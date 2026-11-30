"""Demo outreach policy. No external messaging or legal compliance certification."""
import hashlib
import json
import re
from database.db import ROOT, connect
from core.assignment import norm

REGISTRY = ROOT / 'data/approved_products.json'

def _unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate registry key")
        result[key] = value
    return result

def registry():
    try:
        data = json.loads(REGISTRY.read_text(encoding='utf-8'), object_pairs_hook=_unique_pairs)
        if not isinstance(data['version'], str) or not data['version'].strip() or not isinstance(data['products'], dict):
            raise ValueError('Invalid registry')
        keys = [norm(k) for k in data['products']]
        if not all(keys) or len(keys) != len(set(keys)):
            raise ValueError('Ambiguous product registry')
        for item in data['products'].values():
            if not isinstance(item['information_id'], str) or not item['information_id'] or not isinstance(item['text'], str) or not item['text'] or not isinstance(item['channels'], list) or any(c not in ('email','meeting') for c in item['channels']):
                raise ValueError('Invalid product')
        return data
    except (OSError, ValueError, KeyError, TypeError, AttributeError, RecursionError):
        return {'version':'unavailable','products':{}}

def evaluate(conn, lead_id, rep_id, channel, information_id):
    lead = conn.execute('SELECT * FROM leads WHERE id=?',(lead_id,)).fetchone()
    if lead is None: raise ValueError('Lead not found')
    rep = conn.execute('SELECT * FROM representatives WHERE id=?',(rep_id,)).fetchone()
    if rep_id is not None and rep is None: raise ValueError('Representative not found')
    active = conn.execute("SELECT * FROM assignments WHERE lead_id=? AND status='active'",(lead_id,)).fetchone()
    catalog = registry()
    product = next((v for k,v in catalog['products'].items() if norm(k)==norm(lead['product_interest'])),None)
    checks = {
        'consent_verified': lead['consent_status']=='verified',
        'active_lead': lead['status'] in ('Assigned','Engaged','Proposal'),
        'assigned_representative': bool(rep and active and active['rep_id']==rep_id),
        'representative_authorized': bool(rep and rep['authorized']==1 and rep['available']==1 and bool(norm(lead['product_interest'])) and bool(norm(lead['territory'] or lead['city'])) and norm(rep['specialty'])==norm(lead['product_interest']) and norm(rep['territory'])==norm(lead['territory'] or lead['city'])),
        'approved_information': bool(product and information_id and product['information_id']==information_id),
        'permitted_channel': bool(product and channel in product['channels']),
        'contact_available': bool(channel!='email' or (lead['email'] and re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+', lead['email'])))
    }
    consent_revision = conn.execute("SELECT coalesce(max(id),0) FROM compliance_logs WHERE lead_id=? AND decision='consent_recorded'", (lead_id,)).fetchone()[0]
    context = dict(consent_revision=consent_revision,lead=dict(lead),rep=dict(rep) if rep else None,assignment=dict(active) if active else None,registry=catalog,channel=channel,information_id=information_id)
    token = hashlib.sha256(json.dumps(context,sort_keys=True).encode()).hexdigest()
    return dict(lead_id=lead_id,rep_id=rep_id,channel=channel,information_id=information_id,registry_version=catalog['version'],approved_text=product['text'] if product and product['information_id']==information_id else None,checks=checks,failed=[k for k,v in checks.items() if not v],decision='pending_review' if all(checks.values()) else 'blocked',token=token)

def preview(lead_id, rep_id, channel, information_id, path=None):
    with connect(path) as conn:
        conn.execute('BEGIN')
        return evaluate(conn,lead_id,rep_id,channel,information_id)

def _log(conn, result, decision, reviewer=None, note='', parent_id=None):
    reason = dict(result, note=note, parent_id=parent_id)
    return conn.execute('INSERT INTO compliance_logs(lead_id,rep_id,action,decision,reason,reviewed_by) VALUES (?,?,?,?,?,?)',(result['lead_id'],result['rep_id'],result['channel'],decision,json.dumps(reason,sort_keys=True),reviewer)).lastrowid

def submit(plan,path=None):
    """Record blocked attempts or pending requests after rechecking snapshot."""
    with connect(path) as conn:
        conn.execute('BEGIN IMMEDIATE')
        current=evaluate(conn,plan['lead_id'],plan['rep_id'],plan['channel'],plan['information_id'])
        if current!=plan: raise ValueError('Stale or altered preview; check again')
        return _log(conn,current,current['decision'])

def review(request_id, reviewer, approve, confirmed=False, note='', path=None):
    if type(request_id) is not int or request_id <= 0:
        raise ValueError("Request ID must be a positive integer")
    if confirmed is not True or type(approve) is not bool or not isinstance(reviewer,str) or not reviewer.strip() or len(reviewer)>100 or not isinstance(note,str) or len(note)>1000:
        raise ValueError('Explicit review, reviewer name and valid note required')
    with connect(path) as conn:
        conn.execute('BEGIN IMMEDIATE')
        row=conn.execute("SELECT * FROM compliance_logs WHERE id=? AND decision='pending_review'",(request_id,)).fetchone()
        if not row: raise ValueError('Pending request not found')
        for old in conn.execute("SELECT reason FROM compliance_logs WHERE decision IN ('approved','rejected','blocked_on_review')"):
            if json.loads(old['reason']).get('parent_id')==request_id: raise ValueError('Request already reviewed')
        previous=json.loads(row['reason'])
        current=evaluate(conn,row['lead_id'],row['rep_id'],row['action'],previous['information_id'])
        decision='rejected' if not approve else 'approved' if current['decision']=='pending_review' and current['token']==previous['token'] else 'blocked_on_review'
        return _log(conn,current,decision,reviewer.strip(),note,request_id),decision

def audit(path=None):
    with connect(path) as conn:
        return [dict(r) for r in conn.execute('SELECT * FROM compliance_logs ORDER BY id DESC')]

def pending(path=None):
    rows=audit(path)
    resolved={json.loads(r['reason']).get('parent_id') for r in rows if r['decision'] in ('approved','rejected','blocked_on_review')}
    return [r for r in rows if r['decision']=='pending_review' and r['id'] not in resolved]

def record_consent(lead_id,status,reviewer,evidence,confirmed=False,path=None):
    if status not in ('unknown','verified','denied') or confirmed is not True or not isinstance(reviewer,str) or not reviewer.strip() or len(reviewer)>100 or not isinstance(evidence,str) or not evidence.strip() or len(evidence)>1000:
        raise ValueError('Select a status and confirm reviewer and evidence')
    with connect(path) as conn:
        conn.execute('BEGIN IMMEDIATE')
        row=conn.execute('SELECT consent_status FROM leads WHERE id=?',(lead_id,)).fetchone()
        if not row: raise ValueError('Lead not found')
        conn.execute('UPDATE leads SET consent_status=? WHERE id=?',(status,lead_id))
        return conn.execute('INSERT INTO compliance_logs(lead_id,action,decision,reason,reviewed_by) VALUES (?,?,?,?,?)',(lead_id,'consent_update','consent_recorded',json.dumps({'old':row[0],'new':status,'evidence':evidence.strip()}),reviewer.strip())).lastrowid

def metrics(path=None):
    with connect(path) as conn:
        conn.execute('BEGIN')
        rows=[dict(r) for r in conn.execute('SELECT * FROM compliance_logs')]
        resolved={json.loads(r['reason']).get('parent_id') for r in rows if r['decision'] in ('approved','rejected','blocked_on_review')}
        return dict(unverified=conn.execute("SELECT count(*) FROM leads WHERE consent_status!='verified'").fetchone()[0],blocked=sum(r['decision'] in ('blocked','blocked_on_review') for r in rows),pending=sum(r['decision']=='pending_review' and r['id'] not in resolved for r in rows),approved=sum(r['decision']=='approved' for r in rows))
