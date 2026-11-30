import sqlite3
import pytest
from database.db import init_db, list_leads, get_dashboard_metrics, delete_lead, connect
from database.seed import seed_db
from core.lead_capture import validate_lead, parse_csv, import_leads, edit_lead, filter_leads

BASE = dict(organization='Demo Test', city='Mysuru', product_interest='Diagnostics')
@pytest.fixture
def db(tmp_path):
    p=tmp_path/'test.db'; init_db(p); return p

def test_defaults():
    r=validate_lead(BASE); assert r['consent_status']=='unknown' and r['territory']=='Mysuru'
@pytest.mark.parametrize('patch',[{'organization':' '},{'email':'bad'},{'consent_status':'yes'},{'intent':'101'},{'engagement':'2.5'},{'score':90}])
def test_invalid(patch):
    with pytest.raises(ValueError): validate_lead(BASE|patch)

def test_import_and_repeat(db):
    assert import_leads([BASE, BASE],db)=={'inserted':1,'skipped':1}
    assert import_leads([BASE],db)['skipped']==1
    assert get_dashboard_metrics(db)['unscored']==1

def test_atomic_validation(db):
    with pytest.raises(ValueError): import_leads([BASE,BASE|{'city':''}],db)
    assert not list_leads(db)

def test_csv():
    rows, errors=parse_csv(b'organization,city,product_interest,score,priority\nDemo,Mysuru,Diagnostics,99,High\n')
    assert not errors and 'score' not in rows[0] and 'priority' not in rows[0]
@pytest.mark.parametrize('data',[b'x\n1',b'organization,city,product_interest\nDemo,Mysuru',b'\xff',b'organization,city,product_interest\n',b'organization,city,product_interest,city\nA,B,C,D',b'organization,city,product_interest\n"broken'])
def test_bad_csv(data):
    assert parse_csv(data)[1]

def test_edit_search_delete(db):
    import_leads([BASE],db); lead=list_leads(db)[0]
    edit_lead(lead['id'],BASE|{'city':'Hubballi'},db)
    assert len(filter_leads(list_leads(db),'demo',city='Hubballi',priority='Unscored'))==1
    assert not filter_leads(list_leads(db),'missing')
    assert delete_lead(lead['id'],db)
    assert get_dashboard_metrics(db)['total_leads']==0

def test_seed_preserved(db):
    seed_db(db); old=list_leads(db)[0]
    raw={k:old[k] for k in ('organization','city','product_interest','organization_type','contact_name','email','territory','source','inquiry_text','consent_status')}
    edit_lead(old['id'],raw|{'contact_name':'Edited'},db)
    assert list_leads(db)[0]['score']==old['score']
    edit_lead(old['id'],raw|{'product_interest':'Other'},db)
    assert list_leads(db)[0]['score'] is None

def test_history_protected(db):
    import_leads([BASE],db); i=list_leads(db)[0]['id']
    with connect(db) as conn: conn.execute('INSERT INTO interactions(lead_id,event_type) VALUES (?,?)',(i,'inquiry'))
    with pytest.raises(ValueError): edit_lead(i,BASE,db)
    with pytest.raises(sqlite3.IntegrityError): delete_lead(i,db)
