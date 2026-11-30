"""Run from project root: python -m docs.benchmark. Never changes your live DB."""
from tempfile import TemporaryDirectory
from pathlib import Path
import json
from database.seed import seed_db
from core.scoring import qualify_batch
from core.assignment import compare, allocate, metrics

def run():
    with TemporaryDirectory() as tmp:
        path=Path(tmp)/'benchmark.db'
        seed_db(path); qualify_batch(path)
        original=compare(path)
    leads=[dict(id=i,organization=f'Demo {i}',city='Mysuru',territory='Mysuru',product_interest='Oncology',organization_type=segment,score=score) for i,segment,score in [(1,'Hospital',90),(2,'Clinic',80)]]
    reps=[dict(id=i,name=f'Rep {i}',territory='Mysuru',specialty='Oncology',segment='Hospital',capacity=1,workload=0,available=1,authorized=1) for i in (1,2)]
    relationships=[('demo 2','mysuru',1)]
    controlled={m:metrics(allocate(leads,reps,relationships,m)) for m in ('round_robin','greedy','optimal')}
    return {'original_dataset':original,'controlled_overlap':controlled}

if __name__=='__main__':
    print(json.dumps(run(),indent=2))
