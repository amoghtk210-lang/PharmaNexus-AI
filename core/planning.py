"""Read-only decision support; scenarios cannot be approved or written to SQLite."""
from collections import defaultdict
from datetime import date
from database.db import connect
from core.assignment import snapshot, allocate, metrics, norm, eligible, compatibility, owner_suitable


def coverage(leads, reps):
    groups = defaultdict(list)
    for lead in leads:
        groups[norm(lead['territory'] or lead['city']), norm(lead['product_interest'])].append(lead)
    result = []
    for (territory, product), rows in sorted(groups.items()):
        matching = [r for r in reps if territory and product and norm(r['territory']) == territory and norm(r['specialty']) == product]
        ready = [r for r in matching if r['available'] == 1 and r['authorized'] == 1]
        slots = sum(max(0,r['capacity']-r['workload']) for r in ready)
        result.append(dict(territory=territory, product=product, demand=len(rows), specialists=len(matching), ready_specialists=len(ready), free_slots=slots, gap=max(0,len(rows)-slots), high_priority=sum(l['score']>=75 for l in rows), reason='No configured specialist' if not matching else 'No available authorized specialist' if not ready else 'Insufficient capacity' if slots<len(rows) else 'Covered'))
    return result


def scenario(leads, reps, relationships=(), changes=None, additions=()):
    copies = [dict(r) for r in reps]
    changes = changes or {}
    if set(changes)-{r['id'] for r in copies}: raise ValueError('Unknown representative')
    for r in copies:
        for key,value in changes.get(r['id'],{}).items():
            if key not in ('capacity','available'): raise ValueError('Unsupported scenario change')
            if type(value) is not int or (key=='capacity' and not r['workload']<=value<=1000) or (key=='available' and value not in (0,1)): raise ValueError('Invalid scenario value')
            r[key]=value
    for a in additions:
        if not all(isinstance(a.get(k),str) and a[k].strip() for k in ('territory','specialty','segment')) or type(a.get('capacity')) is not int or not 1<=a['capacity']<=1000: raise ValueError('Invalid hypothetical specialist')
        copies.append(dict(id=max([r['id'] for r in copies]+[0])+1,name='Hypothetical specialist '+str(len(copies)+1),territory=a['territory'],specialty=a['specialty'],segment=a['segment'],capacity=a['capacity'],workload=0,available=1,authorized=1))
    baseline=allocate(leads,reps,relationships)
    simulated=allocate(leads,copies,relationships)
    return dict(baseline=metrics(baseline), simulated=metrics(simulated), coverage=coverage(leads,copies), rows=simulated)


def counterfactual(leads,reps,relationships,lead_id,rep_id):
    """Force one eligible match, optimize remaining slots using frozen original scores."""
    l=next((x for x in leads if x['id']==lead_id),None); r=next((x for x in reps if x['id']==rep_id),None)
    if l is None or r is None: raise ValueError('Unknown lead or representative')
    if not eligible(l,r): raise ValueError('Alternative is ineligible or has no capacity')
    baseline=allocate(leads,reps,relationships)
    # Keep workload contribution frozen: reduce capacity slots without changing ratio by
    # solving on original slot matrix directly, with one reserved slot removed.
    import numpy as np
    from scipy.optimize import linear_sum_assignment
    rest=[x for x in leads if x['id']!=lead_id]
    slots=[p for p in reps if p['available'] and p['authorized'] for _ in range(min(len(rest),max(0,p['capacity']-p['workload']-(p['id']==rep_id))))]
    cost=np.full((len(rest),len(slots)+len(rest)),1e6); cost[:,len(slots):]=0
    for i,x in enumerate(rest):
        for j,p in enumerate(slots):
            if eligible(x,p): cost[i,j]=-compatibility(x,p,relationships)[0]*(1+x['score']/100)
    ri,ci=linear_sum_assignment(cost)
    forced_score,points=compatibility(l,r,relationships)
    forced=forced_score*(1+l['score']/100)-sum(cost[i,j] for i,j in zip(ri,ci))
    chosen=next(x for x in baseline if x['lead_id']==lead_id)
    return dict(original_representative=chosen['representative'], alternative=r['name'], alternative_match=forced_score, contributions=points, original_objective=metrics(baseline)['weighted_objective'], forced_objective=round(float(forced),4), objective_loss=round(metrics(baseline)['weighted_objective']-float(forced),4), forced_assigned=1+sum(bool(cost[i,j]<0) for i,j in zip(ri,ci)))


def risks(conn,today=None):
    today=today or date.today().isoformat()
    reps={r['id']:dict(r) for r in conn.execute('SELECT * FROM representatives')}
    rows=[]
    for x in conn.execute("SELECT l.*,o.follow_up_date,a.rep_id FROM leads l LEFT JOIN opportunities o ON o.lead_id=l.id LEFT JOIN assignments a ON a.lead_id=l.id AND a.status='active' WHERE l.status IN ('Assigned','Engaged','Proposal')"):
        l=dict(x); reasons=[]
        if l['rep_id'] not in reps or not owner_suitable(l,reps[l['rep_id']]): reasons.append('Assignment needs review')
        if l['consent_status']!='verified': reasons.append('Permission not verified')
        if l['follow_up_date'] and l['follow_up_date']<today: reasons.append('Follow-up overdue')
        if not l['follow_up_date']: reasons.append('No follow-up scheduled')
        if l['score'] is None: reasons.append('Qualification incomplete')
        rows.append(dict(lead_id=l['id'],organization=l['organization'],stage=l['status'],priority=l['priority'],risk='Attention' if reasons else 'No listed flags',flags='; '.join(reasons),flag_count=len(reasons)))
    return sorted(rows,key=lambda x:(-x['flag_count'],x['lead_id']))


def read_context(path=None):
    with connect(path) as conn:
        conn.execute('BEGIN')
        leads,reps,relationships,_=snapshot(conn,'new')
        return leads,reps,relationships,risks(conn)
