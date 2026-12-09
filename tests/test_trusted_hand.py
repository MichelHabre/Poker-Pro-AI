"""Capability boundaries and exact reference equivalence, plus independent oracles."""
from dataclasses import replace
import json
from pathlib import Path
import pickle
import random

import pytest

from poker_pro_ai.adapters.pokerkit_evaluator import PokerKitEvaluator
from poker_pro_ai.core.deck import Deck
from poker_pro_ai.core.game_actions import Action, ActionKind
from poker_pro_ai.core.hand_engine import binding
from poker_pro_ai.core.hand_replay import dump_private_replay, load_private_replay, record
from poker_pro_ai.core.hand_types import BranchId, HandError, HandId, HandRequest
from poker_pro_ai.core.information_set import decision_information
from poker_pro_ai.core.trusted_hand import TrustedHand, TrustedHandEngine
from scripts.hand_workloads import IDENTITY, configuration, metadata, verify
from scripts.readiness_workloads import Execution, snapshot


def pair(stacks=(200,200),button=0,seed=17):
    a,b=Execution('audited'),Execution('trusted')
    config=configuration(stacks,button);cards=Deck(seed=seed).remaining
    x=a.start(config=config,cards=cards);y=b.start(config=config,cards=cards)
    return a,b,x,y


def equivalent(a,b,x,y):
    sx,sy=snapshot(x),snapshot(y)
    assert sx==sy
    assert binding(sx)==binding(sy)
    assert record(sx)==record(sy)
    assert a.public(x)==b.public(y)
    for p in sx.config.seats:
        assert a.observe(x,p.player)==b.observe(y,p.player)
    verify(sy)  # primitive independent cards/cashflow/ranks/per-chip payout, not just shared logic


@pytest.mark.parametrize('stacks',[(1,1),(1,2),(2,1),(2,2),(3,5),(5,3),(200,200),(7,200)])
@pytest.mark.parametrize('button',[0,1])
@pytest.mark.parametrize('schedule',['passive','maximum','fold'])
def test_exact_complete_equivalence(stacks,button,schedule):
    a,b,x,y=pair(stacks,button)
    while True:
        equivalent(a,b,x,y)
        if snapshot(x).settlement is not None:break
        actor=snapshot(x).betting.snapshot.table.actor
        legal=a.observe(x,actor).legal
        if schedule=='passive':d=next(t for t in legal if t.kind in (ActionKind.CALL,ActionKind.CHECK))
        elif schedule=='fold':d=legal[0]
        else:d=legal[-1]
        amount=d.maximum if schedule=='maximum' else d.minimum
        x=a.take(x,d.kind,amount);y=b.take(y,d.kind,amount)
    text=dump_private_replay(a.reference,snapshot(x)).text
    assert text is not None
    parsed=b.trusted.load_replay(text)
    assert parsed.error is None and parsed.state.snapshot==snapshot(x)


@pytest.mark.parametrize('length',[0,2,10,30,60,90])
def test_long_branch_siblings(length):
    a,b=Execution('audited'),Execution('trusted')
    x,y=a.long(length),b.long(length)
    equivalent(a,b,x,y)
    left=a.fork(x,'left');fastleft=b.fork(y,'left')
    right=a.fork(x,'right');fastright=b.fork(y,'right')
    equivalent(a,b,left,fastleft);equivalent(a,b,right,fastright)
    p=snapshot(left).betting.snapshot.table.actor
    request=HandRequest(binding(snapshot(left)),p,Action(ActionKind.FOLD))
    assert a.request(right,request)[1] is b.request(fastright,request)[1] is HandError.WRONG_BRANCH
    assert snapshot(x)==snapshot(y)


@pytest.mark.parametrize('change',['wrong_hand','stale','wrong_branch','wrong_actor','amount'])
def test_rejected_equivalence_and_source(change):
    a,b,x,y=pair()
    s=snapshot(x);p=s.betting.snapshot.table.actor
    r=HandRequest(binding(s),p,Action(ActionKind.CALL,1))
    if change=='wrong_hand':r=replace(r,binding=replace(r.binding,hand=HandId('other','hand')))
    elif change=='stale':r=replace(r,binding=replace(r.binding,revision=r.binding.revision-1))
    elif change=='wrong_branch':r=replace(r,binding=replace(r.binding,path='0'*64))
    elif change=='wrong_actor':r=replace(r,player=next(t.player for t in s.config.seats if t.player!=p))
    else:r=replace(r,action=Action(ActionKind.CALL,2))
    assert a.request(x,r)[1] is b.request(y,r)[1]
    assert snapshot(x)==snapshot(y)==s


def test_capability_cannot_be_constructed_replaced_imported_or_transferred():
    _,b,_,y=pair()
    assert isinstance(y,TrustedHand)
    with pytest.raises(TypeError):TrustedHand()
    with pytest.raises(TypeError):replace(y)
    with pytest.raises(AttributeError):y._snapshot=snapshot(y)
    with pytest.raises(TypeError):pickle.dumps(y)
    foreign=TrustedHandEngine(PokerKitEvaluator(),IDENTITY)
    r=HandRequest(binding(snapshot(y)),snapshot(y).betting.snapshot.table.actor,Action(ActionKind.CALL,1))
    for value in [snapshot(y),replace(snapshot(y)),record(snapshot(y)),None,object(),object.__new__(TrustedHand)]:
        assert b.trusted.act(value,r).error is HandError.INVALID_STATE
    assert foreign.act(y,r).error is HandError.INVALID_STATE
    assert foreign.observe(y,r.player).error is HandError.INVALID_STATE
    assert foreign.fork(y,BranchId('x')).error is HandError.INVALID_STATE
    assert replace(b.trusted).act(y,r).error is HandError.INVALID_STATE
    assert repr(y)=='TrustedHand(<privileged engine-owned state>)'


@pytest.mark.parametrize('filename',['full_hand_v1_fold.json','full_hand_v1_checkdown.json'])
def test_durable_fixtures_unchanged_actual_replay(filename):
    e=TrustedHandEngine(PokerKitEvaluator(),IDENTITY)
    text=(Path(__file__).parent/'fixtures'/filename).read_text()
    result=e.load_replay(text)
    reference=load_private_replay(Execution('audited').reference,text)
    assert result.error is reference.error is None
    assert result.state.snapshot==reference.states[-1]
    assert dump_private_replay(Execution('audited').reference,result.state.snapshot).text==text.strip()


def test_partial_actual_replay_and_tampering():
    a,b,x,y=pair()
    text=dump_private_replay(a.reference,snapshot(x)).text
    assert b.trusted.load_replay(text).error is HandError.INCOMPLETE_REPLAY
    assert b.trusted.load_replay(text,require_complete=False).state.snapshot==snapshot(y)
    document=json.loads(text)
    document['record']['fields']['deck'][0],document['record']['fields']['deck'][1]=document['record']['fields']['deck'][1],document['record']['fields']['deck'][0]
    assert b.trusted.load_replay(json.dumps(document),require_complete=False).error is HandError.REPLAY_MISMATCH


@pytest.mark.parametrize('text',['x','{}','{"schema":2,"rules":"nlhe-cash-v1","record":null}', 'x'*(4*1024*1024+1)])
def test_codec_errors_match_reference(text):
    a,b,_,_=pair()
    assert b.trusted.load_replay(text).error is load_private_replay(a.reference,text).error


def test_atomic_evaluator_failure_no_privileged_exception():
    class Broken:
        def evaluate(self,cards):raise RuntimeError('hidden payload')
    e=TrustedHandEngine(Broken(),IDENTITY)
    initial=e.start(HandId('fail','hand'),configuration((200,200),0),Deck(seed=17).remaining,metadata('failure')).state
    p=initial.snapshot.betting.snapshot.table.actor
    raised=e.act(initial,HandRequest(binding(initial.snapshot),p,Action(ActionKind.RAISE,200))).state
    p=raised.snapshot.betting.snapshot.table.actor
    result=e.act(raised,HandRequest(binding(raised.snapshot),p,Action(ActionKind.CALL,198)))
    assert result.error is HandError.EVALUATION and result.state is None
    assert raised.snapshot.settlement is None and len(raised.snapshot.commands)==1
    assert 'hidden' not in repr(result)


def test_private_seed_determinism_and_ambient_rng():
    before=random.getstate()
    e=TrustedHandEngine(PokerKitEvaluator(),IDENTITY)
    m=replace(metadata('seeded'),seed=123)
    x=e.seeded(HandId('seed','x'),configuration((200,200),0),m).state
    y=e.seeded(HandId('seed','x'),configuration((200,200),0),m).state
    assert x.snapshot==y.snapshot and random.getstate()==before


def info(execution,node):
    return decision_information(execution.observe(node,snapshot(node).betting.snapshot.table.actor))


def test_information_identity_forks_metadata_and_hidden_cards_do_not_partition():
    b=Execution('trusted');x=b.start()
    s=snapshot(x);deck=list(s.initial_deck)
    # Actor button0 owns cards at indices1,3; swap opponent-only/undealt cards.
    deck[0],deck[10]=deck[10],deck[0]
    b.source='different-source'
    y=b.start('independent',cards=tuple(deck))
    z=b.fork(x,'operational-traversal')
    assert info(b,x)==info(b,y)==info(b,z)
    assert hash(info(b,x))==hash(info(b,y))
    assert binding(snapshot(x))!=binding(snapshot(y))!=binding(snapshot(z))


@pytest.mark.parametrize('change',['cards','button','stack','blind','action'])
def test_information_legitimate_differences(change):
    b=Execution('trusted');x=b.start()
    if change=='cards':
        cards=list(snapshot(x).initial_deck);cards[1],cards[11]=cards[11],cards[1]
        y=b.start('different',cards=tuple(cards))
    elif change=='button':y=b.start('different',config=configuration((200,200),1))
    elif change=='stack':y=b.start('different',config=configuration((201,200),0))
    elif change=='blind':y=b.start('different',config=replace(configuration((200,200),0),big_blind=3))
    else:y=b.take(x,ActionKind.CALL,1)
    assert info(b,x)!=info(b,y)


def test_information_remembers_different_sequences_with_same_current_finances():
    b=Execution('trusted');x=b.start();y=b.start('independent')
    # Equal preflop final contributions via raise-to6/call vs raise-to4/reraise6/call.
    x=b.take(b.take(x,ActionKind.RAISE,6),ActionKind.CALL,4)
    y=b.take(b.take(b.take(y,ActionKind.RAISE,4),ActionKind.RAISE,6),ActionKind.CALL,2)
    ix,iy=info(b,x),info(b,y)
    assert ix.seats==iy.seats and ix.board==iy.board and ix.round==iy.round
    assert ix!=iy and len(ix.actions)!=len(iy.actions)


def test_information_rejects_nonactor_and_terminal():
    b=Execution('trusted');x=b.start()
    p=next(t.player for t in snapshot(x).config.seats if t.player!=snapshot(x).betting.snapshot.table.actor)
    with pytest.raises(ValueError):decision_information(b.observe(x,p))
    x=b.take(x,ActionKind.FOLD)
    with pytest.raises(ValueError):decision_information(b.observe(x,p))


def test_modified_snapshot_never_inherits_parent_capability():
    _,b,_,y=pair()
    state=snapshot(y)
    changed=replace(state,hand=HandId('constructed','different'))
    assert b.reference.audit(changed) is HandError.INVALID_STATE
    r=HandRequest(binding(changed),changed.betting.snapshot.table.actor,Action(ActionKind.CALL,1))
    assert b.trusted.act(changed,r).error is HandError.INVALID_STATE
    assert b.trusted.observe(changed,r.player).error is HandError.INVALID_STATE
    assert b.trusted.public(changed).error is HandError.INVALID_STATE
    assert snapshot(y)==state


def test_hidden_card_replacement_preserves_exact_selected_views():
    b=Execution('trusted');x=b.start()
    deck=list(snapshot(x).initial_deck);deck[0],deck[10]=deck[10],deck[0]
    y=b.start(cards=tuple(deck))
    actor=snapshot(x).betting.snapshot.table.actor
    assert snapshot(x)!=snapshot(y)
    assert b.public(x)==b.public(y)
    assert b.observe(x,actor)==b.observe(y,actor)


@pytest.mark.parametrize('field',['schema','rules','type','enum','duplicate','float','integer','depth','nodes'])
def test_import_error_classification_unchanged(field):
    a,b,x,_=pair()
    text=dump_private_replay(a.reference,snapshot(x)).text
    d=json.loads(text)
    if field=='schema':d['schema']=True
    elif field=='rules':d['rules']='unsupported'
    elif field=='type':d['record']['type']='NotAllowed'
    elif field=='enum':d['record']['fields']['complete']={'enum':'Unknown','value':'x'}
    elif field=='duplicate':text='{"schema":1,"schema":1,"rules":"nlhe-cash-v1","record":null}'
    elif field=='float':text='{"schema":1,"rules":"nlhe-cash-v1","record":1.5}'
    elif field=='integer':text='{"schema":1,"rules":"nlhe-cash-v1","record":123456789012345678901}'
    elif field=='depth':text='{"schema":1,"rules":"nlhe-cash-v1","record":'+'['*60+'0'+']'*60+'}'
    else:text='{"schema":1,"rules":"nlhe-cash-v1","record":['+','.join(['0']*100001)+']}'
    if field in ('schema','rules','type','enum'):text=json.dumps(d)
    assert b.trusted.load_replay(text,require_complete=False).error is load_private_replay(a.reference,text,require_complete=False).error


def test_bounded_independent_harness_ci_subset():
    from scripts.validate_readiness import bounded,randomized
    tree=bounded(60);sample=randomized(4)
    assert tree['processed_nodes']==60 and tree['node_cap_reached']
    assert sample['completed_hands']==4


def test_worker_failure_isolation_and_deterministic_evidence(monkeypatch):
    from scripts import resource_readiness
    # Real peak RSS is a conservative local guard; ps is sandbox-restricted here.
    # Dedicated resource experiments measure actual current RSS without this substitution.
    monkeypatch.setattr(resource_readiness,'rss',resource_readiness.peak_rss)
    from scripts.resource_readiness import worker
    a=worker((tuple(range(8)),True));b=worker((tuple(reversed(range(8))),True))
    assert sorted(a['results'])==sorted(b['results'])
    assert sum(r[2] is not None for r in a['results'])==1


def test_resource_aggregation_counts_helpers_and_arbitrary_descendant_depth():
    from scripts.resource_readiness import process_family_rss
    listing='1 0 100\n2 1 20\n3 2 30\n4 3 40\n5 4 50\n6 5 60\n99 0 999\n'
    assert process_family_rss(listing,1)==300*1024
    assert process_family_rss(listing,2)==200*1024


def test_experiment_budget_guards_are_failures_not_terminal_results(monkeypatch):
    from scripts import resource_readiness as r
    monkeypatch.setattr(r,'rss',lambda:r.LOCAL_RSS_CEILING+1)
    with pytest.raises(MemoryError):r.guard(r.perf_counter())
    monkeypatch.setattr(r,'rss',lambda:0)
    with pytest.raises(RuntimeError):r.guard(r.perf_counter()-1000)


@pytest.mark.parametrize('workers',[2,4])
def test_threaded_independence_small_ci_sample(workers,monkeypatch):
    from concurrent.futures import ThreadPoolExecutor
    from scripts import resource_readiness as r
    monkeypatch.setattr(r,'rss',r.peak_rss)
    expected=r.worker((tuple(range(8)),True))['results']
    with ThreadPoolExecutor(max_workers=workers) as pool:
        rows=list(pool.map(r.worker,[(tuple(range(i,8,workers)),True) for i in range(workers)]))
    actual=sorted(row for output in rows for row in output['results'])
    assert actual==expected


@pytest.mark.parametrize('street',['preflop','flop','turn','river'])
@pytest.mark.parametrize('button',[0,1])
def test_actual_allin_runout_equivalence_at_each_street(street,button):
    a,b,x,y=pair(button=button)
    while snapshot(x).betting.round.value!=street:
        actor=snapshot(x).betting.snapshot.table.actor
        d=next(t for t in a.observe(x,actor).legal if t.kind in (ActionKind.CHECK,ActionKind.CALL))
        x=a.take(x,d.kind,d.minimum);y=b.take(y,d.kind,d.minimum)
        equivalent(a,b,x,y)
    actor=snapshot(x).betting.snapshot.table.actor
    d=next(t for t in a.observe(x,actor).legal if t.kind in (ActionKind.BET,ActionKind.RAISE))
    x=a.take(x,d.kind,d.maximum);y=b.take(y,d.kind,d.maximum)
    x=a.passive(x);y=b.passive(y)
    equivalent(a,b,x,y)
    assert snapshot(y).settlement is not None and len(snapshot(y).betting.snapshot.table.board)==5
