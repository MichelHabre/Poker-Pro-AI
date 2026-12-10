"""Complete independently tabulated Kuhn tree and selected-information evidence."""

import ast
from dataclasses import FrozenInstanceError, fields, replace
from fractions import Fraction
import inspect

import pytest

from poker_pro_ai.core.extensive_game import GameValidationError, PlayerNode, traverse
from poker_pro_ai.research.kuhn import KuhnGame, KuhnInformation, KuhnState, information
from poker_pro_ai.research import kuhn_reference
from poker_pro_ai.research.kuhn_reference import reference_recall, reference_tree
from poker_pro_ai.research.kuhn_validation import validate_kuhn


def test_complete_tree():
    assert validate_kuhn() == {
        'history_nodes': 55, 'chance_nodes': 1, 'player_nodes': 24,
        'terminal_nodes': 30, 'edges': 54, 'maximum_depth': 4,
        'information_sets': 12, 'members_per_set': 2,
        'player_0_sets': 6, 'player_1_sets': 6, 'recall_members_checked': 24,
        'terminal_payoffs_compared': 30, 'failed_cases': [],
    }


@pytest.mark.parametrize('history,expected', [
    (h, r.utilities) for h, r in reference_tree().items() if r.kind == 'terminal'])
def test_every_terminal_payoff(history, expected):
    game, state = KuhnGame(), KuhnState()
    for action in history:
        state = game.transition(state, action)
    assert game.node(state).utilities == expected
    assert sum(expected) == 0
    assert abs(expected[0]) in (1, 2)


def test_all_transitions_pure_and_deterministic():
    game = KuhnGame()
    for record in traverse(game):
        state = record.state
        snapshot = (state.deal, state.public, hash(state))
        node = record.node
        actions = node.actions if isinstance(node, PlayerNode) else (
            tuple(a for a, _ in node.outcomes) if record.history == () else ())
        for action in actions:
            first = game.transition(state, action)
            assert first == game.transition(state, action)
            assert first is not state
            assert snapshot == (state.deal, state.public, hash(state))
        with pytest.raises(FrozenInstanceError):
            state.deal = 'JQ'


def test_information_partition_and_hidden_card_invariance():
    seen = {}
    for record in traverse(KuhnGame()):
        if not isinstance(record.node, PlayerNode):
            continue
        view = information(record.state)
        assert [f.name for f in fields(view)] == ['player', 'rank', 'public']
        assert view.rank == record.state.deal[view.player]
        assert record.node.information_set == view.key
        seen.setdefault(view.key, []).append((view, record.state.deal))
    assert len(seen) == 12
    for members in seen.values():
        assert len(members) == 2
        assert members[0][0] == members[1][0]
        assert members[0][1] != members[1][1]
    # Every distinct legitimate acting-player observation has a distinct key.
    views = {pair[0] for members in seen.values() for pair in members}
    assert len(views) == len({v.key for v in views}) == 12


@pytest.mark.parametrize('state', [KuhnState(), KuhnState('JQ', ('check', 'check'))])
def test_nonacting_information_rejected(state):
    with pytest.raises(GameValidationError):
        information(state)


@pytest.mark.parametrize('deal,public', [
    ('JJ', ()), ('AJ', ()), ('JQK', ()), (3, ()),
    (None, ('check',)), ('JQ', ['check']), ('JQ', ('raise',)),
    ('JQ', ('call',)), ('JQ', ('check', 'fold')), ('JQ', (False,)),
])
def test_invalid_states(deal, public):
    with pytest.raises(GameValidationError):
        KuhnState(deal, public)


@pytest.mark.parametrize('args', [(True, 'J', ()), (2, 'J', ()), (0, 'A', ()),
                                  (1, 'J', ()), (0, 'J', ['check', 'bet']),
                                  (0, 'J', ('check', 'check'))])
def test_invalid_information(args):
    with pytest.raises(GameValidationError):
        KuhnInformation(*args)


@pytest.mark.parametrize('state,action', [
    (KuhnState(), 'JJ'), (KuhnState(), None),
    (KuhnState('JQ'), 'call'), (KuhnState('JQ'), 'raise'),
    (KuhnState('JQ', ('bet',)), 'check'),
    (KuhnState('JQ', ('check', 'check')), 'bet'),
])
def test_illegal_actions(state, action):
    before = hash(state)
    with pytest.raises(GameValidationError):
        KuhnGame().transition(state, action)
    assert hash(state) == before


def test_reference_has_no_production_imports():
    tree = ast.parse(inspect.getsource(kuhn_reference))
    imports = [n.module for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)]
    assert imports == ['dataclasses', 'fractions']


def test_independent_recall_detects_corrupted_partition():
    tree = reference_tree()
    first = tree[('JQ',)]
    tree[('KQ',)] = replace(tree[('KQ',)], information=first.information)
    with pytest.raises(ValueError):
        reference_recall(tree)


def test_oracle_catches_wrong_utility(monkeypatch):
    original = KuhnGame.node
    from poker_pro_ai.core.extensive_game import TerminalNode

    def wrong(self, state):
        node = original(self, state)
        return TerminalNode((Fraction(0), Fraction(0))) if isinstance(node, TerminalNode) else node
    monkeypatch.setattr(KuhnGame, 'node', wrong)
    with pytest.raises(ValueError, match='payoff'):
        validate_kuhn()


def test_oracle_catches_wrong_selected_key(monkeypatch):
    original_key = KuhnInformation.key.fget
    monkeypatch.setattr(KuhnInformation, 'key',
                        property(lambda self: original_key(self) + ':wrong'))
    with pytest.raises(ValueError, match='information'):
        validate_kuhn()


def test_independent_recall_compares_own_remembered_sequence():
    tree = reference_tree()
    history = ('JQ', 'check', 'bet')
    tree[history] = replace(tree[history], information=tree[('JQ',)].information)
    with pytest.raises(ValueError, match='recall'):
        reference_recall(tree)


def test_oracle_catches_wrong_chance_probabilities(monkeypatch):
    from poker_pro_ai.core.extensive_game import ChanceNode
    original = KuhnGame.node

    def wrong(self, state):
        node = original(self, state)
        if isinstance(node, ChanceNode):
            entries = list(node.outcomes)
            entries[0] = (entries[0][0], Fraction(1, 12))
            entries[1] = (entries[1][0], Fraction(1, 4))
            return ChanceNode(tuple(entries))
        return node
    monkeypatch.setattr(KuhnGame, 'node', wrong)
    with pytest.raises(ValueError, match='chance'):
        validate_kuhn()


def test_oracle_catches_wrong_legal_order(monkeypatch):
    original = KuhnGame.node

    def wrong(self, state):
        node = original(self, state)
        return replace(node, actions=tuple(reversed(node.actions))) if isinstance(node, PlayerNode) else node
    monkeypatch.setattr(KuhnGame, 'node', wrong)
    with pytest.raises(ValueError, match='action'):
        validate_kuhn()
