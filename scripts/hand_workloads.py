"""Declared research workloads and independent checks; no strategic action policy."""

from importlib.metadata import version
import platform

from poker_pro_ai.adapters.pokerkit_evaluator import PokerKitEvaluator
from poker_pro_ai.core.cards import Card
from poker_pro_ai.core.deck import Deck
from poker_pro_ai.core.game_actions import Action, ActionKind
from poker_pro_ai.core.game_config import GameConfig, PlayerId, SeatConfig, SeatId
from poker_pro_ai.core.game_state import TerminalReason
from poker_pro_ai.core.hand_engine import HandEngine, binding
from poker_pro_ai.core.hand_types import (
    Accepted, BoardDealt, Burned, FullHand, HandId, HandRequest, HoleDealt,
    ReplayMetadata, EvaluatorIdentity, Returned,
)
from tests.reference.full_hand import cards_at, cashflow
from tests.reference.high_poker import seven
from tests.reference.settlement_chips import reference

IDENTITY = EvaluatorIdentity('PP-PokerKitEvaluator','1',dependencies=(('pokerkit',version('pokerkit')),))
ENGINE = HandEngine(PokerKitEvaluator(),IDENTITY)


def configuration(stacks: tuple[int,int], button: int) -> GameConfig:
    return GameConfig(tuple(SeatConfig(SeatId(i),PlayerId(f'p{i}'),s) for i,s in enumerate(stacks)),SeatId(button))


def metadata(source: str, seed: int | None = None) -> ReplayMetadata:
    return ReplayMetadata(IDENTITY,source,'CPython '+platform.python_version(),seed)


def new_hand(stacks: tuple[int,int] = (200,200), button: int = 0, seed: int = 17,
             number: int = 0, source: str = 'research-workload') -> FullHand:
    outcome = ENGINE.start(HandId('local_research',f'hand_{number}'),configuration(stacks,button),
                           Deck(seed=seed).remaining,metadata(source,seed))
    assert outcome.state is not None,outcome.error
    return outcome.state


def take(state: FullHand, kind: ActionKind, amount: int | None = None) -> FullHand:
    actor = state.betting.snapshot.table.actor
    assert actor is not None
    outcome = ENGINE.act(state,HandRequest(binding(state),actor,Action(kind,amount)))
    assert outcome.state is not None,outcome.error
    return outcome.state


def passive(state: FullHand) -> FullHand:
    while state.settlement is None:
        actor = state.betting.snapshot.table.actor
        assert actor is not None
        view = ENGINE.observe(state,actor).observation
        assert view is not None
        choice = next(x for x in view.legal if x.kind in (ActionKind.CHECK,ActionKind.CALL))
        state = take(state,choice.kind,choice.minimum)
    return state


def verify(state: FullHand) -> None:
    """Primitive independent physical consumption/cashflow and existing hand reference."""
    snapshot = state.betting.snapshot
    table = snapshot.table
    ids = {p.player:i for i,p in enumerate(table.players)}
    expected = cards_at(tuple(c.code for c in state.initial_deck),state.config.button.value,len(table.board))
    actual = (tuple(tuple(c.code for c in p.hole_cards) for p in snapshot.private),
              tuple(c.code for c in table.board),tuple(c.code for c in snapshot.burned),
              tuple(c.code for c in snapshot.deck_order))
    assert actual == expected
    # Verify physical evidence incrementally, including private events not public views.
    holes: list[Card] = []
    cursor = 4
    primitives = []
    for event in state.events:
        data = event.data
        if isinstance(data,HoleDealt):
            holes.append(data.card)
            assert tuple(holes) == state.initial_deck[:len(holes)]
        elif isinstance(data,Burned):
            assert data.card == state.initial_deck[cursor]
            cursor += 1
        elif isinstance(data,BoardDealt):
            assert data.cards == state.initial_deck[cursor:cursor+len(data.cards)]
            cursor += len(data.cards)
            primitives.append(('board',0,'',0,0))
        elif isinstance(data,Accepted):
            e = data.event
            primitives.append(('action',ids[e.player],e.action.kind.value,e.action.amount or 0,e.contributed))
        elif isinstance(data,Returned):
            r = data.refund
            primitives.append(('return',ids[r.player],'',r.amount,0))
    assert tuple(holes) == state.initial_deck[:4]
    assert snapshot.deck_order == state.initial_deck[cursor:]
    starting = tuple(s.starting_stack for s in state.config.seats)
    remaining,net,returns = cashflow(starting,state.config.button.value,
        (state.config.small_blind,state.config.big_blind),tuple(primitives))
    assert remaining == [p.stack for p in table.players]
    assert net == [p.total_contribution for p in table.players]
    assert returns == [sum(r.amount for r in state.refunds if r.player == p.player) for p in table.players]
    assert tuple(e.data.refund for e in state.events if isinstance(e.data,Returned)) == state.refunds
    assert ENGINE.audit(state) is None
    if state.settlement is not None:
        if table.terminal is not None and table.terminal.reason is TerminalReason.SHOWDOWN:
            values = tuple(seven(h.hole_cards+table.board) for h in snapshot.private)
            ordering = sorted(set(values))
            ranks = tuple(ordering.index(v) for v in values)
            assert all((r.value.category,r.value.kickers) == values[ids[r.player]] for r in state.settlement.ranks)
        else:
            ranks = (1,1)
        _,new_refunds,awards = reference(tuple(net),tuple(p.folded for p in table.players),ranks,state.config.button.value)
        assert [e.final_stack for e in state.settlement.entries] == [remaining[i]+new_refunds[i]+awards[i] for i in (0,1)]
        assert sum(e.profit for e in state.settlement.entries) == 0
        assert state.settlement.refund_provenance_complete
