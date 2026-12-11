"""Independent exact fixtures and adversarial information-set evaluation tests."""

from dataclasses import FrozenInstanceError
from fractions import Fraction as F
from itertools import product
from typing import Any

import pytest

from poker_pro_ai.core.extensive_game import (
    ChanceNode, GameValidationError, Node, PlayerNode, TerminalNode,
    TraversalBudget, TraversalBudgetError, traverse,
)
from poker_pro_ai.core.strategy_evaluation import (
    BehavioralProfile, best_response, evaluate_profile, profile_metrics,
)
from poker_pro_ai.research.kuhn import KuhnGame
from poker_pro_ai.research.kuhn_profiles import kuhn_profile, reference_bits
from poker_pro_ai.research.kuhn_strategy_reference import (
    ASYMMETRIC, UNIFORM, Fixture, enumerate_responses, equilibrium, ledger_utility,
)

FIXTURES = (equilibrium(F(0)), equilibrium(F(1, 6)), equilibrium(F(1, 3)),
            UNIFORM, ASYMMETRIC)


@pytest.mark.parametrize('fixture', FIXTURES)
def test_exact_kuhn_metrics_and_independent_64_policy_maxima(fixture: Fixture) -> None:
    m = profile_metrics(KuhnGame(), kuhn_profile(fixture))
    assert m.utilities == ledger_utility(fixture)
    for i, response in enumerate(m.responses):
        enumeration = enumerate_responses(fixture, i)
        assert len(enumeration) == 64
        assert len({p for p, _ in enumeration}) == 64
        assert response.utility == max(value for _, value in enumeration)
        assert ledger_utility(fixture, i, reference_bits(response))[i] == response.utility
        assert len(response.policy) == 6
    if fixture in FIXTURES[:3]:
        assert m.utilities == (-F(1, 18), F(1, 18))
        assert tuple(r.utility for r in m.responses) == m.utilities
        assert m.gains == (0, 0)
        assert m.nash_conv == m.exploitability == 0
    elif fixture == UNIFORM:
        assert m.utilities == (F(1, 8), -F(1, 8))
        assert tuple(r.utility for r in m.responses) == (F(1, 2), F(5, 12))
        assert m.gains == (F(3, 8), F(13, 24))
        assert m.nash_conv == F(11, 12) and m.exploitability == F(11, 24)
    else:
        # Separate five-ending ledger expansion gives the exact rational tuple.
        assert m.utilities == (F(17, 240), -F(17, 240))
        assert tuple(r.utility for r in m.responses) == (F(1, 9), F(7, 72))
        assert m.gains == (F(29, 720), F(121, 720))
        assert m.nash_conv == F(5, 24) and m.exploitability == F(5, 48)


@pytest.mark.parametrize('player', (0, 1))
@pytest.mark.parametrize('fixture', FIXTURES)
def test_all_64_pure_policy_root_values_not_only_maximum(fixture: Fixture, player: int) -> None:
    base = kuhn_profile(fixture)
    for bits, expected in enumerate_responses(fixture, player):
        # Keep conversion explicit and independent of production evaluation.
        entries = []
        for key, dist in base.entries:
            actor, rank, public = key.split(':')
            if int(actor) != player:
                entries.append((key, dist))
                continue
            index = 'JQK'.index(rank) + (3 if public in ('check,bet', 'bet') else 0)
            aggressive = 'call' if public in ('check,bet', 'bet') else 'bet'
            chosen = aggressive if bits[index] else next(a for a, _ in dist if a != aggressive)
            entries.append((key, tuple((a, F(int(a == chosen))) for a, _ in dist)))
        actual = evaluate_profile(KuhnGame(), BehavioralProfile(KuhnGame(), entries))
        assert actual.utilities[player] == expected


def test_every_history_reach_independently_from_prefixes() -> None:
    game = KuhnGame()
    profile = kuhn_profile(ASYMMETRIC)
    table = {r.history: r.node for r in traverse(game)}
    weights = {k: dict(dist) for k, dist in profile.entries}
    evaluation = evaluate_profile(game, profile)
    assert len(evaluation.reaches) == 55 and evaluation.terminal_mass == 1
    for reach in evaluation.reaches:
        factors = [F(1)] * 3
        for index, action in enumerate(reach.history):
            node = table[reach.history[:index]]
            if isinstance(node, ChanceNode):
                factors[2] *= dict(node.outcomes)[action]
            else:
                assert isinstance(node, PlayerNode)
                factors[node.player] *= weights[node.information_set][action]
        assert (reach.r0, reach.r1, reach.rc) == tuple(factors)
        assert reach.full == factors[0]*factors[1]*factors[2]
        for player in (0, 1):
            assert reach.opponent_only(player) == factors[1-player]
            assert reach.counterfactual(player) == factors[2]*factors[1-player]


class TableGame:
    """Small original games; states are complete histories, keys hide private edges."""

    def __init__(self, nodes: dict[tuple[str, ...], Node]) -> None:
        self.nodes = nodes

    def root(self) -> tuple[str, ...]:
        return ()

    def node(self, state: tuple[str, ...]) -> Node:
        return self.nodes[state]

    def transition(self, state: tuple[str, ...], action: str) -> tuple[str, ...]:
        return state + (action,)


def payoff(value: int) -> TerminalNode:
    return TerminalNode((F(value), F(-value)))


def coin_game(p: F = F(1, 2), own: bool = False, opponent: bool = False) -> TableGame:
    nodes: dict[tuple[str, ...], Node] = {}
    prefix = ('play',) if own else ()
    if own:
        nodes[()] = PlayerNode(0, 'entry', ('skip', 'play'))
        nodes[('skip',)] = payoff(0)
    nodes[prefix] = ChanceNode((('H', p), ('T', 1-p)))
    for coin in ('H', 'T'):
        h = prefix + (coin,)
        if opponent:
            nodes[h] = PlayerNode(1, coin, ('gate', 'skip'))
            nodes[h + ('skip',)] = payoff(0)
            h += ('gate',)
        nodes[h] = PlayerNode(0, 'guess', ('H', 'T'))
        for guess in ('H', 'T'):
            nodes[h + (guess,)] = payoff(1 if guess == coin else -1)
    return TableGame(nodes)


def coin_profile(game: TableGame, gated: bool = False, own: bool = False) -> BehavioralProfile:
    entries = [('guess', (('H', F(1, 2)), ('T', F(1, 2))))]
    if gated:
        entries.extend([('H', (('gate', F(4, 5)), ('skip', F(1, 5)))),
                        ('T', (('gate', F(1, 5)), ('skip', F(4, 5))))])
    if own:
        entries.append(('entry', (('skip', F(1)), ('play', F()))))
    return BehavioralProfile(game, entries)


def test_hidden_fair_coin_consistent_policy_not_clairvoyant() -> None:
    game = coin_game()
    response = best_response(game, coin_profile(game), 0)
    assert response.utility == 0  # Per-hidden-history maximization would give+1.
    assert response.policy == (('guess', 'H'),)
    assert response.action_scores == (('guess', (('H', F()), ('T', F()))),)
    # Selected policy has no coin/history-indexed branches.
    assert len(response.policy) == 1


def test_unequal_chance_opponent_and_zero_own_reach() -> None:
    game = coin_game(F(1, 4), own=True, opponent=True)
    profile = coin_profile(game, gated=True, own=True)
    evaluated = evaluate_profile(game, profile)
    response = best_response(game, profile, 0)
    assert dict(response.policy) == {'entry': 'play', 'guess': 'H'}
    assert response.utility == F(1, 20)  # (1/4)(4/5) -(3/4)(1/5).
    assert dict(dict(response.action_scores)['guess']) == {'H': F(1, 20), 'T': -F(1, 20)}
    reach = {r.history: r for r in evaluated.reaches}
    for coin, expected in [('H', F(1, 5)), ('T', F(3, 20))]:
        r = reach[('play', coin, 'gate')]
        assert r.full == r.r0 == 0 and r.counterfactual(0) == expected
    # Squaring the chance prefix would incorrectly prefer T.
    assert F(1, 4)**2*F(4, 5) < F(3, 4)**2*F(1, 5)


def test_zero_counterfactual_reach_uses_declared_first_action() -> None:
    game = coin_game(F(1, 4), opponent=True)
    entries = list(coin_profile(game, gated=True).entries)
    entries = [(k, (('gate', F()), ('skip', F(1)))) if k in ('H', 'T') else (k, d)
               for k, d in entries]
    response = best_response(game, BehavioralProfile(game, entries), 0)
    assert response.policy == (('guess', 'H'),) and response.utility == 0
    assert dict(response.action_scores)['guess'] == (('H', F()), ('T', F()))


def test_later_responder_information_set_resolved_before_earlier() -> None:
    nodes: dict[tuple[str, ...], Node] = {(): PlayerNode(0, 'start', ('exit', 'enter')),
                                        ('exit',): payoff(0)}
    nodes[('enter',)] = ChanceNode((('H', F(3, 4)), ('T', F(1, 4))))
    for coin in ('H', 'T'):
        h = ('enter', coin)
        nodes[h] = PlayerNode(0, 'middle', ('quit', 'go'))
        nodes[h + ('quit',)] = payoff(0)
        nodes[h + ('go',)] = PlayerNode(0, 'last', ('T', 'H'))
        for guess in ('T', 'H'):
            nodes[h + ('go', guess)] = payoff(1 if guess == coin else -1)
    game = TableGame(nodes)
    profile = BehavioralProfile(game, [(k, tuple((a, F(1, 2)) for a in actions))
                                       for k, actions in [('start', ('exit', 'enter')),
                                                          ('middle', ('quit', 'go')),
                                                          ('last', ('T', 'H'))]])
    response = best_response(game, profile, 0)
    assert dict(response.policy) == {'start': 'enter', 'middle': 'go', 'last': 'H'}
    assert response.utility == F(1, 2)


@pytest.mark.parametrize('bad', [F(-1), 0, 1, True, .5, '1/2', None])
def test_non_fraction_negative_rejected_even_unreachable(bad: Any) -> None:
    game = coin_game(own=True)
    entries: Any = list(coin_profile(game, own=True).entries)
    entries[1] = ('guess', [('H', bad), ('T', F(1, 2))])
    # Replace by key rather than rely on traversal order.
    entries = [(k, [('H', bad), ('T', F(1, 2))]) if k == 'guess' else (k, d)
               for k, d in entries]
    with pytest.raises(GameValidationError):
        BehavioralProfile(game, entries)


@pytest.mark.parametrize('bad', [[], [('guess', [])], [('guess', [('H', F(1))])],
    [('guess', [('H', F(1, 2)), ('T', F(1, 3))])],
    [('guess', [('H', F(1, 2)), ('H', F(1, 2))])],
    [('guess', [('H', F(1)), ('T', F()), ('illegal', F())])],
    [('guess', [('H', F(1)), ('T', F())]), ('extra', [('H', F(1))])],
    [('guess', [('H', F(1)), ('T', F())])]*2,
    [('guess', [('H', F(1)), ('T', F())]), ('guess', [('H', F()), ('T', F(1))])],
    [('guess', [('H', F(1, 3)), ('T', F(1, 3))])], None, [('guess', None)], [('guess', [('H',)])]])
def test_malformed_complete_profiles(bad: Any) -> None:
    with pytest.raises(GameValidationError):
        BehavioralProfile(coin_game(), bad)


def test_profile_copy_and_frozen_storage() -> None:
    game = coin_game()
    distribution = [('T', F(1, 3)), ('H', F(2, 3))]
    entries = [('guess', distribution)]
    profile = BehavioralProfile(game, entries)
    distribution.clear()
    entries.clear()
    assert profile.entries == (('guess', (('H', F(2, 3)), ('T', F(1, 3)))),)
    with pytest.raises(FrozenInstanceError):
        profile.entries = ()  # type: ignore[misc]


@pytest.mark.parametrize('player', [-1, 2, True, '0', None])
def test_invalid_player(player: Any) -> None:
    game = coin_game()
    with pytest.raises(GameValidationError):
        best_response(game, coin_profile(game), player)
    with pytest.raises(GameValidationError):
        evaluate_profile(game, coin_profile(game)).reaches[0].counterfactual(player)


@pytest.mark.parametrize('budget', [TraversalBudget(54), TraversalBudget(256, 3),
                                  TraversalBudget(256, 8, 5)])
@pytest.mark.parametrize('operation', ['bind', 'evaluate', 'response', 'metrics'])
def test_budget_exhaustion_never_partial_exact_result(budget: TraversalBudget, operation: str) -> None:
    game, profile = KuhnGame(), kuhn_profile(UNIFORM)
    with pytest.raises(TraversalBudgetError):
        if operation == 'bind':
            BehavioralProfile(game, profile.entries, budget)
        elif operation == 'evaluate':
            evaluate_profile(game, profile, budget)
        elif operation == 'response':
            best_response(game, profile, 0, budget)
        else:
            profile_metrics(game, profile, budget)


def test_profile_partition_mismatch_and_unreachable_structure() -> None:
    game = coin_game()
    profile = coin_profile(game)
    game.nodes[('H',)] = PlayerNode(1, 'guess', ('H', 'T'))
    with pytest.raises(GameValidationError):
        evaluate_profile(game, profile)  # Inconsistent actors in same set.
    game.nodes[('T',)] = PlayerNode(1, 'guess', ('H', 'T'))
    with pytest.raises(GameValidationError):
        evaluate_profile(game, profile)  # Consistent but different bound partition.
    game.nodes[()] = ChanceNode((('H', F(1)), ('T', F())))
    game.nodes[('T',)] = PlayerNode(0, 'guess', ('illegal',))
    with pytest.raises(GameValidationError):
        evaluate_profile(game, profile)  # Invalid zero-chance branch still traversed.


def test_independent_oracle_has_no_production_evaluation_imports() -> None:
    import ast
    from pathlib import Path
    source = Path('src/poker_pro_ai/research/kuhn_strategy_reference.py').read_text()
    imports = [n.module for n in ast.walk(ast.parse(source)) if isinstance(n, ast.ImportFrom)]
    assert all('core' not in (module or '') and 'kuhn_profiles' not in (module or '')
               for module in imports)


def test_terminal_only_game_empty_profile_and_player_without_sets() -> None:
    game = TableGame({(): payoff(7)})
    m = profile_metrics(game, BehavioralProfile(game, []))
    assert m.utilities == (7, -7) and m.gains == (0, 0)
    assert all(r.policy == () for r in m.responses)


def test_responder_one_reach_and_response_are_symmetric() -> None:
    original = coin_game(F(1, 4), own=True, opponent=True)
    nodes: dict[tuple[str, ...], Node] = {}
    for h, n in original.nodes.items():
        if isinstance(n, PlayerNode):
            nodes[h] = PlayerNode(1-n.player, n.information_set, n.actions)
        elif isinstance(n, TerminalNode):
            nodes[h] = TerminalNode((n.utilities[1], n.utilities[0]))
        else:
            nodes[h] = n
    game = TableGame(nodes)
    profile = coin_profile(game, gated=True, own=True)
    response = best_response(game, profile, 1)
    assert response.utility == F(1, 20)
    assert dict(response.policy) == {'entry': 'play', 'guess': 'H'}
    reaches = {r.history: r for r in evaluate_profile(game, profile).reaches}
    r = reaches[('play', 'H', 'gate')]
    assert r.r1 == r.full == 0 and r.counterfactual(1) == F(1, 5)


def test_nonzero_exact_tie_prefers_declared_order() -> None:
    game = TableGame({(): PlayerNode(0, 'tie', ('z', 'a')),
                      ('z',): payoff(2), ('a',): payoff(2)})
    profile = BehavioralProfile(game, [('tie', [('a', F(1)), ('z', F())])])
    r = best_response(game, profile, 0)
    assert r.policy == (('tie', 'z'),) and r.utility == 2


def test_imperfect_recall_rejected_before_evaluation() -> None:
    game = TableGame({(): PlayerNode(0, 'first', ('a', 'b'))})
    for a in ('a', 'b'):
        game.nodes[(a,)] = PlayerNode(0, 'forgotten', ('end',))
        game.nodes[(a, 'end')] = payoff(1)
    with pytest.raises(GameValidationError, match='imperfect recall'):
        BehavioralProfile(game, [('first', [('a', F(1)), ('b', F())]),
                                ('forgotten', [('end', F(1))])])


def test_standalone_complete_strategy_validation() -> None:
    from poker_pro_ai.research.kuhn_strategy_validation import validate_strategies
    result = validate_strategies()
    assert result['fixture_count'] == 5
    assert result['individual_policy_values_checked'] == 640
    assert result['exhaustive_maxima_checked'] == 10
    assert len(result['budget_rejections']) == 3 and result['failed_cases'] == []


@pytest.mark.parametrize('chance,action', [(F(), 'T'), (F(1), 'H')])
def test_explicit_zero_chance_paths_retained(chance: F, action: str) -> None:
    game = coin_game(chance)
    profile = coin_profile(game)
    evaluated = evaluate_profile(game, profile)
    assert len(evaluated.reaches) == 7 and evaluated.terminal_mass == 1
    assert best_response(game, profile, 0).policy == (('guess', action),)
    assert best_response(game, profile, 0).utility == 1


@pytest.mark.parametrize('fault', ['utility', 'returned_policy'])
def test_independent_validator_rejects_injected_evaluation_defects(
        monkeypatch: pytest.MonkeyPatch, fault: str) -> None:
    from dataclasses import replace
    import poker_pro_ai.research.kuhn_strategy_validation as validation
    original = validation.profile_metrics

    def defective(*args: Any, **kwargs: Any) -> Any:
        result = original(*args, **kwargs)
        if fault == 'utility':
            return replace(result, utilities=(result.utilities[0]+1, result.utilities[1]-1))
        response = result.responses[0]
        wrong = tuple((key, 'fold' if key.endswith('check,bet') else 'check')
                      for key, _ in response.policy)
        return replace(result, responses=(replace(response, policy=wrong), result.responses[1]))

    monkeypatch.setattr(validation, 'profile_metrics', defective)
    with pytest.raises(ValueError, match='independent'):
        validation.validate_strategies()
