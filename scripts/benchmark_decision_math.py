"""Reproducible local EV microbenchmarks; excludes computing input equity.

Run python scripts/benchmark_decision_math.py > benchmark.json. No timing assertion
belongs in CI. Scenario/parameter construction boundaries are recorded per workload.
"""

import argparse
from collections.abc import Callable
import cProfile
from fractions import Fraction
from hashlib import sha256
from importlib.metadata import version
import io
import json
from pathlib import Path
import platform
import pstats
from statistics import median
import subprocess
import sys
from time import perf_counter
import tracemalloc

from poker_pro_ai.adapters.pokerkit_evaluator import PokerKitEvaluator
from poker_pro_ai.core.cards import parse_cards
from poker_pro_ai.core.decision_math import TerminalBet, TerminalCall
from poker_pro_ai.core.equity import EquityEngine, EquityScenario
from poker_pro_ai.core.equity_value import value_equity
from poker_pro_ai.core.expected_value import ChipDistribution
from poker_pro_ai.core.ranges import WeightedRange

ROOT = Path(__file__).resolve().parents[1]


def command(*args: str) -> str:
    try:
        return subprocess.check_output(args, text=True, stderr=subprocess.DEVNULL).strip()
    except (OSError, subprocess.CalledProcessError):
        return "unavailable"


def positive(value: str) -> int:
    result = int(value)
    if result <= 0:
        raise argparse.ArgumentTypeError("Counts must be positive")
    return result


def measure(job: Callable[[], object], count: int, repeats: int) -> dict[str, object]:
    for _ in range(100):
        job()
    batches = []
    for _ in range(repeats):
        start = perf_counter()
        for _ in range(count):
            job()
        batches.append(perf_counter()-start)
    seconds = median(batches)
    # Separate instrumentation: results are discarded, not retained in a batch list.
    memory_count = min(count, 1000)
    tracemalloc.start()
    for _ in range(memory_count):
        job()
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return {"operations_per_batch": count, "repeats": repeats, "warmup_operations": 100,
            "batch_seconds": batches, "median_batch_seconds": seconds,
            "median_batch_mean_microseconds": seconds/count*1e6,
            "operations_per_second": count/seconds,
            "separate_memory_operations": memory_count, "peak_traced_python_bytes": peak}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--count', type=positive, default=10000)
    parser.add_argument('--repeats', type=positive, default=5)
    parser.add_argument('--sensitivity-count', type=positive, default=100)
    args = parser.parse_args()
    e, f = Fraction(2, 5), Fraction(1, 3)
    events = ((-50, Fraction(3, 5)), (150, Fraction(2, 5)))
    call, bet = TerminalCall(150, 50), TerminalBet(100, 50)
    call_model = call.equity_model
    grid = tuple(Fraction(i, 100) for i in range(101))
    opponent = WeightedRange([(parse_cards('KhKd'), 1), (parse_cards('7c7d'), 2), (parse_cards('AcAh'), 3)])
    scenario = EquityScenario(parse_cards('AsAd'), (opponent,), parse_cards('2c3d7h9sTc'))
    engine = EquityEngine(PokerKitEvaluator())
    # Explicitly excluded precomputation; timing reported separately, not in EV rows.
    start = perf_counter()
    exact = engine.exact(scenario)
    exact_seconds = perf_counter()-start
    start = perf_counter()
    estimated = engine.monte_carlo(scenario, samples=1000, seed=20261207)
    estimated_seconds = perf_counter()-start
    jobs: dict[str, Callable[[], object]] = {
        "empty_harness": lambda: None,
        "discrete_mean": lambda: ChipDistribution(events).mean,
        "discrete_variance": lambda: ChipDistribution(events).variance,
        "pot_odds_and_threshold": lambda: (TerminalCall(150, 50).pot_odds, TerminalCall(150, 50).break_even_equity),
        "terminal_call": lambda: call.value(e),
        "hypothetical_bet": lambda: bet.value(fold_probability=f, call_probability=1-f, called_equity=e),
        "sensitivity_101_points": lambda: call_model.sensitivity(grid),
        "integrate_precomputed_exact": lambda: value_equity(exact, call_model),
        "integrate_precomputed_estimated": lambda: value_equity(estimated, call_model),
    }
    results = {name: measure(job, args.sensitivity_count if name.startswith('sensitivity') else args.count, args.repeats)
               for name, job in jobs.items()}
    profiler = cProfile.Profile()
    profiler.enable()
    for _ in range(1000):
        value_equity(estimated, call_model)
    profiler.disable()
    report = io.StringIO()
    pstats.Stats(profiler, stream=report).sort_stats('cumulative').print_stats(15)
    files = sorted((ROOT/'src').rglob('*.py'))+[Path(__file__).resolve()]
    output = {
        "environment": {"platform": platform.platform(), "python": sys.version, "executable": sys.executable,
                        "machine": platform.machine(), "cpu": command('/usr/sbin/sysctl', '-n', 'machdep.cpu.brand_string'),
                        "hardware": command('/usr/sbin/sysctl', '-n', 'hw.model'), "physical_memory_bytes": command('/usr/sbin/sysctl', '-n', 'hw.memsize'),
                        "pokerkit": version('pokerkit'), "pytest": version('pytest'), "mypy": version('mypy')},
        "source_base_revision": command('git', '-C', str(ROOT), 'rev-parse', 'HEAD'),
        "dirty_at_measurement": command('git', '-C', str(ROOT), 'status', '--porcelain'),
        "source_sha256": {str(p.relative_to(ROOT)): sha256(p.read_bytes()).hexdigest() for p in files},
        "methodology": "5 default batches after 100 warmup calls each; median batch mean, not latency percentiles. Empty harness not subtracted. Preconstructed probabilities, scenarios and model for integration; call/bet rows include model creation; distribution rows include validation/construction. Sensitivity has 101 preconstructed input fractions per operation. Separate tracemalloc (no RSS) and cProfile runs. No concurrent CPU-heavy validation.",
        "precomputation_excluded_from_ev": {"exact_equity": str(exact.equity), "exact_outcomes": exact.outcomes,
                                           "exact_seconds": exact_seconds, "estimated_equity": str(estimated.equity),
                                           "samples": estimated.outcomes, "seed": 20261207, "estimated_seconds": estimated_seconds},
        "workloads": results, "separate_estimated_integration_profile_1000_operations": report.getvalue(),
        "limitations": ["No professional strategy, full decision latency or large-scale throughput claim",
                        "Precomputed equity integration timing excludes all evaluator/equity computation",
                        "Historical V0.2B profile: approximately 95% of engine time in evaluation; algorithms unchanged",
                        "Traced memory covers discarded small EV results, not RSS/equity-engine memory or retained grids"],
    }
    print(json.dumps(output, indent=2))


if __name__ == '__main__':
    main()
