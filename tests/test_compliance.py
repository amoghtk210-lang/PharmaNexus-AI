import pytest
from database.db import init_db, create_lead, create_representative, connect, update_representative
from core import compliance as c

@pytest.fixture
def setup(tmp_path):
    p=tmp_path/'test.db'; init_db(p)
    l=create_lead(dict(organization='Demo',city='Mysuru',product_interest='Oncology',consent_status='verified',email='demo@example.invalid'),p)
    r=create_representative(dict(name='Demo Rep',territory='Mysuru',specialty='Oncology',segment='Hospital',capacity=2,available=1,authorized=1),p)
    with connect(p) as conn:
        conn.execute("UPDATE leads SET status='Assigned' WHERE id=?",(l,))
        conn.execute('INSERT INTO assignments(lead_id,rep_id) VALUES (?,?)',(l,r))
    return p,l,r

def plan(setup, channel='email', info='DEMO-ONC-01'):
    p,l,r=setup; return c.preview(l,r,channel,info,p)

def test_pass_requires_review(setup):
    p,l,r=setup; assert plan(setup)['decision']=='pending_review'; assert c.audit(p)==[]

@pytest.mark.parametrize('status',['unknown','denied'])
def test_consent(setup,status):
    p,l,r=setup; c.record_consent(l,status,'Demo','sample',True,p); assert 'consent_verified' in plan(setup)['failed']

@pytest.mark.parametrize('field',['available','authorized'])
def test_rep(setup,field):
    p,l,r=setup; update_representative(r,{field:0},p); assert 'representative_authorized' in plan(setup)['failed']

def test_no_assignment(setup):
    p,l,r=setup
    with connect(p) as conn: conn.execute("UPDATE assignments SET status='ended'")
    assert 'assigned_representative' in plan(setup)['failed']

def test_channel(setup): assert 'permitted_channel' in plan(setup,'sms')['failed']
def test_information(setup): assert 'approved_information' in plan(setup,info='wrong')['failed']
def test_review(setup):
    p,l,r=setup; rid=c.submit(plan(setup),p); assert len(c.pending(p))==1
    with pytest.raises(ValueError): c.review(rid,'Demo',True,path=p)
    assert c.review(rid,'Demo',True,True,path=p)[1]=='approved'; assert c.pending(p)==[]; assert c.metrics(p)['approved']==1
    with pytest.raises(ValueError): c.review(rid,'Demo',True,True,path=p)
def test_stale_review(setup):
    p,l,r=setup; rid=c.submit(plan(setup),p); c.record_consent(l,'denied','Demo','revoked',True,p)
    assert c.review(rid,'Demo',True,True,path=p)[1]=='blocked_on_review'; assert c.metrics(p)['blocked']==1

def test_stale_submit(setup):
    p,l,r=setup; old=plan(setup); update_representative(r,{'available':0},p)
    with pytest.raises(ValueError): c.submit(old,p)
    assert c.audit(p)==[]
def test_reject(setup):
    p,l,r=setup; rid=c.submit(plan(setup),p); assert c.review(rid,'Demo',False,True,path=p)[1]=='rejected'
def test_missing_registry(setup,monkeypatch,tmp_path):
    monkeypatch.setattr(c,'REGISTRY',tmp_path/'absent.json'); assert plan(setup)['decision']=='blocked'
def test_blocked_not_reviewable(setup):
    p,l,r=setup; rid=c.submit(plan(setup,'sms'),p)
    with pytest.raises(ValueError): c.review(rid,'Demo',True,True,path=p)
def test_consent_audit_atomic(setup):
    p,l,r=setup
    with pytest.raises(ValueError): c.record_consent(l,'denied','Demo','',True,p)
    assert plan(setup)['checks']['consent_verified']; assert c.audit(p)==[]

def test_consent_rollback(setup):
    p,l,r=setup
    with connect(p) as conn:
        conn.execute("CREATE TRIGGER fail_log BEFORE INSERT ON compliance_logs BEGIN SELECT RAISE(ABORT,'test failure'); END")
    import sqlite3
    with pytest.raises(sqlite3.IntegrityError): c.record_consent(l,'denied','Demo','revoked',True,p)
    assert plan(setup)['checks']['consent_verified']

def test_wrong_rep(setup):
    p,l,r=setup
    other=create_representative(dict(name='Other',territory='Mysuru',specialty='Oncology',segment='Hospital',capacity=2,available=1,authorized=1),p)
    assert 'assigned_representative' in c.preview(l,other,'email','DEMO-ONC-01',p)['failed']
