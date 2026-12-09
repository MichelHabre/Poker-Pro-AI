"""Atomic immutable full-hand execution, safe policy boundaries and provenance audit."""

from collections.abc import Iterable
from dataclasses import dataclass, field, replace
from hashlib import sha256
import json
from random import Random

from poker_pro_ai.core.betting import apply_action, initialize, legal_actions, open_round
from poker_pro_ai.core.betting_state import BettingError, BettingState
from poker_pro_ai.core.cards import Card
from poker_pro_ai.core.deck import Deck
from poker_pro_ai.core.evaluation import EvaluatedHand, HandEvaluator
from poker_pro_ai.core.game_actions import ActionRequest, BettingRound
from poker_pro_ai.core.game_config import GameConfig, PlayerId
from poker_pro_ai.core.game_state import Phase, observe
from poker_pro_ai.core.hand_types import (
    Accepted, BoardDealt, BranchId, BranchRequest, Burned, Closed, Command, Ended,
    EvaluationRecord, EvaluatorIdentity, Exposed, Forked, FullHand, HandError,
    HandEvent, HandId, HandObservation, HandOutcome, HandRequest, HoleDealt,
    Initialized, MAX_COMMANDS, MAX_EVENTS, ObservationOutcome, Paid, Payload,
    Posted, PUBLIC_KINDS, PublicHandEvent, PublicHandView, PublicOutcome, ReplayMetadata, Returned,
    Runout, StateBinding,
)
from poker_pro_ai.core.settlement import settle
from poker_pro_ai.core.settlement_types import Participant, SettlementError, SettlementFailure


def binding(state: FullHand) -> StateBinding:
    """Only public config/identity/command path enters the branch digest."""
    config = state.config
    choices = [(['action', c.player.value, c.action.kind.value, c.action.amount]
                if isinstance(c, HandRequest) else ['fork', c.branch.value]) for c in state.commands]
    public = [state.hand.namespace, state.hand.value,
              [(s.player.value,s.seat.value,s.starting_stack) for s in config.seats],
              config.button.value,config.small_blind,config.big_blind,config.chip_unit,
              config.rules_version, choices]
    digest = sha256(json.dumps(public,separators=(',',':'),ensure_ascii=True).encode()).hexdigest()
    return StateBinding(state.hand,state.revision,digest)


class _Failure(Exception):
    def __init__(self, code: HandError) -> None:
        self.code = code


class _Recorder:
    def __init__(self, evaluator: HandEvaluator) -> None:
        self.evaluator = evaluator
        self.records: list[EvaluationRecord] = []

    def evaluate(self, cards: Iterable[Card]) -> EvaluatedHand:
        supplied = tuple(cards)
        result = self.evaluator.evaluate(supplied)
        self.records.append(EvaluationRecord(supplied,result))
        return result


class _Recorded:
    """Audit previously captured outputs, never a semantic evaluator or policy."""
    def __init__(self, records: tuple[EvaluationRecord, ...]) -> None:
        self.records = records
        self.position = 0

    def evaluate(self, cards: Iterable[Card]) -> EvaluatedHand:
        if self.position >= len(self.records):
            raise ValueError('Missing internal audit evidence')
        record = self.records[self.position]
        self.position += 1
        if record.cards != tuple(cards):
            raise ValueError('Internal audit cards disagree')
        return record.result


@dataclass
class _Work:
    """Private per-call builder; no references to mutable caller-owned state."""
    hand: HandId
    config: GameConfig
    deck: tuple[Card, ...]
    metadata: ReplayMetadata
    commands: tuple[Command, ...]
    betting: BettingState
    events: list[HandEvent]
    refunds: list[Returned]
    evaluator: HandEvaluator

    def emit(self, data: Payload) -> None:
        if len(self.events) >= MAX_EVENTS:
            raise _Failure(HandError.BUDGET)
        self.events.append(HandEvent(len(self.events)+1,data))

    def collect(self, start: int = 0) -> None:
        for refund in self.betting.returns[start:]:
            record = Returned(refund)
            self.refunds.append(record)
            self.emit(record)

    def finish(self) -> FullHand:
        recorder = _Recorder(self.evaluator)
        result = None
        while self.betting.info.complete:
            self.emit(Closed(self.betting.round))
            snapshot = self.betting.snapshot
            table = snapshot.table
            if table.terminal is not None:
                self.emit(Ended(table.terminal.reason))
                # Verify complete gross/net/refund reconciliation before claiming completeness.
                participants = []
                for p, seat, initial in zip(table.players,self.config.seats,
                                           initialize(self.config,self.deck).origin.players):
                    returned = sum(r.refund.amount for r in self.refunds if r.refund.player == p.player)
                    gross = initial.total_contribution+sum(e.contributed for e in table.history if e.player == p.player)
                    if gross != p.total_contribution+returned or p.stack+p.total_contribution != seat.starting_stack:
                        raise _Failure(HandError.INVALID_STATE)
                    participants.append(Participant(p.player,p.seat,seat.starting_stack,p.stack,
                                                    p.total_contribution,p.folded,returned))
                result = settle(tuple(participants),self.config.button,table.terminal.reason,
                    table.board,snapshot.private,recorder,
                    tuple(p.player for p in table.players if p.revealed), True,self.config.chip_unit)
                for exposed in result.exposed:
                    self.emit(Exposed(exposed))
                self.emit(Paid(result.observation()))
                break
            if sum(p.stack > 0 and not p.folded for p in table.players) < 2:
                self.emit(Runout(self.betting.round))
            next_round = {BettingRound.PREFLOP:BettingRound.FLOP,
                          BettingRound.FLOP:BettingRound.TURN,
                          BettingRound.TURN:BettingRound.RIVER}[self.betting.round]
            size = 3 if next_round is BettingRound.FLOP else 1
            consumed = snapshot.deck_order[:size+1]
            if len(consumed) != size+1:
                raise _Failure(HandError.INVALID_STATE)
            self.emit(Burned(next_round,consumed[0]))
            self.emit(BoardDealt(next_round,consumed[1:]))
            players = tuple(replace(p,street_contribution=0) for p in table.players)
            # This origin derives from the preceding validated hand; never a caller import.
            next_table = replace(table,players=players,phase=Phase(next_round.value),
                                 board=table.board+consumed[1:],actor=None,revision=table.revision+1)
            next_snapshot = replace(snapshot,table=next_table,deck_order=snapshot.deck_order[size+1:],
                                    burned=snapshot.burned+(consumed[0],))
            self.betting = open_round(next_snapshot)
            self.collect()
        return FullHand(self.hand,self.config,self.deck,self.metadata,self.commands,self.betting,
                        tuple(self.events),tuple(r.refund for r in self.refunds),tuple(recorder.records),result)


def _start(hand: HandId, config: GameConfig, deck: tuple[Card, ...], metadata: ReplayMetadata,
           evaluator: HandEvaluator) -> FullHand:
    state = initialize(config,deck)
    work = _Work(hand,config,deck,metadata,(),state,[],[],evaluator)
    work.emit(Initialized(hand,config))
    for posted in state.blind_postings:
        work.emit(Posted(posted))
    # Record actual deal order, not player-grouped private hand order.
    for offset in range(4):
        seat = (1-config.button.value+offset)%2
        work.emit(HoleDealt(config.seats[seat].player,deck[offset]))
    work.collect()
    return work.finish()


def _take(state: FullHand, command: Command, evaluator: HandEvaluator) -> FullHand:
    if state.settlement is not None:
        raise _Failure(HandError.SETTLED)
    if len(state.commands) >= MAX_COMMANDS:
        raise _Failure(HandError.BUDGET)
    current = binding(state)
    if command.binding.hand != current.hand:
        raise _Failure(HandError.WRONG_HAND)
    if command.binding.revision != current.revision:
        raise _Failure(HandError.STALE)
    if command.binding.path != current.path:
        raise _Failure(HandError.WRONG_BRANCH)
    if isinstance(command, BranchRequest):
        if len(state.events) >= MAX_EVENTS:
            raise _Failure(HandError.BUDGET)
        return replace(state,commands=state.commands+(command,),
                       events=state.events+(HandEvent(state.revision+1,Forked(command.branch)),))
    table = state.betting.snapshot.table
    result = apply_action(state.betting,ActionRequest(command.player,command.action,table.revision))
    if result.state is None:
        raise _Failure(HandError.WRONG_ACTOR if result.error is BettingError.WRONG_ACTOR else HandError.ILLEGAL)
    work = _Work(state.hand,state.config,state.initial_deck,state.metadata,state.commands+(command,),
                 result.state,list(state.events),[Returned(r) for r in state.refunds],evaluator)
    work.emit(Accepted(result.state.snapshot.table.history[-1]))
    work.collect(len(state.betting.returns))
    return work.finish()


@dataclass(frozen=True, slots=True)
class HandEngine:
    """Stateless orchestration service with explicitly injected deterministic evaluator."""
    evaluator: HandEvaluator = field(repr=False)
    identity: EvaluatorIdentity

    def __post_init__(self) -> None:
        if not isinstance(self.identity, EvaluatorIdentity) or not callable(getattr(self.evaluator,'evaluate',None)):
            raise ValueError('Expected evaluator port and identity')

    def start(self, hand: HandId, config: GameConfig, deck: tuple[Card, ...], metadata: ReplayMetadata) -> HandOutcome:
        try:
            if not isinstance(config,GameConfig) or len(config.seats) != 2:
                return HandOutcome(error=HandError.UNSUPPORTED_CONFIG)
            if not isinstance(metadata,ReplayMetadata) or metadata.evaluator != self.identity:
                return HandOutcome(error=HandError.UNSUPPORTED_EVALUATOR)
            return HandOutcome(state=_start(hand,config,deck,metadata,self.evaluator))
        except _Failure as exc:
            return HandOutcome(error=exc.code)
        except SettlementFailure as exc:
            return HandOutcome(error=HandError.EVALUATION if exc.code is SettlementError.EVALUATOR else HandError.INVALID_STATE)
        except Exception:
            return HandOutcome(error=HandError.INVALID_INPUT)

    def seeded(self, hand: HandId, config: GameConfig, metadata: ReplayMetadata, rng: Random | None = None) -> HandOutcome:
        try:
            if not isinstance(metadata,ReplayMetadata) or (rng is not None and metadata.seed is not None):
                return HandOutcome(error=HandError.INVALID_INPUT)
            if rng is None and metadata.seed is None:
                return HandOutcome(error=HandError.INVALID_INPUT)
            deck = Deck(seed=metadata.seed)
            if rng is not None:
                deck.shuffle(rng)
            return self.start(hand,config,deck.remaining,metadata)
        except Exception:
            return HandOutcome(error=HandError.INVALID_INPUT)

    def audit(self, state: FullHand) -> HandError | None:
        """Reconstruct full reachable history with stored evaluation evidence, no external calls.

        This checks provenance/structure, not an independent semantic hand evaluation.
        Actual replay always invokes the compatible injected evaluator.
        """
        try:
            if not isinstance(state,FullHand):
                return HandError.INVALID_STATE
            if state.metadata.evaluator != self.identity:
                return HandError.UNSUPPORTED_EVALUATOR
            provider = _Recorded(state.evaluations)
            expected = _start(state.hand,state.config,state.initial_deck,state.metadata,provider)
            for command in state.commands:
                expected = _take(expected,command,provider)
            if expected != state or provider.position != len(state.evaluations):
                return HandError.INVALID_STATE
            return None
        except Exception:
            return HandError.INVALID_STATE

    def act(self, state: FullHand, request: HandRequest) -> HandOutcome:
        return self._command(state,request)

    def fork(self, state: FullHand, branch: BranchId) -> HandOutcome:
        if not isinstance(state,FullHand) or not isinstance(branch,BranchId):
            return HandOutcome(error=HandError.INVALID_INPUT)
        return self._command(state,BranchRequest(binding(state),branch))

    def _command(self, state: FullHand, command: Command) -> HandOutcome:
        try:
            failure = self.audit(state)
            if failure is not None:
                return HandOutcome(error=failure)
            if not isinstance(command,(HandRequest,BranchRequest)):
                return HandOutcome(error=HandError.INVALID_INPUT)
            return HandOutcome(state=_take(state,command,self.evaluator))
        except _Failure as exc:
            return HandOutcome(error=exc.code)
        except SettlementFailure as exc:
            return HandOutcome(error=HandError.EVALUATION if exc.code is SettlementError.EVALUATOR else HandError.INVALID_STATE)
        except Exception:
            return HandOutcome(error=HandError.INVALID_STATE)

    def observe(self, state: FullHand, player: PlayerId) -> ObservationOutcome:
        try:
            failure = self.audit(state)
            if failure is not None:
                return ObservationOutcome(error=failure)
            return _observe_produced(state,player)
        except Exception:
            return ObservationOutcome(error=HandError.INVALID_INPUT)


    def public(self, state: FullHand) -> PublicOutcome:
        """Project an observer-independent view; the temporary own-hand view is discarded."""
        try:
            if not isinstance(state,FullHand):
                return PublicOutcome(error=HandError.INVALID_STATE)
            outcome = self.observe(state,state.config.seats[0].player)
            view = outcome.observation
            if view is None:
                return PublicOutcome(error=outcome.error)
            return PublicOutcome(PublicHandView(view.binding,view.stage,view.player.public,
                                                view.events,view.refunds,view.settlement))
        except Exception:
            return PublicOutcome(error=HandError.INVALID_INPUT)


def _observe_produced(state: FullHand, player: PlayerId) -> ObservationOutcome:
    """Shared selected projection; caller must establish full-hand provenance first."""
    try:
        snapshot = state.betting.snapshot
        if state.settlement is not None:
            ids = {h.player for h in state.settlement.exposed}
            snapshot = replace(snapshot,table=replace(snapshot.table,players=tuple(
                replace(p,revealed=p.player in ids) for p in snapshot.table.players)))
        view = observe(snapshot,player)
        public = tuple(PublicHandEvent(e.revision,e.data)
                       for e in state.events if isinstance(e.data,PUBLIC_KINDS))
        legal = legal_actions(state.betting) if state.settlement is None and snapshot.table.actor == player else ()
        ledger = state.settlement.observation() if state.settlement is not None else None
        return ObservationOutcome(HandObservation(binding(state),state.stage,view,public,state.refunds,legal,ledger))
    except Exception:
        return ObservationOutcome(error=HandError.INVALID_INPUT)
