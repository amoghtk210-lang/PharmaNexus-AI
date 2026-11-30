"""Deterministic synthetic load test; no persistent database writes."""
import json
from collections import Counter
from time import perf_counter
from database.seed import generate_records
from core.assignment import allocate, eligible, metrics


def run():
    raw, pool = generate_records()
    results=[]
    for n in (100, 500, 1000):
        leads=[dict(raw[i%len(raw)],id=i+1,organization=f'Stress lead {i+1}') for i in range(n)]
        reps=[dict(r,id=i+1,workload=i%3) for i,r in enumerate(pool*(n//100))]
        by_l={l['id']:l for l in leads}; by_r={r['id']:r for r in reps}
        runs={}
        for method in ('round_robin','greedy','optimal'):
            start=perf_counter(); rows=allocate(leads,reps,method=method); elapsed=perf_counter()-start
            assigned=[r for r in rows if r['rep_id'] is not None]; loads=Counter(r['rep_id'] for r in assigned)
            violations=sum(not eligible(by_l[r['lead_id']],by_r[r['rep_id']]) for r in assigned)+sum(loads[r['id']]>r['capacity']-r['workload'] for r in reps)+len(rows)-len({r['lead_id'] for r in rows})
            runs[method]=dict(metrics(rows),violations=violations,seconds=round(elapsed,4))
        assert all(r['violations']==0 for r in runs.values())
        assert runs['optimal']['weighted_objective']>=max(runs[m]['weighted_objective'] for m in ('greedy','round_robin'))-0.0001
        results.append(dict(leads=n,representatives=len(reps),results=runs))
    return results

if __name__=='__main__': print(json.dumps(run(),indent=2))
