"""Hand-derived lifecycle fixtures, independent cashflow/cards and safe boundaries."""

from dataclasses import asdict, FrozenInstanceError, replace
from itertools import product
import json
from random import Random
import random

import pytest

from poker_pro_ai.adapters.pokerkit_evaluator import PokerKitEvaluator
from poker_pro_ai.core.cards import Card, parse_cards, standard_cards
from poker_pro_ai.core.deck import Deck
from poker_pro_ai.core.evaluation import EvaluatedHand, HandCategory, HandValue
from poker_pro_ai.core.game_actions import Action, ActionKind
from poker_pro_ai.core.game_config import GameConfig, MAX_CHIPS, PlayerId, SeatConfig, SeatId
from poker_pro_ai.core.game_state import TerminalReason
from poker_pro_ai.core.hand_engine import HandEngine, binding
from poker_pro_ai.core.hand_replay import (
    dump_observation, dump_private_replay, load_private_replay, record, replay,
)
from poker_pro_ai.core.hand_types import (
    Accepted, BoardDealt, BranchId, BranchRequest, Burned, Closed, Ended,
    EvaluatorIdentity, Exposed, Forked, HandError, HandEvent, HandId, HandRequest,
    HandStage, HoleDealt, MAX_COMMANDS, MAX_EVENTS, Paid, PublicHandEvent, ReplayMetadata,
    Returned, Runout,
)
from tests.reference.full_hand import cards_at, cashflow
from tests.reference.high_poker import seven
from tests.reference.settlement_chips import reference

IDENTITY=EvaluatorIdentity('PokerKit','0.7.8',dependencies=(('pokerkit','0.7.8'),))
ENGINE=HandEngine(PokerKitEvaluator(),IDENTITY)
META=ReplayMetadata(IDENTITY,'test-fixtures','CPython-test')


def config(stacks=(200,200),button=0,blinds=(1,2)):
    return GameConfig(tuple(SeatConfig(SeatId(i),PlayerId(f'p{i}'),v) for i,v in enumerate(stacks)),SeatId(button),*blinds)


def start(stacks=(200,200),button=0,seed=17,deck=None,engine=ENGINE):
    result=engine.start(HandId('fixtures','hand_1'),config(stacks,button),
                        deck if deck is not None else Deck(seed=seed).remaining,replace(META,evaluator=engine.identity))
    assert result.state is not None,result
    return result.state


def take(state,kind,amount=None,engine=ENGINE):
    actor=state.betting.snapshot.table.actor
    assert actor is not None
    result=engine.act(state,HandRequest(binding(state),actor,Action(kind,amount)))
    assert result.state is not None,result
    independently_check(result.state)
    return result.state


def passive(state,until=None,engine=ENGINE):
    while state.settlement is None and (until is None or state.betting.round.value!=until):
        view=engine.observe(state,state.betting.snapshot.table.actor).observation
        assert view is not None
        d=next(x for x in view.legal if x.kind in (ActionKind.CALL,ActionKind.CHECK))
        state=take(state,d.kind,d.minimum,engine)
    return state


def independently_check(state):
    snapshot=state.betting.snapshot;table=snapshot.table
    expected=cards_at(tuple(c.code for c in state.initial_deck),state.config.button.value,len(table.board))
    actual=(tuple(tuple(c.code for c in p.hole_cards) for p in snapshot.private),
            tuple(c.code for c in table.board),tuple(c.code for c in snapshot.burned),tuple(c.code for c in snapshot.deck_order))
    assert actual==expected
    events=[]
    ids={s.player:i for i,s in enumerate(state.config.seats)}
    for e in state.events:
        if isinstance(e.data,Accepted):
            x=e.data.event
            events.append(('action',ids[x.player],x.action.kind.value,x.action.amount or 0,x.contributed))
        elif isinstance(e.data,Returned):
            x=e.data.refund;events.append(('return',ids[x.player],'',x.amount,0))
        elif isinstance(e.data,BoardDealt): events.append(('board',0,'',0,0))
    starting=tuple(s.starting_stack for s in state.config.seats)
    remaining,net,returns=cashflow(starting,state.config.button.value,(state.config.small_blind,state.config.big_blind),tuple(events))
    assert remaining==[p.stack for p in table.players]
    assert net==[p.total_contribution for p in table.players]
    assert returns==[sum(r.amount for r in state.refunds if r.player==p.player) for p in table.players]
    assert tuple(e.data.refund for e in state.events if isinstance(e.data,Returned))==state.refunds
    assert ENGINE.audit(state) is None
    if state.settlement is not None:
        if table.terminal.reason is TerminalReason.SHOWDOWN:
            values=tuple(seven(h.hole_cards+table.board) for h in snapshot.private)
            ordering=sorted(set(values))
            ranks=tuple(ordering.index(v) for v in values)
            assert all((r.value.category,r.value.kickers)==values[ids[r.player]] for r in state.settlement.ranks)
        else: ranks=(1,1)
        _,new_refunds,awards=reference(tuple(net),tuple(p.folded for p in table.players),ranks,state.config.button.value)
        assert [e.final_stack for e in state.settlement.entries]==[remaining[i]+new_refunds[i]+awards[i] for i in (0,1)]
        assert sum(e.profit for e in state.settlement.entries)==0
        assert state.settlement.refund_provenance_complete


def explicit_deck(button=0,board='AsKsQsJsTs',holes=('2c3d','4c5d')):
    desired_board=parse_cards(board);hands=tuple(parse_cards(h) for h in holes)
    rest=[c for c in standard_cards() if c not in desired_board+hands[0]+hands[1]]
    prefix=[]
    for i in (0,1):
        prefix.extend((hands[1-button][i],hands[button][i]))
    for cards in (desired_board[:3],desired_board[3:4],desired_board[4:]):
        prefix.append(rest.pop(0));prefix.extend(cards)
    return tuple(prefix+rest)


@pytest.mark.parametrize('button',[0,1])
def test_initial_deal_blinds_and_actor(button):
    s=start(button=button)
    independently_check(s)
    assert s.betting.snapshot.table.actor==PlayerId(f'p{button}')
    assert [p.total_contribution for p in s.betting.snapshot.table.players]==([1,2] if button==0 else [2,1])
    assert len([e for e in s.events if isinstance(e.data,HoleDealt)])==4
    assert s.revision==7


@pytest.mark.parametrize('button',[0,1])
@pytest.mark.parametrize('street',['preflop','flop','turn','river'])
def test_fold_on_every_street_and_no_future_cards(button,street):
    s=passive(start(button=button),street)
    before=len(s.betting.snapshot.table.board)
    f=take(s,ActionKind.FOLD)
    assert f.stage is HandStage.SETTLED
    assert len(f.betting.snapshot.table.board)==before
    assert f.settlement.exposed==f.evaluations==()
    assert not any(isinstance(e.data,Exposed) for e in f.events)
    assert f.settlement.reason is TerminalReason.LAST_PLAYER
    assert [e.final_stack for e in f.settlement.entries]==(
        [199,201] if street=='preflop' and button==0 else
        [201,199] if street=='preflop' else
        [202,198] if button==0 else [198,202])


@pytest.mark.parametrize('button',[0,1])
def test_checkdown_exact_card_consumption_replay_and_observations(button):
    root=start(button=button,deck=explicit_deck(button))
    final=passive(root)
    assert len(final.commands)==8
    assert len(final.betting.snapshot.deck_order)==40
    assert len(final.betting.snapshot.burned)==3
    assert [e.final_stack for e in final.settlement.entries]==[200,200]
    assert len(final.evaluations)==2
    text=dump_private_replay(ENGINE,final).text
    assert text==dump_private_replay(ENGINE,final).text
    reconstructed=load_private_replay(ENGINE,text)
    assert reconstructed.error is None and reconstructed.states[-1]==final
    assert len(reconstructed.states)==9
    for s in reconstructed.states:
        independently_check(s)
        for player in (PlayerId('p0'),PlayerId('p1')):
            assert ENGINE.observe(s,player).observation is not None
    assert root.settlement is None and not root.betting.snapshot.table.board


@pytest.mark.parametrize('button',[0,1])
@pytest.mark.parametrize('street',['preflop','flop','turn','river'])
def test_allins_at_every_street_runout_without_fabricated_actions(button,street):
    s=passive(start(stacks=(20,20),button=button),street)
    actor=s.betting.snapshot.table.actor
    p=next(p for p in s.betting.snapshot.table.players if p.player==actor)
    d=next(x for x in ENGINE.observe(s,actor).observation.legal if x.kind in (ActionKind.BET,ActionKind.RAISE))
    s=take(s,d.kind,d.maximum)
    assert s.settlement is None
    call=next(x for x in ENGINE.observe(s,s.betting.snapshot.table.actor).observation.legal if x.kind is ActionKind.CALL)
    final=take(s,ActionKind.CALL,call.minimum)
    assert final.settlement is not None and len(final.betting.snapshot.table.board)==5
    assert len(final.betting.snapshot.deck_order)==40
    assert len(final.commands)==({'preflop':0,'flop':2,'turn':4,'river':6}[street]+2)
    assert len(final.betting.snapshot.table.history)==len(final.commands)


@pytest.mark.parametrize('stacks',[(1,1),(1,2),(1,200),(2,1),(200,1)])
@pytest.mark.parametrize('button',[0,1])
def test_short_blinds_immediate_runout_or_real_response(stacks,button):
    s=start(stacks,button)
    independently_check(s)
    if s.settlement is None:
        view=ENGINE.observe(s,s.betting.snapshot.table.actor).observation
        assert [d.kind for d in view.legal]==[ActionKind.FOLD,ActionKind.CALL]
        s=take(s,ActionKind.CALL,view.legal[1].minimum)
    assert len(s.betting.snapshot.table.board)==5
    assert sum(e.final_stack for e in s.settlement.entries)==sum(stacks)
    assert s.settlement.refund_provenance_complete


@pytest.mark.parametrize('button',[0,1])
def test_capped_call_refund_survives_three_more_streets(button):
    s=start((50,200),button)
    view=ENGINE.observe(s,s.betting.snapshot.table.actor).observation
    raise_=next(d for d in view.legal if d.kind is ActionKind.RAISE)
    s=take(s,ActionKind.RAISE,raise_.maximum)
    call=next(d for d in ENGINE.observe(s,s.betting.snapshot.table.actor).observation.legal if d.kind is ActionKind.CALL)
    s=take(s,ActionKind.CALL,call.minimum)
    assert s.settlement is not None
    assert sum(r.amount for r in s.refunds)==(150 if button==1 else 0)
    assert not s.settlement.plan.refunds
    assert sum(e.final_stack for e in s.settlement.entries)==250
    for e in s.settlement.entries:
        assert e.participant.covered_gross_wagers==e.participant.committed+e.participant.recorded_returns


@pytest.mark.parametrize('street',['preflop','flop','turn','river'])
def test_branch_bindings_and_independent_replay(street):
    parent=passive(start(),street)
    a=ENGINE.fork(parent,BranchId('left')).state
    b=ENGINE.fork(parent,BranchId('right')).state
    assert a and b and a.revision==b.revision and binding(a)!=binding(b)
    req=HandRequest(binding(a),a.betting.snapshot.table.actor,Action(ActionKind.FOLD))
    assert ENGINE.act(b,req).error is HandError.WRONG_BRANCH
    final=ENGINE.act(a,req).state
    assert final and final.settlement
    assert parent.settlement is None and b.settlement is None
    assert a.betting.snapshot.private is parent.betting.snapshot.private
    assert b.betting.snapshot.deck_order is parent.betting.snapshot.deck_order
    assert load_private_replay(ENGINE,dump_private_replay(ENGINE,final).text).states[-1]==final


def test_wrong_hand_stale_actor_illegal_and_atomicity():
    s=start();original=hash(s)
    actor=s.betting.snapshot.table.actor
    req=HandRequest(binding(s),actor,Action(ActionKind.FOLD))
    for bad,expected in [
        (replace(req,binding=replace(req.binding,hand=HandId('other','same'))),HandError.WRONG_HAND),
        (replace(req,binding=replace(req.binding,revision=req.binding.revision-1)),HandError.STALE),
        (replace(req,binding=replace(req.binding,path='0'*64)),HandError.WRONG_BRANCH),
        (replace(req,player=PlayerId('p1')),HandError.WRONG_ACTOR),
        (replace(req,action=Action(ActionKind.CALL,999)),HandError.ILLEGAL),
    ]:
        out=ENGINE.act(s,bad)
        assert out.state is None and out.error is expected and hash(s)==original
        assert not any(isinstance(v,BaseException) for v in asdict(out).values())
    settled=ENGINE.act(s,req).state
    assert ENGINE.act(settled,req).error is HandError.SETTLED
    assert ENGINE.fork(settled,BranchId('again')).error is HandError.SETTLED


class Exploding:
    def evaluate(self,cards):
        try: raise RuntimeError('SECRET_DECK_AND_EVALUATOR')
        except RuntimeError: raise ValueError('PRIVILEGED_CONTEXT')


def test_evaluator_failure_returns_safe_values_no_context_and_no_partial_progress():
    fail=HandEngine(Exploding(),IDENTITY)
    s=passive(start(),until='river')
    s=take(s,ActionKind.CHECK)
    original=hash(s)
    actor=s.betting.snapshot.table.actor
    outcome=fail.act(s,HandRequest(binding(s),actor,Action(ActionKind.CHECK)))
    assert outcome.error is HandError.EVALUATION and outcome.state is None
    assert hash(s)==original and not s.settlement
    assert set(asdict(outcome))=={'state','error'}
    assert not hasattr(outcome,'__context__') and 'SECRET' not in repr(outcome) and 'PRIVILEGED' not in repr(outcome)
    assert fail.start(HandId('x','y'),config((1,1)),Deck(seed=1).remaining,META).error is HandError.EVALUATION


def test_seeded_and_injected_rng_no_global_mutation():
    before=random.getstate()
    meta=replace(META,seed=1234)
    a=ENGINE.seeded(HandId('rng','one'),config(),meta).state
    b=ENGINE.seeded(HandId('rng','one'),config(),meta).state
    assert a==b and a.initial_deck==Deck(seed=1234).remaining
    c=ENGINE.seeded(HandId('rng','two'),config(),META,Random(17)).state
    d=ENGINE.seeded(HandId('rng','two'),config(),META,Random(17)).state
    assert c==d and c.initial_deck==Deck(seed=17).remaining
    assert random.getstate()==before
    assert ENGINE.seeded(HandId('x','y'),config(),META).error is HandError.INVALID_INPUT
    assert ENGINE.seeded(HandId('x','y'),config(),meta,Random(2)).error is HandError.INVALID_INPUT


@pytest.mark.parametrize('deck',[(), tuple(standard_cards()[:-1]),(Card(0),)*52,list(standard_cards())])
def test_invalid_decks_reject_atomically(deck):
    assert ENGINE.start(HandId('x','y'),config(),deck,META).error is HandError.INVALID_INPUT


def test_explicit_identity_distinguishes_independent_hands_and_rejects_multiway():
    s=start()
    other=ENGINE.start(HandId('fixtures','hand_2'),s.config,s.initial_deck,META).state
    assert other.hand!=s.hand and binding(other)!=binding(s)
    multi=GameConfig(tuple(SeatConfig(SeatId(i),PlayerId(f'p{i}'),20) for i in range(3)),SeatId(0))
    assert ENGINE.start(HandId('x','y'),multi,s.initial_deck,META).error is HandError.UNSUPPORTED_CONFIG


@pytest.mark.parametrize('board,holes,expected',[
 ('AsKsQsJsTs',('2c3d','4c5d'),(200,200)),
 ('AcAd7h9sTc',('KsQd','KhQs'),(200,200)),
 ('AcAd7h9sTc',('KsQd','KhJd'),(202,198)),
 ('2c3d4h5s9c',('AsKd','6h7h'),(198,202)),
])
def test_actual_evaluator_ties_kickers_and_wheel(board,holes,expected):
    final=passive(start(deck=explicit_deck(0,board,holes)))
    assert tuple(e.final_stack for e in final.settlement.entries)==expected


def test_hidden_equivalence_public_serialization_and_debug_redaction():
    original=start()
    deck=list(original.initial_deck)
    # Keep p0 own offsets1,3; alter opponent cards and future undealt order only.
    deck[0],deck[8]=deck[8],deck[0]
    other=start(deck=tuple(deck))
    observer=PlayerId('p0')
    assert ENGINE.observe(original,observer)==ENGINE.observe(other,observer)
    assert binding(original)==binding(other)
    assert dump_observation(ENGINE,original,observer)==dump_observation(ENGINE,other,observer)
    def check(value):
        if isinstance(value,dict):
            for k,v in value.items():
                assert k not in ('initial_deck','deck_order','burned','metadata','evaluations','ranks','seed','source_revision','runtime')
                check(v)
        elif isinstance(value,(tuple,list)):
            for x in value: check(x)
    check(asdict(ENGINE.observe(original,observer).observation))
    final=take(original,ActionKind.FOLD)
    other_final=take(other,ActionKind.FOLD)
    assert ENGINE.observe(final,observer)==ENGINE.observe(other_final,observer)
    assert not ENGINE.observe(final,observer).observation.player.public.revealed_hands
    assert 'Card(' not in repr(final)
    assert 'SECRET' not in repr(ENGINE.observe(None,observer))
    assert ENGINE.observe(original,PlayerId('unknown')).error is HandError.INVALID_INPUT
    with pytest.raises(FrozenInstanceError): original.commands=()


def test_partial_replay_explicit_and_compatible_evaluator_required():
    s=start()
    text=dump_private_replay(ENGINE,s).text
    assert load_private_replay(ENGINE,text).error is HandError.INCOMPLETE_REPLAY
    assert load_private_replay(ENGINE,text,require_complete=False).states==(s,)
    incompatible=HandEngine(PokerKitEvaluator(),replace(IDENTITY,version='other'))
    assert load_private_replay(incompatible,text,require_complete=False).error is HandError.UNSUPPORTED_EVALUATOR


@pytest.mark.parametrize('field',['deck','commands','events','evaluations','config','complete'])
def test_replay_tampering_rejected(field):
    final=passive(start())
    r=record(final)
    if field=='deck': bad=replace(r,deck=(r.deck[1],r.deck[0])+r.deck[2:])
    elif field=='commands':
        c=r.commands[0];bad=replace(r,commands=(replace(c,action=Action(ActionKind.RAISE,4)),)+r.commands[1:])
    elif field=='events':
        index=next(i for i,e in enumerate(r.events) if isinstance(e.data,Burned))
        e=r.events[index];bad=replace(r,events=r.events[:index]+(replace(e,data=replace(e.data,card=Card((e.data.card.code+1)%52))),)+r.events[index+1:])
    elif field=='evaluations':
        e=r.evaluations[0];bad=replace(r,evaluations=(replace(e,result=replace(e.result,value=HandValue(HandCategory.STRAIGHT,(14,)))),)+r.evaluations[1:])
    else:
        with pytest.raises(ValueError):
            replace(r,**({'config':replace(r.config,small_blind=2)} if field=='config' else {'complete':False}))
        return
    assert replay(ENGINE,bad).error is HandError.REPLAY_MISMATCH


@pytest.mark.parametrize('text',[
 '', '{}','[]','null','{"schema":1,"schema":1,"rules":"nlhe-cash-v1","record":null}',
 '{"schema":1,"rules":"nlhe-cash-v1","record":NaN}',
 '{"schema":1,"rules":"nlhe-cash-v1","record":1.5}',
 '{"schema":1,"rules":"nlhe-cash-v1","record":999999999999999999999999}',
 '['*2000+']'*2000,
])
def test_malformed_json_rejected_safely(text):
    assert load_private_replay(ENGINE,text).error is not None


@pytest.mark.parametrize('schema,rules',[(2,'nlhe-cash-v1'),(True,'nlhe-cash-v1'),(1,'other-rules')])
def test_unsupported_replay_schema_rules(schema,rules):
    text=json.dumps({'schema':schema,'rules':rules,'record':None})
    assert load_private_replay(ENGINE,text).error is HandError.UNSUPPORTED_REPLAY


def test_replay_resource_limits_and_no_executable_types():
    assert load_private_replay(ENGINE,' '* (4*1024*1024+1)).error is HandError.BUDGET
    text=json.dumps({'schema':1,'rules':'nlhe-cash-v1','record':{'type':'os.system','fields':{}}})
    assert load_private_replay(ENGINE,text).error is HandError.UNSUPPORTED_REPLAY
    s=start()
    with pytest.raises(ValueError): replace(s,commands=(BranchRequest(binding(s),BranchId('a')),)*(MAX_COMMANDS+1))
    with pytest.raises(ValueError): replace(s,events=(HandEvent(1,s.events[0].data),)*(MAX_EVENTS+1))


def test_settlement_and_balance_tampering_and_order_rejected():
    final=passive(start())
    r=record(final)
    last=r.events[-1]
    entries=last.data.ledger.entries
    # Constructing inconsistent public balances is itself rejected by the ledger contract.
    with pytest.raises(ValueError): replace(last.data.ledger,entries=(replace(entries[0],award=999),)+entries[1:])
    with pytest.raises(ValueError): replace(r,events=(r.events[1],r.events[0])+r.events[2:])
    with pytest.raises(ValueError): replace(r,events=r.events[:-1])
    invalid=replace(final,events=final.events[:-1]+(replace(last,data=Closed(final.betting.round)),))
    assert ENGINE.audit(invalid) is HandError.INVALID_STATE
    assert dump_private_replay(ENGINE,invalid).error is HandError.INVALID_STATE


def test_counting_evaluator_audits_do_not_reinvoke_port():
    class Counted:
        def __init__(self): self.count=0
        def evaluate(self,cards):
            self.count+=1
            return PokerKitEvaluator().evaluate(cards)
    port=Counted();e=HandEngine(port,IDENTITY)
    s=passive(start(engine=e),engine=e)
    assert port.count==2
    assert e.audit(s) is None
    e.observe(s,PlayerId('p0'));dump_private_replay(e,s)
    assert port.count==2
    assert replay(e,record(s)).states[-1]==s
    assert port.count==4


def test_equal_revision_action_siblings_are_bound_without_fork_labels():
    root=start()
    a=take(root,ActionKind.RAISE,4);b=take(root,ActionKind.RAISE,6)
    assert a.revision==b.revision and binding(a)!=binding(b)
    request=HandRequest(binding(a),a.betting.snapshot.table.actor,Action(ActionKind.FOLD))
    assert ENGINE.act(b,request).error is HandError.WRONG_BRANCH
    assert root.betting.snapshot.table.players[0].total_contribution==1


def test_observer_independent_public_view_omits_all_unrevealed_holes():
    from poker_pro_ai.core.hand_replay import dump_public
    a=start();deck=list(a.initial_deck)
    for x,y in ((0,10),(1,11),(2,12),(3,13)):deck[x],deck[y]=deck[y],deck[x]
    b=start(deck=tuple(deck))
    assert ENGINE.public(a)==ENGINE.public(b)
    assert dump_public(ENGINE,a)==dump_public(ENGINE,b)
    view=ENGINE.public(a).view
    assert not hasattr(view,'own') and not view.game.revealed_hands
    assert not hasattr(view,'metadata')
    assert 'HoleDealt' not in dump_public(ENGINE,a).text
    assert 'Burned' not in dump_public(ENGINE,a).text
    with pytest.raises(ValueError): PublicHandEvent(1,HoleDealt(PlayerId('p0'),Card(0)))


@pytest.mark.parametrize('button',[0,1])
def test_bounded_pokerkit_differential_intended_agreement(button):
    from scripts.simulator_feasibility import checkdown, fixtures
    upstream=checkdown()
    pp=passive(start(button=button,deck=explicit_deck(button)))
    assert [e.final_stack for e in pp.settlement.entries]==upstream.stacks==[200,200]
    folded=take(start(button=button),ActionKind.FOLD)
    mapped=[folded.settlement.entries[1-button].final_stack,folded.settlement.entries[button].final_stack]
    assert mapped==fixtures()['fold_uncalled_return_stacks']


@pytest.mark.parametrize('cls,args',[
 (HandId,('bad namespace','x')),(BranchId,('',)),
 (EvaluatorIdentity,('', 'v')),(EvaluatorIdentity,('x','v',(('k','a'),('k','b')))),
 (ReplayMetadata,(IDENTITY,'','runtime')),
])
def test_identity_and_metadata_contracts(cls,args):
    with pytest.raises(ValueError): cls(*args)


def test_full_hand_metadata_and_event_provenance_tampering():
    s=start()
    assert ENGINE.audit(replace(s,refunds=())) is None # no refunds yet
    with pytest.raises(ValueError): replace(s,schema_version=True)
    with pytest.raises(ValueError): replace(s,commands=[])
    with pytest.raises(ValueError): replace(s,events=s.events[1:])
    e=s.events[3]
    altered=replace(e,data=replace(e.data,card=Card((e.data.card.code+1)%52)))
    bad=replace(s,events=s.events[:3]+(altered,)+s.events[4:])
    assert ENGINE.audit(bad) is HandError.INVALID_STATE
    assert ENGINE.act(bad,HandRequest(binding(bad),PlayerId('p0'),Action(ActionKind.FOLD))).error is HandError.INVALID_STATE


@pytest.mark.parametrize('mutation',['missing','extra','type','enum_bool','unknown_enum','long_string'])
def test_typed_json_fields_strictly_validated(mutation):
    final=passive(start())
    root=json.loads(dump_private_replay(ENGINE,final).text)
    fields=root['record']['fields']
    if mutation=='missing':del fields['metadata']
    elif mutation=='extra':fields['unexpected']=1
    elif mutation=='type':fields['deck'][0]['fields']['code']=True
    elif mutation=='long_string':fields['metadata']['fields']['runtime']='x'*257
    else:
        evaluator=fields['evaluations'][0]['fields']['result']['fields']['value']['fields']['category']
        if mutation=='enum_bool': evaluator['value']=True
        else:evaluator['enum']='UnknownEvaluatorEnum'
    assert load_private_replay(ENGINE,json.dumps(root)).error is not None


def test_small_full_hand_harness_and_random_paths():
    from scripts.validate_full_hand import bounded,randomized
    result=bounded(2,(17,))
    assert result['configuration_count']==8
    assert result['complete_hands']==result['complete_replay_comparisons']
    samples=randomized((0,1),2)
    assert samples['complete_hands']==4
    assert samples['terminal_reasons']['showdown']>=2


@pytest.mark.parametrize('stacks',[(MAX_CHIPS-1,1),(MAX_CHIPS//2,MAX_CHIPS-MAX_CHIPS//2)])
def test_full_hand_max_supply_and_replay_integer_bounds(stacks):
    s=start(stacks)
    if s.settlement is None:s=take(s,ActionKind.FOLD)
    assert sum(e.final_stack for e in s.settlement.entries)==MAX_CHIPS
    assert load_private_replay(ENGINE,dump_private_replay(ENGINE,s).text).states[-1]==s


def test_public_settled_exposure_only_winners_and_own_hand():
    s=passive(start(deck=explicit_deck(0,'AcAd7h9sTc',('KsQd','KhJd'))))
    view=ENGINE.public(s).view
    assert tuple(h.player for h in view.game.revealed_hands)==(PlayerId('p0'),)
    assert tuple(h.player for h in view.settlement.exposed)==(PlayerId('p0'),)
    own=ENGINE.observe(s,PlayerId('p1')).observation
    assert own.player.own.player==PlayerId('p1')
    assert tuple(h.player for h in own.player.public.revealed_hands)==(PlayerId('p0'),)
    assert view.refund_provenance_complete


def test_independent_initial_short_blind_refund_provenance():
    s=start((200,1),button=1)
    assert s.settlement is not None and len(s.commands)==0
    assert len(s.refunds)==1 and s.refunds[0].amount==1
    assert s.refunds[0].revision==0
    assert s.settlement.entries[0].participant.recorded_returns==1
    assert not s.settlement.plan.refunds
    independently_check(s)


def test_replay_mismatched_final_public_evidence_is_not_trusted_instruction():
    s=take(start(),ActionKind.FOLD)
    r=record(s)
    # A valid alternate ledger cannot override the recomputed actual fold winner.
    other=take(start(button=1),ActionKind.FOLD)
    alternate=replace(r,events=r.events[:-1]+(replace(r.events[-1],data=other.events[-1].data),))
    assert replay(ENGINE,alternate).error is HandError.REPLAY_MISMATCH


@pytest.mark.parametrize('limit', ['MAX_JSON_NODES','MAX_JSON_DEPTH','MAX_JSON_STRING'])
def test_replay_encoder_and_parser_share_resource_limits(monkeypatch,limit):
    import poker_pro_ai.core.hand_replay as codec
    s=take(start(),ActionKind.FOLD)
    text=dump_private_replay(ENGINE,s).text
    monkeypatch.setattr(codec,limit,1)
    assert dump_private_replay(ENGINE,s).error is HandError.BUDGET
    assert load_private_replay(ENGINE,text).error is HandError.BUDGET


@pytest.mark.parametrize('payload',[
 '{"schema":1,"rules":"nlhe-cash-v1","record":999999999999999999999999}',
 '{"schema":1,"rules":"nlhe-cash-v1","record":'+'['*100+']'*100+'}',
],ids=['large-integer','deep-record'])
def test_parsing_resource_failure_is_safe_budget_error(payload):
    assert load_private_replay(ENGINE,payload).error is HandError.BUDGET


def test_duplicate_keys_remain_malformed_not_supported_evidence():
    assert load_private_replay(ENGINE,'{"schema":1,"schema":1,"rules":"nlhe-cash-v1","record":null}').error is HandError.MALFORMED_REPLAY


@pytest.mark.parametrize('name',['fold','checkdown'])
def test_preserved_python312_replay_fixtures_on_supported_runtime(name):
    from pathlib import Path
    from scripts.hand_workloads import ENGINE as fixture_engine
    text=(Path(__file__).parent/'fixtures'/f'full_hand_v1_{name}.json').read_text()
    outcome=load_private_replay(fixture_engine,text)
    assert outcome.error is None and outcome.states[-1].settlement is not None
    assert dump_private_replay(fixture_engine,outcome.states[-1]).text==text.strip()
    assert outcome.states[-1].metadata.runtime=='CPython 3.12.16'
    assert sum(e.final_stack for e in outcome.states[-1].settlement.entries)==400
