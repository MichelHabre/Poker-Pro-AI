"""Profile the selected trusted boundary on equivalent declared work, not latency."""
import cProfile
import json
import pstats
from typing import Any,cast

from scripts.benchmark_readiness import fingerprint,jobs_for
from scripts.readiness_workloads import Execution


def main() -> None:
    jobs=jobs_for(Execution('trusted'));profiles={}
    for name,count in [('complete_checkdown_actual_prepared_root',20),
      ('legal_via_actor_observation',100),('json_parse_and_replay_actual_final_state_only',20),
      ('branch_raise_history_90',3)]:
        job=jobs[name];prof=cProfile.Profile();prof.enable()
        for _ in range(count):job()
        prof.disable();stats=cast(Any,pstats.Stats(prof))
        rows=[]
        for (path,line,function),(primitive,calls,exclusive,cumulative,_) in stats.stats.items():
            rows.append({'file':path,'line':line,'function':function,'calls':calls,
                         'exclusive_seconds':exclusive,'cumulative_seconds':cumulative})
        profiles[name]={'operations':count,'total_exclusive_seconds':stats.total_tt,
          'rows':sorted(rows,key=lambda r:float(str(r['cumulative_seconds'])),reverse=True)}
    print(json.dumps({**fingerprint(),'profiles':profiles,
      'methodology':'cProfile, equivalent workload/actual evaluator; cumulative costs overlap, recursive attribution may exceed total; not benchmark latency'},indent=2))

if __name__=='__main__':main()
