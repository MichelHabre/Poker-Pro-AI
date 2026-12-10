"""Independent Kuhn rules-table oracle, not importing production game contracts.

Original derivation from the five legal public lines and contributions minus payout.
Not an independent external software evaluator; full finite enumeration is independent
of the model's transitions, selected-view/key builder and terminal utility routine.
"""

from dataclasses import dataclass
from fractions import Fraction


@dataclass(frozen=True)
class ReferenceHistory:
    """Primitive reference description keyed by root-relative action sequence."""

    kind: str
    actor: int | None = None
    actions: tuple[str, ...] = ()
    probabilities: tuple[Fraction, ...] = ()
    information: tuple[int, str, tuple[str, ...]] | None = None
    utilities: tuple[Fraction, ...] = ()


def reference_tree() -> dict[tuple[str, ...], ReferenceHistory]:
    """Construct every history directly from an independent finite rules table."""
    cards = ('J', 'Q', 'K')
    deals = tuple(a + b for a in cards for b in cards if a != b)
    result: dict[tuple[str, ...], ReferenceHistory] = {(): ReferenceHistory('chance', actions=deals,
                                  probabilities=(Fraction(1, 6),) * 6)}
    decisions: tuple[tuple[tuple[str, ...], int, tuple[str, ...]], ...] = (
        ((), 0, ('check', 'bet')),
        (('check',), 1, ('check', 'bet')),
        (('bet',), 1, ('call', 'fold')),
        (('check', 'bet'), 0, ('call', 'fold')),
    )
    # Line, contributions (including ante), folding player if any.
    endings: tuple[tuple[tuple[str, ...], tuple[int, int], int | None], ...] = (
        (('check', 'check'), (1, 1), None),
        (('bet', 'call'), (2, 2), None),
        (('bet', 'fold'), (2, 1), 1),
        (('check', 'bet', 'call'), (2, 2), None),
        (('check', 'bet', 'fold'), (1, 2), 0),
    )
    strength = {'J': 11, 'Q': 12, 'K': 13}
    for deal in deals:
        for line, actor, actions in decisions:
            result[(deal,) + line] = ReferenceHistory(
                'player', actor, actions, information=(actor, deal[actor], line))
        for line, contributions, folded in endings:
            winner = (1 - folded if folded is not None
                      else int(strength[deal[1]] > strength[deal[0]]))
            # Pay total pot to winner, subtract each player's own ante + wager.
            net = tuple(Fraction((sum(contributions) if player == winner else 0)
                                 - contributions[player]) for player in (0, 1))
            result[(deal,) + line] = ReferenceHistory('terminal', utilities=net)
    return result


def reference_recall(tree: dict[tuple[str, ...], ReferenceHistory]) -> dict[str, int]:
    """Check complete partition and own remembered sequence using only the table.

    Reconstruct prior own decisions from every proper history prefix. This does
    not consume production traversal's carried memory or its consistency result.
    """
    remembered: dict[tuple[int, str, tuple[str, ...]],
                     tuple[tuple[tuple[int, str, tuple[str, ...]], str], ...]] = {}
    members: dict[tuple[int, str, tuple[str, ...]], int] = {}
    for history, record in tree.items():
        if record.information is None:
            continue
        own: list[tuple[tuple[int, str, tuple[str, ...]], str]] = []
        for index in range(len(history)):
            prior = tree[history[:index]]
            if prior.actor == record.actor and prior.information is not None:
                own.append((prior.information, history[index]))
        key = record.information
        memory = tuple(own)
        if remembered.setdefault(key, memory) != memory:
            raise ValueError('independent perfect-recall mismatch')
        members[key] = members.get(key, 0) + 1
    if len(members) != 12 or any(count != 2 for count in members.values()):
        raise ValueError('independent partition cardinality mismatch')
    return {'information_sets': len(members), 'members_per_set': 2,
            'player_0_sets': sum(key[0] == 0 for key in members),
            'player_1_sets': sum(key[0] == 1 for key in members),
            'recall_members_checked': sum(members.values())}
