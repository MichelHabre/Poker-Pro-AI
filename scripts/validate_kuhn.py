"""Run the complete deterministic Kuhn validation in a child with a 60-second timeout.

Usage: python scripts/validate_kuhn.py --output /tmp/kuhn-validation.json
Allocation peaks are tracemalloc Python allocations during validation, not total RSS.
"""

import argparse
import hashlib
import json
from pathlib import Path
import platform
import resource
import subprocess
import sys
import time
import tracemalloc
from typing import Any

from poker_pro_ai.core.extensive_game import TraversalBudget, TraversalBudgetError, traverse
from poker_pro_ai.research.kuhn import KuhnGame
from poker_pro_ai.research.kuhn_validation import validate_kuhn


def worker() -> dict[str, Any]:
    """Collect exact full-tree evidence and resource measurements, with no RNG."""
    revision = subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()
    dirty = bool(subprocess.check_output(['git', 'status', '--porcelain'], text=True))
    tracemalloc.start()
    started = time.perf_counter()
    result = validate_kuhn()
    rejected: list[str] = []
    for name, budget in (
        ('nodes54', TraversalBudget(54, 8, 16)),
        ('depth3', TraversalBudget(256, 3, 16)),
        ('edges5', TraversalBudget(256, 8, 5)),
    ):
        try:
            traverse(KuhnGame(), budget)
        except TraversalBudgetError:
            rejected.append(name)
        else:
            raise ValueError('budget truncation was not rejected: ' + name)
    elapsed = time.perf_counter() - started
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return {
        'source_sha': revision, 'source_dirty': dirty,
        'command': [sys.executable, *sys.argv],
        'environment': {'python': sys.version, 'platform': platform.platform(),
                        'machine': platform.machine(), 'processor': platform.processor()},
        'workload': 'complete Kuhn history/reference/recall comparison plus three rejected budget cases',
        'budget': {'max_nodes': 256, 'max_depth': 8, 'max_edges': 16},
        'timeout_seconds': 60, 'rng': 'none; deterministic enumeration',
        'result': result, 'budget_rejections': rejected,
        'elapsed_seconds': elapsed, 'python_allocation_peak_bytes': peak,
        'allocation_method': 'tracemalloc during validation and negative budget probes',
        'process_peak_rss_raw': rss,
        'process_peak_rss_unit': 'bytes' if sys.platform == 'darwin' else 'KiB',
        'rss_method': 'resource.getrusage(RUSAGE_SELF).ru_maxrss; whole child lifetime',
        'result_sha256': hashlib.sha256(json.dumps(result, sort_keys=True).encode()).hexdigest(),
        'failed_cases': [],
    }


def main() -> None:
    """Persist success or failure evidence; truncation/timeouts are never success."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--worker', action='store_true')
    args = parser.parse_args()
    if args.worker:
        print(json.dumps(worker(), indent=2))
        return
    if args.output is None:
        parser.error('--output is required')
    command = [sys.executable, str(Path(__file__).resolve()), '--worker']
    try:
        child = subprocess.run(command, timeout=60, check=True, text=True,
                               capture_output=True)
        evidence = json.loads(child.stdout)
    except (subprocess.TimeoutExpired, subprocess.CalledProcessError) as error:
        evidence = {'failed_cases': [str(error)], 'timeout_seconds': 60,
                    'command': command, 'stdout': str(error.stdout),
                    'stderr': str(error.stderr)}
        args.output.write_text(json.dumps(evidence, indent=2) + '\n')
        raise SystemExit(1) from error
    evidence['launcher_command'] = [sys.executable, *sys.argv]
    args.output.write_text(json.dumps(evidence, indent=2) + '\n')
    print(json.dumps(evidence, indent=2))


if __name__ == '__main__':
    main()
