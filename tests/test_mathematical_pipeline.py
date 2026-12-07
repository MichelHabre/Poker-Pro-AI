"""Consolidation regressions: explicit cross-module scenarios, no new production math."""

from collections.abc import Iterable
from fractions import Fraction as F
from itertools import combinations
from math import log, sqrt

import pytest

from poker_pro_ai.adapters.pokerkit_evaluator import PokerKitEvaluator
from poker_pro_ai.core.cards import Card, parse_cards as c, serialize_cards
from poker_pro_ai.core.deck import Deck
from poker_pro_ai.core.decision_math import TerminalCall, fold_value
from poker_pro_ai.core.equity import EquityEngine, EquityScenario, SamplingExhausted
from poker_pro_ai.core.equity_value import value_equity
from poker_pro_ai.core.evaluation import EvaluatedHand, HandCategory, HandValue
from poker_pro_ai.core.ranges import WeightedRange
from tests.reference.decision_payoffs import call_tickets
from tests.reference.high_poker import five
from tests.reference.showdown import reference_equity


class ReferenceEvaluator:
    """Test-only port implementation using the independent classifier, no PokerKit."""

    def evaluate(self, cards: Iterable[Card]) -> EvaluatedHand:
        key, best = max((five(subset), subset) for subset in combinations(tuple(cards), 5))
        return EvaluatedHand(HandValue(HandCategory(key[0]), key[1]), best)


@pytest.mark.parametrize('evaluator', [PokerKitEvaluator(), ReferenceEvaluator()])
def test_blocked_weighted_range_deck_equity_to_net_cashflows(evaluator) -> None:
    hero, board, dead = c('AsAd'), c('2c3d7h9sTc'), c('Qc')
    known = hero+board+dead
    deck = Deck(seed=20261207)
    deck.remove(known)
    replay = Deck(seed=20261207)
    replay.remove(c(serialize_cards(known)))
    assert deck.remaining == replay.remaining
    assert len(deck) == 44 and not set(known).intersection(deck.remaining)
    raw = WeightedRange([(c('KhKd'), 1), (c('7c7d'), 2), (c('AcAh'), 3),
                         (c('AsKs'), 5), (c('QcQd'), 7)])
    filtered = raw.without(known)
    assert {serialize_cards(e.cards): e.weight for e in filtered.entries} == {
        serialize_cards(tuple(sorted(c('KhKd')))): F(1, 6),
        serialize_cards(tuple(sorted(c('7c7d')))): F(1, 3),
        serialize_cards(tuple(sorted(c('AcAh')))): F(1, 2),
    }
    scenario = EquityScenario(hero, (raw,), board, dead)
    source = EquityEngine(evaluator).exact(scenario)
    events, shares, outcomes = reference_equity(scenario)
    assert source.player_equities == shares == (F(5, 12), F(7, 12))
    assert (source.win_probability, source.tie_probability, source.loss_probability) == events
    assert sum(events) == sum(shares) == 1 and source.outcomes == outcomes == 3
    assert source == EquityEngine(evaluator).exact(EquityScenario(hero, (filtered,), board, dead))
    valuation = value_equity(source, TerminalCall.from_opponent_bet(100, 50, 50).equity_model)
    assert valuation.net_value == call_tickets(150, 50, (1, 0, 0, 2, 2, 2)) == F(100, 3)
    assert valuation.source is source and valuation.uncertainty is None
    assert source.method == 'exact_weighted_enumeration' and source.complete
    assert fold_value() == 0  # Previous contributions were sunk, not new spending.
    assert all(a in valuation.assumptions for a in source.assumptions)


@pytest.mark.parametrize('evaluator', [PokerKitEvaluator(), ReferenceEvaluator()])
def test_turn_runout_exclusion_flows_into_exact_call_value(evaluator) -> None:
    # AA vs KK: two losing kings among 44 rivers; mark Kc dead -> one among 43.
    hero, board, opponent, dead = c('AsAd'), c('2c3d7h9s'), c('KhKd'), c('Kc')
    remaining = Deck(excluded=hero+board+opponent+dead)
    assert len(remaining) == 43 and not set(dead).intersection(remaining.remaining)
    scenario = EquityScenario(hero, (WeightedRange.known(opponent),), board, dead)
    source = EquityEngine(evaluator).exact(scenario)
    events, shares, outcomes = reference_equity(scenario)
    assert events == (F(42, 43), F(0), F(1, 43))
    assert source.player_equities == shares and source.outcomes == outcomes == 43
    assert source.equity == F(42, 43)
    value = value_equity(source, TerminalCall(150, 50).equity_model)
    assert value.net_value == call_tickets(150, 50, (1,)*42+(0,)) == F(6250, 43)


@pytest.mark.parametrize('strategy', ['rejection', 'enumerated_joint'])
def test_joint_conditioned_multiway_sampling_to_ev_and_uncertainty(strategy: str) -> None:
    # All legal showdowns are a board-only three-way tie. Overlapping priors still
    # require legal joint conditioning; a blocked entry must never reach evaluation.
    board, hero = c('AsKsQsJsTs'), c('2c3c')
    first = WeightedRange([(c('4c5c'), 3), (c('6c7c'), 1), (c('As2d'), 9)])
    second = WeightedRange([(c('4c8c'), 1), (c('9cTc'), 1)])
    scenario = EquityScenario(hero, (first, second), board)
    engine = EquityEngine(PokerKitEvaluator())
    exact = engine.exact(scenario)
    _, shares, count = reference_equity(scenario)
    assert count == 3 and exact.player_equities == shares == (F(1, 3),)*3
    estimate = engine.monte_carlo(scenario, samples=50, seed=314159, strategy=strategy)
    assert estimate == engine.monte_carlo(scenario, samples=50, seed=314159, strategy=strategy)
    assert estimate.player_equities == shares and sum(shares) == 1
    if strategy == 'rejection':
        assert estimate.sampling.attempts > estimate.sampling.accepted
    else:
        assert estimate.sampling.rejection_rate == 0
    # Eligible final common pot 90, additional cost 30 -> exactly zero at 1/3.
    view = value_equity(estimate, TerminalCall(60, 30).equity_model)
    assert view.net_value == call_tickets(60, 30, (3,)) == 0
    assert view.source.method == 'monte_carlo' and view.source.complete
    assert view.uncertainty.sample_variance == 0 and view.uncertainty.normal_interval is None
    radius = sqrt(log(2/(1-estimate.uncertainty.confidence))/(2*50))
    expected = (90*max(0, 1/3-radius)-30, 90*min(1, 1/3+radius)-30)
    assert view.uncertainty.hoeffding_interval == pytest.approx(expected)
    assert view.uncertainty.hoeffding_interval[0] < 0 < view.uncertainty.hoeffding_interval[1]
    with pytest.raises(SamplingExhausted) as caught:
        engine.monte_carlo(scenario, samples=50, max_attempts=4, seed=314159, strategy=strategy)
    partial = caught.value.partial_result
    assert partial is not None and not partial.complete
    with pytest.raises(ValueError, match='Incomplete'):
        value_equity(partial, TerminalCall(60, 30).equity_model)


@pytest.mark.parametrize('strategy', ['rejection', 'enumerated_joint'])
def test_nondegenerate_joint_prior_to_ev_cashflow_moments(strategy: str) -> None:
    # Three legal joints have masses 3/8,1/8,1/8; the first wins outright.
    # Conditioning gives win 3/5, not the 3/4 of sequential renormalization.
    from statistics import variance

    scenario = EquityScenario(c('AsAd'), (
        WeightedRange([(c('KhKd'), 3), (c('7c7d'), 1)]),
        WeightedRange([(c('KhQd'), 1), (c('QsQh'), 1)])), c('2c3d7h9sTc'))
    engine = EquityEngine(PokerKitEvaluator())
    exact = engine.exact(scenario)
    assert exact.player_equities == reference_equity(scenario)[1]
    assert exact.equity == F(3, 5)
    model = TerminalCall(120, 30).equity_model
    assert value_equity(exact, model).net_value == call_tickets(120, 30, (1, 1, 1, 0, 0)) == 60
    n = 200
    estimated = engine.monte_carlo(scenario, samples=n, seed=1234, strategy=strategy)
    view = value_equity(estimated, model)
    wins = estimated.win_probability*n
    assert wins.denominator == 1 and estimated.tie_probability == 0
    wallets = (120,)*int(wins)+(-30,)*(n-int(wins))
    assert view.net_value == F(sum(wallets), n)
    independent_sample_variance = variance(tuple(F(x) for x in wallets))
    assert view.uncertainty.sample_variance == pytest.approx(float(independent_sample_variance))
    assert view.uncertainty.standard_error == pytest.approx(sqrt(float(independent_sample_variance)/n))
    # Fixed seed/sample count, conservative Hoeffding tolerance; no claim of nominal
    # normal-interval coverage. Model/behavior uncertainty remains unmeasured.
    assert abs(float(estimated.equity-F(3, 5))) < sqrt(log(2/1e-10)/(2*n))
    assert any('not quantified' in a for a in view.assumptions)
