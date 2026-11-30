import pytest
from core import planning as p, assignment as a
from database.db import connect, update_representative
from docs.demo_setup import prepare
from docs.benchmark_planning import run
from test_assignment import lead, rep

@pytest.mark.parametrize('reps,reason,gap', [([], 'No configured specialist',2),([rep(1,available=0)],'No available authorized specialist',2),([rep(1)],'Insufficient capacity',1),([rep(1,capacity=2)],'Covered',0)])
def test_gap(reps,reason,gap):
    g=p.coverage([lead(1),lead(2)],reps)[0]
    assert (g['reason'],g['gap'])==(reason,gap)

def test_scenario_readonly(tmp_path):
    db=tmp_path/'demo.db'; prepare(db); before=db.read_bytes()
    leads,reps,rel,_=p.read_context(db)
    result=p.scenario(leads,reps,rel,{reps[0]['id']:{'available':0}})
    assert result['simulated']['assigned']<=result['baseline']['assigned']
    assert db.read_bytes()==before and reps[0]['available']==1

@pytest.mark.parametrize('change',[{'capacity':-1},{'available':2},{'authorized':1},{'capacity':1.2}])
def test_invalid(change):
    with pytest.raises(ValueError): p.scenario([lead(1)],[rep(1)],changes={1:change})

def test_counterfactual():
    leads=[lead(1,90),lead(2,80,'Clinic')]; reps=[rep(1),rep(2)]; rel=[('demo 2','mysuru',1)]
    r=p.counterfactual(leads,reps,rel,1,1)
    assert r['objective_loss']==9 and r['forced_assigned']==2
    assert p.counterfactual(leads,reps,rel,1,2)['objective_loss']==0
    with pytest.raises(ValueError): p.counterfactual(leads,[rep(1,available=0)],rel,1,1)

def test_single_counterfactual():
    assert p.counterfactual([lead(1)],[rep(1)],(),1,1)['objective_loss']==0

def test_risk(tmp_path):
    db=tmp_path/'demo.db'; lid=prepare(db)['showcase_lead_id']; a.approve(a.preview(path=db),True,db)
    from core.opportunities import create_opportunity
    create_opportunity(lid,100,'2020-01-01',db)
    with connect(db) as c:
        r=next(x for x in p.risks(c,'2020-01-02') if x['lead_id']==lid)
        assert 'Follow-up overdue' in r['flags'] and 'Permission not verified' in r['flags']
    rid=next(x['rep_id'] for x in a.history(db) if x['lead_id']==lid)
    update_representative(rid,{'available':0},db)
    with connect(db) as c:
        assert 'Assignment needs review' in next(x for x in p.risks(c) if x['lead_id']==lid)['flags']

def test_benchmark():
    r=run(); assert r['baseline']['assigned']==43 and r['simulated']['assigned']==100 and r['remaining_gap']==0
