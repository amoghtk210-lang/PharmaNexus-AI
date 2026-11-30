import json
from database.seed import generate_records
from core.planning import coverage, scenario

def run():
    raw, reps=generate_records()
    leads=[dict(l,id=i) for i,l in enumerate(raw,1)]
    reps=[dict(r,id=i,workload=0) for i,r in enumerate(reps,1)]
    gaps=coverage(leads,reps)
    additions=[dict(territory=g['territory'],specialty=g['product'],segment='Hospital',capacity=g['gap']) for g in gaps if g['gap'] and g['territory'] and g['product']]
    result=scenario(leads,reps,additions=additions)
    return dict(baseline=result['baseline'],simulated=result['simulated'],new_specialists=len(additions),added_slots=sum(a['capacity'] for a in additions),initial_gap=sum(g['gap'] for g in gaps),remaining_gap=sum(g['gap'] for g in result['coverage']))
if __name__=='__main__': print(json.dumps(run(),indent=2))
