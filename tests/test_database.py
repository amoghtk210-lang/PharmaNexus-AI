import sqlite3
import pytest
from database.db import *
from database.seed import seed_db, generate_records

@pytest.fixture
def path(tmp_path):
    p=tmp_path/'test.db'
    init_db(p)
    return p

def test_tables(path):
    with connect(path) as c:
        names={r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    assert names=={'leads','representatives','assignments','interactions','opportunities','compliance_logs','notifications'}

def test_seed(path):
    assert seed_db(path)
    assert len(list_leads(path))==100
    assert len(list_representatives(path))==10
    assert not seed_db(path)
    assert len(list_leads(path))==100

def test_lead_crud(path):
    i=create_lead({'organization':'Test Hospital'},path)
    assert get_lead(i,path)['organization']=='Test Hospital'
    assert update_lead(i,{'city':'Mysuru'},path)
    assert get_lead(i,path)['city']=='Mysuru'
    assert delete_lead(i,path)
    assert get_lead(i,path) is None

def test_rep_crud(path):
    i=create_representative(generate_records()[1][0],path)
    assert get_representative(i,path)['workload']==0
    assert update_representative(i,{'available':0},path)
    assert get_representative(i,path)['available']==0
    assert delete_representative(i,path)
    assert get_representative(i,path) is None

def test_invalid_score(path):
    with pytest.raises(sqlite3.IntegrityError):
        create_lead({'organization':'Test','score':101},path)

def test_unsupported_field(path):
    with pytest.raises(ValueError):
        create_lead({'organization':'Test','status':'Assigned'},path)

def test_foreign_key(path):
    with pytest.raises(sqlite3.IntegrityError):
        with connect(path) as c:
            c.execute("INSERT INTO interactions(lead_id,event_type) VALUES(999,'test')")

def test_unique_assignment_and_history(path):
    seed_db(path)
    with connect(path) as c:
        c.execute('INSERT INTO assignments(lead_id,rep_id) VALUES(1,1)')
    with pytest.raises(sqlite3.IntegrityError):
        with connect(path) as c:
            c.execute('INSERT INTO assignments(lead_id,rep_id) VALUES(1,2)')
    with pytest.raises(sqlite3.IntegrityError):
        delete_lead(1,path)
    assert list_representatives(path)[0]['workload']==1
    with pytest.raises(ValueError):
        update_representative(1,{'capacity':0},path)

def test_dashboard(path):
    seed_db(path)
    m=get_dashboard_metrics(path)
    assert m['total_leads']==100 and m['assigned']==0 and m['pending']==100
    assert m['high_priority']==sum(r['score']>=75 for r in list_leads(path))

def test_parameter_binding(path):
    name="O'Brien; DROP TABLE leads;"
    i=create_lead({'organization':name},path)
    assert get_lead(i,path)['organization']==name

def test_seed_preserves_existing(path):
    create_lead({'organization':'Existing'},path)
    assert not seed_db(path)
    assert len(list_leads(path))==1
