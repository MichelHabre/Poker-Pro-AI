"""Bounded, workload-specific cProfile attribution; overlapping inclusive costs."""
import cProfile
from functools import partial
from hashlib import sha256
import json
from pathlib import Path
import pstats
from typing import Any, cast
from collections.abc import Callable
from time import perf_counter

from poker_pro_ai.core.game_actions import ActionKind
from poker_pro_ai.core.hand_replay import dump_private_replay, load_private_replay
from scripts.benchmark_betting import command
from scripts.hand_workloads import ENGINE, new_hand, passive, take


def main() -> None:
    root = new_hand()
    actor = root.betting.snapshot.table.actor
    assert actor is not None
    final = passive(root)
    text = dump_private_replay(ENGINE,final).text
    assert text is not None
    long = root
    for _ in range(90):
        long = take(long,ActionKind.RAISE,long.betting.highest_outstanding+long.betting.info.last_full_increment)
    jobs: dict[str, tuple[Callable[[], object], int]] = {'checkdown':(partial(passive,root),20),
            'observation':(partial(ENGINE.observe,root,actor),100),
            'json_replay':(partial(load_private_replay,ENGINE,text),20),
            'raise_after_90':(partial(take,long,ActionKind.RAISE,long.betting.highest_outstanding+long.betting.info.last_full_increment),3)}
    profiles = {}
    for name,(job,count) in jobs.items():
        profile = cProfile.Profile()
        start = perf_counter();profile.enable()
        for _ in range(count):job()
        profile.disable();elapsed=perf_counter()-start
        stats=cast(Any,pstats.Stats(profile))
        # pstats exposes a dynamically typed mapping. Extract its documented tuple fields.
        rows=[]
        for (path,line,function),(primitive,calls,exclusive,cumulative,_) in stats.stats.items():
            rows.append({'file':path,'line':line,'function':function,'primitive_calls':primitive,
                         'calls':calls,'exclusive_seconds':exclusive,'cumulative_seconds':cumulative})
        profiles[name]={'operations':count,'profile_wall_seconds':elapsed,
                        'total_profile_seconds':stats.total_tt,
                        'rows':sorted(rows,key=lambda r:float(str(r['cumulative_seconds'])),reverse=True)}
    paths=[*Path('src/poker_pro_ai/core').glob('*.py'),Path('scripts/profile_full_hand.py')]
    print(json.dumps({'source':command('git','rev-parse','HEAD'),
      'sha256':{str(p):sha256(p.read_bytes()).hexdigest() for p in paths},
      'methodology':'cProfile single process, default GC, actual evaluator; inclusive attribution overlaps; profiled wall times are not benchmarks; tuple copies attributed within callers',
      'profiles':profiles},indent=2))

if __name__=='__main__':main()
