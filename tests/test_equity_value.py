"""Precomputed equity provenance, fractional ties and independent EV uncertainty."""

from dataclasses import replace
from fractions import Fraction as F
from math import sqrt
from statistics import variance

import pytest

from poker_pro_ai.adapters.pokerkit_evaluator import PokerKitEvaluator
from poker_pro_ai.core.cards import parse_cards as cards
from poker_pro_ai.core.decision_math import TerminalCall, TerminalBet, check_to_showdown
from poker_pro_ai.core.equity import (
    EquityEngine, EquityResult, EquityScenario, MonteCarloUncertainty, SamplingExhausted, SamplingStats,
)
from poker_pro_ai.core.equity_value import value_equity
from poker_pro_ai.core.expected_value import AffineValue
from poker_pro_ai.core.ranges import WeightedRange
from tests.reference.decision_payoffs import call_tickets


def river() -> EquityScenario:
    opponent = WeightedRange([(cards('KhKd'), 1), (cards('7c7d'), 2), (cards('AcAh'), 3)])
    return EquityScenario(cards('AsAd'), (opponent,), cards('2c3d7h9sTc'))


@pytest.fixture(scope='module')
def exact() -> EquityResult:
    return EquityEngine(PokerKitEvaluator()).exact(river())


@pytest.fixture(scope='module')
def estimate() -> EquityResult:
    return EquityEngine(PokerKitEvaluator()).monte_carlo(river(), samples=100, seed=20261207)


def test_exact_fractional_share_not_outright_win(exact: EquityResult) -> None:
    assert exact.equity == F(5, 12) and exact.win_probability == F(1, 6)
    model = TerminalCall(150, 50).equity_model
    result = value_equity(exact, model)
    assert result.net_value == F(100, 3)
    assert result.net_value == call_tickets(150, 50, (1, 0, 0, 2, 2, 2))
    assert result.net_value != model.at(exact.win_probability)
    assert result.source is exact and result.model is model and result.uncertainty is None
    assert all(a in result.assumptions for a in exact.assumptions+model.assumptions)


@pytest.mark.parametrize('players', [2, 3, 4, 6])
def test_multiway_board_tie_fractional_equity(players: int) -> None:
    holdings = ['2c3c', '4c5c', '6c7c', '8c9c', 'TcJc'][:players-1]
    scenario = EquityScenario(cards('2d3d'), tuple(WeightedRange.known(cards(h)) for h in holdings), cards('AsKsQsJsTs'))
    source = EquityEngine(PokerKitEvaluator()).exact(scenario)
    assert source.equity == F(1, players) and source.tie_probability == 1
    model = TerminalCall(100*(players-1), 100).equity_model
    assert value_equity(source, model).net_value == 0
    assert sum(source.player_equities) == 1


def test_estimated_equity_method_and_uncertainty_preserved(estimate: EquityResult) -> None:
    model = TerminalCall(150, 50).equity_model
    result = value_equity(estimate, model)
    assert result.source is estimate and result.source.method == 'monte_carlo'
    assert result.net_value == 200*estimate.equity-50
    u, original = result.uncertainty, estimate.uncertainty
    assert u is not None and original is not None
    assert u.sample_variance == pytest.approx(40000*original.sample_variance)
    assert u.standard_error == pytest.approx(200*original.standard_error)
    assert u.confidence == original.confidence
    assert u.normal_interval == pytest.approx(tuple(200*x-50 for x in original.normal_interval))
    assert u.hoeffding_interval == pytest.approx(tuple(200*x-50 for x in original.hoeffding_interval))
    assert any('behavior' in a and 'not quantified' in a for a in result.assumptions)


def test_independent_event_sample_variance_propagation() -> None:
    # Six actual fractional-share observations; use independent statistics.variance.
    shares = (F(1), F(0), F(0), F(1, 2), F(1, 2), F(1, 2))
    sample_variance = float(variance(shares))
    u = MonteCarloUncertainty(sample_variance, sqrt(sample_variance/6),
                              (0.1, 0.9), (0.0, 1.0), 0.95, 'test iid tickets')
    source = EquityResult(F(1, 6), F(1, 2), F(1, 3), F(5, 12), (F(5, 12), F(7, 12)),
                          6, 'monte_carlo', ('Explicit synthetic iid ticket fixture',), True,
                          u, SamplingStats(6, 6, 6, F(0), 'rejection', 7))
    for a, b in [(200, -50), (-200, 70), (0, 30)]:
        v = value_equity(source, AffineValue(F(a), F(b)))
        cashflows = tuple(a*x+b for x in shares)
        assert v.net_value == sum(cashflows)/6
        assert v.uncertainty.sample_variance == pytest.approx(float(variance(cashflows)))
        assert v.uncertainty.standard_error == pytest.approx(sqrt(float(variance(cashflows))/6))
        assert v.uncertainty.normal_interval == pytest.approx(tuple(sorted((a*0.1+b, a*0.9+b))))
        assert v.uncertainty.hoeffding_interval == pytest.approx(tuple(sorted((b, a+b))))


def test_bet_integration_is_conditional_equity_not_check_equity(exact: EquityResult) -> None:
    bet = TerminalBet(100, 50)
    result = value_equity(exact, bet.equity_model(F(1, 3)))
    assert result.net_value == bet.value(fold_probability=F(1, 3), call_probability=F(2, 3), called_equity=F(5, 12))
    separately_specified_check = check_to_showdown(100).at(F(2, 5))
    assert separately_specified_check == 40
    assert any('conditional on call' in a for a in result.assumptions)


def test_incomplete_sampling_rejected_by_default_and_explicitly_labeled() -> None:
    engine = EquityEngine(PokerKitEvaluator())
    with pytest.raises(SamplingExhausted) as caught:
        engine.monte_carlo(river(), samples=100, max_attempts=10, seed=19)
    partial = caught.value.partial_result
    assert partial is not None and not partial.complete
    with pytest.raises(ValueError, match='Incomplete'):
        value_equity(partial, TerminalCall(150, 50).equity_model)
    view = value_equity(partial, TerminalCall(150, 50).equity_model, allow_incomplete=True)
    assert view.source is partial and not view.source.complete
    assert view.source.sampling.accepted == 10 and view.source.sampling.requested == 100


@pytest.mark.parametrize('samples', [1, 10])
def test_zero_observed_variance_and_n_one_remain_explicit(samples: int) -> None:
    tie = EquityScenario(cards('2c3c'), (WeightedRange.known(cards('4c5c')),), cards('AsKsQsJsTs'))
    result = EquityEngine(PokerKitEvaluator()).monte_carlo(tie, samples=samples, seed=4)
    view = value_equity(result, TerminalCall(150, 50).equity_model)
    assert view.net_value == 50 and view.uncertainty.normal_interval is None
    if samples == 1:
        assert view.uncertainty.sample_variance is None and view.uncertainty.standard_error is None
    else:
        assert view.uncertainty.sample_variance == 0 and view.uncertainty.standard_error == 0
    assert view.uncertainty.hoeffding_interval[0] < 50 < view.uncertainty.hoeffding_interval[1]


@pytest.mark.parametrize('change', [
    {'complete': False}, {'equity': F(2)}, {'outcomes': 0}, {'outcomes': True},
    {'player_equities': (F(1, 4), F(1, 4))}, {'win_probability': F(2)},
    {'method': 'unknown'}, {'method': 'monte_carlo'}, {'tie_probability': F(0)},
    {'equity': F(0), 'player_equities': (F(0), F(1))}, {'complete': 1}])
def test_invalid_equity_contract_rejected(exact: EquityResult, change: dict) -> None:
    with pytest.raises(ValueError):
        value_equity(replace(exact, **change), check_to_showdown(100))


@pytest.mark.parametrize('change', [
    {'uncertainty': None}, {'sampling': None}, {'complete': False}, {'outcomes': 101},
    {'method': 'exact_weighted_enumeration'}])
def test_invalid_estimator_metadata_rejected(estimate: EquityResult, change: dict) -> None:
    with pytest.raises(ValueError):
        value_equity(replace(estimate, **change), check_to_showdown(100), allow_incomplete=True)


@pytest.mark.parametrize('change', [{'confidence': 1.0}, {'sample_variance': -1.0},
    {'standard_error': float('nan')}, {'normal_interval': (0.9, 0.1)},
    {'hoeffding_interval': (-0.1, 1.0)}, {'normal_interval': (0.99, 1.0)}])
def test_malformed_uncertainty_rejected(estimate: EquityResult, change: dict) -> None:
    u = replace(estimate.uncertainty, **change)
    with pytest.raises(ValueError):
        value_equity(replace(estimate, uncertainty=u), check_to_showdown(100))


@pytest.mark.parametrize('change', [{'accepted': 0}, {'attempts': 0}, {'requested': 99},
    {'accepted': True}, {'rejection_rate': F(1, 2)}])
def test_malformed_sampling_counts_rejected(estimate: EquityResult, change: dict) -> None:
    sampling = replace(estimate.sampling, **change)
    with pytest.raises(ValueError):
        value_equity(replace(estimate, sampling=sampling), check_to_showdown(100))


def test_large_exact_values_and_floating_reporting_limit(exact: EquityResult, estimate: EquityResult) -> None:
    model = check_to_showdown(10**500)
    assert value_equity(exact, model).net_value == F(5*10**500, 12)
    with pytest.raises(ValueError, match='reporting capacity'):
        value_equity(estimate, model)


@pytest.mark.parametrize('change', [
    {'sample_variance': None}, {'standard_error': None}, {'standard_error': 0.0},
    {'sample_variance': 0.0, 'standard_error': 0.0, 'normal_interval': (0.0, 1.0)}])
def test_incoherent_sampling_moments_rejected(estimate: EquityResult, change: dict) -> None:
    u = replace(estimate.uncertainty, **change)
    with pytest.raises(ValueError):
        value_equity(replace(estimate, uncertainty=u), check_to_showdown(100))


def test_fractional_tie_bounds_for_forged_results(exact: EquityResult) -> None:
    # A tie cannot award the entire pot or zero share to a tied hero.
    for equity in (F(1, 6), F(2, 3)):
        with pytest.raises(ValueError, match='Fractional equity'):
            value_equity(replace(exact, equity=equity, player_equities=(equity, 1-equity)), check_to_showdown(100))


def test_n_one_cannot_claim_sample_variance(estimate: EquityResult) -> None:
    sampling = replace(estimate.sampling, accepted=1, requested=1, attempts=1, rejection_rate=F(0))
    with pytest.raises(ValueError, match='One sample'):
        value_equity(replace(estimate, outcomes=1, sampling=sampling), check_to_showdown(100))
