"""Schema-2 betting envelope over unchanged schema-1 physical snapshots.

Reachability is audited within one street from a declared origin. A caller-supplied
postflop origin is trusted for prior-street/deal provenance, not a complete replay.
"""

from dataclasses import dataclass, field, replace
from enum import Enum

from poker_pro_ai.core.betting_rules import RoundInfo, _Cursor, _normalize, _seed, _step
from poker_pro_ai.core.game_actions import ActionEvent, BettingRound, LegalAction
from poker_pro_ai.core.game_config import PlayerId, integer
from poker_pro_ai.core.game_state import (
    Phase, PlayerObservation, SimulatorState, TableState, TerminalReason, TerminalState,
)


@dataclass(frozen=True, slots=True)
class ChipReturn:
    """Public refund of unmatched street chips, paired atomically with revision.

    Not winnings. revision==origin revision denotes normalization after postings;
    otherwise it denotes the completed betting action that closed the round.
    """

    player: PlayerId
    round: BettingRound
    amount: int
    revision: int

    def __post_init__(self) -> None:
        if not isinstance(self.player, PlayerId) or not isinstance(self.round, BettingRound):
            raise ValueError("Expected typed return identity/round")
        integer(self.amount, "returned amount", 1)
        integer(self.revision, "return revision")


@dataclass(frozen=True, slots=True)
class BlindPosting:
    player: PlayerId
    nominal: int
    posted: int

    def __post_init__(self) -> None:
        if not isinstance(self.player, PlayerId):
            raise ValueError("Expected blind player")
        integer(self.nominal, "nominal blind", 1)
        integer(self.posted, "posted blind", 1)
        if self.posted > self.nominal:
            raise ValueError("Posted blind exceeds nominal")


def _context(origin: TableState) -> BettingRound:
    if not isinstance(origin, TableState):
        raise ValueError("Expected a validated street origin")
    origin.validate()
    if len(origin.config.seats) != 2:
        raise ValueError("Executable betting supports heads-up only")
    if origin.phase is Phase.TERMINAL or origin.actor is not None:
        raise ValueError("Street origin must be nonterminal and have no selected actor")
    if any(p.folded or p.revealed for p in origin.players):
        raise ValueError("Street origin requires two unrevealed live players")
    round_ = BettingRound(origin.phase.value)
    if round_ is BettingRound.PREFLOP:
        if origin.history or origin.revision:
            raise ValueError("Preflop origin must be initial blind postings")
        for i, p in enumerate(origin.players):
            nominal = origin.config.small_blind if i == origin.config.button.value else origin.config.big_blind
            posted = min(nominal, origin.config.seats[i].starting_stack)
            if p.total_contribution != posted or p.street_contribution != posted:
                raise ValueError("Preflop origin disagrees with blind postings")
    else:
        if any(p.street_contribution for p in origin.players):
            raise ValueError("New postflop street contributions must start at zero")
        if origin.players[0].total_contribution != origin.players[1].total_contribution:
            raise ValueError("Heads-up prior street must have normalized equal commitments")
        if any(e.round is round_ for e in origin.history):
            raise ValueError("Postflop origin already contains current-round actions")
    return round_


def _returns(cursor: _Cursor, entries: tuple[tuple[int, int], ...], round_: BettingRound,
             revision: int) -> tuple[ChipReturn, ...]:
    return tuple(ChipReturn(cursor.players[i].player, round_, amount, revision) for i, amount in entries)


def _table(origin: TableState, cursor: _Cursor, history: tuple[ActionEvent, ...], revision: int) -> TableState:
    terminal = None
    if cursor.info.complete:
        if sum(not p.folded for p in cursor.players) == 1:
            terminal = TerminalState(TerminalReason.LAST_PLAYER, BettingRound(origin.phase.value))
        elif origin.phase is Phase.RIVER:
            terminal = TerminalState(TerminalReason.SHOWDOWN, BettingRound.RIVER)
    actor = None if cursor.info.complete else cursor.players[cursor.info.pending[0]].player
    return replace(origin, players=cursor.players, phase=Phase.TERMINAL if terminal else origin.phase,
                   actor=actor, history=history, revision=revision, terminal=terminal)


@dataclass(frozen=True, slots=True)
class BettingState:
    """Privileged immutable street state, never passed directly to a policy.

    snapshot is authoritative for live chips/cards. origin is historical public
    provenance; metadata is cross-checked by deterministic legal street replay.
    No independently mutable duplicated financial state is stored.
    """

    snapshot: SimulatorState = field(repr=False)
    origin: TableState = field(repr=False)
    info: RoundInfo
    returns: tuple[ChipReturn, ...] = ()
    schema_version: int = 2

    def __post_init__(self) -> None:
        self.validate()

    def validate(self) -> None:
        if type(self.schema_version) is not int or self.schema_version != 2:
            raise ValueError("Unsupported betting schema")
        if not isinstance(self.snapshot, SimulatorState) or not isinstance(self.info, RoundInfo):
            raise ValueError("Expected physical snapshot and betting metadata")
        self.snapshot.validate()
        round_ = _context(self.origin)
        if type(self.returns) is not tuple or any(not isinstance(e, ChipReturn) for e in self.returns):
            raise ValueError("Expected immutable chip-return events")
        current = self.snapshot.table
        start = len(self.origin.history)
        if current.history[:start] != self.origin.history:
            raise ValueError("Historical action prefix changed")
        cursor, entries = _normalize(_seed(self.origin.players, round_, self.origin.config.big_blind,
                                            self.origin.config.button.value))
        refunds = _returns(cursor, entries, round_, self.origin.revision)
        for offset, event in enumerate(current.history[start:], 1):
            if cursor.info.complete or event.player != cursor.players[cursor.info.pending[0]].player:
                raise ValueError("History acts after closure or out of turn")
            cursor, spent, all_in, entries = _step(cursor, event.action)
            expected = ActionEvent(start+offset-1, event.player, round_, event.action, spent, all_in)
            if event != expected:
                raise ValueError("Action history amount/round/status disagrees with replay")
            refunds += _returns(cursor, entries, round_, self.origin.revision+offset)
        expected_table = _table(self.origin, cursor, current.history,
                                self.origin.revision+len(current.history)-start)
        if current != expected_table or self.info != cursor.info or self.returns != refunds:
            raise ValueError("Snapshot, rights, obligations, returns or revision disagree with street replay")

    @property
    def round(self) -> BettingRound:
        return BettingRound(self.origin.phase.value)

    @property
    def nominal_bring_in(self) -> int:
        return self.origin.config.big_blind if self.round is BettingRound.PREFLOP else 0

    @property
    def highest_outstanding(self) -> int:
        """Current target level; an empty pending queue still means no obligation."""
        return _Cursor(self.snapshot.table.players, self.info, self.nominal_bring_in).highest

    @property
    def blind_postings(self) -> tuple[BlindPosting, ...]:
        if self.round is not BettingRound.PREFLOP:
            return ()
        c = self.origin.config
        return tuple(BlindPosting(p.player, c.small_blind if i == c.button.value else c.big_blind,
                                  p.street_contribution) for i, p in enumerate(self.origin.players))


class BettingError(Enum):
    INVALID_REQUEST = "invalid-request"
    UNSUPPORTED_STATE = "unsupported-state"
    STALE_REVISION = "stale-revision"
    WRONG_ACTOR = "wrong-actor"
    ROUND_COMPLETE = "round-complete"
    ILLEGAL_ACTION = "illegal-action"
    INVALID_AMOUNT = "invalid-amount"
    REVISION_LIMIT = "revision-limit"


@dataclass(frozen=True, slots=True)
class BettingResult:
    """Exactly a new privileged state or a payload-free public rejection code."""

    state: BettingState | None = field(default=None, repr=False)
    error: BettingError | None = None

    def __post_init__(self) -> None:
        if (self.state is None) == (self.error is None):
            raise ValueError("Expected exactly one transition state or error")
        if self.state is not None and not isinstance(self.state, BettingState):
            raise ValueError("Expected BettingState")
        if self.error is not None and not isinstance(self.error, BettingError):
            raise ValueError("Expected BettingError")


@dataclass(frozen=True, slots=True)
class BettingObservation:
    """Selected immutable public metadata, own cards, and actor-only legal bounds."""

    player: PlayerObservation
    info: RoundInfo
    returns: tuple[ChipReturn, ...]
    legal: tuple[LegalAction, ...]
    schema_version: int = 2

    def __post_init__(self) -> None:
        if type(self.schema_version) is not int or self.schema_version != 2:
            raise ValueError("Unsupported betting observation schema")
        if not isinstance(self.player, PlayerObservation) or not isinstance(self.info, RoundInfo):
            raise ValueError("Expected selected player view/metadata")
        if type(self.returns) is not tuple or any(not isinstance(e, ChipReturn) for e in self.returns):
            raise ValueError("Expected public return events")
        if type(self.legal) is not tuple or any(not isinstance(d, LegalAction) for d in self.legal):
            raise ValueError("Expected immutable legal descriptors")
