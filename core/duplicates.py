"""Organization similarity is a review signal, not identity proof."""
import re
import unicodedata
from rapidfuzz import fuzz
from core.lead_capture import identity, validate_lead
from database.db import connect, insert_record, LEAD_FIELDS

def normalize(value):
    text=unicodedata.normalize('NFKC',str(value or '')).casefold()
    text=re.sub(r'\bmultispeciality\b|\bmulti\s+specialty\b|\bmultispecialty\b','multi speciality',text)
    text=re.sub(r'\bhosp\b','hospital',text)
    return ' '.join(re.findall(r'\w+',text))

def find_duplicates(lead, records, threshold=85, exclude_id=None):
    if not 0 <= threshold <= 100:
        raise ValueError('Threshold must be 0–100')
    name=normalize(lead.get('organization'))
    if not name:
        return []
    results=[]
    for row in records:
        if exclude_id is not None and row.get('id')==exclude_id:
            continue
        other=normalize(row.get('organization'))
        if not other:
            continue
        similarity=round(fuzz.ratio(name,other),1)
        email=normalize(lead.get('email'))
        same_email=bool(email and str(lead.get('email')).strip().casefold()==str(row.get('email') or '').strip().casefold())
        if similarity < threshold and not same_email:
            continue
        conflicts=[k for k in ('city','product_interest','contact_name','email') if lead.get(k) and row.get(k) and normalize(lead[k])!=normalize(row[k])]
        results.append({'id':row['id'],'organization':row['organization'],'city':row.get('city'),'product_interest':row.get('product_interest'),'similarity':similarity,'same_email':same_email,'conflicts':', '.join(conflicts),'exact':identity(lead)==identity(row)})
    return sorted(results,key=lambda r:(r['exact'],r['same_email'],r['similarity']),reverse=True)

def save_reviewed_lead(raw, reviewed=False, keep_separate=False, reviewed_ids=(), path=None):
    if not reviewed:
        raise ValueError('Verify extracted fields first')
    row=validate_lead(raw)
    # Re-read inside a write transaction to prevent stale duplicate checks.
    with connect(path) as conn:
        conn.execute('BEGIN IMMEDIATE')
        matches=find_duplicates(row,[dict(r) for r in conn.execute('SELECT * FROM leads')])
        if any(m['exact'] for m in matches):
            raise ValueError('Exact duplicate already exists')
        if matches and (not keep_separate or set(reviewed_ids)!= {m['id'] for m in matches}):
            raise ValueError('Review current duplicate candidates before keeping separate')
        return insert_record(conn,'leads',row,LEAD_FIELDS)
