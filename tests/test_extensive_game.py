"""Adversarial finite-tree contract, budget, partition and perfect-recall checks."""

from dataclasses import FrozenInstanceError
from fractions import Fraction as F

import pytest

from poker_pro_ai.core.extensive_game import (
    ChanceNode, GameValidationError, PlayerNode, TerminalNode, TraversalBudget,
    TraversalBudgetError, traverse,
)
from poker_pro_ai.research.kuhn import KuhnGame


@pytest.mark.parametrize('outcomes', [
    (), [], (('a', F(1, 2)),), (('a', F(-1)), ('b', F(2))),
    (('a', 1),), (('a', 1.0),), (('a', True),),
    (('a', F(1)), ('a', F(0))), (('', F(1)),), ((1, F(1)),),
    (['a', F(1)],), (('a',),), (('a', F(1), 3),),
])
def test_malformed_chance(outcomes):
    with pytest.raises(GameValidationError):
        ChanceNode(outcomes)


@pytest.mark.parametrize('args', [
    (True, 'x', ('a',)), (2, 'x', ('a',)), (-1, 'x', ('a',)),
    (0.0, 'x', ('a',)), (0, '', ('a',)), (0, 3, ('a',)),
    (0, 'x', ()), (0, 'x', ['a']), (0, 'x', ('a', 'a')),
    (0, 'x', ('',)), (0, 'x', (False,)),
])
def test_malformed_player(args):
    with pytest.raises(GameValidationError):
        PlayerNode(*args)


@pytest.mark.parametrize('utilities', [
    (), (F(0),), (F(0), F(0), F(0)), [F(0), F(0)],
    (0, 0), (True, False), (0.0, 0.0), (F(1), F(0)),
])
def test_malformed_utilities(utilities):
    with pytest.raises(GameValidationError):
        TerminalNode(utilities)


@pytest.mark.parametrize('budget', [(0, 8, 16), (256, -1, 16), (256, 8, -1),
                                   (True, 8, 16), (256, 1.0, 16)])
def test_invalid_budget(budget):
    with pytest.raises(GameValidationError):
        TraversalBudget(*budget)


class TableGame:
    """Synthetic immutable-state provider for malformed and transposition tests."""

    def __init__(self, nodes, edges):
        self.nodes, self.edges = nodes, edges

    def root(self):
        return 'root'

    def node(self, state):
        return self.nodes[state]

    def transition(self, state, action):
        return self.edges[state, action]


def diamond():
    return TableGame({'root': ChanceNode((('a', F(1)), ('b', F(0)))),
                      'end': TerminalNode((F(0), F(0)))},
                     {('root', 'a'): 'end', ('root', 'b'): 'end'})


def test_histories_not_states_and_zero_edge_retained():
    records = traverse(diamond(), TraversalBudget(3, 1, 2))
    assert [r.history for r in records] == [(), ('a',), ('b',)]
    assert records[1].state == records[2].state
    assert records == traverse(diamond(), TraversalBudget(3, 1, 2))


@pytest.mark.parametrize('budget', [(2, 1, 2), (3, 0, 2), (3, 1, 1)])
def test_no_partial_success_on_budget(budget):
    with pytest.raises(TraversalBudgetError):
        traverse(diamond(), TraversalBudget(*budget))


def test_terminal_root_zero_depth_zero_edges():
    game = TableGame({'root': TerminalNode((F(-2), F(2)))}, {})
    assert len(traverse(game, TraversalBudget(1, 0, 0))) == 1


def test_cycle_is_path_local_even_on_zero_weight_edge():
    game = diamond()
    game.edges['root', 'b'] = 'root'
    with pytest.raises(GameValidationError, match='cycle'):
        traverse(game)


@pytest.mark.parametrize('other', [PlayerNode(1, 'shared', ('a',)),
                                  PlayerNode(0, 'shared', ('b',))])
def test_inconsistent_information_sets(other):
    game = TableGame({
        'root': ChanceNode((('left', F(1, 2)), ('right', F(1, 2)))),
        'left': PlayerNode(0, 'shared', ('a',)), 'right': other,
        'end': TerminalNode((F(0), F(0)))},
        {('root', 'left'): 'left', ('root', 'right'): 'right',
         ('left', 'a'): 'end', ('right', other.actions[0]): 'end'})
    with pytest.raises(GameValidationError, match='inconsistent'):
        traverse(game)


def test_perfect_recall_cannot_forget_own_action():
    game = TableGame({'root': PlayerNode(0, 'first', ('a', 'b')),
                      'left': PlayerNode(0, 'forgot', ('end',)),
                      'right': PlayerNode(0, 'forgot', ('end',)),
                      'end': TerminalNode((F(0), F(0)))},
                     {('root', 'a'): 'left', ('root', 'b'): 'right',
                      ('left', 'end'): 'end', ('right', 'end'): 'end'})
    with pytest.raises(GameValidationError, match='recall'):
        traverse(game)


def test_perfect_recall_cannot_forget_prior_information():
    game = TableGame({
        'root': ChanceNode((('a', F(1, 2)), ('b', F(1, 2)))),
        'a': PlayerNode(0, 'observed-a', ('go',)),
        'b': PlayerNode(0, 'observed-b', ('go',)),
        'aa': PlayerNode(0, 'forgot', ('end',)),
        'bb': PlayerNode(0, 'forgot', ('end',)),
        'end': TerminalNode((F(0), F(0)))},
        {('root', 'a'): 'a', ('root', 'b'): 'b', ('a', 'go'): 'aa',
         ('b', 'go'): 'bb', ('aa', 'end'): 'end', ('bb', 'end'): 'end'})
    with pytest.raises(GameValidationError, match='recall'):
        traverse(game)


def test_unhashable_state_rejected():
    game = diamond()
    game.edges['root', 'a'] = []
    with pytest.raises(GameValidationError, match='hashable'):
        traverse(game)


def test_unknown_node_rejected():
    game = diamond()
    game.nodes['end'] = object()
    with pytest.raises(GameValidationError, match='unsupported'):
        traverse(game)


def test_immutable_node_and_budget():
    for value, name in [(PlayerNode(0, 'x', ('a',)), 'player'),
                        (ChanceNode((('a', F(1)),)), 'outcomes'),
                        (TerminalNode((F(0), F(0))), 'utilities'),
                        (TraversalBudget(), 'max_nodes')]:
        with pytest.raises(FrozenInstanceError):
            setattr(value, name, None)


def test_exact_kuhn_budget_boundaries():
    assert len(traverse(KuhnGame(), TraversalBudget(55, 4, 6))) == 55
    for budget in [TraversalBudget(54, 4, 6), TraversalBudget(55, 3, 6),
                   TraversalBudget(55, 4, 5)]:
        with pytest.raises(TraversalBudgetError):
            traverse(KuhnGame(), budget)
