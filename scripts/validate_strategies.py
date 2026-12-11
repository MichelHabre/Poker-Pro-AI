"""Exact V0.4B evidence and separate fixed-workload benchmarks, 60-second timeout."""

import argparse
import hashlib
import json
from pathlib import Path
import platform
import resource
import statistics
import subprocess
import sys
import time
import tracemalloc
from typing import Any, Callable

from poker_pro_ai.core.strategy_evaluation import best_response, evaluate_profile
from poker_pro_ai.research.kuhn import KuhnGame
from poker_pro_ai.research.kuhn_profiles import kuhn_profile
from poker_pro_ai.research.kuhn_strategy_reference import UNIFORM, enumerate_responses
from poker_pro_ai.research.kuhn_strategy_validation import validate_strategies


def measure(function: Callable[[], object]) -> dict[str, Any]:
    """Two warmups/seven uninstrumented timings, then separate allocation probe."""
    for _ in range(2):
        function()
    samples = []
    for _ in range(7):
        started = time.perf_counter_ns()
        function()
        samples.append((time.perf_counter_ns()-started)/1e9)
    tracemalloc.start()
    function()
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return {'warmup': 2, 'repeats': 7, 'elapsed_seconds': samples,
            'median_seconds': statistics.median(samples), 'min_seconds': min(samples),
            'max_seconds': max(samples), 'separate_traced_peak_bytes': peak}


def worker() -> dict[str, Any]:
    """No RNG, no new dependencies; allocation and timing are separate passes."""
    result = validate_strategies()
    game = KuhnGame()
    profile = kuhn_profile(UNIFORM)
    benchmarks = {
        'reach_utility': measure(lambda: evaluate_profile(game, profile)),
        'generic_best_response_p0': measure(lambda: best_response(game, profile, 0)),
        'oracle_64_policies_p0': measure(lambda: enumerate_responses(UNIFORM, 0)),
    }
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return {'source_sha': subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
            'source_dirty': bool(subprocess.check_output(['git', 'status', '--porcelain'], text=True)),
            'environment': {'python': sys.version, 'platform': platform.platform(),
                            'machine': platform.machine(), 'processor': platform.processor()},
            'inputs': 'uniform Kuhn; antes1/bet1; fixed player0; no RNG',
            'counts': {'histories': 55, 'edges': 54, 'information_sets': 12,
                       'responder_sets': 6, 'max_responder_decision_depth': 2},
            'budget': {'histories': 256, 'depth': 8, 'edges_per_node': 16},
            'timeout_seconds': 60, 'result': result, 'benchmarks': benchmarks,
            'methods': 'perf_counter_ns uninstrumented; separate one-pass tracemalloc; '
                       'whole-child getrusage RSS includes validation, imports and all workloads; '
                       'reach/BR include structural traversal, exclude initial profile binding; '
                       'oracle includes independent table construction per pure policy',
            'process_peak_rss_raw': rss,
            'process_peak_rss_unit': 'bytes' if sys.platform == 'darwin' else 'KiB',
            'result_sha256': hashlib.sha256(json.dumps(result, sort_keys=True).encode()).hexdigest(),
            'failed_cases': []}


def main() -> None:
    """Persist actual failures/timeouts; never publish a partial exact success."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--worker', action='store_true')
    args = parser.parse_args()
    if args.worker:
        print(json.dumps(worker(), indent=2))
        return
    if args.output is None:
        parser.error('--output required')
    command = [sys.executable, str(Path(__file__).resolve()), '--worker']
    try:
        child = subprocess.run(command, capture_output=True, text=True, check=True, timeout=60)
        evidence = json.loads(child.stdout)
    except (subprocess.TimeoutExpired, subprocess.CalledProcessError) as error:
        evidence = {'failed_cases': [str(error)], 'stdout': str(error.stdout),
                    'stderr': str(error.stderr), 'timeout_seconds': 60}
        args.output.write_text(json.dumps(evidence, indent=2)+'\n')
        raise SystemExit(1) from error
    evidence['command'] = [sys.executable, *sys.argv]
    args.output.write_text(json.dumps(evidence, indent=2)+'\n')
    print(json.dumps(evidence, indent=2))


if __name__ == '__main__':
    main()
