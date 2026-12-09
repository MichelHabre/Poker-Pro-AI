"""Engine-owned execution capabilities, not authentication or a Python sandbox.

The fully audited HandEngine remains the external FullHand boundary. No arbitrary
snapshot can acquire a capability. All existing rule/physical/settlement checks run;
only repeated full-hand reachability reconstruction is inherited from the parent.
"""
from dataclasses import dataclass, field
from random import Random
from typing import NoReturn

from poker_pro_ai.core.cards import Card
from poker_pro_ai.core.evaluation import HandEvaluator
from poker_pro_ai.core.game_config import GameConfig, PlayerId
from poker_pro_ai.core.hand_engine import HandEngine, _Failure, _observe_produced, _take, binding
from poker_pro_ai.core.hand_replay import ReplayRecord, _parse_replay, _Resource, _Unsupported, record
from poker_pro_ai.core.hand_types import (
    BranchId, BranchRequest, Command, EvaluatorIdentity, FullHand, HandError, HandId,
    HandOutcome, HandRequest, ObservationOutcome, PublicHandView, PublicOutcome, ReplayMetadata,
)
from poker_pro_ai.core.settlement_types import SettlementError, SettlementFailure


class TrustedHand:
    """Privileged immutable capability issued only by its owning engine.

    snapshot is for inspection/reference/export; it cannot be reimported as trusted.
    Private-field/object mutation and arbitrary Python introspection are outside the
    supported boundary. Do not send this object to policies or serialize/pickle it.
    """
    __slots__ = ('_snapshot','_owner')
    _snapshot: FullHand
    _owner: object

    def __new__(cls) -> 'TrustedHand':
        raise TypeError('TrustedHand has no public constructor')

    def __setattr__(self, name: str, value: object) -> NoReturn:
        raise AttributeError('Immutable engine-owned handle')

    def __reduce__(self) -> NoReturn:
        raise TypeError('Replay explicit inputs instead of pickling trusted handles')

    def __repr__(self) -> str:
        return 'TrustedHand(<privileged engine-owned state>)'

    @property
    def snapshot(self) -> FullHand:
        return self._snapshot


def _issue(state: FullHand, owner: object) -> TrustedHand:
    result = object.__new__(TrustedHand)
    object.__setattr__(result,'_snapshot',state)
    object.__setattr__(result,'_owner',owner)
    return result


@dataclass(frozen=True, slots=True)
class TrustedOutcome:
    state: TrustedHand | None = field(default=None,repr=False)
    error: HandError | None = None

    def __post_init__(self) -> None:
        if (self.state is None) == (self.error is None):
            raise ValueError('Expected exactly handle or fixed error')
        if self.state is not None and type(self.state) is not TrustedHand:
            raise ValueError('Expected engine-issued handle')
        if self.error is not None and not isinstance(self.error,HandError):
            raise ValueError('Expected fixed safe error')


@dataclass(frozen=True, slots=True)
class TrustedHandEngine:
    """No global registry/cache. One local owner token, immutable issued states.

    Evaluators must satisfy the declared deterministic port. Independent workers
    construct independent engines/evaluators; handles do not cross process boundaries.
    """
    evaluator: HandEvaluator = field(repr=False)
    identity: EvaluatorIdentity
    _owner: object = field(default_factory=object,init=False,repr=False,compare=False)
    _reference: HandEngine = field(init=False,repr=False,compare=False)

    def __post_init__(self) -> None:
        object.__setattr__(self,'_reference',HandEngine(self.evaluator,self.identity))

    def _owns(self, state: TrustedHand) -> bool:
        return type(state) is TrustedHand and getattr(state,'_owner',None) is self._owner

    def _wrap(self, result: HandOutcome) -> TrustedOutcome:
        if result.state is None:
            return TrustedOutcome(error=result.error)
        return TrustedOutcome(_issue(result.state,self._owner))

    def start(self, hand: HandId, config: GameConfig, deck: tuple[Card,...], metadata: ReplayMetadata) -> TrustedOutcome:
        return self._wrap(self._reference.start(hand,config,deck,metadata))

    def seeded(self, hand: HandId, config: GameConfig, metadata: ReplayMetadata, rng: Random | None = None) -> TrustedOutcome:
        return self._wrap(self._reference.seeded(hand,config,metadata,rng))

    def act(self, state: TrustedHand, request: HandRequest) -> TrustedOutcome:
        if not isinstance(request,HandRequest):
            return TrustedOutcome(error=HandError.INVALID_INPUT)
        return self._command(state,request)

    def _command(self, state: TrustedHand, command: Command) -> TrustedOutcome:
        try:
            if not self._owns(state):
                return TrustedOutcome(error=HandError.INVALID_STATE)
            if not isinstance(command,(HandRequest,BranchRequest)):
                return TrustedOutcome(error=HandError.INVALID_INPUT)
            return TrustedOutcome(_issue(_take(state.snapshot,command,self.evaluator),self._owner))
        except _Failure as exc:
            return TrustedOutcome(error=exc.code)
        except SettlementFailure as exc:
            return TrustedOutcome(error=HandError.EVALUATION if exc.code is SettlementError.EVALUATOR else HandError.INVALID_STATE)
        except Exception:
            return TrustedOutcome(error=HandError.INVALID_STATE)

    def fork(self, state: TrustedHand, branch: BranchId) -> TrustedOutcome:
        if not isinstance(branch,BranchId):
            return TrustedOutcome(error=HandError.INVALID_INPUT)
        if not self._owns(state):
            return TrustedOutcome(error=HandError.INVALID_STATE)
        return self._command(state,BranchRequest(binding(state.snapshot),branch))

    def observe(self, state: TrustedHand, player: PlayerId) -> ObservationOutcome:
        if not self._owns(state):
            return ObservationOutcome(error=HandError.INVALID_STATE)
        return _observe_produced(state.snapshot,player)

    def public(self, state: TrustedHand) -> PublicOutcome:
        if not self._owns(state):
            return PublicOutcome(error=HandError.INVALID_STATE)
        outcome = self.observe(state,state.snapshot.config.seats[0].player)
        v = outcome.observation
        if v is None:
            return PublicOutcome(error=outcome.error)
        return PublicOutcome(PublicHandView(v.binding,v.stage,v.player.public,v.events,v.refunds,v.settlement))

    def verify_replay(self, evidence: ReplayRecord, *, require_complete: bool = True) -> TrustedOutcome:
        """Actual evaluator replay with full evidence comparison; retain final state only."""
        try:
            if type(evidence) is not ReplayRecord or type(require_complete) is not bool:
                return TrustedOutcome(error=HandError.MALFORMED_REPLAY)
            if evidence.metadata.evaluator != self.identity:
                return TrustedOutcome(error=HandError.UNSUPPORTED_EVALUATOR)
            if require_complete and not evidence.complete:
                return TrustedOutcome(error=HandError.INCOMPLETE_REPLAY)
            result = self.start(evidence.hand,evidence.config,evidence.deck,evidence.metadata)
            if result.state is None:
                return result
            for command in evidence.commands:
                result = self._command(result.state,command)
                if result.state is None:
                    return TrustedOutcome(error=HandError.EVALUATION if result.error is HandError.EVALUATION else HandError.REPLAY_MISMATCH)
            assert result.state is not None
            if record(result.state.snapshot) != evidence:
                return TrustedOutcome(error=HandError.REPLAY_MISMATCH)
            return result
        except Exception:
            return TrustedOutcome(error=HandError.MALFORMED_REPLAY)

    def load_replay(self, text: str, *, require_complete: bool = True) -> TrustedOutcome:
        """Shared bounded schema-1 decoder; parsing alone never confers trust."""
        try:
            return self.verify_replay(_parse_replay(text),require_complete=require_complete)
        except (_Resource,RecursionError):
            return TrustedOutcome(error=HandError.BUDGET)
        except _Unsupported:
            return TrustedOutcome(error=HandError.UNSUPPORTED_REPLAY)
        except Exception:
            return TrustedOutcome(error=HandError.MALFORMED_REPLAY)
