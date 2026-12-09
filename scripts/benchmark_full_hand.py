"""Local complete-hand/replay measurements, not strategy or training performance."""

import argparse
from collections.abc import Callable
from functools import partial
from hashlib import sha256
import json
from pathlib import Path
import platform
from statistics import median
from time import perf_counter
import tracemalloc

from poker_pro_ai.core.deck import Deck
from poker_pro_ai.core.game_actions import ActionKind
from poker_pro_ai.core.hand_replay import dump_private_replay, load_private_replay, replay, record
from poker_pro_ai.core.hand_types import BranchId, FullHand, HandId
from scripts.benchmark_betting import command
from scripts.hand_workloads import ENGINE, configuration, metadata, new_hand, passive, take

ROOT = Path(__file__).resolve().parents[1]


def measure(job: Callable[[],object], count: int, repeats: int, long_history: bool = False) -> dict[str,object]:
    warmup = 3 if long_history else 10
    memory_count = 3 if long_history else 10
    for _ in range(warmup): job()
    batches = []
    for _ in range(repeats):
        start = perf_counter()
        for _ in range(count): job()
        batches.append(perf_counter()-start)
    peaks = []
    for _ in range(memory_count):
        tracemalloc.start();job()
        peaks.append(tracemalloc.get_traced_memory()[1]);tracemalloc.stop()
    elapsed = median(batches)
    return {'warmups':warmup,'operations_per_batch':count,'batches':repeats,'batch_seconds':batches,
            'median_batch_mean_microseconds':elapsed/count*1e6,'operations_per_second':count/elapsed,
            'separate_traced_operations':memory_count,'max_single_operation_traced_python_bytes':max(peaks)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--count',type=int,default=30)
    parser.add_argument('--repeats',type=int,default=5)
    parser.add_argument('--sustained-hands',type=int,default=300)
    args = parser.parse_args()
    if min(args.count,args.repeats,args.sustained_hands) <= 0:
        parser.error('Positive counts required')
    source = command('git','rev-parse','HEAD')
    config = configuration((200,200),0)
    cards = Deck(seed=17).remaining
    meta = metadata(source,17)
    root = new_hand(source=source)
    limped = take(root,ActionKind.CALL,1)
    river = passive(root)
    serialized = dump_private_replay(ENGINE,river).text
    assert serialized is not None
    evidence = record(river)
    actor = root.betting.snapshot.table.actor
    assert actor is not None
    raised = take(root,ActionKind.RAISE,200)
    def all_in() -> object:
        return take(take(root,ActionKind.RAISE,200),ActionKind.CALL,198)
    def betting_sequence() -> FullHand:
        state = root
        for kind,amount in ((ActionKind.RAISE,6),(ActionKind.CALL,4),(ActionKind.BET,8),
                            (ActionKind.CALL,8),(ActionKind.CHECK,None),(ActionKind.CHECK,None),
                            (ActionKind.BET,12),(ActionKind.CALL,12)):
            state = take(state,kind,amount)
        return state
    jobs: dict[str,Callable[[],object]] = {
        'initialize_explicit_deck':partial(ENGINE.start,HandId('bench','init'),config,cards,meta),
        'legal_via_actor_observation':partial(ENGINE.observe,root,actor),
        'ordinary_call':partial(take,root,ActionKind.CALL,1),
        'automatic_flop_after_bb_check':partial(take,limped,ActionKind.CHECK),
        'immediate_fold_settlement':partial(take,root,ActionKind.FOLD),
        'complete_checkdown_actual_prepared_root':partial(passive,root),
        'preflop_allin_full_runout_actual_prepared_root':all_in,
        'call_after_prepared_allin_actual':partial(take,raised,ActionKind.CALL,198),
        'complete_bet_call_sequence_actual_prepared_root':betting_sequence,
        'public_projection':partial(ENGINE.public,root),
        'full_replay_from_typed_evidence_actual':partial(replay,ENGINE,evidence),
        'private_replay_serialization_includes_audit':partial(dump_private_replay,ENGINE,river),
        'private_json_parse_and_full_replay_actual':partial(load_private_replay,ENGINE,serialized),
        'immutable_fork_includes_audit':partial(ENGINE.fork,root,BranchId('left')),
    }
    # Long histories explicitly use fewer operations/warmups/traced samples, recorded per job.
    historical = root
    for length in range(1,91):
        actor = historical.betting.snapshot.table.actor
        assert actor is not None
        view = ENGINE.observe(historical,actor).observation
        assert view is not None
        d = next(x for x in view.legal if x.kind is ActionKind.RAISE)
        historical = take(historical,ActionKind.RAISE,d.minimum)
        if length in (2,10,30,60,90):
            jobs[f'branch_raise_history_{length}'] = partial(take,historical,ActionKind.RAISE,
                historical.betting.highest_outstanding+historical.betting.info.last_full_increment)
            jobs[f'audit_full_history_{length}'] = partial(ENGINE.audit,historical)
    measurements = {name:measure(job,min(args.count,3) if 'history_' in name else args.count,
                                args.repeats,'history_' in name) for name,job in jobs.items()}
    # Declared sustained research workload: fresh caller-owned identities,32 prepared decks.
    decks = tuple(Deck(seed=i).remaining for i in range(32))
    for i in range(10):
        initial = ENGINE.start(HandId('warmup',f'h{i}'),config,decks[i],metadata(source)).state
        assert initial is not None
        passive(initial)
    elapsed_batches = []
    final_supply = 0
    for batch in range(3):
        start = perf_counter()
        for i in range(args.sustained_hands):
            state = ENGINE.start(HandId('sustained',f'b{batch}_h{i}'),config,decks[i%32],metadata(source)).state
            assert state is not None
            final = passive(state)
            assert final.settlement is not None
            final_supply = sum(e.final_stack for e in final.settlement.entries)
            assert final_supply == 400
        elapsed_batches.append(perf_counter()-start)
    retained = {}
    for length in (0,90):
        parent = root if length == 0 else historical
        tracemalloc.start()
        branches = [ENGINE.fork(parent,BranchId(f'b{i}')).state for i in range(100)]
        current,peak = tracemalloc.get_traced_memory();tracemalloc.stop()
        assert all(b is not None and b.betting is parent.betting and b.initial_deck is parent.initial_deck for b in branches)
        retained[str(length)] = {'branches':100,'incremental_traced_bytes':current,'peak_traced_bytes':peak,
                                 'betting_and_initial_deck_shared':True}
    paths = [*sorted((ROOT/'src/poker_pro_ai/core').glob('*.py')),
             ROOT/'src/poker_pro_ai/adapters/pokerkit_evaluator.py',ROOT/'scripts/benchmark_full_hand.py',
             ROOT/'scripts/hand_workloads.py',ROOT/'tests/reference/full_hand.py']
    data = {'source_revision':source,'source_tree_status':command('git','status','--porcelain'),
            'source_sha256':{str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths},
            'python':platform.python_version(),'platform':platform.platform(),
            'hardware':command('sysctl','-n','machdep.cpu.brand_string'),'memory_bytes':command('sysctl','-n','hw.memsize'),
            'evaluator':{'name':meta.evaluator.name,'version':meta.evaluator.version,'dependencies':meta.evaluator.dependencies},
            'starting_stacks':[200,200],'blinds':[1,2],'button':0,'micro_deck_seed':17,
            'serialized_checkdown_bytes':len(serialized.encode()),
            'methodology':'Median batch means;5 batches default,30 operations for ordinary jobs,3 for long histories. '
                          '10 warmups/10 separately traced operations for ordinary jobs;3/3 for long history. '
                          'Prepared input deck/root/evidence/JSON excluded except initialization. Full public API validation/audit and output construction INCLUDED. '
                          'Complete checkdown includes actor-observation queries and8 actions with actual evaluation. Replay invokes actual evaluator. '
                          'Serialization includes cached-evidence reachability audit, not actual evaluation. Single process, default GC, discarded outputs. '
                          'No cold-start/percentiles/concurrency/training performance. Memory is tracemalloc, NOT RSS.',
            'measurements':measurements,
            'sustained_complete_checkdowns':{'batches':3,'hands_per_batch':args.sustained_hands,'warmup_hands':10,
                'batch_seconds':elapsed_batches,'median_complete_hands_per_second':args.sustained_hands/median(elapsed_batches),
                'fresh_hand_ids':True,'prepared_deck_seeds':list(range(32)),
                'includes':'fresh initialization, identity/metadata construction, observations/legal choice and8 action APIs, normal audits, actual evaluation/settlement; no full replay, no JSON, no training',
                'last_final_supply':final_supply},
            'retained_fork_memory_by_parent_action_count':retained,
            'scope':'Complete bounded research hands, not strategic strength, full decision latency, or sustained training readiness. '
                    'History auditing can be quadratic per orchestration call and cubic over an action path; no optimization introduced.'}
    print(json.dumps(data,indent=2))


if __name__ == '__main__':
    main()
