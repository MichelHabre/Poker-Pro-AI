"""Bounded audited/trusted equivalence plus independently derived physical/financial checks."""
import argparse
from dataclasses import replace
from itertools import product
import json
from pathlib import Path
import random
from time import perf_counter

from poker_pro_ai.core.deck import Deck
from poker_pro_ai.core.game_actions import Action, ActionKind
from poker_pro_ai.core.game_config import MAX_CHIPS
from poker_pro_ai.core.hand_engine import binding
from poker_pro_ai.core.hand_replay import dump_private_replay, load_private_replay, record
from poker_pro_ai.core.hand_types import HandError, HandId, HandRequest
from scripts.benchmark_readiness import fingerprint
from scripts.hand_workloads import configuration, verify
from scripts.readiness_workloads import Execution, Node, snapshot


def equivalent(a: Execution, b: Execution, x: Node, y: Node) -> None:
    sx,sy=snapshot(x),snapshot(y)
    assert sx==sy and binding(sx)==binding(sy) and record(sx)==record(sy)
    assert a.public(x)==b.public(y)
    for p in sx.config.seats:assert a.observe(x,p.player)==b.observe(y,p.player)
    verify(sy)  # independent cards/cashflow, seven-card and per-chip references retained


def replays(a: Execution, b: Execution, x: Node) -> None:
    state=snapshot(x)
    text=dump_private_replay(a.reference,state).text
    assert text is not None
    slow=load_private_replay(a.reference,text,require_complete=state.settlement is not None)
    fast=b.trusted.load_replay(text,require_complete=state.settlement is not None)
    assert slow.error is fast.error is None and fast.state is not None
    assert slow.states[-1]==fast.state.snapshot==state
    assert dump_private_replay(a.reference,fast.state.snapshot).text==text


def rejects(a: Execution, b: Execution, x: Node, y: Node) -> int:
    s=snapshot(x);actor=s.betting.snapshot.table.actor
    assert actor is not None
    original=hash(s)
    request=HandRequest(binding(s),actor,Action(ActionKind.CALL,MAX_CHIPS))
    for r,expected in (
        (request,HandError.ILLEGAL),
        (replace(request,binding=replace(request.binding,revision=request.binding.revision-1)),HandError.STALE),
        (replace(request,binding=replace(request.binding,path='0'*64)),HandError.WRONG_BRANCH),
        (replace(request,binding=replace(request.binding,hand=HandId('wrong','hand'))),HandError.WRONG_HAND),
    ):
        slow,err=a.request(x,r);fast,other=b.request(y,r)
        assert slow is fast is None and err is other is expected
    assert hash(s)==original and snapshot(y)==s
    return 4


def bounded(node_limit: int = 10_000) -> dict[str,object]:
    if not 1<=node_limit<=10_000:raise ValueError('Node budget1..10000')
    a,b=Execution('audited'),Execution('trusted')
    nodes=edges=configs=finished_configs=rejections=replayed=0
    reasons={'last-player':0,'showdown':0};max_depth=0;frontier=0
    started=perf_counter()
    for sa,sb,button,seed in product(range(1,7),range(1,7),(0,1),range(32)):
        configs+=1;config=configuration((sa,sb),button);cards=Deck(seed=seed).remaining
        name=f'tree_{configs}'
        pending=[(a.start(name,config,cards),b.start(name,config,cards))]
        while pending and nodes<node_limit:
            assert perf_counter()-started<540,'Tree runtime budget exceeded'
            x,y=pending.pop();nodes+=1
            equivalent(a,b,x,y)
            state=snapshot(x);max_depth=max(max_depth,len(state.commands))
            if state.settlement is not None:
                reasons[state.settlement.reason.value]+=1
                replays(a,b,x);replayed+=1
                continue
            rejections+=rejects(a,b,x,y)
            actor=state.betting.snapshot.table.actor
            assert actor is not None
            for d in a.observe(x,actor).legal:
                amounts: tuple[int | None,...]=(None,) if d.minimum is None else tuple(range(d.minimum,(d.maximum or d.minimum)+1))
                for amount in amounts:
                    assert nodes+len(pending)<node_limit+64,'Frontier budget exceeded'
                    pending.append((a.take(x,d.kind,amount),b.take(y,d.kind,amount)));edges+=1
        if not pending:finished_configs+=1
        if nodes>=node_limit:
            frontier=len(pending);break
    return {'processed_nodes':nodes,'generated_edges':edges,'configuration_roots_started':configs,
      'fully_explored_configurations':finished_configs,'frontier_at_stop':frontier,
      'declared_node_limit':node_limit,'node_cap_reached':nodes==node_limit,
      'terminal_counts':reasons,'completed_replays':replayed,'injected_rejections':rejections,
      'max_actions':max_depth,'seconds':perf_counter()-started,
      'domain':'stacks1..6 x1..6, both buttons, deck seeds0..31, lexicographic prefixes until cap; all legal integer amounts per visited node; no full-game exhaustive claim'}


def randomized(hands: int = 1000) -> dict[str,object]:
    if not 1<=hands<=1000:raise ValueError('Hand budget1..1000')
    a,b=Execution('audited'),Execution('trusted')
    before=random.getstate();rng=random.Random(2026120903)
    reasons={'last-player':0,'showdown':0};streets: dict[str,int]={}
    actions=rejections=siblings=replayed=0;max_actions=0;started=perf_counter()
    for i in range(hands):
        assert perf_counter()-started<540,'Randomized runtime budget exceeded'
        stacks=(200,200) if i%5==0 else (rng.randint(1,300),rng.randint(1,300))
        button=i%2;seed=rng.randrange(2**31)
        config=configuration(stacks,button);cards=Deck(seed=seed).remaining;name=f'random_{i}'
        x,y=a.start(name,config,cards),b.start(name,config,cards)
        if snapshot(x).settlement is None:
            left=a.fork(x,'left');right=a.fork(x,'right')
            fastleft=b.fork(y,'left');fastright=b.fork(y,'right')
            equivalent(a,b,left,fastleft);equivalent(a,b,right,fastright)
            p=snapshot(left).betting.snapshot.table.actor
            assert p is not None
            r=HandRequest(binding(snapshot(left)),p,Action(ActionKind.FOLD))
            assert a.request(right,r)[1] is b.request(fastright,r)[1] is HandError.WRONG_BRANCH
            siblings+=1
            if i%20==0:replays(a,b,left);replayed+=1
        while True:
            equivalent(a,b,x,y);s=snapshot(x)
            if s.settlement is not None:
                reasons[s.settlement.reason.value]+=1
                replays(a,b,x);replayed+=1
                max_actions=max(max_actions,len(s.commands));break
            assert len(s.commands)<64,'Action budget exceeded'
            rejections+=rejects(a,b,x,y)
            round_=s.betting.round.value;streets[round_]=streets.get(round_,0)+1
            actor=s.betting.snapshot.table.actor
            assert actor is not None
            legal=a.observe(x,actor).legal
            schedule=i%8
            target=('preflop','flop','turn','river')[max(0,schedule-2)%4]
            if schedule in (0,2,3,4,5):
                d=legal[0] if schedule!=0 and round_==target else next(t for t in legal if t.kind in (ActionKind.CHECK,ActionKind.CALL))
                amount=d.minimum
            elif schedule==1:d=legal[-1];amount=d.maximum
            else:
                d=rng.choice(legal);amount=None if d.minimum is None else rng.randint(d.minimum,d.maximum or d.minimum)
            x=a.take(x,d.kind,amount);y=b.take(y,d.kind,amount);actions+=1
    assert random.getstate()==before
    return {'attempted_hands':hands,'completed_hands':sum(reasons.values()),'private_schedule_seed':2026120903,
      'terminal_counts':reasons,'actions':actions,'injected_rejections':rejections,
      'wrong_sibling_rejections':siblings,'complete_and_partial_replay_checks':replayed,
      'decision_streets':streets,'max_actions':max_actions,'action_budget_per_hand':64,
      'seconds':perf_counter()-started,'configuration':'every5th100BB, otherwise stacks1..300, alternating buttons, explicit private-seeded deck; passive/max/fold-at-each-street/random schedules, not strategy'}


def main() -> None:
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--kind',choices=['tree','random'],required=True)
    p.add_argument('--limit',type=int)
    args=p.parse_args()
    data=bounded(10_000 if args.limit is None else args.limit) if args.kind=='tree' else randomized(1000 if args.limit is None else args.limit)
    print(json.dumps({**fingerprint(),'kind':args.kind,'result':data,
      'limits':'One bounded job,540s internal/600s supervisor, max10000 visited nodes/<64 pending extra and64 actions/sample; explicit cap stops, never fake terminals. Exact field/view/binding/evidence equivalence supplements independent mathematical references.'},indent=2))

if __name__=='__main__':main()
