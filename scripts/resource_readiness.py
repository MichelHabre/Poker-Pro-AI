"""Bounded local RSS, retained-state, replay-budget and independent concurrency evidence."""
import argparse
from collections.abc import Callable, Iterable
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from dataclasses import replace
import gc
from hashlib import sha256
import json
import multiprocessing
import os
from pathlib import Path
import platform
import random
import resource
import subprocess
import sys
from time import perf_counter
import tracemalloc
from typing import TypedDict

from poker_pro_ai.core.cards import Card
from poker_pro_ai.core.evaluation import EvaluatedHand
from poker_pro_ai.core.game_actions import Action, ActionKind
from poker_pro_ai.core.hand_engine import binding
from poker_pro_ai.core.hand_replay import MAX_JSON_BYTES, _dump, dump_private_replay, record
from poker_pro_ai.core.hand_types import BranchId, HandError, HandRequest, MAX_COMMANDS
from poker_pro_ai.core.trusted_hand import TrustedHand, TrustedHandEngine
from scripts.benchmark_readiness import fingerprint
from scripts.hand_workloads import IDENTITY
from scripts.readiness_workloads import Execution, Node, snapshot

# Conservative sub-ceilings, aggregate experiment ceiling remains4GiB.
LOCAL_RSS_CEILING=1024**3
AGGREGATE_RSS_CEILING=4*1024**3


def rss() -> int:
    """ps RSS KiB on supported local macOS/Linux; current resident pages, not VMS."""
    return int(subprocess.check_output(['ps','-o','rss=','-p',str(os.getpid())],text=True).strip())*1024


def peak_rss() -> int:
    raw=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return int(raw if sys.platform=='darwin' else raw*1024)


def guard(start: float, max_seconds: int = 540) -> None:
    if perf_counter()-start>max_seconds:raise RuntimeError('Declared experiment runtime budget')
    if rss()>LOCAL_RSS_CEILING:raise MemoryError('Conservative1GiB per-process RSS sub-ceiling')


def memory() -> dict[str,object]:
    ex=Execution('trusted');started=perf_counter();rows=[]
    for depth in (0,2,10,30,60,90):
        parent=ex.long(depth)
        gc.collect();baseline=rss();tracemalloc.start()
        states=[]
        for i in range(1000):
            if i%100==0:guard(started)
            states.append(ex.fork(parent,f'sibling_{i}'))
            if i+1 in (100,1000):
                current,peak=tracemalloc.get_traced_memory()
                rows.append({'parent_actions':depth,'retained_siblings':i+1,
                  'incremental_traced_bytes':current,'peak_traced_bytes':peak,
                  'current_rss_bytes':rss(),'baseline_rss_bytes':baseline,'process_peak_rss_bytes':peak_rss()})
        assert snapshot(parent).commands==snapshot(states[0]).commands[:-1]
        assert all(snapshot(s).betting is snapshot(parent).betting for s in states)
        tracemalloc.stop();del states;gc.collect()
    # Mixed-depth immutable branches retained at cap; no global cache/registry.
    parents=[ex.long(n) for n in (0,2,10)]
    baseline=rss();tracemalloc.start();tree=[]
    for i in range(9_996):
        if i%200==0:guard(started)
        tree.append(ex.fork(parents[i%3],f'node_{i}'))
    current,peak=tracemalloc.get_traced_memory();tracemalloc.stop()
    mixed={'retained_nodes':len(tree),'parent_actions':[0,2,10],'retained_including_four_prepared_parents':len(tree)+4,
      'incremental_traced_bytes':current,'peak_traced_bytes':peak,
      'current_rss_bytes':rss(),'baseline_rss_bytes':baseline,'process_peak_rss_bytes':peak_rss()}
    del tree;gc.collect()
    # Retain complete stable paths, versus discarded identical schedules.
    retained_paths=[];baseline=rss();tracemalloc.start()
    for hand in range(100):
        node=ex.start(f'path_{hand}');retained_paths.append(node)
        while snapshot(node).settlement is None:
            actor=snapshot(node).betting.snapshot.table.actor
            assert actor is not None
            d=next(x for x in ex.observe(node,actor).legal if x.kind in (ActionKind.CALL,ActionKind.CHECK))
            node=ex.take(node,d.kind,d.minimum);retained_paths.append(node)
        if hand%10==0:guard(started)
    current,peak=tracemalloc.get_traced_memory();tracemalloc.stop()
    paths={'complete_hands':100,'retained_states':len(retained_paths),
      'incremental_traced_bytes':current,'peak_traced_bytes':peak,
      'current_rss_bytes':rss(),'baseline_rss_bytes':baseline,'process_peak_rss_bytes':peak_rss()}
    del retained_paths;gc.collect()
    baseline=rss();tracemalloc.start()
    for hand in range(100):ex.passive(ex.start(f'discarded_{hand}'))
    current,peak=tracemalloc.get_traced_memory();tracemalloc.stop()
    return {'sibling_growth':rows,'mixed_depth_tree':mixed,'retained_complete_paths':paths,
      'discarded_complete_hands':{'hands':100,'incremental_traced_bytes':current,'peak_traced_bytes':peak,
        'current_rss_bytes':rss(),'baseline_rss_bytes':baseline,'process_peak_rss_bytes':peak_rss()},
      'seconds':perf_counter()-started,'limits':{'retained_node_cap':10_000,'per_process_rss_ceiling':LOCAL_RSS_CEILING},
      'methodology':'Separate tracemalloc runs, parent/input storage excluded; currentRSS psKiB*1024, ru_maxrss bytes on macOS/KiB*1024 Linux. RSS includes interpreter, allocator retention and modules; RSS delta not retained object size. Traced peaks include temporaries; no sum of unrelated peaks.'}


def replay_resources() -> dict[str,object]:
    ex=Execution('trusted');root=ex.start();final=ex.passive(root);long=ex.long(90)
    text=dump_private_replay(ex.reference,snapshot(final)).text
    longtext=dump_private_replay(ex.reference,snapshot(long)).text
    assert text is not None and longtext is not None
    cases=[('normal_complete',text,True),('long_valid_partial',longtext,False),
      ('near_byte_budget_whitespace',text+' '*(MAX_JSON_BYTES-len(text.encode())-1),True),
      ('oversized',text+' '*MAX_JSON_BYTES,True),
      ('deep_malformed','{"schema":1,"rules":"nlhe-cash-v1","record":'+'['*60+'0'+']'*60+'}',True),
      ('duplicate_fields','{"schema":1,"schema":1,"rules":"nlhe-cash-v1","record":null}',True)]
    rows=[]
    for name,body,complete in cases:
        baseline=rss();tracemalloc.start();start=perf_counter()
        outcome=ex.trusted.load_replay(body,require_complete=complete)
        seconds=perf_counter()-start;current,peak=tracemalloc.get_traced_memory();tracemalloc.stop()
        rows.append({'case':name,'bytes':len(body.encode()),'seconds_including_tracing':seconds,
          'success':outcome.state is not None,'error':None if outcome.error is None else outcome.error.value,
          'incremental_traced_bytes':current,'peak_traced_bytes':peak,'rss_bytes':rss(),
          'baseline_rss_bytes':baseline,'process_peak_rss_bytes':peak_rss()})
        if name in ('normal_complete','long_valid_partial','near_byte_budget_whitespace'):assert outcome.state is not None
        else:assert outcome.error is not None
    # Reach exact command budget using legal immutable forks, no fake poker outcomes.
    node=root
    for i in range(MAX_COMMANDS):node=ex.fork(node,f'fork_{i}')
    before=snapshot(node)
    exhausted=ex.trusted.fork(node, BranchId('over')) if isinstance(node,TrustedHand) else None
    assert exhausted is not None and exhausted.error is HandError.BUDGET
    assert snapshot(node)==before and before.settlement is None
    # Full-state materialization remains available through the audited API.
    from poker_pro_ai.core.hand_replay import load_private_replay
    baseline=rss();tracemalloc.start();start=perf_counter()
    all_states=load_private_replay(ex.reference,longtext,require_complete=False)
    elapsed=perf_counter()-start;current,peak=tracemalloc.get_traced_memory();tracemalloc.stop()
    assert all_states.error is None and all_states.states[-1]==snapshot(long)
    return {'parsing_and_final_only':rows,'exact_command_limit':MAX_COMMANDS,
      'next_command_error':exhausted.error.value,'budget_outcome_not_terminal':before.settlement is None,
      'retained_reference_replay':{'states':len(all_states.states),'seconds_including_tracing':elapsed,
        'incremental_traced_bytes':current,'peak_traced_bytes':peak,'rss_bytes':rss(),'baseline_rss_bytes':baseline},
      'event_limit':'8192 retained; direct boundary/encoder/decoder regressions in normal tests, not 8192 naturally generated legal events',
      'limits':'4MiB bytes/100000 values/depth48/1024 commands/8192 events preserved; caps do not guarantee runtime or RSS. Near byte limit uses legal trailing whitespace, not maximal semantic record complexity.'}


class FailingEvaluator:
    def evaluate(self, cards: Iterable[Card]) -> EvaluatedHand:
        raise RuntimeError('synthetic private evaluator failure')


class WorkerResult(TypedDict):
    results: list[tuple[int,str | None,str | None]]
    pid: int
    seconds: float
    rss_bytes: int
    peak_rss_bytes: int


def worker(job: tuple[tuple[int,...],bool]) -> WorkerResult:
    indices,inject=job;before=random.getstate();start=perf_counter()
    results: list[tuple[int,str | None,str | None]]=[]
    for index in indices:
        ex=Execution('trusted','concurrency-fixed-source')
        if inject and index==7:ex.trusted=TrustedHandEngine(FailingEvaluator(),IDENTITY)
        from poker_pro_ai.core.deck import Deck
        node=ex.start(f'concurrent_{index}',cards=Deck(seed=10000+index).remaining)
        error=None
        while snapshot(node).settlement is None:
            actor=snapshot(node).betting.snapshot.table.actor
            assert actor is not None and isinstance(node,TrustedHand)
            d=next(x for x in ex.observe(node,actor).legal if x.kind in (ActionKind.CALL,ActionKind.CHECK))
            result=ex.trusted.act(node,HandRequest(binding(snapshot(node)),actor,Action(d.kind,d.minimum)))
            if result.state is None:
                assert result.error is HandError.EVALUATION and inject and index==7
                error=result.error.value;break
            node=result.state
        digest=None if error else sha256(_dump(record(snapshot(node))).encode()).hexdigest()
        results.append((index,digest,error))
        if index%16==0:guard(start,170)
    assert random.getstate()==before
    return {'results':results,'pid':os.getpid(),'seconds':perf_counter()-start,
      'rss_bytes':rss(),'peak_rss_bytes':peak_rss()}


# Imported below rather than inside serialization/policy code: experiment command only.
from poker_pro_ai.core.hand_types import HandRequest


def process_family_rss(listing: str, root: int) -> int:
    """Include all sampled descendants, including multiprocessing helpers and ps."""
    processes=[tuple(map(int,line.split())) for line in listing.splitlines() if len(line.split())==3]
    family={root}
    while True:
        expanded=family | {pid for pid,parent,_ in processes if parent in family}
        if expanded==family:break
        family=expanded
    return sum(kib*1024 for pid,_,kib in processes if pid in family)


def concurrency(total: int = 128) -> dict[str,object]:
    if not 8<=total<=256:raise ValueError('Total workload8..256 hands')
    before=random.getstate();rows=[];expected=None
    for method in ('single','thread','process'):
        for count in ((1,) if method=='single' else (2,4)):
            jobs=[(tuple(range(i,total,count)),True) for i in range(count)]
            base=rss();start=perf_counter();sampled_peak=base
            if method=='single':outputs=[worker(jobs[0])]
            else:
                executor=(ThreadPoolExecutor(max_workers=count) if method=='thread' else
                          ProcessPoolExecutor(max_workers=count,mp_context=multiprocessing.get_context('spawn')))
                with executor:
                    futures=[executor.submit(worker,j) for j in jobs]
                    # Poll futures with short bounded waits and aggregate descendant RSS.
                    while not all(f.done() for f in futures):
                        listing=subprocess.check_output(['ps','-axo','pid=,ppid=,rss='],text=True)
                        aggregate=process_family_rss(listing,os.getpid())
                        sampled_peak=max(sampled_peak,aggregate)
                        if aggregate>AGGREGATE_RSS_CEILING:raise MemoryError('Aggregate4GiB RSS ceiling')
                        guard(start,170)
                        from concurrent.futures import wait
                        wait(futures,timeout=.1)
                    outputs=[f.result() for f in futures]
            elapsed=perf_counter()-start
            combined=sorted((row for out in outputs for row in out['results']),key=lambda r:r[0])
            if expected is None:expected=combined
            assert combined==expected and len(combined)==total
            assert sum(r[2] is not None for r in combined)==1
            unique_peaks={int(str(o['pid'])):int(str(o['peak_rss_bytes'])) for o in outputs}
            parent_worker_peak_sum=peak_rss()+sum(unique_peaks.values()) if method=='process' else max(unique_peaks.values())
            assert max(parent_worker_peak_sum,sampled_peak)<AGGREGATE_RSS_CEILING
            rows.append({'method':method,'workers':count,'attempted_hands':total,'complete_hands':total-1,
              'isolated_evaluation_failures':1,'results_equal_to_single':True,'seconds_including_startup_serialization':elapsed,
              'complete_hands_per_second':(total-1)/elapsed,'baseline_parent_rss_bytes':base,
              'sampled_aggregate_rss_peak_bytes':sampled_peak,'observed_parent_and_worker_peak_sum_bytes':parent_worker_peak_sum,
              'worker_records':outputs})
    assert random.getstate()==before
    return {'rows':rows,'total_hands_per_workload':total,
      'methodology':'Same index-assigned IDs/private deck seeds/actual evaluator/checkdown, canonical full replay evidence digest; deterministic sorted reconciliation, one injected evaluator failure at index7. Each hand has independent engine/evaluator. Parent elapsed includes spawn/startup, workers and digest encoding; not same as micro/sustained benchmark. ps full process-family RSS (including resource-tracker/ps descendants) sampled at~100ms; sampled peak can miss transients. Parent+worker peak sum covers those tracked PIDs only, excludes helper processes, and is not an upper bound on full-family peak. Both views must remain below ceiling; neither is an allocator-enforced hard limit. Threads share GIL/process RSS; no distributed services.'}


def main() -> None:
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--kind',choices=['memory','replay','concurrency'],required=True)
    args=p.parse_args();start=perf_counter()
    experiments: dict[str,Callable[[],dict[str,object]]]={'memory':memory,'replay':replay_resources,'concurrency':concurrency}
    result=experiments[args.kind]()
    print(json.dumps({**fingerprint(),'kind':args.kind,'result':result,'seconds':perf_counter()-start,
      'aggregate_additional_experiment_memory_ceiling_bytes':AGGREGATE_RSS_CEILING},indent=2))

if __name__=='__main__':main()
