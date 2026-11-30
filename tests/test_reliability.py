import json
import pytest
from core import compliance as c, opportunities as o, copilot, assignment as a, planning
from database import db
from docs.demo_setup import prepare
from docs.check_project import inspect
from docs.stress import run

@pytest.fixture
def active(tmp_path):
    p=tmp_path/'demo.db'; l=prepare(p)['showcase_lead_id']; a.approve(a.preview(path=p),True,p)
    r=next(x['rep_id'] for x in a.history(p) if x['lead_id']==l)
    o.create_opportunity(l,path=p); c.record_consent(l,'verified','Demo','Fictional evidence',True,p)
    return p,l,r

def approval(p,l,r):
    req=c.submit(c.preview(l,r,'meeting','DEMO-ONC-01',p),p)
    return c.review(req,'Demo',True,True,path=p)[0]

def test_repeat_review_string_id(active):
    p,l,r=active; req=c.submit(c.preview(l,r,'meeting','DEMO-ONC-01',p),p)
    c.review(req,'Demo',True,True,path=p)
    with pytest.raises(ValueError): c.review(str(req),'Demo',True,True,path=p)
    assert c.metrics(p)['approved']==1

def test_replay_at_saturated_engagement(active):
    p,l,r=active
    for _ in range(2): o.record_engagement(l,approval(p,l,r),'Demo',True,p)
    aid=approval(p,l,r); o.record_engagement(l,aid,'Demo',True,p)
    for other in (aid,str(aid),float(aid)):
        with pytest.raises(ValueError): o.record_engagement(l,other,'Replay',True,p)
    assert len(o.interactions(l,p))==3

def test_duplicate_registry_keys(tmp_path,monkeypatch):
    p=tmp_path/'registry.json'; p.write_text('{"version":"a","version":"b","products":{}}')
    monkeypatch.setattr(c,'REGISTRY',p); assert c.registry()['version']=='unavailable'

def test_nested_model_response(active,monkeypatch):
    p,l,r=active; monkeypatch.setenv('COPILOT_LOCAL_LLM','true')
    monkeypatch.setattr(copilot,'local_model',lambda _: '['*2000+'0'+']'*2000)
    assert copilot.generate(l,use_llm=True,path=p)['source']=='offline template'

def test_huge_value(active):
    p,l,r=active
    with pytest.raises(ValueError): o.update_opportunity(l,10**1000,path=p)
    assert o.list_opportunities(p)[0]['estimated_value'] is None

def test_null_specialist_fields():
    with pytest.raises(ValueError): planning.scenario([],[],additions=[dict(territory=None,specialty='Oncology',segment='Hospital',capacity=1)])

def test_recovery_backup(active,tmp_path):
    import sqlite3
    p,l,r=active; dest=tmp_path/'backup.db'
    with db.connect(p) as src, sqlite3.connect(dest) as target: src.backup(target)
    assert inspect(dest)==inspect(p)
    assert db.get_lead(l,dest)==db.get_lead(l,p)
    db.update_representative(r,{'available':0},p)
    assert db.get_representative(r,dest)['available']==1

def test_stress():
    assert len(run())==3
