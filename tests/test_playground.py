"""Selected browser boundary, independent engine integration and safe protocol errors."""
from dataclasses import replace
import json
import random

import pytest

from poker_pro_ai.api.playground import Playground
from poker_pro_ai.adapters.scripted_player import scripted_action
from poker_pro_ai.core.deck import Deck
from poker_pro_ai.core.game_actions import ActionKind
from poker_pro_ai.core.game_config import PlayerId
from poker_pro_ai.core.hand_engine import binding
from poker_pro_ai.core.hand_types import HandRequest
from tests.test_simulation_pipeline import explicit_deck


def call(p, op, payload=None):
    return p.request({'v':1,'session':p.session,'id':p.last_id+1,'op':op,'payload':payload or {}})


def new(**options):
    p=Playground('test')
    result=call(p,'new',options)
    assert result['ok'],result
    return p,result['data']


def complete(p, view):
    for _ in range(64):
        if view['final']:return view
        if view['actor']=='p0' and view['mode']=='play':
            d=next(d for d in view['legal'] if d['kind'] in ('call','check'))
            r=call(p,'action',dict(binding=view['binding'],kind=d['kind'],amount=d['minimum']))
        else:r=call(p,'step')
        assert r['ok'] and 'rejected' not in r['data'],r
        view=r['data']
    raise AssertionError('Hand did not complete within demo cap')


@pytest.mark.parametrize('button',[0,1])
@pytest.mark.parametrize('stacks',[[200,200],[1,1],[1,2],[2,1],[7,200],[200,7]])
@pytest.mark.parametrize('demo',['check-call','all-in','seeded-random','prescribed-bet'])
def test_complete_real_engine_lifecycle(button,stacks,demo):
    p,v=new(mode='spectate',button=button,stacks=stacks,demo=demo)
    v=complete(p,v)
    assert v['chip_conservation'] and v['zero_sum_profit']
    assert sum(e['final_stack'] for e in v['final']['entries'])==sum(stacks)
    assert sum(e['profit'] for e in v['final']['entries'])==0
    replay=call(p,'replay');assert replay['ok'] and replay['data']['replay']['active']
    end=call(p,'seek',{'index':replay['data']['replay']['length']-1})
    assert end['data']['final']==v['final']
    assert call(p,'step')['ok'] is False
    assert call(p,'live')['data']['final']==v['final']


@pytest.mark.parametrize('kind',['call','raise'])
def test_amount_semantics_and_duplicate_atomicity(kind):
    p,v=new()
    amount=1 if kind=='call' else 6
    request={'v':1,'session':p.session,'id':2,'op':'action','payload':dict(binding=v['binding'],kind=kind,amount=amount)}
    response=p.request(request);assert response['ok']
    state=p.handle.snapshot
    assert state.betting.snapshot.table.players[0].street_contribution==(2 if kind=='call' else 6)
    assert p.request(request)['error']=='stale' and p.handle.snapshot==state
    assert call(p,'action',dict(binding=v['binding'],kind='fold'))['data']['rejected']=='wrong-turn'
    assert p.handle.snapshot==state


@pytest.mark.parametrize('field,value',[('v',True),('session','foreign'),('id',True),('op','exec'),('payload',[]),('unknown',1)])
def test_fixed_errors_no_input_echo(field,value):
    p,v=new();state=p.handle.snapshot
    r={'v':1,'session':p.session,'id':2,'op':'view','payload':{}};r[field]=value
    result=p.request(r)
    assert not result['ok'] and p.handle.snapshot==state
    assert set(result)<= {'v','session','id','ok','error'}
    assert 'traceback' not in json.dumps(result).lower()


def test_stale_binding_invalid_actions_and_new_hand():
    p,v=new();state=p.handle.snapshot
    for data in [dict(binding={**v['binding'],'path':'0'*64},kind='call',amount=1),
                 dict(binding=v['binding'],kind='call',amount=2)]:
        r=call(p,'action',data);assert r['data']['rejected'] in ('stale','illegal-action')
        assert p.handle.snapshot==state
    v2=call(p,'new')['data']
    assert v['binding']['hand']!=v2['binding']['hand']
    assert call(p,'action',dict(binding=v['binding'],kind='fold'))['data']['rejected']=='stale'


@pytest.mark.parametrize('mode',['play','spectate'])
def test_hidden_card_changes_never_enter_selected_response(mode):
    a,v=new(mode=mode);deck=list(a.handle.snapshot.initial_deck)
    deck[0],deck[10]=deck[10],deck[0]
    b,other=new(mode=mode,research=True,deck=''.join(map(str,deck)))
    assert v==other
    assert v['players'][1]['cards']==[]
    if mode=='spectate':assert v['players'][0]['cards']==[] and v['information'] is None
    text=json.dumps(v)
    for forbidden in ('initial_deck','burned','metadata','seed','evaluations'):
        assert forbidden not in text
    assert not call(a,'inspect',{'confirmed':False})['ok']
    revealed=call(a,'inspect',{'confirmed':True})['data'];assert revealed['research']
    assert len(revealed['holes'])==2
    assert call(a,'view')['data']==v


def test_demo_inputs_are_selected_and_rng_is_private(monkeypatch):
    before=random.getstate();p,v=new(mode='spectate',demo='seeded-random')
    import poker_pro_ai.api.playground as module
    actual=module.scripted_action
    seen=[]
    def spy(view,schedule,rng):
        assert not hasattr(view,'initial_deck') and not hasattr(view,'metadata')
        assert len(view.player.own.hole_cards)==2
        seen.append(view)
        return actual(view,schedule,rng)
    monkeypatch.setattr(module,'scripted_action',spy)
    complete(p,v)
    assert seen and random.getstate()==before


@pytest.mark.parametrize('tie',[True,False])
@pytest.mark.parametrize('button',[0,1])
def test_explicit_research_deck_ties_refunds_and_replay(tie,button):
    p,v=new(mode='spectate',stacks=[7,200],button=button,demo='all-in',research=True,deck=''.join(map(str,explicit_deck(tie))))
    final=complete(p,v)
    assert final['zero_sum_profit']
    if tie:assert set(final['final']['winners'])=={'p0','p1'}
    assert sum(r['amount'] for r in final['refunds']) == (193 if button == 1 else 0)
    assert call(p,'replay')['ok']


def test_partial_replay_and_budget_rejection_are_explicit():
    p,v=new()
    assert call(p,'replay')['data']['rejected']=='incomplete-replay'
    assert call(p,'replay',{'partial':True})['data']['replay']['length']==1
    assert not call(p,'seek',{'index':-1})['ok']
    assert not call(p,'seek',{'index':1})['ok']
    assert json.loads(p.json_request('x'*16385))['error']=='budget'


def test_analysis_known_card_contract_and_supplied_scenario():
    p,v=new()
    r=call(p,'analysis')['data'];assert r['hand'] is None and r['break_even_equity']=='1/4'
    assert 'flop' in call(p,'analysis',{'method':'sampled'})['data']['limitation']
    v=complete(p,v)
    unknown=call(p,'analysis',{'method':'sampled','samples':100})
    assert unknown['ok'] and unknown['data']['method']=='monte_carlo'
    assert 'actual hidden cards never used' in unknown['data']['opponent_input']
    assert unknown['data']['uncertainty'] is not None
    assert call(p,'analysis',{'method':'sampled','samples':101})['error']=='invalid-input'
    assert call(p,'analysis',{'method':'exact'})['error']=='budget'
    assert call(p,'analysis',{'outs':'AsAs'})['error']=='invalid-input'
    assert p.handle.snapshot.settlement is not None


def test_erroring_evaluator_is_sanitized_and_action_atomic():
    p,v=new(demo='all-in')
    class Broken:
        def evaluate(self,cards):raise RuntimeError('SECRET_PRIVATE_PAYLOAD')
    # Test injection into a separate owned engine; never exposed by worker protocol.
    from poker_pro_ai.core.trusted_hand import TrustedHandEngine
    engine=TrustedHandEngine(Broken(),p.identity)
    original=p.handle.snapshot
    p.engine=engine;p.handle=engine.start(original.hand,original.config,original.initial_deck,original.metadata).state
    result=call(p,'action',dict(binding=v['binding'],kind='raise',amount=200))
    before=p.handle.snapshot
    result=call(p,'step')
    assert result['data']['rejected']=='evaluation-failed'
    assert p.handle.snapshot==before
    assert 'SECRET' not in json.dumps(result)


def test_privileged_envelopes_and_duplicate_json_are_never_selected():
    from poker_pro_ai.api.playground import selected
    from poker_pro_ai.core.hand_replay import record
    p,v=new()
    for obj in (p.handle,p.handle.snapshot,p.handle.snapshot.metadata,record(p.handle.snapshot)):
        with pytest.raises(ValueError):selected(obj)
    assert json.loads(p.json_request('{"v":1,"v":1}'))['error']=='invalid-input'


def test_demo_cap_rejects_without_fabricating_terminal():
    p,v=new(stacks=[10000,10000])
    for _ in range(64):
        s=p.handle.snapshot;actor=s.betting.snapshot.table.actor
        d=next(d for d in p.engine.observe(p.handle,actor).observation.legal if d.kind is ActionKind.RAISE)
        p.handle=p.engine.act(p.handle,HandRequest(binding(s),actor,__import__('poker_pro_ai.core.game_actions',fromlist=['Action']).Action(d.kind,d.minimum))).state
    before=p.handle.snapshot
    r=call(p,'action',dict(binding=v['binding'],kind='fold'))
    assert r['data']['rejected']=='budget' and p.handle.snapshot==before and before.settlement is None


def test_rejected_script_step_preserves_rng_and_hand(monkeypatch):
    """Even a failing script may not consume the session's deterministic RNG."""
    import poker_pro_ai.api.playground as module
    p, _ = new(mode='spectate', demo='seeded-random')
    handle, before = p.handle, p.rng.getstate()
    def broken(observation, schedule, rng):
        rng.random()
        raise ValueError('private detail')
    monkeypatch.setattr(module, 'scripted_action', broken)
    result = call(p, 'step')
    assert result['error'] == 'invalid-input'
    assert p.handle is handle and p.rng.getstate() == before
    assert 'private detail' not in json.dumps(result)
