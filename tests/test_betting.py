"""Independent examples, rejection atomicity and information isolation for HU bets."""

from concurrent.futures import ThreadPoolExecutor
from dataclasses import FrozenInstanceError, asdict, replace
import random

import pytest

from poker_pro_ai.core.betting import apply_action, initialize, legal_actions, observe_betting, open_round
from poker_pro_ai.core.betting_rules import RoundInfo, WagerMark, can_reopen, full_raise_to, wager_level
from poker_pro_ai.core.betting_state import BettingError, BettingObservation, BettingResult, BettingState, BlindPosting, ChipReturn
from poker_pro_ai.core.cards import Card, standard_cards
from poker_pro_ai.core.deck import Deck
from poker_pro_ai.core.game_actions import Action, ActionEvent, ActionKind, ActionRequest, BettingRound
from poker_pro_ai.core.game_config import GameConfig, MAX_CHIPS, PlayerId, SeatConfig, SeatId
from poker_pro_ai.core.game_state import Phase, PlayerState, SimulatorState, TerminalReason
from tests.reference.betting_ledger import Ledger, REOPEN_CASES


def config(stacks=(200,200),button=0,blinds=(1,2)):
    return GameConfig(tuple(SeatConfig(SeatId(i),PlayerId(f'p{i}'),n) for i,n in enumerate(stacks)),
                      SeatId(button),*blinds)


def new(stacks=(200,200),button=0,blinds=(1,2)):
    return initialize(config(stacks,button,blinds), Deck(seed=7).remaining)


def play(state,kind,amount=None):
    result=apply_action(state,ActionRequest(state.snapshot.table.actor,Action(kind,amount),state.snapshot.table.revision))
    assert result.error is None
    assert result.state is not None
    return result.state


def choices(state):
    return {d.kind:(d.minimum,d.maximum) for d in legal_actions(state)}


def next_street(state,phase=Phase.FLOP):
    """TEST-ONLY explicit dealing; production engine does not orchestrate streets."""
    assert state.info.complete and state.snapshot.table.phase is not Phase.TERMINAL
    count=3 if phase is Phase.FLOP else 1
    source=state.snapshot
    table=replace(source.table,phase=phase,board=source.table.board+source.deck_order[1:1+count],
                  players=tuple(replace(p,street_contribution=0) for p in source.table.players),
                  actor=None,revision=source.table.revision+1)
    return open_round(replace(source,table=table,burned=source.burned+source.deck_order[:1],
                              deck_order=source.deck_order[1+count:]))


def flop(stacks=(200,200),button=0):
    state=new(stacks,button)
    state=play(state,ActionKind.CALL,1)
    state=play(state,ActionKind.CHECK)
    return next_street(state)


@pytest.mark.parametrize('button',[0,1])
def test_initial_blinds_holes_positions_and_rng(button):
    before=random.getstate();cards=standard_cards();c=config(button=button)
    s=initialize(c,cards)
    assert random.getstate()==before
    assert s.snapshot.table.actor==c.seats[button].player
    assert [p.street_contribution for p in s.snapshot.table.players]==([1,2] if button==0 else [2,1])
    assert [p.stack for p in s.snapshot.table.players]==([199,198] if button==0 else [198,199])
    assert s.snapshot.private[1-button].hole_cards==(cards[0],cards[2])
    assert s.snapshot.private[button].hole_cards==(cards[1],cards[3])
    assert s.snapshot.deck_order==cards[4:] and not s.snapshot.burned
    assert s.info.last_full_increment==2 and s.nominal_bring_in==2 and s.highest_outstanding==2
    assert choices(s)[ActionKind.RAISE]==(4,200)
    assert len(s.blind_postings)==2 and s.schema_version==2 and s.snapshot.table.schema_version==1


@pytest.mark.parametrize('stacks,blinds,expected_stacks,contributions,returns',[
    ((1,200),(1,2),(0,199),(1,1),((1,1),)),
    ((200,1),(1,2),(199,0),(1,1),()),
    ((1,1),(1,2),(0,0),(1,1),()),
    ((200,1),(3,5),(199,0),(1,1),((0,2),)),
    ((2,200),(3,5),(0,198),(2,2),((1,3),)),
])
def test_short_blinds_no_meaningless_decision(stacks,blinds,expected_stacks,contributions,returns):
    s=new(stacks,blinds=blinds)
    assert s.info.complete and s.snapshot.table.actor is None and not legal_actions(s)
    assert tuple(p.stack for p in s.snapshot.table.players)==expected_stacks
    assert tuple(p.total_contribution for p in s.snapshot.table.players)==contributions
    assert tuple((int(e.player.value[1:]),e.amount) for e in s.returns)==returns
    assert all(e.revision==0 for e in s.returns)
    assert sum(expected_stacks)+sum(contributions)==sum(stacks)


def test_equal_blinds_preserve_both_options():
    s=new(blinds=(2,2))
    assert ActionKind.CHECK in choices(s)
    a=play(s,ActionKind.CHECK)
    assert not a.info.complete and a.snapshot.table.actor==PlayerId('p1')
    assert play(a,ActionKind.CHECK).info.complete


def test_big_blind_option_and_exact_call():
    s=new();s=play(s,ActionKind.CALL,1)
    assert not s.info.complete and s.snapshot.table.actor==PlayerId('p1')
    assert choices(s)=={ActionKind.FOLD:(None,None),ActionKind.CHECK:(None,None),ActionKind.RAISE:(4,200)}
    assert play(s,ActionKind.CHECK).info.complete
    # BB raises from its existing street total2 to10 by adding8, increment8.
    r=play(s,ActionKind.RAISE,10)
    assert r.snapshot.table.history[-1].contributed==8
    assert r.info.last_full_increment==8 and choices(r)[ActionKind.RAISE]==(18,200)
    assert choices(r)[ActionKind.CALL]==(8,8)
    called=play(r,ActionKind.CALL,8)
    assert called.info.complete and [p.stack for p in called.snapshot.table.players]==[190,190]


@pytest.mark.parametrize('button',[0,1])
def test_postflop_order_check_check_and_bet_call(button):
    s=flop(button=button)
    assert s.snapshot.table.actor==PlayerId(f'p{1-button}') and s.nominal_bring_in==0
    assert choices(s)[ActionKind.BET]==(2,198)
    checked=play(s,ActionKind.CHECK)
    assert not checked.info.complete and checked.snapshot.table.actor==PlayerId(f'p{button}')
    assert play(checked,ActionKind.CHECK).info.complete
    bet=play(checked,ActionKind.BET,10)
    assert bet.info.last_full_increment==10 and choices(bet)[ActionKind.RAISE]==(20,198)
    called=play(bet,ActionKind.CALL,10)
    assert called.info.complete and all(p.total_contribution==12 for p in called.snapshot.table.players)


@pytest.mark.parametrize('kind,amount',[(ActionKind.FOLD,None),(ActionKind.RAISE,100)])
def test_unmatched_refund_is_not_payout(kind,amount):
    s=play(new(),ActionKind.RAISE,10)
    if kind is ActionKind.RAISE:
        s=play(s,kind,amount)
    folded=play(s,ActionKind.FOLD)
    assert folded.info.complete and folded.snapshot.table.terminal.reason is TerminalReason.LAST_PLAYER
    assert folded.snapshot.table.actor is None
    event=folded.returns[-1]
    assert event.amount==(90 if kind is ActionKind.RAISE else 8)
    assert event.revision==folded.snapshot.table.revision
    assert len({p.street_contribution for p in folded.snapshot.table.players})==1
    assert sum(p.stack for p in folded.snapshot.table.players)+folded.snapshot.table.escrow==400
    assert folded.snapshot.table.escrow>0  # No winner payout.


def test_short_raise_and_all_in_call_no_meaningless_reraise():
    s=play(new((200,14)),ActionKind.RAISE,10)
    assert choices(s)[ActionKind.RAISE]==(14,14)
    s=play(s,ActionKind.RAISE,14)
    assert s.info.last_full_increment==8
    assert s.info.marks[0].street_to==10
    assert choices(s)=={ActionKind.FOLD:(None,None),ActionKind.CALL:(4,4)}
    closed=play(s,ActionKind.CALL,4)
    assert closed.info.complete and [p.stack for p in closed.snapshot.table.players]==[186,0]
    assert not closed.returns


def test_all_in_aggressor_refund_keeps_historical_all_in_event():
    s=play(new(),ActionKind.RAISE,100)
    s=play(s,ActionKind.RAISE,200)
    assert s.snapshot.table.history[-1].all_in
    s=play(s,ActionKind.FOLD)
    winner=s.snapshot.table.players[1]
    assert winner.stack==100 and not winner.all_in and s.returns[-1].amount==100
    assert s.snapshot.table.history[-2].all_in  # Refunded after the action.


def test_short_open_and_capped_call():
    s=flop((200,3))
    assert choices(s)[ActionKind.BET]==(1,1)
    s=play(s,ActionKind.BET,1)
    assert choices(s)=={ActionKind.FOLD:(None,None),ActionKind.CALL:(1,1)}
    assert play(s,ActionKind.CALL,1).info.complete
    s=play(new((5,200)),ActionKind.RAISE,5)
    assert choices(s)=={ActionKind.FOLD:(None,None),ActionKind.CALL:(3,3)}
    s=play(s,ActionKind.CALL,3)
    assert s.info.complete # No raise against an all-in opponent.


@pytest.mark.parametrize('last,highest,increment,expected',REOPEN_CASES)
def test_independent_multiway_rule_level_rights(last,highest,increment,expected):
    assert can_reopen(last,highest,increment) is expected
    assert full_raise_to(highest,increment)==highest+increment


def test_multiway_short_blind_formula_not_runtime():
    assert wager_level(1,2,2)==2 and full_raise_to(wager_level(1,2,2),2)==4
    assert wager_level(1,2,1)==1
    with pytest.raises(ValueError,match='heads-up'):
        initialize(config((200,1,200)),Deck().remaining)


@pytest.mark.parametrize('kind,amount,code',[
    (ActionKind.CHECK,None,BettingError.ILLEGAL_ACTION),
    (ActionKind.CALL,2,BettingError.INVALID_AMOUNT),
    (ActionKind.CALL,200,BettingError.INVALID_AMOUNT),
    (ActionKind.RAISE,3,BettingError.INVALID_AMOUNT),
    (ActionKind.RAISE,201,BettingError.INVALID_AMOUNT),
    (ActionKind.BET,2,BettingError.ILLEGAL_ACTION),
])
def test_atomic_rejections(kind,amount,code):
    s=new();before=asdict(s)
    result=apply_action(s,ActionRequest(s.snapshot.table.actor,Action(kind,amount),0))
    assert result.error is code and result.state is None and asdict(s)==before


def test_stale_wrong_actor_complete_and_invalid_context():
    s=new();a=Action(ActionKind.CALL,1)
    for request,code in [(ActionRequest(PlayerId('p0'),a,1),BettingError.STALE_REVISION),
                         (ActionRequest(PlayerId('p1'),a,0),BettingError.WRONG_ACTOR),
                         (None,BettingError.INVALID_REQUEST)]:
        assert apply_action(s,request).error is code
    assert apply_action(s.snapshot,ActionRequest(PlayerId('p0'),a,0)).error is BettingError.UNSUPPORTED_STATE
    s=play(s,ActionKind.FOLD)
    assert apply_action(s,ActionRequest(PlayerId('p0'),a,s.snapshot.table.revision)).error is BettingError.ROUND_COMPLETE
    with pytest.raises(ValueError):legal_actions(s.snapshot)


def test_independent_money_ledger():
    s=new();ledger=Ledger([199,198],[1,2],[1,2])
    for kind,amount in ((ActionKind.CALL,1),(ActionKind.RAISE,10),(ActionKind.RAISE,30),(ActionKind.CALL,20)):
        actor=s.info.pending[0]
        spent=ledger.spend(actor,kind.value,amount)
        s=play(s,kind,amount)
        assert s.snapshot.table.history[-1].contributed==spent
        assert [p.stack for p in s.snapshot.table.players]==ledger.stacks
        assert [p.total_contribution for p in s.snapshot.table.players]==ledger.total
    assert s.info.complete and ledger.normalize() is None
    assert ledger.stacks==[170,170] and ledger.total==[30,30]
    s=new();ledger=Ledger([199,198],[1,2],[1,2])
    ledger.spend(0,'raise',10);s=play(s,ActionKind.RAISE,10)
    s=play(s,ActionKind.FOLD)
    assert ledger.normalize()==(0,8)
    assert ledger.stacks==[198,198] and s.snapshot.table.escrow==4


def test_round_metadata_and_history_tampering_rejected():
    s=play(new(),ActionKind.RAISE,10)
    for info in (replace(s.info,last_full_increment=2),replace(s.info,pending=(0,)),
                 replace(s.info,marks=(WagerMark(),WagerMark()))):
        with pytest.raises(ValueError):replace(s,info=info)
    with pytest.raises(ValueError):replace(s,returns=(ChipReturn(PlayerId('p0'),BettingRound.PREFLOP,1,1),))
    e=s.snapshot.table.history[-1]
    table=replace(s.snapshot.table,history=(replace(e,contributed=e.contributed-1),))
    with pytest.raises(ValueError):replace(s,snapshot=replace(s.snapshot,table=table))


@pytest.mark.parametrize('phase',[Phase.FLOP,Phase.TURN,Phase.RIVER])
def test_explicit_round_import_and_terminal_awaiting_settlement(phase):
    s=flop()
    while s.origin.phase is not phase:
        s=play(play(s,ActionKind.CHECK),ActionKind.CHECK)
        following=Phase.TURN if s.origin.phase is Phase.FLOP else Phase.RIVER
        s=next_street(s,following)
    s=play(play(s,ActionKind.CHECK),ActionKind.CHECK)
    assert s.info.complete and not legal_actions(s)
    assert (s.snapshot.table.phase is Phase.TERMINAL)==(phase is Phase.RIVER)
    if phase is Phase.RIVER:assert s.snapshot.table.terminal.reason is TerminalReason.SHOWDOWN
    assert s.snapshot.table.escrow==4


def test_hidden_equivalence_before_and_after_legal_transitions():
    s=new();base=s.snapshot
    for seed in range(20):
        hidden=list(base.private[1].hole_cards+base.deck_order)
        random.Random(seed).shuffle(hidden)
        other=replace(base.private[1],hole_cards=tuple(hidden[:2]))
        changed=replace(s,snapshot=replace(base,private=(base.private[0],other),deck_order=tuple(hidden[2:]),replay_seed=seed))
        assert legal_actions(changed)==legal_actions(s)
        assert observe_betting(changed,PlayerId('p0'))==observe_betting(s,PlayerId('p0'))
        a=play(s,ActionKind.RAISE,10);b=play(changed,ActionKind.RAISE,10)
        assert observe_betting(a,PlayerId('p0'))==observe_betting(b,PlayerId('p0'))
        assert asdict(observe_betting(a,PlayerId('p0')))==asdict(observe_betting(b,PlayerId('p0')))
        assert repr(a)==repr(b) and repr(observe_betting(a,PlayerId('p0')))==repr(observe_betting(b,PlayerId('p0')))
    assert not observe_betting(s,PlayerId('p1')).legal
    with pytest.raises(ValueError):observe_betting(s,PlayerId('missing'))
    assert not any(k in str(asdict(observe_betting(s,PlayerId('p0')))) for k in ('deck_order','replay_seed','origin','snapshot','burned'))


def test_immutable_branching_replay_and_concurrent_pure_calls():
    s=new();before=asdict(s)
    a=play(s,ActionKind.RAISE,10);b=play(s,ActionKind.RAISE,20)
    assert asdict(s)==before and a!=b
    assert a.snapshot.private is s.snapshot.private and a.snapshot.deck_order is s.snapshot.deck_order
    assert a.origin is s.origin
    with pytest.raises(FrozenInstanceError):a.info.pending=()
    def sequence(_):
        return play(play(s,ActionKind.RAISE,10),ActionKind.CALL,8)
    rng_before=random.getstate()
    with ThreadPoolExecutor(max_workers=4) as pool:results=list(pool.map(sequence,range(12)))
    assert all(r==results[0] for r in results) and random.getstate()==rng_before


@pytest.mark.parametrize('factory',[
    lambda:WagerMark(None,1),lambda:WagerMark('raise',2),lambda:WagerMark(ActionKind.CALL,True),
    lambda:RoundInfo((WagerMark(),WagerMark()),(0,0),2),
    lambda:RoundInfo((WagerMark(),WagerMark()),(False,),2),
    lambda:RoundInfo((WagerMark(),WagerMark()),[0],2),
    lambda:RoundInfo((WagerMark(),),(0,),2),
    lambda:RoundInfo((WagerMark(),WagerMark()),(0,),False),
    lambda:ChipReturn(PlayerId('p0'),BettingRound.FLOP,0,0),
    lambda:ChipReturn(PlayerId('p0'),BettingRound.FLOP,1,False),
    lambda:ChipReturn('p0',BettingRound.FLOP,1,0),
    lambda:BlindPosting(PlayerId('p0'),1,2),lambda:BlindPosting('p0',2,1),
    lambda:BlindPosting(PlayerId('p0'),True,1),lambda:BettingResult(),
    lambda:BettingResult(error='wrong-actor'),lambda:BettingResult(state='state'),
])
def test_new_contract_invalid_types_and_units(factory):
    with pytest.raises(ValueError):factory()


@pytest.mark.parametrize('bad_deck',[[],(),standard_cards()[:51],(Card(0),)*52,tuple(range(52))])
def test_invalid_initial_deck_atomic(bad_deck):
    before=random.getstate()
    with pytest.raises(ValueError):initialize(config(),bad_deck)
    assert random.getstate()==before


def test_round_origin_and_schema_rejections():
    s=new()
    for origin in (replace(s.origin,actor=PlayerId('p0')),
                   replace(s.origin,revision=1),
                   replace(s.origin,players=(replace(s.origin.players[0],stack=198,street_contribution=2,total_contribution=2),s.origin.players[1]))):
        with pytest.raises(ValueError):open_round(replace(s.snapshot,table=origin))
    for changes in ({'schema_version':1},{'schema_version':True},{'info':None},{'returns':[]},{'origin':None},{'snapshot':None}):
        with pytest.raises(ValueError):replace(s,**changes)
    finished=play(s,ActionKind.FOLD)
    with pytest.raises(ValueError):open_round(finished.snapshot)
    with pytest.raises(ValueError):open_round(s)
    with pytest.raises(ValueError):observe_betting(s,None)
    with pytest.raises(ValueError):observe_betting(None,PlayerId('p0'))
    f=flop()
    p=f.origin.players[0]
    unequal=replace(f.origin,players=(replace(p,stack=p.stack-1,total_contribution=p.total_contribution+1),f.origin.players[1]))
    with pytest.raises(ValueError):open_round(replace(f.snapshot,table=unequal))
    with pytest.raises(ValueError):open_round(replace(f.snapshot,table=replace(f.origin,actor=PlayerId('p1'))))


def test_chip_and_revision_budget_boundaries():
    s=new((MAX_CHIPS-10,10))
    assert choices(s)[ActionKind.RAISE]==(4,MAX_CHIPS-10)
    s=play(s,ActionKind.RAISE,MAX_CHIPS-10)
    s=play(s,ActionKind.CALL,8)
    assert s.info.complete and [p.total_contribution for p in s.snapshot.table.players]==[10,10]
    assert sum(p.stack+p.total_contribution for p in s.snapshot.table.players)==MAX_CHIPS
    assert s.returns[-1].amount==MAX_CHIPS-20
    f=flop();source=replace(f.snapshot,table=replace(f.origin,revision=MAX_CHIPS))
    limited=open_round(source)
    assert not legal_actions(limited) and not limited.info.complete
    result=apply_action(limited,ActionRequest(limited.snapshot.table.actor,Action(ActionKind.CHECK),MAX_CHIPS))
    assert result.error is BettingError.REVISION_LIMIT


def test_postflop_burn_hidden_and_observation_contracts():
    s=flop();o=observe_betting(s,PlayerId('p0'))
    hidden=s.snapshot.burned+s.snapshot.deck_order
    changed=replace(s,snapshot=replace(s.snapshot,burned=hidden[-1:],deck_order=hidden[:-1],replay_seed=999))
    assert observe_betting(changed,PlayerId('p0'))==o and legal_actions(changed)==legal_actions(s)
    for changes in ({'schema_version':True},{'player':None},{'info':None},{'returns':[]},{'legal':[]}):
        with pytest.raises(ValueError):replace(o,**changes)
    assert not hasattr(o,'origin') and not hasattr(o,'snapshot')
    for text in (repr(o),str(asdict(o))):
        assert 'replay_seed' not in text and 'deck_order' not in text and 'burned' not in text


def test_explicit_cumulative_multiway_fixture_labels():
    # Rule level ONLY: A wagered10, B called10; C/D then short-all-in14/18.
    old_marks={'A':10,'B':10,'C':14}
    assert {p:can_reopen(v,14,8) for p,v in old_marks.items()}=={'A':False,'B':False,'C':False}
    assert {p:can_reopen(v,18,8) for p,v in old_marks.items()}=={'A':True,'B':True,'C':False}
    assert can_reopen(None,1,2) and full_raise_to(1,2)==3 # checked or unacted
    assert wager_level(1,2,2)==2 and full_raise_to(2,2)==4



def test_explicit_request_replay_from_fresh_initialization():
    c=config();cards=Deck(seed=7).remaining
    original=initialize(c,cards);requests=[]
    for kind,amount in ((ActionKind.CALL,1),(ActionKind.RAISE,10),(ActionKind.RAISE,30),(ActionKind.FOLD,None)):
        request=ActionRequest(original.snapshot.table.actor,Action(kind,amount),original.snapshot.table.revision)
        requests.append(request)
        result=apply_action(original,request);assert result.state is not None;original=result.state
    replayed=initialize(c,cards)
    assert replayed is not original
    for request in requests:
        result=apply_action(replayed,request);assert result.state is not None;replayed=result.state
    assert replayed==original and replayed.returns[-1].amount==20
    assert replayed.info.complete and replayed.snapshot.table.escrow==20


def test_short_call_caps_spending_and_refunds_larger_wager():
    s=play(new((200,5)),ActionKind.RAISE,20)
    assert choices(s)=={ActionKind.FOLD:(None,None),ActionKind.CALL:(3,3)}
    result=apply_action(s,ActionRequest(PlayerId('p1'),Action(ActionKind.CALL,18),1))
    assert result.error is BettingError.INVALID_AMOUNT
    s=play(s,ActionKind.CALL,3)
    assert s.info.complete and [p.stack for p in s.snapshot.table.players]==[195,0]
    assert [p.total_contribution for p in s.snapshot.table.players]==[5,5]
    assert s.returns[-1].amount==15 and s.snapshot.table.history[-1].contributed==3
