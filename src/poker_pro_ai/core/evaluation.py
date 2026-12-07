"""Library-neutral high-poker evaluation contracts, version 1.

Larger (category, kickers) values are stronger. Suits never break ties. A royal
flush is an ace-high straight flush, not a tenth category. No payouts are computed.
"""

from collections.abc import Iterable
from dataclasses import dataclass
from enum import IntEnum
from typing import Protocol

from poker_pro_ai.core.cards import Card


class HandCategory(IntEnum):
    """Nine disjoint standard high-poker categories, weakest first."""

    HIGH_CARD = 0
    ONE_PAIR = 1
    TWO_PAIR = 2
    THREE_OF_A_KIND = 3
    STRAIGHT = 4
    FLUSH = 5
    FULL_HOUSE = 6
    FOUR_OF_A_KIND = 7
    STRAIGHT_FLUSH = 8


@dataclass(frozen=True, slots=True, order=True)
class HandValue:
    """Comparison key: category and descending significance of rank tiebreakers.

    Examples: pair (pair, k1, k2, k3), two pair (high pair, low pair, kicker),
    full house (trips, pair), straight (high rank,), wheel (5,).
    Values are produced by evaluators; they do not represent cards or probabilities.
    """

    category: HandCategory
    kickers: tuple[int, ...]


@dataclass(frozen=True, slots=True)
class EvaluatedHand:
    """Best five physical cards and value; compare `.value` for split-pot ties.

    Where multiple subsets tie, the adapter returns a deterministic representative.
    The physical-card representative must not be used as a poker tiebreaker.
    """

    value: HandValue
    best_five: tuple[Card, ...]


class HandEvaluator(Protocol):
    """Port for exactly five or seven distinct, known standard cards."""

    def evaluate(self, cards: Iterable[Card]) -> EvaluatedHand:
        """Reject invalid inputs and return the strongest five-card high hand."""
        ...
