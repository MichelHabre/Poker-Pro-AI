"""Finite simulation decks with explicit local randomness and atomic operations."""

from collections.abc import Iterable
from random import Random

from poker_pro_ai.core.cards import Card, standard_cards, validate_cards


class Deck:
    """Own the remaining cards; first remaining card is next to draw.

    With no seed, retain canonical code order. With an integer seed, shuffle a
    fresh canonical deck after exclusions using a private Random instance.
    Reproducibility requires the same interpreter, seed and operation sequence.
    """

    def __init__(self, *, excluded: Iterable[Card] = (), seed: int | None = None) -> None:
        known = set(validate_cards(excluded))
        if seed is not None and type(seed) is not int:
            raise ValueError("Seed must be an integer or None")
        self._cards = [card for card in standard_cards() if card not in known]
        if seed is not None:
            self.shuffle(Random(seed))

    @property
    def remaining(self) -> tuple[Card, ...]:
        """Immutable snapshot of remaining cards in draw order."""
        return tuple(self._cards)

    def __len__(self) -> int:
        return len(self._cards)

    def shuffle(self, rng: Random) -> None:
        """Shuffle using an injected RNG; never use or seed the module-global RNG."""
        if not isinstance(rng, Random):
            raise ValueError("Expected a local Random instance")
        rng.shuffle(self._cards)

    def remove(self, cards: Iterable[Card]) -> None:
        """Remove known cards atomically; fail if any is absent or repeated."""
        removed = set(validate_cards(cards))
        if not removed.issubset(self._cards):
            raise ValueError("Cannot remove a card absent from the deck")
        self._cards = [card for card in self._cards if card not in removed]

    def draw(self, count: int = 1) -> tuple[Card, ...]:
        """Draw without replacement; zero is allowed, overdraw is atomic failure."""
        if type(count) is not int or not 0 <= count <= len(self):
            raise ValueError("Draw count must be an integer within remaining capacity")
        drawn = tuple(self._cards[:count])
        del self._cards[:count]
        return drawn
