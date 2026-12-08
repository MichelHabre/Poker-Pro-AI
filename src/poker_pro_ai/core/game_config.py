"""Immutable simulator configuration, schema 1; no simulator is implemented."""

from dataclasses import dataclass
from enum import Enum

MAX_CHIPS = 2**63 - 1
RULES_VERSION = "nlhe-cash-v1"


def integer(value: int, name: str, minimum: int = 0) -> None:
    """Reject bool/float coercions and amounts outside the declared chip budget."""
    if type(value) is not int or not minimum <= value <= MAX_CHIPS:
        raise ValueError(f"{name} must be an integer in [{minimum}, {MAX_CHIPS}]")


@dataclass(frozen=True, slots=True, order=True)
class PlayerId:
    """Stable opaque identity, independent of the player's current seat."""

    value: str

    def __post_init__(self) -> None:
        if type(self.value) is not str or not self.value or len(self.value) > 64:
            raise ValueError("Player identifier must contain 1–64 ASCII characters")
        if any(not (c.isascii() and (c.isalnum() or c in "_-")) for c in self.value):
            raise ValueError("Player identifier must use ASCII letters/digits/_/-")


@dataclass(frozen=True, slots=True, order=True)
class SeatId:
    """Clockwise physical position, zero-based; not an upstream player index."""

    value: int

    def __post_init__(self) -> None:
        if type(self.value) is not int or not 0 <= self.value < 9:
            raise ValueError("Seat must be an integer from 0 through 8")


class GameVariant(Enum):
    """Only standard single-board, cash-game no-limit Hold'em is specified."""

    NLHE_CASH = "nlhe-cash"


@dataclass(frozen=True, slots=True)
class SeatConfig:
    """An occupied seat and its initial integer-chip bankroll."""

    seat: SeatId
    player: PlayerId
    starting_stack: int

    def __post_init__(self) -> None:
        if not isinstance(self.seat, SeatId) or not isinstance(self.player, PlayerId):
            raise ValueError("Expected typed seat and player identifiers")
        integer(self.starting_stack, "starting_stack", 1)


@dataclass(frozen=True, slots=True)
class GameConfig:
    """2–9 occupied seats; structural support does not imply multiway execution.

    All stacks/contributions use chip_unit as an indivisible accounting label.
    No currency conversion, rake, ante, straddle or tournament mode is implicit.
    There is no production runtime yet, including heads-up.
    """

    seats: tuple[SeatConfig, ...]
    button: SeatId
    small_blind: int = 1
    big_blind: int = 2
    chip_unit: str = "research-chip"
    variant: GameVariant = GameVariant.NLHE_CASH
    rules_version: str = RULES_VERSION
    schema_version: int = 1

    def __post_init__(self) -> None:
        if type(self.seats) is not tuple or not 2 <= len(self.seats) <= 9:
            raise ValueError("Expected an immutable tuple of 2–9 occupied seats")
        if any(not isinstance(s, SeatConfig) for s in self.seats):
            raise ValueError("Expected SeatConfig values")
        if tuple(s.seat.value for s in self.seats) != tuple(range(len(self.seats))):
            raise ValueError("Seats must be contiguous in clockwise order")
        if len({s.player for s in self.seats}) != len(self.seats):
            raise ValueError("Duplicate player identity")
        if not isinstance(self.button, SeatId) or self.button.value >= len(self.seats):
            raise ValueError("Button must identify an occupied seat")
        integer(self.small_blind, "small_blind", 1)
        integer(self.big_blind, "big_blind", 1)
        if self.small_blind > self.big_blind:
            raise ValueError("Small blind cannot exceed big blind")
        integer(sum(s.starting_stack for s in self.seats), "table chip supply", 1)
        if type(self.chip_unit) is not str or not self.chip_unit.strip() or len(self.chip_unit) > 64:
            raise ValueError("Expected a nonempty chip-unit label up to 64 characters")
        if self.variant is not GameVariant.NLHE_CASH or self.rules_version != RULES_VERSION:
            raise ValueError("Unsupported variant/rules version")
        if type(self.schema_version) is not int or self.schema_version != 1:
            raise ValueError("Unsupported configuration schema")

    @classmethod
    def heads_up(cls) -> "GameConfig":
        """Default research stacks: 100 BB each, SB=1, BB=2, button=seat 0."""
        return cls(tuple(SeatConfig(SeatId(i), PlayerId(f"p{i}"), 200) for i in range(2)), SeatId(0))

    @property
    def small_blind_seat(self) -> SeatId:
        """Heads-up button is SB; multiway SB is first clockwise from button."""
        return SeatId((self.button.value + (len(self.seats) != 2)) % len(self.seats))

    @property
    def big_blind_seat(self) -> SeatId:
        """BB follows SB clockwise."""
        return SeatId((self.small_blind_seat.value + 1) % len(self.seats))
