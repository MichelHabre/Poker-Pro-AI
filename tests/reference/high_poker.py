"""Transparent five-card classification, independent of PokerKit lookups.

This deliberately slow reference uses only rank frequencies and suit equality.
Seven cards are checked by enumerating all C(7,5)=21 subsets. Integer category
codes are specified independently here, not derived from production enum values.
"""

from collections import Counter
from itertools import combinations

from poker_pro_ai.core.cards import Card


def five(cards: tuple[Card, ...]) -> tuple[int, tuple[int, ...]]:
    """Return conventional category and lexicographic rank tiebreakers."""
    ranks = sorted((int(card.rank) for card in cards), reverse=True)
    counts = Counter(ranks)
    groups = sorted(((count, rank) for rank, count in counts.items()), reverse=True)
    flush = len({card.suit for card in cards}) == 1
    straight = 0
    if len(counts) == 5:
        if ranks[0] - ranks[-1] == 4:
            straight = ranks[0]
        elif ranks == [14, 5, 4, 3, 2]:
            straight = 5
    if flush and straight:
        return 8, (straight,)
    if groups[0][0] == 4:
        return 7, (groups[0][1], groups[1][1])
    if [g[0] for g in groups] == [3, 2]:
        return 6, (groups[0][1], groups[1][1])
    if flush:
        return 5, tuple(ranks)
    if straight:
        return 4, (straight,)
    if groups[0][0] == 3:
        return 3, tuple(g[1] for g in groups)
    if [g[0] for g in groups] == [2, 2, 1]:
        return 2, tuple(g[1] for g in groups)
    if groups[0][0] == 2:
        return 1, tuple(g[1] for g in groups)
    return 0, tuple(ranks)


def seven(cards: tuple[Card, ...]) -> tuple[int, tuple[int, ...]]:
    """Exact best-of-21 reference; no shared production evaluation logic."""
    return max(five(subset) for subset in combinations(cards, 5))
