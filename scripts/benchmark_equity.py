"""Fixed V0.2B workload measurements; emits JSON, no speed assertions.

Run from repository root: python scripts/benchmark_equity.py --counts 1000,10000,100000
Warm measurements use preconstructed scenarios and include engine preparation.
Each cold measurement launches a fresh interpreter and includes imports plus one
1,000-sample request (or the full exact request). Peak traced Python allocation is
measured separately, with at most 1,000 MC samples; it is not process RSS.
"""

import argparse
import cProfile
from fractions import Fraction
import hashlib
from importlib.metadata import version
import io
import json
from pathlib import Path
import platform
import pstats
import subprocess
import sys
from time import perf_counter
import tracemalloc

from poker_pro_ai.adapters.pokerkit_evaluator import PokerKitEvaluator
from poker_pro_ai.core.cards import parse_cards as c
from poker_pro_ai.core.equity import EquityEngine, EquityResult, EquityScenario, SamplingExhausted
from poker_pro_ai.core.ranges import WeightedRange as R

SEED=20261207


def cases() -> dict[str, EquityScenario]:
    hero=c('AsAd')
    board=c('2c3d7h9sTc')
    conflict=EquityScenario(hero,(R([(c('KhKd'),999),(c('7c7d'),1)]),R.known(c('KhQd'))),board)
    return {
        'exact_river_unknown':EquityScenario(hero,(None,),board),
        'exact_turn_known':EquityScenario(hero,(R.known(c('KhKd')),),board[:4]),
        'exact_flop_known':EquityScenario(hero,(R.known(c('KhKd')),),board[:3]),
        'heads_up_unknown_river':EquityScenario(hero,(None,),board),
        'multiway_known_turn':EquityScenario(hero,(R.known(c('KhKd')),R.known(c('QhQd'))),board[:4]),
        'weighted_river':EquityScenario(hero,(R([(c('KhKd'),1),(c('7c7d'),2),(c('AcAh'),3)]),),board),
        'narrow_overlap':EquityScenario(hero,(R([(c('KhKd'),3),(c('7c7d'),1)]),
                         R([(c('KhQd'),1),(c('QsQh'),1)])),board),
        'conflicting_rejection':conflict,
        'conflicting_joint':conflict,
    }


def execute(name: str, scenario: EquityScenario, count: int) -> tuple[EquityResult | None, int]:
    engine=EquityEngine(PokerKitEvaluator())
    if name.startswith('exact_'):
        return engine.exact(scenario),0
    try:
        result=engine.monte_carlo(scenario,samples=count,seed=SEED,
            strategy='enumerated_joint' if name=='conflicting_joint' else 'rejection',
            max_attempts=2*count if name=='conflicting_rejection' else 100*count)
        return result,result.sampling.attempts if result.sampling else 0
    except SamplingExhausted as error:
        return error.partial_result,error.attempts


def summarize(result: EquityResult | None, attempts: int, requested: int, seconds: float,
              reference: Fraction | None = None) -> dict[str, object]:
    accepted=result.outcomes if result else 0
    return {
        'seconds':seconds,'outcomes_or_accepted':accepted,'requested':requested,
        'complete':result.complete if result else False,'attempts':attempts,
        'accepted_or_outcomes_per_second':accepted/seconds,
        'rejection_rate':float(Fraction(attempts-accepted,attempts)) if attempts else None,
        'equity_fraction':str(result.equity) if result else None,
        'equity':float(result.equity) if result else None,
        'exact_reference_fraction':str(reference) if reference is not None else None,
        'absolute_error':abs(float(result.equity-reference)) if result and reference is not None else None,
        'sample_variance':result.uncertainty.sample_variance if result and result.uncertainty else None,
        'standard_error':result.uncertainty.standard_error if result and result.uncertainty else None,
        'normal_interval':result.uncertainty.normal_interval if result and result.uncertainty else None,
    }


def main() -> None:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--counts',default='1000,10000,100000')
    parser.add_argument('--child-case',choices=list(cases()))
    args=parser.parse_args()
    all_cases=cases()
    if args.child_case:
        start=perf_counter()
        result,attempts=execute(args.child_case,all_cases[args.child_case],1000)
        print(json.dumps(summarize(result,attempts,1000,perf_counter()-start)))
        return
    counts=[int(n) for n in args.counts.split(',')]
    if any(n<=0 for n in counts): parser.error('counts must be positive')
    references={name:EquityEngine(PokerKitEvaluator()).exact(scenario).equity for name,scenario in all_cases.items()}
    measured=[]
    for name,scenario in all_cases.items():
        print(f'Measuring {name}',file=sys.stderr,flush=True)
        cold_start=perf_counter()
        cold=json.loads(subprocess.check_output([sys.executable,__file__,'--child-case',name],text=True))
        cold_wall=perf_counter()-cold_start
        # Warmup independent of all timed and memory-traced sections.
        execute(name,scenario,100)
        timings=[]
        for count in ([0] if name.startswith('exact_') else counts):
            start=perf_counter()
            result,attempts=execute(name,scenario,count)
            timings.append(summarize(result,attempts,count,perf_counter()-start,references[name]))
        tracemalloc.start()
        execute(name,scenario,1000)
        _,peak=tracemalloc.get_traced_memory()
        tracemalloc.stop()
        measured.append({'case':name,'cold_process_seconds':cold_wall,'cold_request':cold,
                         'peak_traced_python_bytes_at_1000_or_exact':peak,'warm':timings})
    profiler=cProfile.Profile()
    profiler.enable()
    execute('heads_up_unknown_river',all_cases['heads_up_unknown_river'],1000)
    profiler.disable()
    output=io.StringIO()
    pstats.Stats(profiler,stream=output).strip_dirs().sort_stats('cumulative').print_stats(25)
    paths=sorted(Path('src').rglob('*.py'))
    source_hash=hashlib.sha256(b''.join(str(p).encode()+b'\0'+p.read_bytes() for p in paths)).hexdigest()
    hardware_read=subprocess.run(['sysctl','-n','machdep.cpu.brand_string','hw.model','hw.memsize'],
                                 capture_output=True,text=True)
    hardware_lines=hardware_read.stdout.splitlines()
    hardware=({'cpu':hardware_lines[0],'model':hardware_lines[1],'memory_bytes':int(hardware_lines[2])}
              if hardware_read.returncode==0 and len(hardware_lines)==3 else
              {'unavailable':hardware_read.stderr.strip()})
    result_doc={
        'python':sys.version,'platform':platform.platform(),'machine':platform.machine(),
        'hardware':hardware,
        'pokerkit':version('pokerkit'),'seed':SEED,'base_revision':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        'source_sha256':source_hash,'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'counts':counts,'repetitions':1,'warmup_samples':100,
        'workloads':measured,'profile_1000_heads_up':output.getvalue(),
    }
    print(json.dumps(result_doc,indent=2))


if __name__=='__main__': main()
