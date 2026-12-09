"""Equivalent audited/trusted workloads; simulation is not training throughput."""
import argparse
from collections.abc import Callable
from functools import partial
from hashlib import sha256
import json
from math import ceil
from pathlib import Path
import platform
from statistics import median
from time import perf_counter

from poker_pro_ai.core.deck import Deck
from poker_pro_ai.core.game_actions import Action, ActionKind
from poker_pro_ai.core.hand_engine import binding
from poker_pro_ai.core.hand_replay import dump_private_replay, load_private_replay, record, replay
from poker_pro_ai.core.hand_types import HandRequest
from scripts.benchmark_betting import command
from scripts.benchmark_full_hand import measure
from scripts.hand_workloads import configuration
from scripts.readiness_workloads import Execution, Node, snapshot


def fingerprint() -> dict[str,object]:
    paths=[*sorted(Path('src').rglob('*.py')),*sorted(Path('scripts').glob('*readiness*.py')),
           Path('scripts/readiness_workloads.py'),Path('scripts/validate_readiness.py')]
    return {'source':command('git','rev-parse','HEAD'),'working_tree':command('git','status','--porcelain'),
      'sha256':{str(p):sha256(p.read_bytes()).hexdigest() for p in paths if p.exists()},
      'python':platform.python_version(),'platform':platform.platform(),
      'hardware':command('sysctl','-n','machdep.cpu.brand_string'),
      'physical_memory_bytes':command('sysctl','-n','hw.memsize')}


def jobs_for(ex: Execution) -> dict[str,Callable[[],object]]:
    config=configuration((200,200),0);cards=Deck(seed=17).remaining
    root=ex.start(config=config,cards=cards)
    actor=snapshot(root).betting.snapshot.table.actor
    assert actor is not None
    limped=ex.take(root,ActionKind.CALL,1)
    raised=ex.take(root,ActionKind.RAISE,200)
    river=ex.passive(root);evidence=record(snapshot(river))
    text=dump_private_replay(ex.reference,snapshot(river)).text
    assert text is not None
    invalid=HandRequest(binding(snapshot(root)),actor,Action(ActionKind.CALL,2))
    jobs: dict[str,Callable[[],object]]={
      'initialize_explicit_deck':partial(ex.start,'hand_0',config,cards),
      'legal_via_actor_observation':partial(ex.observe,root,actor),
      'ordinary_call':partial(ex.take,root,ActionKind.CALL,1),
      'invalid_action_rejection':partial(ex.request,root,invalid),
      'automatic_flop_after_bb_check':partial(ex.take,limped,ActionKind.CHECK),
      'immediate_fold_settlement':partial(ex.take,root,ActionKind.FOLD),
      'complete_checkdown_actual_prepared_root':partial(ex.passive,root),
      'preflop_allin_full_runout_actual_prepared_root':lambda:ex.take(ex.take(root,ActionKind.RAISE,200),ActionKind.CALL,198),
      'complete_bet_call_sequence_actual_prepared_root':partial(ex.sequence,root),
      'public_projection':partial(ex.public,root),
      'immutable_fork':partial(ex.fork,root,'left'),
    }
    if ex.mode=='trusted':
        jobs['full_replay_actual_final_state_only']=partial(ex.trusted.verify_replay,evidence)
        jobs['json_parse_and_replay_actual_final_state_only']=partial(ex.trusted.load_replay,text)
    else:
        jobs['full_replay_actual_all_states']=partial(replay,ex.reference,evidence)
        jobs['json_parse_and_replay_actual_all_states']=partial(load_private_replay,ex.reference,text)
    # Output retention differs for replay and is explicitly labeled; evidence is identical.
    for length in (2,10,30,60,90):
        node=ex.long(length);s=snapshot(node)
        jobs[f'branch_raise_history_{length}']=partial(ex.take,node,ActionKind.RAISE,
             s.betting.highest_outstanding+s.betting.info.last_full_increment)
    return jobs


def sustained(ex: Execution, count: int) -> dict[str,object]:
    config=configuration((200,200),0);decks=tuple(Deck(seed=i).remaining for i in range(32))
    for i in range(10):ex.passive(ex.start(f'warm_{i}',config,decks[i]))
    batches=[]
    for batch in range(3):
        start=perf_counter()
        for i in range(count):
            end=ex.passive(ex.start(f'b{batch}_h{i}',config,decks[i%32]))
            result=snapshot(end).settlement
            assert result is not None and sum(e.final_stack for e in result.entries)==400
        batches.append(perf_counter()-start)
    return {'hands_per_batch':count,'warmups':10,'batches':batches,
      'median_hands_per_second':count/median(batches),'deck_seeds':list(range(32)),
      'includes':'fresh caller IDs/metadata, initialization, actor observations/legal choice, 8 actions, actual evaluation/settlement; no JSON/replay/training'}


def main() -> None:
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--mode',choices=['audited','trusted'],required=True)
    p.add_argument('--hands',type=int,default=300)
    args=p.parse_args()
    if not 1<=args.hands<=1000:p.error('hands must be1..1000')
    ex=Execution(args.mode,command('git','rev-parse','HEAD'))
    jobs=jobs_for(ex);measurements={}
    for name,job in jobs.items():
        long='history_' in name
        m=measure(job,3 if long else 30,5,long)
        count=11 if long else 31
        samples=[]
        for _ in range(count):
            start=perf_counter();job();samples.append((perf_counter()-start)*1e6)
        ordered=sorted(samples)
        m.update({'separate_latency_samples_us':samples,'sample_p50_us':median(samples),
                  'sample_nearest_rank_p95_us':ordered[ceil(.95*len(ordered))-1]})
        measurements[name]=m
    print(json.dumps({**fingerprint(),'mode':args.mode,'evaluator':'PP-PokerKitEvaluator1/PokerKit0.7.8',
      'configuration':{'stacks':[200,200],'blinds':[1,2],'button':0,'explicit_micro_deck_seed':17},
      'methodology':'Same workloads/config/cards and actual evaluation in both modes; wrappers add identical selection/binding bookkeeping. Ordinary10warmups,5x30; history3warmups,5x3; tracemalloc10/3 separate.31/11 separate per-operation latency samples, nearest-rank p95; not tail guarantees. Default GC/single process, discarded outputs. Audited reconstructs provenance each call; trusted inherits engine-issued parent provenance but retains all street/physical/settlement checks. Replay final-only vs all-states retention labeled, not identical output allocation.',
      'measurements':measurements,'sustained':sustained(ex,args.hands)},indent=2))

if __name__=='__main__':main()
