import sqlite3
import pytest
from database.db import init_db,create_lead,create_representative,connect,get_lead,get_representative,get_dashboard_metrics,update_representative
from core import opportunities as o, compliance as c
from core.scoring import qualify_lead
from core.assignment import preview,approve

@pytest.fixture
def setup(tmp_path):
    p=tmp_path/'demo.db'; init_db(p)
    l=create_lead(dict(organization='Demo Hospital',organization_type='Hospital',city='Mysuru',product_interest='Oncology',consent_status='verified',email='demo@example.invalid',intent=90,product_fit=100,engagement=80,business_potential=85),p)
    r=create_representative(dict(name='Demo Rep',territory='Mysuru',specialty='Oncology',segment='Hospital',capacity=1,available=1,authorized=1),p)
    qualify_lead(l,path=p); approve(preview(path=p),True,p)
    return p,l,r

def approval(p,l,r,channel='meeting'):
    req=c.submit(c.preview(l,r,channel,'DEMO-ONC-01',p),p)
    aid,status=c.review(req,'Demo reviewer',True,True,path=p)
    assert status=='approved'; return aid

def test_create_update(setup):
    p,l,r=setup; o.create_opportunity(l,500,'2026-01-01',p)
    with pytest.raises(ValueError): o.create_opportunity(l,path=p)
    o.update_opportunity(l,900,'2026-02-01',p)
    assert o.list_opportunities(p)[0]['estimated_value']==900
    assert o.metrics(p)['pipeline_value']==900

@pytest.mark.parametrize('value,deadline', [(-1,None),(float('nan'),None),(0,'2026-02-30'),(0,'20260101')])
def test_invalid_metadata(setup,value,deadline):
    p,l,r=setup
    with pytest.raises(ValueError): o.create_opportunity(l,value,deadline,p)
    assert o.list_opportunities(p)==[]

def test_unassigned(tmp_path):
    p=tmp_path/'db'; init_db(p); l=create_lead({'organization':'Demo'},p)
    with pytest.raises(ValueError): o.create_opportunity(l,path=p)

def test_engagement_and_rescore(setup):
    p,l,r=setup; o.create_opportunity(l,path=p); aid=approval(p,l,r)
    result=o.record_engagement(l,aid,'Demo meeting',True,p)
    assert result['score']==91.5 and get_lead(l,p)['engagement']==90
    assert get_lead(l,p)['status']==o.list_opportunities(p)[0]['stage']=='Engaged'
    assert len(o.interactions(l,p))==1
    with pytest.raises(ValueError): o.record_engagement(l,aid,'Repeat',True,p)

def test_missing_approval(setup):
    p,l,r=setup; o.create_opportunity(l,path=p)
    with pytest.raises(ValueError): o.record_engagement(l,999,'Demo',True,p)
    assert o.interactions(l,p)==[]

@pytest.mark.parametrize('change',['consent','availability'])
def test_stale_approval(setup,change):
    p,l,r=setup; o.create_opportunity(l,path=p); aid=approval(p,l,r)
    if change=='consent': c.record_consent(l,'denied','Demo','revoked',True,p)
    else: update_representative(r,{'available':0},p)
    with pytest.raises(ValueError): o.record_engagement(l,aid,'Demo',True,p)
    assert get_lead(l,p)['status']=='Assigned'

def test_unknown_preserved(setup):
    p,l,r=setup; o.create_opportunity(l,path=p)
    with connect(p) as conn: conn.execute('UPDATE leads SET engagement=NULL WHERE id=?',(l,))
    result=o.record_engagement(l,approval(p,l,r),'Demo',True,p)
    assert result['score'] is None and get_lead(l,p)['engagement'] is None

def test_lifecycle_release(setup):
    p,l,r=setup; o.create_opportunity(l,1000,'2026-01-01',p)
    with pytest.raises(ValueError): o.transition(l,'Converted','Too early',True,p)
    o.record_engagement(l,approval(p,l,r),'Demo',True,p)
    o.transition(l,'Proposal','Internal stage',True,p)
    o.transition(l,'Converted','Fictional win',True,p)
    assert get_representative(r,p)['workload']==0
    assert get_dashboard_metrics(p)['pending']==0
    assert o.metrics(p)['converted_estimate']==1000 and o.metrics(p)['pipeline_value']==0
    assert o.list_opportunities(p)[0]['follow_up_date'] is None
    with connect(p) as conn: assert conn.execute('SELECT status FROM assignments').fetchone()[0]=='ended'
    with pytest.raises(ValueError): o.transition(l,'Proposal','Reopen',True,p)

def test_lost_release(setup):
    p,l,r=setup; o.create_opportunity(l,path=p); o.transition(l,'Closed lost','Demo reason',True,p)
    assert get_representative(r,p)['workload']==0
    assert o.list_opportunities(p)[0]['closed_reason']=='Demo reason'

def test_alerts(setup):
    p,l,r=setup; o.create_opportunity(l,0,'2026-01-01',p)
    assert o.refresh_alerts(p,'2026-01-01')==0
    assert o.refresh_alerts(p,'2026-01-02')==1
    assert o.refresh_alerts(p,'2026-01-03')==0
    n=next(n for n in o.notifications(p) if n['category']=='overdue')
    assert o.mark_read(n['id'],p)
    assert o.refresh_alerts(p,'2026-01-04')==0
    assert n['id'] not in [a['id'] for a in o.notifications(p,True)]
    o.update_opportunity(l,0,'2026-02-01',p)
    assert o.metrics(p,'2026-01-04')['overdue']==0
    assert o.refresh_alerts(p,'2026-02-02')==1
    o.transition(l,'Closed lost','Demo',True,p)
    assert o.metrics(p,'2026-02-03')['overdue']==0

def test_rollback(setup):
    p,l,r=setup; o.create_opportunity(l,path=p); aid=approval(p,l,r)
    with connect(p) as conn: conn.execute("CREATE TRIGGER fail_alert BEFORE INSERT ON notifications BEGIN SELECT RAISE(ABORT,'test'); END")
    with pytest.raises(sqlite3.IntegrityError): o.record_engagement(l,aid,'Demo',True,p)
    assert get_lead(l,p)['status']=='Assigned' and o.interactions(l,p)==[]
    with pytest.raises(sqlite3.IntegrityError): o.transition(l,'Closed lost','Demo',True,p)
    assert get_representative(r,p)['workload']==1
