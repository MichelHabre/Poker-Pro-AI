"""Standard 52-card values and starting-hand combinatorics, schema version 1."""

from collections.abc import Iterable
from dataclasses import dataclass
from enum import IntEnum
from itertools import combinations

RANK_SYMBOLS = "23456789TJQKA"
SUIT_SYMBOLS = "cdhs"


class Rank(IntEnum):
    """Ranks use their natural high-poker values; ace is 14."""

    TWO = 2
    THREE = 3
    FOUR = 4
    FIVE = 5
    SIX = 6
    SEVEN = 7
    EIGHT = 8
    NINE = 9
    TEN = 10
    JACK = 11
    QUEEN = 12
    KING = 13
    ACE = 14


class Suit(IntEnum):
    """Suit codes are serialization identifiers, never hand tiebreakers."""

    CLUBS = 0
    DIAMONDS = 1
    HEARTS = 2
    SPADES = 3


@dataclass(frozen=True, slots=True, order=True)
class Card:
    """Immutable card: code = 4 * (rank - 2) + suit, in [0, 51]."""

    code: int

    def __post_init__(self) -> None:
        if type(self.code) is not int or not 0 <= self.code < 52:
            raise ValueError("Card code must be an integer from 0 through 51")

    @classmethod
    def from_parts(cls, rank: Rank, suit: Suit) -> "Card":
        """Construct from explicit enums; reject raw integers and unknown cards."""
        if not isinstance(rank, Rank) or not isinstance(suit, Suit):
            raise ValueError("Expected Rank and Suit enums")
        return cls(4 * (int(rank) - 2) + int(suit))

    @classmethod
    def parse(cls, text: str) -> "Card":
        """Parse exactly two case-sensitive ASCII characters, e.g. 'As' or 'Tc'."""
        if not isinstance(text, str) or len(text) != 2:
            raise ValueError("Expected a two-character card token")
        if text[0] not in RANK_SYMBOLS or text[1] not in SUIT_SYMBOLS:
            raise ValueError("Invalid card rank or suit")
        return cls(4 * RANK_SYMBOLS.index(text[0]) + SUIT_SYMBOLS.index(text[1]))

    @property
    def rank(self) -> Rank:
        """Return natural rank, with ace high."""
        return Rank(self.code // 4 + 2)

    @property
    def suit(self) -> Suit:
        """Return the suit enum."""
        return Suit(self.code % 4)

    def __str__(self) -> str:
        return RANK_SYMBOLS[self.code // 4] + SUIT_SYMBOLS[self.code % 4]


def validate_cards(cards: Iterable[Card]) -> tuple[Card, ...]:
    """Materialize once and reject non-card values and repeated physical cards."""
    result = tuple(cards)
    if any(not isinstance(card, Card) for card in result):
        raise ValueError("Expected Card instances")
    if len(set(result)) != len(result):
        raise ValueError("Duplicate physical cards")
    return result


def parse_cards(text: str) -> tuple[Card, ...]:
    """Parse compact or whitespace-separated tokens; empty input means no cards."""
    if not isinstance(text, str):
        raise ValueError("Expected card text")
    tokens = text.split()
    if any(len(token) % 2 for token in tokens):
        raise ValueError("Incomplete card token")
    return validate_cards(Card.parse(token[i:i + 2]) for token in tokens
                          for i in range(0, len(token), 2))


def serialize_cards(cards: Iterable[Card]) -> str:
    """Serialize a validated sequence to canonical compact ASCII, preserving order."""
    return "".join(map(str, validate_cards(cards)))


def standard_cards() -> tuple[Card, ...]:
    """Return all 52 cards in ascending code order."""
    return tuple(Card(code) for code in range(52))


def starting_combinations() -> tuple[tuple[Card, Card], ...]:
    """Return the 1,326 unordered distinct two-card combinations exactly once."""
    return tuple((a, b) for a, b in combinations(standard_cards(), 2))


def starting_class(cards: Iterable[Card]) -> str:
    """Return AA, AKs or AKo; class membership implies no strategic strength."""
    hand = validate_cards(cards)
    if len(hand) != 2:
        raise ValueError("A starting hand requires two distinct cards")
    high, low = sorted(hand, key=lambda card: card.rank, reverse=True)
    ranks = RANK_SYMBOLS[int(high.rank) - 2] + RANK_SYMBOLS[int(low.rank) - 2]
    if high.rank == low.rank:
        return ranks
    return ranks + ("s" if high.suit == low.suit else "o")


def starting_classes() -> tuple[str, ...]:
    """Return all 169 canonical starting classes in lexical order."""
    return tuple(sorted({starting_class(pair) for pair in starting_combinations()}))
