"""V0.3A local contract/prototype measurements; no simulator/training claims.

Run python -m scripts.benchmark_game_state > docs/benchmarks/v0.3a-macos-python312.json
Single process, no concurrency, no timing assertions. Separate traced Python peaks
are NOT RSS. All initialization uses the research-only scoped no-shuffle patch.
"""

import argparse
from collections.abc import Callable
from copy import deepcopy
from hashlib import sha256
from importlib.metadata import distribution, version
import inspect
import json
from pathlib import Path
import platform
from statistics import median
import subprocess
from time import perf_counter
import tracemalloc

from pokerkit import State
from poker_pro_ai.core.cards import standard_cards
from poker_pro_ai.core.game_config import GameConfig, PlayerId, SeatConfig, SeatId
from poker_pro_ai.core.game_state import Phase, PlayerState, PrivatePlayerState, SimulatorState, TableState, observe
from scripts.simulator_feasibility import checkdown, create, dealt, fixtures

ROOT = Path(__file__).resolve().parents[1]


def command(*args: str) -> str:
    return subprocess.check_output(args, text=True).strip()


def snapshot(n: int = 2) -> SimulatorState:
    """Construct a valid public-blind snapshot, not execute a hand initialization."""
    config = GameConfig(tuple(SeatConfig(SeatId(i), PlayerId(f'p{i}'), 200) for i in range(n)), SeatId(0))
    players = tuple(PlayerState(s.player, s.seat, 198, 2, 2) for s in config.seats)
    cards = standard_cards()
    private = tuple(PrivatePlayerState(s.player, cards[2*i:2*i+2]) for i, s in enumerate(config.seats))
    table = TableState(config, players, Phase.PREFLOP, actor=players[0].player)
    return SimulatorState(table, private, cards[2*n:])


def measure(job: Callable[[], object], count: int, repeats: int,
            prepare: Callable[[], State] | None = None) -> dict[str, object]:
    """Optional setup is outside EACH timed transition, with explicit timer overhead."""
    def once() -> None:
        if prepare is None:
            job()
        else:
            prepare().complete_bet_or_raise_to(6)
    for _ in range(20):
        once()
    batches = []
    for _ in range(repeats):
        if prepare is None:
            start = perf_counter()
            for _ in range(count):
                job()
            elapsed = perf_counter()-start
        else:
            elapsed = 0.0
            for _ in range(count):
                state = prepare()
                start = perf_counter()
                state.complete_bet_or_raise_to(6)
                elapsed += perf_counter()-start
        batches.append(elapsed)
    memory_count = 100
    # Peak per isolated operation, setup outside tracing for transition-only row.
    peaks = []
    for _ in range(memory_count):
        memory_state = prepare() if prepare is not None else None
        tracemalloc.start()
        if memory_state is None:
            job()
        else:
            memory_state.complete_bet_or_raise_to(6)
        peaks.append(tracemalloc.get_traced_memory()[1])
        tracemalloc.stop()
    seconds = median(batches)
    return {'operations_per_batch': count, 'repeats': repeats, 'warmup_operations': 20,
            'batch_seconds': batches, 'median_batch_mean_microseconds': seconds/count*1e6,
            'operations_per_second': count/seconds, 'separate_memory_operations': memory_count,
            'max_single_operation_traced_python_bytes': max(peaks),
            'excluded_setup_per_transition': prepare is not None}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--count', type=int, default=500)
    parser.add_argument('--repeats', type=int, default=5)
    args = parser.parse_args()
    if args.count <= 0 or args.repeats <= 0:
        parser.error('Counts must be positive')
    states = [snapshot(2), snapshot(9)]
    upstream = dealt()
    jobs: dict[str, Callable[[], object]] = {
        'contract_construct_2': snapshot,
        'contract_construct_9': lambda: snapshot(9),
        'contract_validate_2': states[0].validate,
        'contract_validate_9': states[1].validate,
        'observation_2_including_validation': lambda: observe(states[0], PlayerId('p0')),
        'observation_9_including_validation': lambda: observe(states[1], PlayerId('p0')),
        'pokerkit_initialization_no_shuffle': create,
        'pokerkit_complete_explicit_checkdown_and_replay': checkdown,
        'pokerkit_deepcopy_dealt_state': lambda: deepcopy(upstream),
    }
    data: dict[str, object] = {
        'milestone': 'V0.3A feasibility only',
        'source_revision': command('git', 'rev-parse', 'HEAD'),
        'source_tree_status': command('git', 'status', '--porcelain'),
        'platform': platform.platform(), 'python': platform.python_version(),
        'machine': platform.machine(), 'hardware': command('sysctl', '-n', 'machdep.cpu.brand_string'),
        'memory_bytes': command('sysctl', '-n', 'hw.memsize'),
        'pokerkit': version('pokerkit'),
        'pokerkit_metadata': {'requires_python': distribution('pokerkit').metadata['Requires-Python'],
                              'license': distribution('pokerkit').metadata['License'],
                              'requires_dist': distribution('pokerkit').requires},
        'inspected_state_source_sha256': sha256(Path(inspect.getfile(State)).read_bytes()).hexdigest(),
        'methodology': '20 warmups; five batch means by default; median; discarded results; '
                       'single-threaded no-shuffle initialization patch; explicit cards; complete-hand/fixture RNG save/restore; no cold-import, '
                       'RSS, concurrency or tree/training throughput. Projection includes full validation. '
                       'Transition-only excludes per-op init/deal, includes timer overhead. '
                       'Complete checkdown includes init, holes, burns, board, actions and settlement.',
        'source_sha256': {str(p.relative_to(ROOT)): sha256(p.read_bytes()).hexdigest()
                          for p in [ROOT/'scripts/benchmark_game_state.py', ROOT/'scripts/simulator_feasibility.py',
                                    *sorted((ROOT/'src/poker_pro_ai/core').glob('game_*.py'))]},
        'fixtures': fixtures(),
    }
    measurements = {name: measure(job, args.count, args.repeats) for name, job in jobs.items()}
    measurements['pokerkit_raise_transition_only'] = measure(lambda: None, args.count, args.repeats, dealt)
    data['measurements'] = measurements
    print(json.dumps(data, indent=2))


if __name__ == '__main__':
    main()
