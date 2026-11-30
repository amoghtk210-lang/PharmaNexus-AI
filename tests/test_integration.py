from pathlib import Path
import pytest
from database import db
from core import assignment as a, compliance as c, opportunities as o, copilot, scoring
from core.lead_capture import import_leads, edit_lead
from core.enrichment import extract_inquiry
from core.duplicates import save_reviewed_lead
from docs.demo_setup import prepare, SHOWCASE
from docs.check_project import inspect
from docs.benchmark_overlap import run


def approval(p,l,r,channel='meeting'):
    q=c.submit(c.preview(l,r,channel,'DEMO-ONC-01',p),p)
    aid,status=c.review(q,'Demo reviewer',True,True,path=p)
    assert status=='approved'
    return aid


def test_end_to_end(tmp_path):
    p=tmp_path/'showcase.db'; info=prepare(p); l=info['showcase_lead_id']
    assert (info['leads'],info['representatives'])==(101,12)
    a.approve(a.preview(path=p),True,p)
    primary=next(x['rep_id'] for x in a.history(p) if x['lead_id']==l)
    o.create_opportunity(l,500000,'2020-01-01',p)
    assert o.refresh_alerts(p,'2020-01-02')==1
    assert o.refresh_alerts(p,'2020-01-03')==0
    c.record_consent(l,'verified','Demo reviewer','Fictional evidence',True,p)
    aid=approval(p,l,primary,'email')
    assert copilot.generate(l,'email',approval_id=aid,path=p)['draft_allowed']
    db.update_representative(primary,{'available':0},p)
    assert not copilot.generate(l,'email',approval_id=aid,path=p)['draft_allowed']
    a.approve(a.preview('reassign',p),True,p)
    replacement=next(x['rep_id'] for x in a.history(p) if x['lead_id']==l and x['status']=='active')
    assert replacement!=primary
    new=approval(p,l,replacement)
    assert o.record_engagement(l,new,'Fictional meeting',True,p)['score']==91.5
    with pytest.raises(ValueError): o.record_engagement(l,new,'Repeat',True,p)
    o.transition(l,'Proposal','Internal proposal',True,p)
    o.transition(l,'Converted','Fictional closure',True,p)
    assert db.get_representative(replacement,p)['workload']==0
    assert db.get_lead(l,p)['status']=='Converted'
    assert 'closed' in copilot.generate(l,path=p)['next_action']
    assert inspect(p)=={'issues':[],'needs_reassignment':0}
    before=p.read_bytes()
    with pytest.raises(FileExistsError): prepare(p)
    assert p.read_bytes()==before


def test_enrichment_import_qualification(tmp_path):
    p=tmp_path/'db'; db.init_db(p)
    extracted=extract_inquiry('ABC Hospital in Mysuru requests an oncology demo.')['fields']
    lid=save_reviewed_lead(extracted,reviewed=True,path=p)
    assert import_leads([extracted],p)['skipped']==1
    assert scoring.qualify_lead(lid,path=p)['score'] is None
    assert scoring.qualify_lead(lid,dict(intent=90,product_fit=100,engagement=80,business_potential=85),p)['score']==89.5


def test_consent_reverted_still_stale(tmp_path):
    p=tmp_path/'db'; l=prepare(p)['showcase_lead_id']; a.approve(a.preview(path=p),True,p)
    r=a.history(p)[0]['rep_id']; c.record_consent(l,'verified','Demo','Evidence',True,p)
    aid=approval(p,l,r,'email'); o.create_opportunity(l,path=p)
    c.record_consent(l,'denied','Demo','Withdrawn',True,p)
    c.record_consent(l,'verified','Demo','New evidence',True,p)
    assert not copilot.generate(l,'email',approval_id=aid,path=p)['draft_allowed']
    with pytest.raises(ValueError): o.record_engagement(l,aid,'Old approval',True,p)


def test_reassignment_product_changed(tmp_path):
    p=tmp_path/'db'; l=prepare(p)['showcase_lead_id']; a.approve(a.preview(path=p),True,p)
    r=a.history(p)[0]['rep_id']; db.update_representative(r,{'specialty':'Vaccines'},p)
    assert inspect(p)['needs_reassignment']==1
    assert a.approve(a.preview('reassign',p),True,p)['assigned']==1
    assert inspect(p)['needs_reassignment']==0


def test_generic_consent_change_rejected(tmp_path):
    p=tmp_path/'db'; db.init_db(p)
    raw=dict(organization='Demo',city='Mysuru',product_interest='Oncology')
    import_leads([raw],p); l=db.list_leads(p)[0]['id']
    with pytest.raises(ValueError): edit_lead(l,dict(raw,consent_status='verified'),p)
    with pytest.raises(ValueError): db.update_lead(l,{'consent_status':'verified'},p)
    assert db.get_lead(l,p)['consent_status']=='unknown'


def test_capacity_and_env(tmp_path,monkeypatch):
    monkeypatch.setenv('DATABASE_PATH',str(tmp_path/'configured.db'))
    assert db.database_path()==tmp_path/'configured.db'
    db.init_db()
    for cap in (1.5,-1,1001,True):
        with pytest.raises(ValueError): db.create_representative({'capacity':cap})


def test_overlap():
    result=run(); r=result['results']
    assert result['leads']==100 and result['representatives']==40
    assert all(x['constraint_violations']==0 for x in r.values())
    assert r['optimal']['weighted_objective']>max(r['greedy']['weighted_objective'],r['round_robin']['weighted_objective'])


def test_bad_email_fails_policy(tmp_path):
    p=tmp_path/'db'; l=prepare(p)['showcase_lead_id']; a.approve(a.preview(path=p),True,p)
    r=a.history(p)[0]['rep_id']; c.record_consent(l,'verified','Demo','Evidence',True,p)
    with db.connect(p) as conn: conn.execute('UPDATE leads SET email=? WHERE id=?',('invalid@',l))
    assert 'contact_available' in c.preview(l,r,'email','DEMO-ONC-01',p)['failed']


def test_ambiguous_registry_fails_closed(tmp_path,monkeypatch):
    import json
    p=tmp_path/'registry.json'
    item={'information_id':'X','text':'Fictional','channels':['email']}
    p.write_text(json.dumps({'version':'demo','products':{'Oncology':item,'oncology':item}}))
    monkeypatch.setattr(c,'REGISTRY',p)
    assert c.registry()['products']=={}
