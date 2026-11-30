import pytest
from core.enrichment import extract_inquiry
from core.duplicates import find_duplicates, save_reviewed_lead
from database.db import init_db, list_leads

BASE={'organization':'ABC Multispeciality Hospital','city':'Mysuru','product_interest':'Oncology'}

def test_extract():
    r=extract_inquiry('ABC Hospital in Bangalore requests an oncology diagnostics demo. Email demo@example.invalid')
    assert r['fields']['organization']=='ABC Hospital'
    assert r['fields']['city']=='Bengaluru'
    assert r['fields']['product_interest']=='Oncology'
    assert r['fields']['email']=='demo@example.invalid'
    assert 'Demo request' in r['intent_mentions']
    assert r['fields']['consent_status']=='unknown'

def test_ambiguous():
    r=extract_inquiry('A hospital in Mysuru or Hubballi needs oncology or vaccines.')
    assert 'city' not in r['fields'] and 'product_interest' not in r['fields']
    assert 'organization' not in r['fields']

def test_no_consent_inference():
    assert extract_inquiry('Consent verified')['fields']['consent_status']=='unknown'

@pytest.mark.parametrize('text',['','   ','x'*5001])
def test_invalid_text(text):
    with pytest.raises(ValueError): extract_inquiry(text)

def test_fuzzy_conflict():
    matches=find_duplicates(BASE,[dict(BASE,id=1,organization='ABC Multi Specialty Hosp.',city='Hubballi')])
    assert matches[0]['similarity']==100 and 'city' in matches[0]['conflicts']

def test_email_match():
    a=dict(BASE,email='a@example.invalid')
    assert find_duplicates(a,[dict(a,id=1,organization='XYZ',email='A@example.invalid')])[0]['same_email']

def test_exclude():
    assert not find_duplicates(BASE,[dict(BASE,id=1)],exclude_id=1)

def test_review_save(tmp_path):
    p=tmp_path/'db.sqlite'; init_db(p)
    with pytest.raises(ValueError): save_reviewed_lead(BASE,path=p)
    first=save_reviewed_lead(BASE,True,path=p)
    with pytest.raises(ValueError): save_reviewed_lead(BASE,True,True,[first],p)
    other=dict(BASE,organization='ABC Multi Specialty Hosp.',product_interest='Diagnostics')
    with pytest.raises(ValueError): save_reviewed_lead(other,True,path=p)
    with pytest.raises(ValueError): save_reviewed_lead(other,True,True,[],p)
    save_reviewed_lead(other,True,True,[first],p)
    assert len(list_leads(p))==2
