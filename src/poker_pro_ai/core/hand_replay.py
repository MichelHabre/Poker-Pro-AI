"""Bounded deterministic JSON replay and separate selected observation serialization.

Replay JSON is privileged: complete deck, holes, burns, metadata and evaluation
records. It must never be offered to policies. No pickle, imports from input or code
execution. The fixed registry is an interchange whitelist, not a Python sandbox.
"""

from dataclasses import dataclass, field, fields, is_dataclass
from enum import Enum
import json
from typing import Any

from poker_pro_ai.core.betting_state import BlindPosting, ChipReturn
from poker_pro_ai.core.cards import Card, validate_cards
from poker_pro_ai.core.evaluation import EvaluatedHand, HandCategory, HandValue
from poker_pro_ai.core.game_actions import Action, ActionEvent, ActionKind, BettingRound, LegalAction
from poker_pro_ai.core.game_config import GameConfig, GameVariant, PlayerId, RULES_VERSION, SeatConfig, SeatId
from poker_pro_ai.core.game_state import (
    Phase, PlayerObservation, PlayerState, PrivatePlayerState, PublicGameState,
    TableState, TerminalReason, TerminalState,
)
from poker_pro_ai.core.hand_engine import HandEngine
from poker_pro_ai.core.hand_types import (
    Accepted, BoardDealt, BranchId, BranchRequest, Burned, Closed, Command, Ended,
    EvaluationRecord, EvaluatorIdentity, Exposed, Forked, FullHand, HandError,
    HandEvent, HandId, HandObservation, HandRequest, HandStage, HoleDealt,
    Initialized, MAX_COMMANDS, MAX_EVENTS, Paid, Posted, PublicHandEvent, PublicHandView,
    ReplayMetadata, Returned, Runout, StateBinding,
)
from poker_pro_ai.core.settlement_types import (
    Allocation, ContestedPot, ContributionLayer, Eligibility, Participant,
    PlayerSettlement, PotPayout, SettlementObservation, WinnerRecord, records,
)

MAX_JSON_BYTES = 4*1024*1024
MAX_JSON_NODES = 100_000
MAX_JSON_DEPTH = 48
MAX_JSON_STRING = 256


@dataclass(frozen=True, slots=True)
class ReplayRecord:
    hand: HandId
    config: GameConfig
    deck: tuple[Card, ...] = field(repr=False)
    metadata: ReplayMetadata = field(repr=False)
    commands: tuple[Command, ...] = field(repr=False)
    events: tuple[HandEvent, ...] = field(repr=False)
    evaluations: tuple[EvaluationRecord, ...] = field(repr=False)
    complete: bool
    schema_version: int = 1
    rules: str = RULES_VERSION

    def __post_init__(self) -> None:
        if type(self.schema_version) is not int or self.schema_version != 1 or self.rules != RULES_VERSION:
            raise ValueError('Unsupported replay version/rules')
        if not isinstance(self.hand,HandId) or not isinstance(self.config,GameConfig) or not isinstance(self.metadata,ReplayMetadata):
            raise ValueError('Expected explicit replay inputs')
        if type(self.deck) is not tuple or len(validate_cards(self.deck)) != 52:
            raise ValueError('Expected explicit complete deck')
        if type(self.commands) is not tuple or any(not isinstance(c,(HandRequest,BranchRequest)) for c in self.commands):
            raise ValueError('Expected immutable accepted commands')
        records(self.events,HandEvent)
        records(self.evaluations,EvaluationRecord)
        if len(self.commands)>MAX_COMMANDS or not self.events or len(self.events)>MAX_EVENTS or len(self.evaluations)>2:
            raise ValueError('Replay resource budget exceeded')
        if tuple(e.revision for e in self.events) != tuple(range(1,len(self.events)+1)):
            raise ValueError('Invalid event sequence')
        if not isinstance(self.events[0].data,Initialized) or self.events[0].data != Initialized(self.hand,self.config):
            raise ValueError('Initialization evidence changed')
        if type(self.complete) is not bool or self.complete != isinstance(self.events[-1].data,Paid):
            raise ValueError('Incomplete/truncated replay marker')


def record(state: FullHand) -> ReplayRecord:
    return ReplayRecord(state.hand,state.config,state.initial_deck,state.metadata,state.commands,
                        state.events,state.evaluations,state.settlement is not None)


@dataclass(frozen=True, slots=True)
class ReplayOutcome:
    states: tuple[FullHand, ...] = field(default=(),repr=False)
    error: HandError | None = None

    def __post_init__(self) -> None:
        if bool(self.states) == (self.error is not None):
            raise ValueError('Expected reconstructed states or safe error')
        records(self.states,FullHand)
        if self.error is not None and not isinstance(self.error,HandError):
            raise ValueError('Expected safe error')


@dataclass(frozen=True, slots=True)
class SerializedOutcome:
    text: str | None = field(default=None,repr=False)
    error: HandError | None = None

    def __post_init__(self) -> None:
        if (self.text is None) == (self.error is None):
            raise ValueError('Expected serialized text or safe error')
        if self.text is not None and type(self.text) is not str:
            raise ValueError('Expected text')
        if self.error is not None and not isinstance(self.error,HandError):
            raise ValueError('Expected safe error')


# Explicit trusted constructors only. Any is restricted to these fixed dataclass
# constructors; decoded values remain object until their constructors validate.
_CLASSES: tuple[type[Any], ...] = (
    Card, HandValue, EvaluatedHand, GameConfig, PlayerId, SeatId, SeatConfig, Action,
    ActionEvent, BlindPosting, ChipReturn, HandId, BranchId, StateBinding, HandRequest,
    BranchRequest, EvaluatorIdentity, ReplayMetadata, Initialized, Posted, HoleDealt,
    Accepted, Returned, Closed, Burned, BoardDealt, Runout, Ended, Exposed, Paid,
    Forked, HandEvent, EvaluationRecord, ReplayRecord, Participant, Eligibility,
    ContributionLayer, ContestedPot, Allocation, WinnerRecord, PotPayout,
    PlayerSettlement, SettlementObservation, HandObservation, PlayerObservation,
    PublicGameState, TableState, PlayerState, PrivatePlayerState, TerminalState,
    PublicHandEvent, PublicHandView, LegalAction,
)
_REGISTRY = {c.__name__:c for c in _CLASSES}
_ENUMS: dict[str,type[Enum]] = {c.__name__:c for c in (
    HandCategory,ActionKind,BettingRound,GameVariant,Phase,TerminalReason,HandStage)}


class _Unsupported(ValueError):
    pass


class _Resource(ValueError):
    pass


def _encode(value: object, depth: int = 0, budget: list[int] | None = None) -> object:
    if budget is None:
        budget = [0]
    budget[0] += 1
    if depth > MAX_JSON_DEPTH or budget[0] > MAX_JSON_NODES:
        raise _Resource('Serialization node/depth budget')
    if isinstance(value,Enum):
        if type(value) not in _ENUMS.values():
            raise ValueError('Unknown enum')
        return {'enum':type(value).__name__,'value':value.value}
    if value is None or type(value) in (bool,int,str):
        if type(value) is str and len(value) > MAX_JSON_STRING:
            raise _Resource('Serialization string budget')
        return value
    if type(value) is tuple:
        return [_encode(x,depth+1,budget) for x in value]
    if is_dataclass(value) and not isinstance(value,type) and type(value) in _REGISTRY.values():
        return {'type':type(value).__name__,'fields':{f.name:_encode(getattr(value,f.name),depth+1,budget) for f in fields(value)}}
    raise ValueError('Unsupported serialization type')


def _decode(value: object, budget: list[int], depth: int = 0) -> object:
    budget[0] += 1
    if budget[0] > MAX_JSON_NODES or depth > MAX_JSON_DEPTH:
        raise _Resource('Parsing node/depth budget')
    if value is None or type(value) in (bool,int,str):
        if type(value) is str and len(value) > MAX_JSON_STRING:
            raise _Resource('Parsing string budget')
        return value
    if isinstance(value,list):
        return tuple(_decode(x,budget,depth+1) for x in value)
    if isinstance(value,dict):
        if set(value)=={'enum','value'} and type(value['enum']) is str:
            enum = _ENUMS.get(value['enum'])
            if enum is None:
                raise _Unsupported('Unknown enum schema')
            sample = next(iter(enum)).value
            if type(value['value']) is not type(sample):
                raise ValueError('Enum value type mismatch')
            return enum(value['value'])
        if set(value) != {'type','fields'} or type(value['type']) is not str or not isinstance(value['fields'],dict):
            raise ValueError('Expected exact typed fields')
        constructor = _REGISTRY.get(value['type'])
        if constructor is None:
            raise _Unsupported('Unknown record schema')
        if set(value['fields']) != {f.name for f in fields(constructor)}:
            raise ValueError('Missing/extra record fields')
        kwargs = {k:_decode(v,budget,depth+1) for k,v in value['fields'].items()}
        decoded: object = constructor(**kwargs)
        return decoded
    raise ValueError('Unexpected JSON type')


def _dump(value: object) -> str:
    text = json.dumps(_encode(value),ensure_ascii=True,sort_keys=True,separators=(',',':'),allow_nan=False)
    if len(text.encode('utf-8')) > MAX_JSON_BYTES:
        raise _Resource('Serialization byte budget')
    return text


def dump_private_replay(engine: HandEngine, state: FullHand) -> SerializedOutcome:
    try:
        failure = engine.audit(state)
        if failure is not None:
            return SerializedOutcome(error=failure)
        # The public envelope permits early schema rejection before any constructor.
        text = json.dumps({'schema':1,'rules':RULES_VERSION,'record':_encode(record(state))},
                          ensure_ascii=True,sort_keys=True,separators=(',',':'),allow_nan=False)
        if len(text.encode()) > MAX_JSON_BYTES:
            return SerializedOutcome(error=HandError.BUDGET)
        return SerializedOutcome(text=text)
    except _Resource:
        return SerializedOutcome(error=HandError.BUDGET)
    except Exception:
        return SerializedOutcome(error=HandError.INVALID_STATE)


def dump_observation(engine: HandEngine, state: FullHand, player: PlayerId) -> SerializedOutcome:
    try:
        outcome = engine.observe(state,player)
        if outcome.observation is None:
            return SerializedOutcome(error=outcome.error)
        return SerializedOutcome(text=_dump(outcome.observation))
    except _Resource:
        return SerializedOutcome(error=HandError.BUDGET)
    except Exception:
        return SerializedOutcome(error=HandError.INVALID_INPUT)


def replay(engine: HandEngine, evidence: ReplayRecord, *, require_complete: bool = True) -> ReplayOutcome:
    """Actual deterministic reconstruction; system events are evidence, not commands."""
    try:
        if not isinstance(evidence,ReplayRecord) or type(require_complete) is not bool:
            return ReplayOutcome(error=HandError.MALFORMED_REPLAY)
        if evidence.metadata.evaluator != engine.identity:
            return ReplayOutcome(error=HandError.UNSUPPORTED_EVALUATOR)
        if require_complete and not evidence.complete:
            return ReplayOutcome(error=HandError.INCOMPLETE_REPLAY)
        initial = engine.start(evidence.hand,evidence.config,evidence.deck,evidence.metadata)
        if initial.state is None:
            return ReplayOutcome(error=initial.error)
        states = [initial.state]
        for command in evidence.commands:
            outcome = engine._command(states[-1],command)
            if outcome.state is None:
                return ReplayOutcome(error=HandError.EVALUATION if outcome.error is HandError.EVALUATION else HandError.REPLAY_MISMATCH)
            states.append(outcome.state)
        if record(states[-1]) != evidence:
            return ReplayOutcome(error=HandError.REPLAY_MISMATCH)
        return ReplayOutcome(tuple(states))
    except Exception:
        return ReplayOutcome(error=HandError.MALFORMED_REPLAY)


def _pairs(pairs: list[tuple[str,object]]) -> dict[str,object]:
    if len(pairs)>32:
        raise _Resource('Object field budget')
    if len({k for k,_ in pairs}) != len(pairs):
        raise ValueError('Duplicate keys prohibited')
    return dict(pairs)


def _integer(text: str) -> int:
    if len(text.lstrip('-')) > 19:
        raise _Resource('Integer digit budget')
    return int(text)


def _not_number(text: str) -> object:
    raise ValueError('Non-integer JSON numbers prohibited')


def _parse_replay(text: str) -> ReplayRecord:
    """Shared bounded decoder; callers map internal failures to fixed public errors."""
    if type(text) is not str or len(text) > MAX_JSON_BYTES or len(text.encode('utf-8')) > MAX_JSON_BYTES:
        raise _Resource('Input byte budget')
    root = json.loads(text,object_pairs_hook=_pairs,parse_int=_integer,parse_float=_not_number,parse_constant=_not_number)
    if not isinstance(root,dict) or set(root) != {'schema','rules','record'}:
        raise ValueError('Malformed replay envelope')
    if type(root['schema']) is not int or root['schema'] != 1 or root['rules'] != RULES_VERSION:
        raise _Unsupported('Unsupported replay envelope')
    decoded = _decode(root['record'],[0])
    if not isinstance(decoded,ReplayRecord):
        raise ValueError('Malformed replay envelope')
    return decoded


def load_private_replay(engine: HandEngine, text: str, *, require_complete: bool = True) -> ReplayOutcome:
    try:
        return replay(engine,_parse_replay(text),require_complete=require_complete)
    except (_Resource,RecursionError):
        return ReplayOutcome(error=HandError.BUDGET)
    except _Unsupported:
        return ReplayOutcome(error=HandError.UNSUPPORTED_REPLAY)
    except Exception:
        return ReplayOutcome(error=HandError.MALFORMED_REPLAY)


def dump_public(engine: HandEngine, state: FullHand) -> SerializedOutcome:
    """Supported public JSON path; never serializes the full privileged state."""
    try:
        outcome = engine.public(state)
        if outcome.view is None:
            return SerializedOutcome(error=outcome.error)
        return SerializedOutcome(text=_dump(outcome.view))
    except _Resource:
        return SerializedOutcome(error=HandError.BUDGET)
    except Exception:
        return SerializedOutcome(error=HandError.INVALID_INPUT)
