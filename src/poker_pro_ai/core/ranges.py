"""Static weighted physical holdings; no betting-history or behavioral inference."""

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from fractions import Fraction
from math import isfinite
from typing import Literal, TypeAlias

from poker_pro_ai.core.cards import Card, starting_class, starting_classes, starting_combinations, validate_cards

Holding: TypeAlias = tuple[Card, Card]
Weight: TypeAlias = int | float | Fraction


def holding(cards: Iterable[Card]) -> Holding:
    """Canonicalize two distinct cards independently of input order."""
    values = tuple(sorted(validate_cards(cards)))
    if len(values) != 2:
        raise ValueError("A holding requires exactly two distinct cards")
    return values[0], values[1]


def rational_weight(value: Weight) -> Fraction:
    """Preserve rational weights; finite floats mean their decimal str(value)."""
    if isinstance(value, bool) or not isinstance(value, (int, float, Fraction)):
        raise ValueError("Weight must be an int, Fraction or finite float")
    if isinstance(value, float):
        if not isfinite(value):
            raise ValueError("Weight must be finite")
        result = Fraction(str(value))
    else:
        result = Fraction(value)
    if result < 0:
        raise ValueError("Weight must be nonnegative")
    return result


@dataclass(frozen=True, slots=True)
class RangeEntry:
    """Normalized probability mass for one physical unordered holding."""

    cards: Holding
    weight: Fraction


@dataclass(frozen=True, slots=True, init=False)
class WeightedRange:
    """Immutable normalized distribution over distinct physical holdings.

    Duplicate entries are rejected, including reversed or zero-weight duplicates.
    Zero weights are excluded; an empty/zero-mass range is invalid.
    """

    entries: tuple[RangeEntry, ...]

    def __init__(self, entries: Iterable[tuple[Iterable[Card], Weight]]) -> None:
        seen: set[Holding] = set()
        positive: list[tuple[Holding, Fraction]] = []
        for cards, raw_weight in entries:
            pair, weight = holding(cards), rational_weight(raw_weight)
            if pair in seen:
                raise ValueError("Duplicate physical holding")
            seen.add(pair)
            if weight:
                positive.append((pair, weight))
        total = sum((weight for _, weight in positive), Fraction(0))
        if not total:
            raise ValueError("Range has no positive probability mass")
        object.__setattr__(self, "entries", tuple(RangeEntry(pair, weight/total)
                           for pair, weight in sorted(positive)))

    @classmethod
    def from_classes(cls, weights: Mapping[str, Weight], *,
                     weight_mode: Literal["per_combination", "per_class"]) -> "WeightedRange":
        """Expand classes; weight mode is mandatory to prevent 6/4/12 ambiguity.

        per_class divides a class's weight equally across all its physical combos.
        Blocker removal occurs afterwards and renormalizes surviving physical mass.
        """
        if weight_mode not in ("per_combination", "per_class"):
            raise ValueError("Unknown class weight mode")
        valid = set(starting_classes())
        if any(name not in valid for name in weights):
            raise ValueError("Unknown canonical starting-hand class")
        groups: dict[str, list[Holding]] = {name: [] for name in weights}
        for pair in starting_combinations():
            name = starting_class(pair)
            if name in groups:
                groups[name].append(pair)
        expanded: list[tuple[Iterable[Card], Weight]] = []
        for name, pairs in groups.items():
            weight = rational_weight(weights[name])
            if weight_mode == "per_class":
                weight /= len(pairs)
            expanded.extend((pair, weight) for pair in pairs)
        return cls(expanded)

    @classmethod
    def uniform(cls, *, excluded: Iterable[Card] = ()) -> "WeightedRange":
        """All legal two-card holdings have equal mass."""
        known = set(validate_cards(excluded))
        return cls((pair, 1) for pair in starting_combinations() if not known.intersection(pair))

    @classmethod
    def known(cls, cards: Iterable[Card]) -> "WeightedRange":
        """A known opponent holding represented as a point-mass range."""
        return cls([(holding(cards), 1)])

    def without(self, cards: Iterable[Card]) -> "WeightedRange":
        """Condition on no known-card collision; reject empty surviving support."""
        known = set(validate_cards(cards))
        return WeightedRange((entry.cards, entry.weight) for entry in self.entries
                             if not known.intersection(entry.cards))
