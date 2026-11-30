import pytest
from core.scoring import score_lead, qualify_lead, qualify_batch, WEIGHTS
from database.db import init_db, create_lead, get_lead, connect, get_dashboard_metrics

def factors(n): return dict.fromkeys(WEIGHTS,n)

@pytest.mark.parametrize('value,priority',[(0,'Low'),(44,'Low'),(45,'Medium'),(74,'Medium'),(75,'High'),(100,'High')])
def test_boundaries(value,priority):
    r=score_lead(factors(value)); assert r['score']==value and r['priority']==priority

def test_contributions():
    r=score_lead(dict(intent=90,product_fit=100,engagement=80,business_potential=85))
    assert r['score']==89.5 and list(r['contributions'].values())==[31.5,25,16,17]

def test_missing():
    r=score_lead(dict(intent=100,product_fit=0))
    assert r['score'] is None and r['priority'] is None and r['data_completeness']==50
    assert (r['lower_bound'],r['upper_bound'],r['weighted_coverage'])==(35,75,60)
    assert score_lead({})['upper_bound']==100

@pytest.mark.parametrize('bad',[-1,101,True,1.5,'50'])
def test_invalid(bad):
    with pytest.raises(ValueError): score_lead(factors(bad))

def test_persistence(tmp_path):
    p=tmp_path/'test.db'; init_db(p); i=create_lead({'organization':'Demo'},p)
    qualify_lead(i,factors(80),p); assert get_lead(i,p)['status']=='Qualified'
    assert get_dashboard_metrics(p)['high_priority']==1
    qualify_lead(i,factors(None),p); row=get_lead(i,p)
    assert row['status']=='New' and row['score'] is None and row['priority'] is None
    assert get_dashboard_metrics(p)['unscored']==1

def test_batch_and_stage(tmp_path):
    p=tmp_path/'test.db'; init_db(p)
    a=create_lead({'organization':'A',**factors(70)},p); b=create_lead({'organization':'B'},p); c=create_lead({'organization':'C',**factors(80)},p)
    with connect(p) as conn: conn.execute("UPDATE leads SET status='Engaged' WHERE id=?",(c,))
    assert qualify_batch(p)=={'qualified':1,'incomplete':1,'skipped':1}
    assert get_lead(a,p)['score']==70 and get_lead(b,p)['score'] is None and get_lead(c,p)['status']=='Engaged'
    with pytest.raises(ValueError): qualify_lead(c,factors(100),p)

def test_atomic_rollback(tmp_path):
    p=tmp_path/'test.db'; init_db(p); a=create_lead({'organization':'A',**factors(70)},p); create_lead({'organization':'B',**factors(1.5)},p)
    with pytest.raises(ValueError): qualify_batch(p)
    assert get_lead(a,p)['score'] is None
