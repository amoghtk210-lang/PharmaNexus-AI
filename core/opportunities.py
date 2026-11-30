"""Local sales lifecycle. All engagement is fictional; no messages are sent."""
import json
import math
from datetime import date
from database.db import connect
from core import compliance
from core.scoring import score_lead

ACTIVE = ('Assigned', 'Engaged', 'Proposal')
CLOSED = ('Converted', 'Closed lost')
EVENTS = {'meeting': 10, 'email': 5}


def _lead(conn, lead_id):
    row = conn.execute('SELECT * FROM leads WHERE id=?', (lead_id,)).fetchone()
    if row is None:
        raise ValueError('Lead not found')
    return dict(row)


def _opportunity(conn, lead_id):
    row = conn.execute('SELECT * FROM opportunities WHERE lead_id=?', (lead_id,)).fetchone()
    if row is None:
        raise ValueError('Create an opportunity first')
    return dict(row)


def _deadline(value):
    if value is None or value == '':
        return None
    if not isinstance(value, str):
        raise ValueError('Use YYYY-MM-DD')
    try:
        parsed = date.fromisoformat(value)
    except ValueError:
        raise ValueError('Use a valid YYYY-MM-DD date') from None
    if parsed.isoformat() != value:
        raise ValueError('Use YYYY-MM-DD')
    return value


def _value(value):
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 <= value <= 1e15 or not math.isfinite(value):
        raise ValueError('Estimated value must be a finite nonnegative number up to 1e15')
    return value


def _note(value):
    if not isinstance(value, str) or not value.strip() or len(value) > 1000:
        raise ValueError('Provide a note of 1–1000 characters')
    return value.strip()


def _notify(conn, lead_id, message, category):
    return conn.execute('INSERT INTO notifications(lead_id,message,category) VALUES (?,?,?)', (lead_id,message,category)).lastrowid


def create_opportunity(lead_id, estimated_value=None, follow_up_date=None, path=None):
    value, deadline = _value(estimated_value), _deadline(follow_up_date)
    with connect(path) as conn:
        conn.execute('BEGIN IMMEDIATE')
        lead = _lead(conn, lead_id)
        if lead['status'] not in ACTIVE:
            raise ValueError('Qualify and assign the lead first')
        if not conn.execute("SELECT 1 FROM assignments WHERE lead_id=? AND status='active'", (lead_id,)).fetchone():
            raise ValueError('Active assignment required')
        if conn.execute('SELECT 1 FROM opportunities WHERE lead_id=?', (lead_id,)).fetchone():
            raise ValueError('Opportunity already exists')
        return conn.execute('INSERT INTO opportunities(lead_id,stage,estimated_value,follow_up_date,last_activity) VALUES (?,?,?,?,CURRENT_TIMESTAMP)', (lead_id,lead['status'],value,deadline)).lastrowid


def update_opportunity(lead_id, estimated_value=None, follow_up_date=None, path=None):
    value, deadline = _value(estimated_value), _deadline(follow_up_date)
    with connect(path) as conn:
        conn.execute('BEGIN IMMEDIATE')
        lead = _lead(conn, lead_id); _opportunity(conn, lead_id)
        if lead['status'] not in ACTIVE:
            raise ValueError('Opportunity is closed or inactive')
        conn.execute('UPDATE opportunities SET estimated_value=?,follow_up_date=? WHERE lead_id=?', (value,deadline,lead_id))


def _approval(conn, lead_id, approval_id):
    if type(approval_id) is not int or approval_id <= 0:
        raise ValueError("Approval ID must be a positive integer")
    row = conn.execute("SELECT * FROM compliance_logs WHERE id=? AND lead_id=? AND decision='approved'", (approval_id,lead_id)).fetchone()
    if not row:
        raise ValueError('Current approved compliance review required')
    previous = json.loads(row['reason'])
    current = compliance.evaluate(conn,lead_id,row['rep_id'],row['action'],previous['information_id'])
    if current['decision'] != 'pending_review' or current['token'] != previous['token']:
        raise ValueError('Approval is stale or blocked; obtain a new review')
    for event in conn.execute("SELECT notes FROM interactions WHERE lead_id=? AND event_type IN ('email','meeting')", (lead_id,)):
        try:
            if json.loads(event['notes']).get('approval_id') == approval_id:
                raise ValueError('Approval already used')
        except (json.JSONDecodeError, TypeError, AttributeError):
            continue
    return row['action']


def record_engagement(lead_id, approval_id, note, confirmed=False, path=None):
    """Record one simulated completed interaction, not a send operation."""
    note = _note(note)
    if confirmed is not True:
        raise ValueError('Confirm the simulated interaction')
    with connect(path) as conn:
        conn.execute('BEGIN IMMEDIATE')
        lead = _lead(conn,lead_id); _opportunity(conn,lead_id)
        if lead['status'] not in ACTIVE:
            raise ValueError('Opportunity is not active')
        channel = _approval(conn,lead_id,approval_id)
        if channel not in EVENTS:
            raise ValueError('Unsupported interaction channel')
        # Unknown remains unknown; only known engagement changes.
        if lead['engagement'] is not None:
            lead['engagement'] = min(100,lead['engagement']+EVENTS[channel])
        result = score_lead(lead)
        stage = 'Engaged' if lead['status']=='Assigned' else lead['status']
        conn.execute('UPDATE leads SET engagement=?,score=?,priority=?,status=? WHERE id=?', (lead['engagement'],result['score'],result['priority'],stage,lead_id))
        conn.execute('UPDATE opportunities SET stage=?,last_activity=CURRENT_TIMESTAMP WHERE lead_id=?', (stage,lead_id))
        conn.execute('INSERT INTO interactions(lead_id,event_type,notes) VALUES (?,?,?)', (lead_id,channel,json.dumps({'note':note,'approval_id':approval_id})))
        _notify(conn,lead_id,f'Simulated {channel} recorded; priority recalculated','interaction')
        return dict(result,stage=stage)


def transition(lead_id, stage, note, confirmed=False, path=None):
    """Internal pipeline updates only; proposal does not send anything."""
    note = _note(note)
    if confirmed is not True:
        raise ValueError('Confirm the internal stage update')
    with connect(path) as conn:
        conn.execute('BEGIN IMMEDIATE')
        lead = _lead(conn,lead_id); _opportunity(conn,lead_id)
        allowed = {'Assigned':('Closed lost',),'Engaged':('Proposal','Closed lost'),'Proposal':CLOSED}
        if stage not in allowed.get(lead['status'],()):
            raise ValueError('Invalid lifecycle transition')
        conn.execute('UPDATE leads SET status=? WHERE id=?',(stage,lead_id))
        conn.execute('UPDATE opportunities SET stage=?,last_activity=CURRENT_TIMESTAMP,closed_reason=?,follow_up_date=CASE WHEN ? THEN NULL ELSE follow_up_date END WHERE lead_id=?',(stage,note if stage in CLOSED else None,stage in CLOSED,lead_id))
        conn.execute('INSERT INTO interactions(lead_id,event_type,notes) VALUES (?,?,?)',(lead_id,'stage_update',json.dumps({'stage':stage,'note':note})))
        if stage in CLOSED:
            conn.execute("UPDATE assignments SET status='ended',ended_at=CURRENT_TIMESTAMP WHERE lead_id=? AND status='active'",(lead_id,))
        _notify(conn,lead_id,f'Opportunity stage: {stage}','opportunity')


def list_opportunities(path=None):
    with connect(path) as conn:
        return [dict(r) for r in conn.execute('SELECT o.*,l.organization,l.score,l.priority,l.status AS lead_status FROM opportunities o JOIN leads l ON l.id=o.lead_id ORDER BY o.id')]


def interactions(lead_id,path=None):
    with connect(path) as conn:
        return [dict(r) for r in conn.execute('SELECT * FROM interactions WHERE lead_id=? ORDER BY id DESC',(lead_id,))]


def refresh_alerts(path=None,today=None):
    today = _deadline(today) if today is not None else date.today().isoformat()
    if not today: raise ValueError('Date required')
    with connect(path) as conn:
        conn.execute('BEGIN IMMEDIATE')
        rows=conn.execute("SELECT o.lead_id,o.follow_up_date FROM opportunities o JOIN leads l ON l.id=o.lead_id WHERE l.status IN ('Assigned','Engaged','Proposal') AND o.follow_up_date < ?",(today,)).fetchall()
        count=0
        for row in rows:
            message=f"Follow-up overdue: {row['follow_up_date']}"
            if not conn.execute("SELECT 1 FROM notifications WHERE lead_id=? AND category='overdue' AND message=?",(row['lead_id'],message)).fetchone():
                _notify(conn,row['lead_id'],message,'overdue'); count+=1
        return count


def notifications(path=None, unread_only=False):
    with connect(path) as conn:
        return [dict(r) for r in conn.execute('SELECT n.*,l.organization FROM notifications n LEFT JOIN leads l ON l.id=n.lead_id '+('WHERE n.is_read=0 ' if unread_only else '')+'ORDER BY n.id DESC')]


def mark_read(notification_id,path=None):
    with connect(path) as conn:
        return conn.execute('UPDATE notifications SET is_read=1 WHERE id=?',(notification_id,)).rowcount==1


def metrics(path=None,today=None):
    today = _deadline(today) if today is not None else date.today().isoformat()
    with connect(path) as conn:
        conn.execute('BEGIN')
        stages={r[0]:r[1] for r in conn.execute('SELECT status,count(*) FROM leads GROUP BY status')}
        row=conn.execute("SELECT count(*) total, count(CASE WHEN l.status IN ('Assigned','Engaged','Proposal') THEN 1 END) active, count(CASE WHEN l.status IN ('Assigned','Engaged','Proposal') AND o.follow_up_date < ? THEN 1 END) overdue, coalesce(sum(CASE WHEN l.status IN ('Assigned','Engaged','Proposal') THEN o.estimated_value END),0) pipeline_value, coalesce(sum(CASE WHEN l.status='Converted' THEN o.estimated_value END),0) converted_estimate FROM opportunities o JOIN leads l ON l.id=o.lead_id",(today,)).fetchone()
        return dict(row, stages=stages, unread=conn.execute('SELECT count(*) FROM notifications WHERE is_read=0').fetchone()[0])
