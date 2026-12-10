"""Complete comparison of production histories against the independent oracle."""

from collections import Counter
from typing import TypedDict

from poker_pro_ai.core.extensive_game import (
    ChanceNode, PlayerNode, TerminalNode, TraversalBudget, traverse,
)
from poker_pro_ai.research.kuhn import KuhnGame
from poker_pro_ai.research.kuhn_reference import reference_recall, reference_tree


class KuhnValidation(TypedDict):
    """Complete deterministic structural evidence, no estimated/strategic values."""

    history_nodes: int
    chance_nodes: int
    player_nodes: int
    terminal_nodes: int
    edges: int
    maximum_depth: int
    information_sets: int
    members_per_set: int
    player_0_sets: int
    player_1_sets: int
    recall_members_checked: int
    terminal_payoffs_compared: int
    failed_cases: list[str]


def validate_kuhn() -> KuhnValidation:
    """Raise on any mismatch; validate all 55 histories, including hidden partitions."""
    records = traverse(KuhnGame(), TraversalBudget(256, 8, 16))
    reference = reference_tree()
    if {r.history for r in records} != set(reference):
        raise ValueError('history coverage mismatch')
    kinds: Counter[str] = Counter()
    observed_partition: dict[str, set[tuple[str, ...]]] = {}
    expected_partition: dict[str, set[tuple[str, ...]]] = {}
    for record in records:
        node, expected = record.node, reference[record.history]
        if isinstance(node, ChanceNode):
            kind = 'chance'
            if (tuple(a for a, _ in node.outcomes) != expected.actions
                    or tuple(p for _, p in node.outcomes) != expected.probabilities):
                raise ValueError('chance edge mismatch')
        elif isinstance(node, PlayerNode):
            kind = 'player'
            if expected.information is None:
                raise ValueError('missing reference information')
            actor, rank, public = expected.information
            # Independently encode the documented closed-alphabet format.
            key = str(actor) + ':' + rank + ':' + ','.join(public)
            if (node.player != expected.actor or node.actions != expected.actions
                    or node.information_set != key):
                raise ValueError('actor/action/information mismatch')
            observed_partition.setdefault(node.information_set, set()).add(record.history)
            expected_partition.setdefault(key, set()).add(record.history)
        elif isinstance(node, TerminalNode):
            kind = 'terminal'
            if node.utilities != expected.utilities:
                raise ValueError('terminal payoff mismatch')
        else:
            raise ValueError('unknown node')
        if kind != expected.kind:
            raise ValueError('node kind mismatch')
        kinds[kind] += 1
    if observed_partition != expected_partition:
        raise ValueError('information partition mismatch')
    recall = reference_recall(reference)
    result: KuhnValidation = {
        'history_nodes': len(records), 'chance_nodes': kinds['chance'],
        'player_nodes': kinds['player'], 'terminal_nodes': kinds['terminal'],
        'edges': len(records) - 1, 'maximum_depth': max(len(r.history) for r in records),
        'information_sets': recall['information_sets'],
        'members_per_set': recall['members_per_set'],
        'player_0_sets': recall['player_0_sets'], 'player_1_sets': recall['player_1_sets'],
        'recall_members_checked': recall['recall_members_checked'],
        'terminal_payoffs_compared': kinds['terminal'], 'failed_cases': [],
    }
    if (result['history_nodes'], result['chance_nodes'], result['player_nodes'],
        result['terminal_nodes'], result['edges'], result['maximum_depth']) != (55, 1, 24, 30, 54, 4):
        raise ValueError('full-tree counts mismatch')
    return result
