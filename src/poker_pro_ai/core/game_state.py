"""Validated post-deal, pre-settlement snapshots and hidden-information views.

Schema 1 deliberately has no transition implementation. Contribution accounting
holds chips in escrow until a later payout engine; terminal means awaiting settlement.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Protocol

from poker_pro_ai.core.cards import Card, validate_cards
from poker_pro_ai.core.game_actions import (
    ActionEvent, ActionRequest, ActionValidationError, BettingRound, LegalAction,
)
from poker_pro_ai.core.game_config import GameConfig, PlayerId, SeatId, integer


class Phase(Enum):
    PREFLOP = "preflop"
    FLOP = "flop"
    TURN = "turn"
    RIVER = "river"
    TERMINAL = "terminal"


class TerminalReason(Enum):
    LAST_PLAYER = "last-player"
    SHOWDOWN = "showdown"


@dataclass(frozen=True, slots=True)
class TerminalState:
    """Hand ended; contributions are still escrowed, not yet paid or returned."""

    reason: TerminalReason
    last_round: BettingRound

    def __post_init__(self) -> None:
        if not isinstance(self.reason, TerminalReason) or not isinstance(self.last_round, BettingRound):
            raise ValueError("Expected terminal reason and last betting round")
        if self.reason is TerminalReason.SHOWDOWN and self.last_round is not BettingRound.RIVER:
            raise ValueError("Showdown requires a complete river runout")


@dataclass(frozen=True, slots=True)
class PlayerState:
    """Public financial state. All-in is derived, never independently writable."""

    player: PlayerId
    seat: SeatId
    stack: int
    street_contribution: int = 0
    total_contribution: int = 0
    folded: bool = False
    revealed: bool = False

    def __post_init__(self) -> None:
        if not isinstance(self.player, PlayerId) or not isinstance(self.seat, SeatId):
            raise ValueError("Expected typed player/seat")
        for name in ("stack", "street_contribution", "total_contribution"):
            integer(getattr(self, name), name)
        if self.street_contribution > self.total_contribution:
            raise ValueError("Street contribution exceeds hand contribution")
        if type(self.folded) is not bool or type(self.revealed) is not bool:
            raise ValueError("Status flags must be bool")
        if self.folded and not self.stack:
            raise ValueError("An all-in player cannot fold")

    @property
    def all_in(self) -> bool:
        return self.stack == 0 and not self.folded


@dataclass(frozen=True, slots=True)
class PrivatePlayerState:
    """Two actual hole cards, retained internally even after folding."""

    player: PlayerId
    hole_cards: tuple[Card, ...]

    def __post_init__(self) -> None:
        if not isinstance(self.player, PlayerId) or type(self.hole_cards) is not tuple:
            raise ValueError("Expected player identity and immutable cards")
        if len(validate_cards(self.hole_cards)) != 2:
            raise ValueError("Exactly two known hole cards required")


def card_tuple(cards: tuple[Card, ...]) -> None:
    if type(cards) is not tuple:
        raise ValueError("Card sequences must be immutable tuples")
    validate_cards(cards)


@dataclass(frozen=True, slots=True)
class TableState:
    """Public snapshot. No cards other than the current public board live here.

    revision counts future mutations, not just betting actions. Snapshot validation
    proves structure/accounting, not historical reachability or betting legality.
    """

    config: GameConfig
    players: tuple[PlayerState, ...]
    phase: Phase
    board: tuple[Card, ...] = ()
    actor: PlayerId | None = None
    history: tuple[ActionEvent, ...] = ()
    terminal: TerminalState | None = None
    revision: int = 0
    schema_version: int = 1

    def __post_init__(self) -> None:
        self.validate()

    def validate(self) -> None:
        """Check snapshot invariants without reconstructing a betting engine."""
        if not isinstance(self.config, GameConfig) or not isinstance(self.phase, Phase):
            raise ValueError("Expected GameConfig and Phase")
        if type(self.players) is not tuple or any(not isinstance(p, PlayerState) for p in self.players):
            raise ValueError("Expected immutable player states")
        if len(self.players) != len(self.config.seats):
            raise ValueError("Player count disagrees with configuration")
        for p, s in zip(self.players, self.config.seats):
            if (p.player, p.seat) != (s.player, s.seat):
                raise ValueError("Player identity/seat order changed")
            if p.stack + p.total_contribution != s.starting_stack:
                raise ValueError("Per-player chip conservation failed before settlement")
        card_tuple(self.board)
        integer(self.revision, "revision")
        if type(self.schema_version) is not int or self.schema_version != 1:
            raise ValueError("Unsupported state schema")
        if self.phase is Phase.TERMINAL:
            if not isinstance(self.terminal, TerminalState) or self.actor is not None:
                raise ValueError("Terminal snapshots need a reason and no actor")
            round_ = self.terminal.last_round
            live = sum(not p.folded for p in self.players)
            if self.terminal.reason is TerminalReason.LAST_PLAYER and live != 1:
                raise ValueError("Fold termination requires exactly one live player")
            if self.terminal.reason is TerminalReason.SHOWDOWN and live < 2:
                raise ValueError("Showdown requires two or more live players")
        else:
            if self.terminal is not None:
                raise ValueError("Nonterminal state cannot carry terminal metadata")
            round_ = BettingRound(self.phase.value)
            if sum(not p.folded for p in self.players) < 2:
                raise ValueError("A single live player requires terminal state")
        expected = {BettingRound.PREFLOP: 0, BettingRound.FLOP: 3,
                    BettingRound.TURN: 4, BettingRound.RIVER: 5}[round_]
        if len(self.board) != expected:
            raise ValueError("Board length disagrees with the current/last round")
        if round_ is BettingRound.PREFLOP and any(
            p.street_contribution != p.total_contribution for p in self.players
        ):
            raise ValueError("Preflop has no prior-street contributions")
        if any(p.revealed for p in self.players):
            if self.terminal is None or self.terminal.reason is not TerminalReason.SHOWDOWN:
                raise ValueError("Version 1 exposes hands only at terminal showdown")
            if any(p.folded and p.revealed for p in self.players):
                raise ValueError("Folded hands remain private in version 1")
        if self.actor is not None:
            if not isinstance(self.actor, PlayerId):
                raise ValueError("Actor must be PlayerId")
            player = next((p for p in self.players if p.player == self.actor), None)
            if player is None or player.folded or player.all_in:
                raise ValueError("Actor must identify an active player with chips")
        # actor=None also represents dealing/runout or a completed street before
        # the next transition; it is not a declaration that no action is legal.
        if type(self.history) is not tuple or any(not isinstance(e, ActionEvent) for e in self.history):
            raise ValueError("Expected immutable action events")
        ids = {p.player for p in self.players}
        rounds = list(BettingRound)
        previous_round = 0
        for i, event in enumerate(self.history):
            index = rounds.index(event.round)
            if event.sequence != i or event.player not in ids or not previous_round <= index <= rounds.index(round_):
                raise ValueError("History has invalid sequence, identity or round order")
            previous_round = index
        if len(self.history) > self.revision:
            raise ValueError("Revision cannot precede action history")

    @property
    def escrow(self) -> int:
        """Committed chips, including uncollected current-street bets; not pot eligibility."""
        return sum(p.total_contribution for p in self.players)


@dataclass(frozen=True, slots=True)
class SimulatorState:
    """Omniscient complete physical-card partition, never a policy input.

    deck_order's first card is next. Burned cards are isolated. No future board is
    stored separately. Debug repr redacts every private field; generic omniscient
    serialization is privileged and MUST NOT be used for observations.
    """

    table: TableState
    private: tuple[PrivatePlayerState, ...] = field(repr=False)
    deck_order: tuple[Card, ...] = field(repr=False)
    burned: tuple[Card, ...] = field(default=(), repr=False)
    replay_seed: int | None = field(default=None, repr=False)

    def __post_init__(self) -> None:
        self.validate()

    def validate(self) -> None:
        if not isinstance(self.table, TableState):
            raise ValueError("Expected TableState")
        self.table.validate()
        if type(self.private) is not tuple or any(not isinstance(p, PrivatePlayerState) for p in self.private):
            raise ValueError("Expected immutable private player states")
        if tuple(p.player for p in self.private) != tuple(p.player for p in self.table.players):
            raise ValueError("Private identities must match clockwise public players")
        card_tuple(self.deck_order)
        card_tuple(self.burned)
        cards = self.table.board + self.burned + self.deck_order + tuple(c for p in self.private for c in p.hole_cards)
        if len(validate_cards(cards)) != 52:
            raise ValueError("Physical cards must partition the entire standard deck")
        if self.replay_seed is not None:
            integer(self.replay_seed, "replay_seed")
        # Burns are fixed research rules, except an early fold ends without more.
        expected_burns = {0: 0, 3: 1, 4: 2, 5: 3}[len(self.table.board)]
        if len(self.burned) != expected_burns:
            raise ValueError("One burn is required before each dealt board street")


@dataclass(frozen=True, slots=True)
class PublicGameState:
    """Selected public fields plus only explicitly exposed hands."""

    table: TableState
    revealed_hands: tuple[PrivatePlayerState, ...]

    def __post_init__(self) -> None:
        if not isinstance(self.table, TableState) or type(self.revealed_hands) is not tuple:
            raise ValueError("Expected public table and immutable revealed hands")
        if any(not isinstance(p, PrivatePlayerState) for p in self.revealed_hands):
            raise ValueError("Expected revealed hand records")
        if tuple(p.player for p in self.revealed_hands) != tuple(p.player for p in self.table.players if p.revealed):
            raise ValueError("Revealed hands disagree with public flags/order")
        validate_cards(self.table.board + tuple(c for p in self.revealed_hands for c in p.hole_cards))


@dataclass(frozen=True, slots=True)
class PlayerObservation:
    """Immutable information set: public values plus exactly the observer's hand."""

    public: PublicGameState
    own: PrivatePlayerState
    schema_version: int = 1

    def __post_init__(self) -> None:
        if not isinstance(self.public, PublicGameState) or not isinstance(self.own, PrivatePlayerState):
            raise ValueError("Expected public view and own private hand")
        if type(self.schema_version) is not int or self.schema_version != 1:
            raise ValueError("Unsupported observation schema")
        if self.own.player not in {p.player for p in self.public.table.players}:
            raise ValueError("Unknown observer")
        others = tuple(c for p in self.public.revealed_hands if p.player != self.own.player for c in p.hole_cards)
        validate_cards(self.public.table.board + others + self.own.hole_cards)
        for p in self.public.revealed_hands:
            if p.player == self.own.player and p != self.own:
                raise ValueError("Own public and private cards disagree")


def observe(state: SimulatorState, observer: PlayerId) -> PlayerObservation:
    """Project validated state by a whitelist; no back-reference to the simulator.

    Immutable public value objects can be shared safely. No policy object receives
    private opponents, deck, burns, RNG/seed or upstream/debug state.
    """
    if not isinstance(state, SimulatorState) or not isinstance(observer, PlayerId):
        raise ValueError("Expected simulator snapshot and typed observer")
    state.validate()
    own = next((p for p in state.private if p.player == observer), None)
    if own is None:
        raise ValueError("Unknown observer")
    exposed = tuple(hand for hand, player in zip(state.private, state.table.players) if player.revealed)
    return PlayerObservation(PublicGameState(state.table, exposed), own)


@dataclass(frozen=True, slots=True)
class TransitionResult:
    """Proposed engine result: exactly success or a typed rejection, never both.

    Privileged orchestrators only. Policies receive observe(result.state, player).
    No executable production transition implementation is supplied in V0.3A.
    """

    state: SimulatorState | None = field(default=None, repr=False)
    error: ActionValidationError | None = None

    def __post_init__(self) -> None:
        if (self.state is None) == (self.error is None):
            raise ValueError("Expected exactly one of state or error")
        if self.state is not None and not isinstance(self.state, SimulatorState):
            raise ValueError("Expected SimulatorState")
        if self.error is not None and not isinstance(self.error, ActionValidationError):
            raise ValueError("Expected ActionValidationError")


class Simulator(Protocol):
    """Proposed privileged port; semantics/adoption require later reviewed engines.

    No RNG is implied by this port. Initialization receives an explicit immutable
    physical deck order from a caller-owned Deck; replay metadata remains private.
    """

    def initialize(self, config: GameConfig, deck_order: tuple[Card, ...]) -> SimulatorState: ...

    def legal_actions(self, state: SimulatorState) -> tuple[LegalAction, ...]: ...

    def apply(self, state: SimulatorState, request: ActionRequest) -> TransitionResult: ...
