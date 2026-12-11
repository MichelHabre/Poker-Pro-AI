"""Explicit Kuhn research fixtures translated to generic selected profiles."""

from fractions import Fraction

from poker_pro_ai.core.strategy_evaluation import BehavioralProfile, BestResponse
from poker_pro_ai.research.kuhn import KuhnGame, KuhnInformation
from poker_pro_ai.research.kuhn_strategy_reference import Fixture, PurePolicy


def kuhn_profile(fixture: Fixture) -> BehavioralProfile:
    """Bind independently specified aggressive probabilities to legal actions."""
    entries: list[tuple[str, tuple[tuple[str, Fraction], ...]]] = []
    for player, public, actions, row, aggressive in (
        (0, (), ('check', 'bet'), 0, 'bet'),
        (0, ('check', 'bet'), ('call', 'fold'), 1, 'call'),
        (1, ('check',), ('check', 'bet'), 2, 'bet'),
        (1, ('bet',), ('call', 'fold'), 3, 'call'),
    ):
        for index, rank in enumerate(('J', 'Q', 'K')):
            p = fixture[row][index]
            entries.append((KuhnInformation(player, rank, public).key,
                            tuple((a, p if a == aggressive else 1-p) for a in actions)))
    return BehavioralProfile(KuhnGame(), entries)


def reference_bits(response: BestResponse) -> PurePolicy:
    """Convert a returned complete selected policy for independent oracle checking."""
    policy = dict(response.policy)
    contexts = (((), 'bet'), (('check', 'bet'), 'call')) if response.player == 0 else (
        (('check',), 'bet'), (('bet',), 'call'))
    return tuple(int(policy[KuhnInformation(response.player, rank, public).key] == aggressive)
                 for public, aggressive in contexts for rank in ('J', 'Q', 'K'))
