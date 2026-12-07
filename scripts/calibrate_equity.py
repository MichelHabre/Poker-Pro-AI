"""Predetermined-seed calibration experiment; reports observations, not CI assertions."""

from fractions import Fraction
import hashlib
import json
from math import sqrt
from pathlib import Path
import platform
from statistics import mean
import sys

from poker_pro_ai.adapters.pokerkit_evaluator import PokerKitEvaluator
from poker_pro_ai.core.cards import parse_cards as c
from poker_pro_ai.core.equity import EquityEngine, EquityScenario
from poker_pro_ai.core.ranges import WeightedRange as R


def main() -> None:
    scenario=EquityScenario(c('AsAd'),(R([(c('KhKd'),1),(c('7c7d'),2),(c('AcAh'),3)]),),c('2c3d7h9sTc'))
    target=Fraction(5,12)
    # Independently derived population share variance: (1/6)+(3/6)*(1/4)-(5/12)^2.
    variance=Fraction(17,144)
    engine=EquityEngine(PokerKitEvaluator())
    groups=[]
    for samples in [100,1000,10000]:
        trials=[]
        errors: list[float]=[]
        normal_count=0
        hoeffding_count=0
        for seed in range(20):
            result=engine.monte_carlo(scenario,samples=samples,seed=seed)
            assert result.uncertainty is not None
            ci=result.uncertainty.normal_interval
            bound=result.uncertainty.hoeffding_interval
            errors.append(float(result.equity-target))
            normal_count+=int(ci is not None and ci[0]<=float(target)<=ci[1])
            hoeffding_count+=int(bound[0]<=float(target)<=bound[1])
            trials.append({'seed':seed,'equity':float(result.equity),'equity_fraction':str(result.equity),
                'error':float(result.equity-target),'standard_error':result.uncertainty.standard_error,
                'normal_interval':ci,'normal_covers':ci[0]<=float(target)<=ci[1] if ci else None,
                'hoeffding_covers':bound[0]<=float(target)<=bound[1]})
        groups.append({'samples':samples,'rmse':sqrt(mean(error**2 for error in errors)),
                       'theoretical_rmse':sqrt(float(variance)/samples),
                       'normal_coverage_count':normal_count,
                       'hoeffding_coverage_count':hoeffding_count,'trials':trials})
    paths=sorted(Path('src').rglob('*.py'))
    digest=hashlib.sha256(b''.join(str(p).encode()+b'\0'+p.read_bytes() for p in paths)).hexdigest()
    print(json.dumps({'target':str(target),'population_share_variance':str(variance),'seeds':list(range(20)),
          'python':sys.version,'platform':platform.platform(),'source_sha256':digest,
          'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'groups':groups},indent=2))


if __name__=='__main__': main()
