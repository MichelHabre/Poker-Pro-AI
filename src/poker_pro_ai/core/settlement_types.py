"""Immutable settlement schema 1; independent of pre-settlement state schemas."""

from dataclasses import dataclass, field
from enum import Enum

from poker_pro_ai.core.cards import Card, validate_cards
from poker_pro_ai.core.evaluation import HandCategory, HandValue
from poker_pro_ai.core.game_config import PlayerId, SeatId, integer
from poker_pro_ai.core.game_state import PrivatePlayerState, TerminalReason


class SettlementError(Enum):
    INVALID_INPUT = 'invalid-settlement-input'
    INVALID_ELIGIBILITY = 'invalid-pot-eligibility'
    NOT_TERMINAL = 'not-terminal-awaiting-settlement'
    EVALUATOR = 'invalid-evaluator-result'


class SettlementFailure(ValueError):
    """Fixed payload-free error, including when an injected evaluator fails."""

    def __init__(self, code: SettlementError) -> None:
        self.code = code
        super().__init__(code.value)


def chip_label(value: str) -> None:
    if type(value) is not str or not value.strip() or len(value) > 64:
        raise ValueError('Expected nonempty chip-unit label up to 64 characters')


def records(value: object, kind: type[object]) -> None:
    if type(value) is not tuple or any(not isinstance(x, kind) for x in value):
        raise ValueError('Expected immutable typed records')


def identities(value: tuple[PlayerId, ...], empty: bool = False) -> None:
    records(value, PlayerId)
    if len(set(value)) != len(value) or (not value and not empty):
        raise ValueError('Expected distinct player identities')


def hand_value(value: HandValue) -> None:
    """Validate comparison-key shape, not reimplement evaluation semantics."""
    if not isinstance(value, HandValue) or not isinstance(value.category, HandCategory):
        raise ValueError('Expected HandValue')
    lengths = (5, 4, 3, 3, 1, 5, 2, 2, 1)
    if type(value.kickers) is not tuple or len(value.kickers) != lengths[value.category]:
        raise ValueError('Invalid comparison-key length')
    if any(type(k) is not int or not 2 <= k <= 14 for k in value.kickers):
        raise ValueError('Invalid comparison ranks')
    if len(set(value.kickers)) != len(value.kickers):
        raise ValueError('Comparison ranks must be distinct')
    if value.category in (HandCategory.STRAIGHT, HandCategory.STRAIGHT_FLUSH):
        if value.kickers[0] < 5:
            raise ValueError('Invalid straight high rank')
    if value.category in (HandCategory.HIGH_CARD, HandCategory.FLUSH):
        if tuple(sorted(value.kickers, reverse=True)) != value.kickers:
            raise ValueError('Kickers must descend')
    if value.category is HandCategory.ONE_PAIR and tuple(sorted(value.kickers[1:], reverse=True)) != value.kickers[1:]:
        raise ValueError('Pair kickers must descend')
    if value.category is HandCategory.THREE_OF_A_KIND and value.kickers[1] < value.kickers[2]:
        raise ValueError('Trips kickers must descend')
    if value.category is HandCategory.TWO_PAIR and value.kickers[0] < value.kickers[1]:
        raise ValueError('Pair ranks must descend')


@dataclass(frozen=True, slots=True)
class Participant:
    """Net escrow and remaining chips; recorded old returns are provenance only.

    recorded_returns need not cover earlier trusted streets. They never enter a
    new payout. Covered gross wagers = net contribution + recorded returns.
    """

    player: PlayerId
    seat: SeatId
    starting: int
    remaining: int
    committed: int
    folded: bool = False
    recorded_returns: int = 0

    def __post_init__(self) -> None:
        if not isinstance(self.player, PlayerId) or not isinstance(self.seat, SeatId):
            raise ValueError('Expected stable identity/seat')
        integer(self.starting, 'starting', 1)
        for x in (self.remaining, self.committed, self.recorded_returns):
            integer(x, 'chip amount')
        if (type(self.folded) is not bool or self.remaining + self.committed != self.starting
                or (self.folded and self.remaining == 0)):
            raise ValueError('Invalid pre-settlement participant accounting')

    @property
    def covered_gross_wagers(self) -> int:
        return self.committed + self.recorded_returns


@dataclass(frozen=True, slots=True)
class Eligibility:
    players: tuple[PlayerId, ...]

    def __post_init__(self) -> None:
        identities(self.players, empty=True)


@dataclass(frozen=True, slots=True)
class ContributionLayer:
    lower: int
    upper: int
    contributors: tuple[PlayerId, ...]
    eligibility: Eligibility

    def __post_init__(self) -> None:
        integer(self.lower, 'lower cap')
        integer(self.upper, 'upper cap', 1)
        identities(self.contributors)
        if self.lower >= self.upper or not isinstance(self.eligibility, Eligibility):
            raise ValueError('Invalid contribution layer')
        if not set(self.eligibility.players) <= set(self.contributors):
            raise ValueError('Eligibility must be within contributors')
        integer(self.amount, 'layer amount', 1)

    @property
    def amount(self) -> int:
        return (self.upper-self.lower)*len(self.contributors)


@dataclass(frozen=True, slots=True)
class ContestedPot:
    layer: ContributionLayer

    def __post_init__(self) -> None:
        if not isinstance(self.layer, ContributionLayer) or len(self.layer.contributors) < 2:
            raise ValueError('Contested pot needs multiple contributors')
        if not self.layer.eligibility.players:
            raise SettlementFailure(SettlementError.INVALID_ELIGIBILITY)

    @property
    def amount(self) -> int:
        return self.layer.amount


@dataclass(frozen=True, slots=True)
class Refund:
    player: PlayerId
    amount: int

    def __post_init__(self) -> None:
        if not isinstance(self.player, PlayerId):
            raise ValueError('Expected refund player')
        integer(self.amount, 'new refund', 1)


@dataclass(frozen=True, slots=True)
class PotPlan:
    participants: tuple[Participant, ...]
    layers: tuple[ContributionLayer, ...]

    def __post_init__(self) -> None:
        records(self.participants, Participant)
        records(self.layers, ContributionLayer)
        if not 2 <= len(self.participants) <= 9:
            raise ValueError('Expected 2–9 participants')
        identities(tuple(p.player for p in self.participants))
        if tuple(p.seat.value for p in self.participants) != tuple(range(len(self.participants))):
            raise ValueError('Expected clockwise contiguous occupied seats')
        integer(sum(p.starting for p in self.participants), 'starting supply', 1)
        expected = []
        lower = 0
        for upper in sorted({p.committed for p in self.participants if p.committed}):
            contributors = tuple(p.player for p in self.participants if p.committed >= upper)
            eligible = tuple(p.player for p in self.participants if p.committed >= upper and not p.folded)
            expected.append(ContributionLayer(lower, upper, contributors, Eligibility(eligible)))
            lower = upper
        if self.layers != tuple(expected):
            raise ValueError('Layers disagree with contributions')
        # Force invalid-eligibility checks even if caller constructs a plan directly.
        _ = self.pots
        if sum(p.amount for p in self.pots)+sum(r.amount for r in self.refunds) != self.escrow:
            raise ValueError('Escrow partition failed')

    @property
    def escrow(self) -> int:
        return sum(p.committed for p in self.participants)

    @property
    def pots(self) -> tuple[ContestedPot, ...]:
        return tuple(ContestedPot(x) for x in self.layers if len(x.contributors) > 1)

    @property
    def refunds(self) -> tuple[Refund, ...]:
        return tuple(Refund(x.contributors[0], x.amount) for x in self.layers if len(x.contributors) == 1)


@dataclass(frozen=True, slots=True)
class WinnerRecord:
    pot_index: int
    players: tuple[PlayerId, ...]

    def __post_init__(self) -> None:
        integer(self.pot_index, 'pot index')
        identities(self.players)


@dataclass(frozen=True, slots=True)
class Allocation:
    player: PlayerId
    amount: int

    def __post_init__(self) -> None:
        if not isinstance(self.player, PlayerId):
            raise ValueError('Expected payout player')
        integer(self.amount, 'award')


@dataclass(frozen=True, slots=True)
class PotPayout:
    winners: WinnerRecord
    allocations: tuple[Allocation, ...]

    def __post_init__(self) -> None:
        if not isinstance(self.winners, WinnerRecord):
            raise ValueError('Expected winner record')
        records(self.allocations, Allocation)
        if tuple(a.player for a in self.allocations) != self.winners.players:
            raise ValueError('Allocations must identify each winner once')


@dataclass(frozen=True, slots=True)
class PlayerSettlement:
    participant: Participant
    new_refund: int
    award: int

    def __post_init__(self) -> None:
        if not isinstance(self.participant, Participant):
            raise ValueError('Expected participant')
        integer(self.new_refund, 'new refund')
        integer(self.award, 'award')
        integer(self.final_stack, 'final stack')

    @property
    def final_stack(self) -> int:
        return self.participant.remaining+self.new_refund+self.award

    @property
    def profit(self) -> int:
        return self.final_stack-self.participant.starting


@dataclass(frozen=True, slots=True)
class RankEvidence:
    """Privileged comparison values; not a public payout observation."""
    player: PlayerId
    value: HandValue = field(repr=False)

    def __post_init__(self) -> None:
        if not isinstance(self.player, PlayerId):
            raise ValueError('Expected rank player')
        hand_value(self.value)


@dataclass(frozen=True, slots=True)
class SettlementObservation:
    """Selected immutable financial values and legitimately exposed cards only."""
    reason: TerminalReason
    entries: tuple[PlayerSettlement, ...]
    pots: tuple[ContestedPot, ...]
    payouts: tuple[PotPayout, ...]
    board: tuple[Card, ...]
    exposed: tuple[PrivatePlayerState, ...]
    schema_version: int = 1
    chip_unit: str = "research-chip"

    def __post_init__(self) -> None:
        chip_label(self.chip_unit)
        if not isinstance(self.reason, TerminalReason):
            raise ValueError('Expected terminal reason')
        for value, kind in ((self.entries, PlayerSettlement), (self.pots, ContestedPot),
                            (self.payouts, PotPayout), (self.exposed, PrivatePlayerState)):
            records(value, kind)
        if type(self.board) is not tuple:
            raise ValueError('Expected board tuple')
        validate_cards(self.board+tuple(c for h in self.exposed for c in h.hole_cards))
        if type(self.schema_version) is not int or self.schema_version != 1:
            raise ValueError('Unsupported settlement observation schema')
        participants = tuple(e.participant for e in self.entries)
        lower = 0
        layers = []
        for upper in sorted({p.committed for p in participants if p.committed}):
            layers.append(ContributionLayer(lower, upper,
                tuple(p.player for p in participants if p.committed >= upper),
                Eligibility(tuple(p.player for p in participants if p.committed >= upper and not p.folded))))
            lower = upper
        plan = PotPlan(participants, tuple(layers))
        if self.pots != plan.pots or len(self.payouts) != len(self.pots):
            raise ValueError('Public pots disagree with contribution accounting')
        for index, (pot, pay) in enumerate(zip(self.pots, self.payouts)):
            if (pay.winners.pot_index != index
                    or not set(pay.winners.players) <= set(pot.layer.eligibility.players)
                    or sum(a.amount for a in pay.allocations) != pot.amount):
                raise ValueError('Invalid public payout eligibility/accounting')
        for entry in self.entries:
            player = entry.participant.player
            if (entry.new_refund != sum(r.amount for r in plan.refunds if r.player == player)
                    or entry.award != sum(a.amount for pay in self.payouts for a in pay.allocations if a.player == player)):
                raise ValueError('Public player ledger disagrees with payouts/refunds')
        if sum(e.profit for e in self.entries) != 0:
            raise ValueError('Public ledger not zero-sum')
        exposed = tuple(h.player for h in self.exposed)
        identities(exposed, empty=True)
        live = {p.player for p in participants if not p.folded}
        winners = {p for pay in self.payouts for p in pay.winners.players}
        if not set(exposed) <= live:
            raise ValueError('Invalid public exposure')
        if self.reason is TerminalReason.SHOWDOWN:
            if len(live) < 2 or len(self.board) != 5 or not winners <= set(exposed):
                raise ValueError('Showdown requires exposed winners and complete board')
        elif len(live) != 1 or len(self.board) not in (0, 3, 4, 5) or exposed:
            raise ValueError('Fold termination requires sole survivor and no exposure')

