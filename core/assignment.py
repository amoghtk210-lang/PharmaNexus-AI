"""Local demo: capacity-constrained assignment, explicit approval and audit history."""
import hashlib
import json
from collections import Counter
import numpy as np
from scipy.optimize import linear_sum_assignment
from database.db import connect

WEIGHTS = dict(product=40, territory=25, workload=20, segment=10, relationship=5)

def norm(v):
    return str(v or '').strip().casefold()

def owner_suitable(lead, rep):
    return (rep['available'] == 1 and rep['authorized'] == 1
            and bool(norm(lead['territory'] or lead['city']))
            and norm(lead['territory'] or lead['city']) == norm(rep['territory'])
            and bool(norm(lead['product_interest']))
            and norm(lead['product_interest']) == norm(rep['specialty']))

def eligible(lead, rep):
    return (rep['available'] == 1 and rep['authorized'] == 1
            and rep['capacity'] > rep['workload']
            and bool(norm(lead['territory'] or lead['city']))
            and norm(lead['territory'] or lead['city']) == norm(rep['territory'])
            and bool(norm(lead['product_interest']))
            and norm(lead['product_interest']) == norm(rep['specialty']))

def compatibility(lead, rep, relationships=()):
    factors = dict(product=100 if norm(lead['product_interest']) == norm(rep['specialty']) else 0,
                   territory=100 if norm(lead['territory'] or lead['city']) == norm(rep['territory']) else 0,
                   workload=100*max(0, 1-rep['workload']/rep['capacity']) if rep['capacity'] else 0,
                   segment=100 if norm(lead['organization_type']) == norm(rep['segment']) else 0,
                   relationship=100 if (norm(lead['organization']), norm(lead['city']), rep['id']) in relationships else 0)
    points = {k:round(v*WEIGHTS[k]/100, 6) for k,v in factors.items()}
    return round(sum(points.values()),6), points

def allocate(leads, reps, relationships=(), method='optimal'):
    """Maximize priority-weighted compatibility on a frozen workload snapshot."""
    if method not in ('optimal','greedy','round_robin'):
        raise ValueError('Unknown method')
    leads = sorted(leads,key=lambda l:(-l['score'],l['id']))
    reps = sorted(reps,key=lambda r:r['id'])
    n = len(leads)
    if n > 1000 or sum(min(n,max(0,r['capacity']-r['workload'])) for r in reps if r['available'] and r['authorized']) > 10000:
        raise ValueError('Demo optimizer limit: 1000 leads and 10000 eligible capacity slots')
    slots = [r for r in reps for _ in range(min(n,max(0,r['capacity']-r['workload']))) if r['available'] and r['authorized']]
    matches = {(l['id'],r['id']):compatibility(l,r,relationships) for l in leads for r in reps if eligible(l,r)}
    def utility(l,r):
        return matches[l['id'],r['id']][0]*(1+l['score']/100)
    selected = {}
    if n and method == 'optimal':
        costs = np.full((n,len(slots)+n), 1e6)
        costs[:,len(slots):] = 0
        for i,l in enumerate(leads):
            for j,r in enumerate(slots):
                if (l['id'],r['id']) in matches:
                    costs[i,j] = -utility(l,r)
        rows,cols = linear_sum_assignment(costs)
        selected = {leads[i]['id']:slots[j] for i,j in zip(rows,cols) if j<len(slots) and costs[i,j]<0}
    elif n:
        remaining = Counter(r['id'] for r in slots)
        cursor = 0
        for l in leads:
            choices = [r for r in reps if remaining[r['id']] and (l['id'],r['id']) in matches]
            if not choices: continue
            if method == 'greedy':
                r = max(choices,key=lambda r:utility(l,r))
            else:
                indices = [(cursor+k)%len(reps) for k in range(len(reps))]
                j = next(j for j in indices if reps[j] in choices)
                r = reps[j]; cursor = (j+1)%len(reps)
            selected[l['id']] = r; remaining[r['id']] -= 1
    result = []
    for l in leads:
        r = selected.get(l['id'])
        if r:
            score,points = matches[l['id'],r['id']]
            result.append(dict(lead_id=l['id'], organization=l['organization'], rep_id=r['id'], representative=r['name'], match_score=score, utility=round(utility(l,r),6), reason=json.dumps(points,sort_keys=True), previous_assignment=l.get('previous_assignment')))
        else:
            reason = 'Eligible capacity allocated elsewhere' if any((l['id'],r['id']) in matches for r in reps) else 'No eligible representative with remaining capacity'
            result.append(dict(lead_id=l['id'], organization=l['organization'], rep_id=None, representative=None, match_score=None, utility=0, reason=reason, previous_assignment=l.get('previous_assignment')))
    return result

def snapshot(conn, mode, high_priority_only=False):
    if mode not in ('new','reassign'): raise ValueError('Unknown mode')
    reps = [dict(r) for r in conn.execute("SELECT r.*, (SELECT count(*) FROM assignments a WHERE a.rep_id=r.id AND a.status='active') workload FROM representatives r ORDER BY id")]
    if mode=='new':
        query = "SELECT l.* FROM leads l WHERE l.status='Qualified' AND l.score IS NOT NULL AND NOT EXISTS (SELECT 1 FROM assignments a WHERE a.lead_id=l.id AND a.status='active') ORDER BY l.id"
    else:
        query = "SELECT l.*, a.id previous_assignment, a.rep_id previous_rep FROM leads l JOIN assignments a ON a.lead_id=l.id AND a.status='active' JOIN representatives r ON r.id=a.rep_id WHERE l.status IN ('Assigned','Engaged','Proposal') AND l.score IS NOT NULL ORDER BY l.id"
    leads = [dict(r) for r in conn.execute(query)]
    if mode == 'reassign':
        by_id = {r['id']:r for r in reps}
        leads = [l for l in leads if not owner_suitable(l, by_id[l['previous_rep']])]
   
    if high_priority_only:
        leads = [
            lead for lead in leads
            if lead['score'] is not None
            and lead['score'] >= 75
        ]


    relationships = sorted({(norm(r[0]),norm(r[1]),r[2]) for r in conn.execute('SELECT l.organization,l.city,a.rep_id FROM assignments a JOIN leads l ON l.id=a.lead_id')})
    
    token = hashlib.sha256(
        json.dumps(
            [mode, high_priority_only, leads, reps, relationships],
            sort_keys=True
        ).encode()
    ).hexdigest()

    return leads,reps,relationships,token


def preview(mode='new', path=None, high_priority_only=False):
    with connect(path) as conn:
        conn.execute('BEGIN')
        leads, reps, relationships, token = snapshot(
            conn, mode, high_priority_only
        )
        return dict(
            mode=mode,
            high_priority_only=high_priority_only,
            token=token,
            rows=allocate(leads, reps, relationships)
        )


def metrics(rows):
    assigned = [r for r in rows if r['rep_id'] is not None]
    return dict(assigned=len(assigned),unassigned=len(rows)-len(assigned),total_compatibility=round(sum(r['match_score'] for r in assigned),4),weighted_objective=round(sum(r['utility'] for r in assigned),4))

def compare(path=None):
    with connect(path) as conn:
        conn.execute('BEGIN')
        leads,reps,relationships,_ = snapshot(conn,'new')
        return {m:metrics(allocate(leads,reps,relationships,m)) for m in ('round_robin','greedy','optimal')}

def approve(plan, confirmed=False, path=None):
    if confirmed is not True: raise ValueError('Manager confirmation required')
    with connect(path) as conn:
        conn.execute('BEGIN IMMEDIATE')
        
        high_priority_only = plan.get('high_priority_only', False)

        if type(high_priority_only) is not bool:
            raise ValueError('Invalid priority filter')

        leads, reps, relationships, token = snapshot(
            conn, plan['mode'], high_priority_only
        )

        if token != plan['token']: raise ValueError('Preview is stale; generate a new plan')
        rows = allocate(leads,reps,relationships)
        if rows != plan['rows']: raise ValueError('Plan differs from current recommendation')
        for r in rows:
            if r['rep_id'] is None: continue
            if r['previous_assignment'] is not None:
                conn.execute("UPDATE assignments SET status='ended', ended_at=CURRENT_TIMESTAMP WHERE id=?",(r['previous_assignment'],))
            conn.execute('INSERT INTO assignments(lead_id,rep_id,match_score,reason) VALUES (?,?,?,?)',(r['lead_id'],r['rep_id'],r['match_score'],r['reason']))
            conn.execute("UPDATE leads SET status='Assigned' WHERE id=? AND status='Qualified'",(r['lead_id'],))
            conn.execute("UPDATE opportunities SET stage='Assigned' WHERE lead_id=? AND stage='Qualified'",(r['lead_id'],))
            conn.execute('INSERT INTO notifications(lead_id,message,category) VALUES (?,?,?)',(r['lead_id'],f"Assignment approved: {r['representative']}",'assignment'))
        return metrics(rows)

def history(path=None):
    with connect(path) as conn:
        return [dict(r) for r in conn.execute('SELECT a.*,l.organization,r.name representative FROM assignments a JOIN leads l ON l.id=a.lead_id JOIN representatives r ON r.id=a.rep_id ORDER BY a.id DESC')]
