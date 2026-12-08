"""Local V0.3B contract-inclusive benchmarks, not full simulator throughput.

python -m scripts.benchmark_betting > docs/benchmarks/v0.3b-macos-python312.json
No timing assertions in CI. All PP operations include their normal validation.
"""

import argparse
from collections.abc import Callable
from hashlib import sha256
from functools import partial
import json
from pathlib import Path
import platform
from statistics import median
import subprocess
from time import perf_counter
import tracemalloc

from poker_pro_ai.core.betting import apply_action, initialize, legal_actions, observe_betting
from poker_pro_ai.core.betting_state import BettingState
from poker_pro_ai.core.deck import Deck
from poker_pro_ai.core.cards import Card
from poker_pro_ai.core.game_actions import Action, ActionKind, ActionRequest
from poker_pro_ai.core.game_config import GameConfig, PlayerId

ROOT = Path(__file__).resolve().parents[1]


def command(*args: str) -> str:
    return subprocess.check_output(args, text=True).strip()


def take(state: BettingState, kind: ActionKind, amount: int | None = None) -> BettingState:
    actor = state.snapshot.table.actor
    assert actor is not None
    result = apply_action(state, ActionRequest(actor, Action(kind, amount), state.snapshot.table.revision))
    assert result.state is not None
    return result.state


def sequence(config: GameConfig, cards: tuple[Card, ...]) -> BettingState:
    s = initialize(config, cards)
    for kind, amount in ((ActionKind.CALL,1),(ActionKind.RAISE,10),(ActionKind.RAISE,30),(ActionKind.CALL,20)):
        s = take(s, kind, amount)
    return s


def measure(job: Callable[[], object], count: int, repeats: int) -> dict[str, object]:
    for _ in range(20):
        job()
    batches = []
    for _ in range(repeats):
        start = perf_counter()
        for _ in range(count):
            job()
        batches.append(perf_counter()-start)
    peaks = []
    for _ in range(50):
        tracemalloc.start()
        job()
        peaks.append(tracemalloc.get_traced_memory()[1])
        tracemalloc.stop()
    elapsed = median(batches)
    return {'operations_per_batch': count, 'repeats': repeats, 'warmup_operations':20,
            'batch_seconds':batches, 'median_batch_mean_microseconds':elapsed/count*1e6,
            'operations_per_second':count/elapsed,'separate_memory_operations':50,
            'max_single_operation_traced_python_bytes':max(peaks)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--count', type=int, default=300)
    parser.add_argument('--repeats', type=int, default=5)
    args = parser.parse_args()
    if args.count <= 0 or args.repeats <= 0:
        parser.error('Counts must be positive')
    config = GameConfig.heads_up()
    cards = Deck(seed=20261208).remaining
    initial = initialize(config,cards)
    limped = take(initial,ActionKind.CALL,1)
    raised = take(initial,ActionKind.RAISE,10)
    actor = initial.snapshot.table.actor
    assert actor is not None
    invalid = ActionRequest(actor,Action(ActionKind.CALL,2),0)
    jobs: dict[str, Callable[[], object]] = {
        'initialize_explicit_deck':lambda:initialize(config,cards),
        'legal_actions_initial':lambda:legal_actions(initial),
        'valid_call_additional_one':lambda:take(initial,ActionKind.CALL,1),
        'invalid_call_amount_rejection':lambda:apply_action(initial,invalid),
        'close_round_bb_check':lambda:take(limped,ActionKind.CHECK),
        'close_fold_and_return_eight':lambda:take(raised,ActionKind.FOLD),
        'observation_after_raise':lambda:observe_betting(raised,PlayerId('p1')),
        'two_immutable_sibling_branches':lambda:(take(initial,ActionKind.RAISE,4),take(initial,ActionKind.RAISE,10)),
        'initialize_and_four_action_round':lambda:sequence(config,cards),
    }
    histories = {}
    for target in (2,10,50,90):
        s = initial
        for _ in range(target):
            d = next(x for x in legal_actions(s) if x.kind is ActionKind.RAISE)
            assert d.minimum is not None
            s = take(s,ActionKind.RAISE,d.minimum)
        histories[target] = s
    # Bind each prepared historical state rather than late-binding the loop value.
    for length, historical in histories.items():
        jobs[f'legal_actions_history_{length}'] = partial(legal_actions,historical)
        jobs[f'branch_raise_history_{length}'] = partial(take, historical, ActionKind.RAISE,
            historical.highest_outstanding+historical.info.last_full_increment)
    measurements = {name:measure(job,args.count,args.repeats) for name,job in jobs.items()}
    retained = {}
    for length, state in [(0,initial),(50,histories[50])]:
        tracemalloc.start()
        branches = [take(state,ActionKind.RAISE,state.highest_outstanding+state.info.last_full_increment) for _ in range(100)]
        current, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        retained[str(length)] = {'branches':len(branches),'retained_traced_python_bytes':current,
                                 'peak_traced_python_bytes':peak,
                                 'cards_shared':all(b.snapshot.private is state.snapshot.private and b.snapshot.deck_order is state.snapshot.deck_order for b in branches)}
    paths = [*sorted((ROOT/'src/poker_pro_ai/core').glob('betting*.py')),
             ROOT/'scripts/benchmark_betting.py', ROOT/'scripts/validate_betting.py', ROOT/'tests/reference/betting_ledger.py']
    data = {'source_revision':command('git','rev-parse','HEAD'),
            'source_tree_status':command('git','status','--porcelain'),
            'source_sha256':{str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths},
            'python':platform.python_version(),'platform':platform.platform(),
            'hardware':command('sysctl','-n','machdep.cpu.brand_string'),
            'memory_bytes':command('sysctl','-n','hw.memsize'),
            'deck_seed':20261208,'blinds':[1,2],'starting_stacks':[200,200],
            'methodology':'20 warmups; median of five batch means by default; prepared input states/deck excluded except named initialization/sequence. '
                          'Requests and outputs constructed inside take(), validation/replay INCLUDED. Discarded outputs. '
                          'Separate50 single-operation traced peaks and retained100 sibling branches; NOT RSS. '
                          'One process, default GC; no cold-start, percentiles, concurrency, full-game/tree/training throughput.',
            'comparison_limit':'No speed ratio to mutable PokerKit: audited immutable PP transitions and full PK hand evaluation/settlement have different boundaries. '
                               'Differential correctness comparisons cover compatible bounded preflop fixtures instead.',
            'measurements':measurements,'retained_sibling_memory_by_parent_history':retained}
    print(json.dumps(data,indent=2))


if __name__=='__main__':
    main()
