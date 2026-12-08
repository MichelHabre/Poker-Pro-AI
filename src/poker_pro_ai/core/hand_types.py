"""Full-hand schema 1: identities, bound commands, typed histories and safe views."""

from dataclasses import dataclass, field
from enum import Enum

from poker_pro_ai.core.betting_state import BettingState, BlindPosting, ChipReturn
from poker_pro_ai.core.cards import Card, validate_cards
from poker_pro_ai.core.evaluation import EvaluatedHand
from poker_pro_ai.core.game_actions import Action, ActionEvent, BettingRound, LegalAction
from poker_pro_ai.core.game_config import GameConfig, PlayerId, integer
from poker_pro_ai.core.game_state import PlayerObservation, PrivatePlayerState, PublicGameState, TerminalReason
from poker_pro_ai.core.settlement import SettlementResult
from poker_pro_ai.core.settlement_types import SettlementObservation, records

MAX_COMMANDS = 1024
MAX_EVENTS = 8192


def label(value: str, maximum: int = 128) -> None:
    if type(value) is not str or not value or len(value) > maximum or not value.isascii() or any(ord(c) < 32 for c in value):
        raise ValueError('Expected bounded printable ASCII label')


@dataclass(frozen=True, slots=True)
class HandId:
    namespace: str
    value: str

    def __post_init__(self) -> None:
        PlayerId(self.namespace)
        PlayerId(self.value)


@dataclass(frozen=True, slots=True)
class BranchId:
    value: str

    def __post_init__(self) -> None:
        PlayerId(self.value)


@dataclass(frozen=True, slots=True)
class EvaluatorIdentity:
    name: str
    version: str
    configuration: tuple[tuple[str, str], ...] = ()
    dependencies: tuple[tuple[str, str], ...] = ()

    def __post_init__(self) -> None:
        label(self.name)
        label(self.version)
        for entries in (self.configuration, self.dependencies):
            if type(entries) is not tuple or len(entries) > 16:
                raise ValueError('Expected bounded immutable metadata')
            for pair in entries:
                if type(pair) is not tuple or len(pair) != 2:
                    raise ValueError('Expected metadata key/value pair')
                for item in pair:
                    label(item)
            if len({p[0] for p in entries}) != len(entries):
                raise ValueError('Duplicate metadata key')


@dataclass(frozen=True, slots=True)
class ReplayMetadata:
    evaluator: EvaluatorIdentity
    source_revision: str
    runtime: str
    seed: int | None = field(default=None, repr=False)

    def __post_init__(self) -> None:
        if not isinstance(self.evaluator, EvaluatorIdentity):
            raise ValueError('Expected evaluator identity')
        label(self.source_revision)
        label(self.runtime)
        if self.seed is not None and (type(self.seed) is not int or abs(self.seed) > 2**63-1):
            raise ValueError('Seed outside signed replay metadata bound')


@dataclass(frozen=True, slots=True)
class StateBinding:
    hand: HandId
    revision: int
    path: str

    def __post_init__(self) -> None:
        if not isinstance(self.hand, HandId):
            raise ValueError('Expected HandId')
        integer(self.revision, 'full-hand revision')
        if self.revision > MAX_EVENTS or type(self.path) is not str or len(self.path) != 64 or any(c not in '0123456789abcdef' for c in self.path):
            raise ValueError('Invalid public-path binding')


@dataclass(frozen=True, slots=True)
class HandRequest:
    binding: StateBinding
    player: PlayerId
    action: Action

    def __post_init__(self) -> None:
        if not isinstance(self.binding, StateBinding) or not isinstance(self.player, PlayerId) or not isinstance(self.action, Action):
            raise ValueError('Expected typed bound action request')


@dataclass(frozen=True, slots=True)
class BranchRequest:
    binding: StateBinding
    branch: BranchId

    def __post_init__(self) -> None:
        if not isinstance(self.binding, StateBinding) or not isinstance(self.branch, BranchId):
            raise ValueError('Expected bound branch request')


Command = HandRequest | BranchRequest


@dataclass(frozen=True, slots=True)
class Initialized:
    hand: HandId
    config: GameConfig

    def __post_init__(self) -> None:
        if not isinstance(self.hand, HandId) or not isinstance(self.config, GameConfig):
            raise ValueError('Expected initialization values')


@dataclass(frozen=True, slots=True)
class Posted:
    posting: BlindPosting

    def __post_init__(self) -> None:
        if not isinstance(self.posting, BlindPosting):
            raise ValueError('Expected blind posting')


@dataclass(frozen=True, slots=True)
class HoleDealt:
    player: PlayerId
    card: Card = field(repr=False)

    def __post_init__(self) -> None:
        if not isinstance(self.player, PlayerId) or not isinstance(self.card, Card):
            raise ValueError('Expected private deal')


@dataclass(frozen=True, slots=True)
class Accepted:
    event: ActionEvent

    def __post_init__(self) -> None:
        if not isinstance(self.event, ActionEvent):
            raise ValueError('Expected accepted betting event')


@dataclass(frozen=True, slots=True)
class Returned:
    refund: ChipReturn

    def __post_init__(self) -> None:
        if not isinstance(self.refund, ChipReturn):
            raise ValueError('Expected refund provenance')


@dataclass(frozen=True, slots=True)
class Closed:
    round: BettingRound

    def __post_init__(self) -> None:
        if not isinstance(self.round, BettingRound):
            raise ValueError('Expected completed round')


@dataclass(frozen=True, slots=True)
class Burned:
    round: BettingRound
    card: Card = field(repr=False)

    def __post_init__(self) -> None:
        if not isinstance(self.round, BettingRound) or not isinstance(self.card, Card):
            raise ValueError('Expected private burn')


@dataclass(frozen=True, slots=True)
class BoardDealt:
    round: BettingRound
    cards: tuple[Card, ...]

    def __post_init__(self) -> None:
        if not isinstance(self.round, BettingRound) or type(self.cards) is not tuple:
            raise ValueError('Expected public board deal')
        if self.round is BettingRound.PREFLOP or len(validate_cards(self.cards)) != (3 if self.round is BettingRound.FLOP else 1):
            raise ValueError('Invalid board-deal count')


@dataclass(frozen=True, slots=True)
class Runout:
    round: BettingRound

    def __post_init__(self) -> None:
        if not isinstance(self.round, BettingRound):
            raise ValueError('Expected runout round')


@dataclass(frozen=True, slots=True)
class Ended:
    reason: TerminalReason

    def __post_init__(self) -> None:
        if not isinstance(self.reason, TerminalReason):
            raise ValueError('Expected terminal reason')


@dataclass(frozen=True, slots=True)
class Exposed:
    hand: PrivatePlayerState

    def __post_init__(self) -> None:
        if not isinstance(self.hand, PrivatePlayerState):
            raise ValueError('Expected exposed hand')


@dataclass(frozen=True, slots=True)
class Paid:
    ledger: SettlementObservation

    def __post_init__(self) -> None:
        if not isinstance(self.ledger, SettlementObservation):
            raise ValueError('Expected safe public final ledger')


@dataclass(frozen=True, slots=True)
class Forked:
    branch: BranchId

    def __post_init__(self) -> None:
        if not isinstance(self.branch, BranchId):
            raise ValueError('Expected caller-owned branch label')


PublicPayload = Initialized | Posted | Accepted | Returned | Closed | BoardDealt | Runout | Ended | Exposed | Paid | Forked
Payload = PublicPayload | HoleDealt | Burned
PUBLIC_KINDS = (Initialized, Posted, Accepted, Returned, Closed, BoardDealt, Runout, Ended, Exposed, Paid, Forked)


@dataclass(frozen=True, slots=True)
class HandEvent:
    revision: int
    data: Payload = field(repr=False)

    def __post_init__(self) -> None:
        integer(self.revision, 'event revision', 1)
        if self.revision > MAX_EVENTS or not isinstance(self.data, PUBLIC_KINDS+(HoleDealt, Burned)):
            raise ValueError('Invalid lifecycle event')


@dataclass(frozen=True, slots=True)
class PublicHandEvent:
    revision: int
    data: PublicPayload

    def __post_init__(self) -> None:
        integer(self.revision, 'event revision', 1)
        if self.revision > MAX_EVENTS or not isinstance(self.data, PUBLIC_KINDS):
            raise ValueError('Privileged event cannot be public')


@dataclass(frozen=True, slots=True)
class EvaluationRecord:
    cards: tuple[Card, ...] = field(repr=False)
    result: EvaluatedHand = field(repr=False)

    def __post_init__(self) -> None:
        if type(self.cards) is not tuple or len(validate_cards(self.cards)) != 7 or not isinstance(self.result, EvaluatedHand):
            raise ValueError('Expected privileged evaluation evidence')


class HandStage(Enum):
    ACTION = 'awaiting-action'
    SETTLED = 'settled'


class HandError(Enum):
    INVALID_INPUT = 'invalid-input'
    INVALID_STATE = 'invalid-state'
    UNSUPPORTED_CONFIG = 'unsupported-configuration'
    WRONG_HAND = 'wrong-hand'
    STALE = 'stale-revision'
    WRONG_BRANCH = 'wrong-branch'
    WRONG_ACTOR = 'wrong-actor'
    ILLEGAL = 'illegal-action'
    SETTLED = 'already-settled'
    EVALUATION = 'evaluation-failed'
    BUDGET = 'resource-budget'
    MALFORMED_REPLAY = 'malformed-replay'
    UNSUPPORTED_REPLAY = 'unsupported-replay-schema-or-rules'
    UNSUPPORTED_EVALUATOR = 'unsupported-evaluator'
    REPLAY_MISMATCH = 'replay-mismatch'
    INCOMPLETE_REPLAY = 'incomplete-replay'


@dataclass(frozen=True, slots=True)
class FullHand:
    """Privileged immutable envelope. Use engine.audit for historical verification.

    Direct construction validates structure only, never certifies reachability.
    Only selected observation projection is a policy input, not asdict(self).
    """
    hand: HandId
    config: GameConfig = field(repr=False)
    initial_deck: tuple[Card, ...] = field(repr=False)
    metadata: ReplayMetadata = field(repr=False)
    commands: tuple[Command, ...] = field(repr=False)
    betting: BettingState = field(repr=False)
    events: tuple[HandEvent, ...] = field(repr=False)
    refunds: tuple[ChipReturn, ...] = field(repr=False)
    evaluations: tuple[EvaluationRecord, ...] = field(repr=False)
    settlement: SettlementResult | None = field(default=None, repr=False)
    schema_version: int = 1

    def __post_init__(self) -> None:
        if not isinstance(self.hand, HandId) or not isinstance(self.config, GameConfig) or len(self.config.seats) != 2:
            raise ValueError('Full runtime requires typed identity and two seats')
        if type(self.initial_deck) is not tuple or len(validate_cards(self.initial_deck)) != 52:
            raise ValueError('Expected explicit complete initial deck')
        if not isinstance(self.metadata, ReplayMetadata) or not isinstance(self.betting, BettingState):
            raise ValueError('Expected replay metadata and betting state')
        if type(self.commands) is not tuple or any(not isinstance(c,(HandRequest,BranchRequest)) for c in self.commands):
            raise ValueError("Expected immutable typed commands")
        records(self.events, HandEvent)
        records(self.refunds, ChipReturn)
        records(self.evaluations, EvaluationRecord)
        if len(self.commands) > MAX_COMMANDS or not self.events or len(self.events) > MAX_EVENTS:
            raise ValueError('History budget exceeded')
        if tuple(e.revision for e in self.events) != tuple(range(1, len(self.events)+1)):
            raise ValueError('Lifecycle revision order invalid')
        if type(self.schema_version) is not int or self.schema_version != 1:
            raise ValueError('Unsupported full-hand schema')
        self.betting.validate()
        if self.betting.snapshot.table.config != self.config:
            raise ValueError('Configuration changed')
        if self.settlement is not None:
            if not isinstance(self.settlement, SettlementResult):
                raise ValueError('Expected settlement')
            self.settlement.validate()
        elif self.betting.info.complete:
            raise ValueError('Stable active hand must await a real decision')

    @property
    def revision(self) -> int:
        return len(self.events)

    @property
    def stage(self) -> HandStage:
        return HandStage.SETTLED if self.settlement is not None else HandStage.ACTION


@dataclass(frozen=True, slots=True)
class HandOutcome:
    state: FullHand | None = field(default=None, repr=False)
    error: HandError | None = None

    def __post_init__(self) -> None:
        if (self.state is None) == (self.error is None):
            raise ValueError('Expected exactly state or safe error')
        if self.state is not None and not isinstance(self.state, FullHand):
            raise ValueError('Expected FullHand')
        if self.error is not None and not isinstance(self.error, HandError):
            raise ValueError('Expected fixed safe error enum')


@dataclass(frozen=True, slots=True)
class HandObservation:
    binding: StateBinding
    stage: HandStage
    player: PlayerObservation
    events: tuple[PublicHandEvent, ...]
    refunds: tuple[ChipReturn, ...]
    legal: tuple[LegalAction, ...]
    settlement: SettlementObservation | None
    refund_provenance_complete: bool = True
    schema_version: int = 1

    def __post_init__(self) -> None:
        if not isinstance(self.binding, StateBinding) or not isinstance(self.stage, HandStage) or not isinstance(self.player, PlayerObservation):
            raise ValueError('Expected selected full-hand observation')
        records(self.events, PublicHandEvent)
        records(self.refunds, ChipReturn)
        records(self.legal, LegalAction)
        if self.settlement is not None and not isinstance(self.settlement, SettlementObservation):
            raise ValueError('Expected selected settlement projection')
        if self.refund_provenance_complete is not True or type(self.schema_version) is not int or self.schema_version != 1:
            raise ValueError('Unsupported observation/provenance')


@dataclass(frozen=True, slots=True)
class ObservationOutcome:
    observation: HandObservation | None = None
    error: HandError | None = None

    def __post_init__(self) -> None:
        if (self.observation is None) == (self.error is None):
            raise ValueError('Expected exactly observation or safe error')
        if self.observation is not None and not isinstance(self.observation, HandObservation):
            raise ValueError('Expected safe observation')
        if self.error is not None and not isinstance(self.error, HandError):
            raise ValueError('Expected fixed error')


@dataclass(frozen=True, slots=True)
class PublicHandView:
    """Observer-independent selected table, events and final ledger; no own hand."""
    binding: StateBinding
    stage: HandStage
    game: PublicGameState
    events: tuple[PublicHandEvent, ...]
    refunds: tuple[ChipReturn, ...]
    settlement: SettlementObservation | None
    refund_provenance_complete: bool = True
    schema_version: int = 1

    def __post_init__(self) -> None:
        if not isinstance(self.binding,StateBinding) or not isinstance(self.stage,HandStage) or not isinstance(self.game,PublicGameState):
            raise ValueError('Expected selected public hand values')
        records(self.events,PublicHandEvent)
        records(self.refunds,ChipReturn)
        if self.settlement is not None and not isinstance(self.settlement,SettlementObservation):
            raise ValueError('Expected safe final ledger')
        if self.refund_provenance_complete is not True or type(self.schema_version) is not int or self.schema_version != 1:
            raise ValueError('Unsupported public schema/provenance')


@dataclass(frozen=True, slots=True)
class PublicOutcome:
    view: PublicHandView | None = None
    error: HandError | None = None

    def __post_init__(self) -> None:
        if (self.view is None) == (self.error is None):
            raise ValueError('Expected exactly public view or safe error')
        if self.view is not None and not isinstance(self.view,PublicHandView):
            raise ValueError('Expected public hand view')
        if self.error is not None and not isinstance(self.error,HandError):
            raise ValueError('Expected safe error')
