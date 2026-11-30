"""Explainable qualification; incomplete evidence never becomes a final score."""
from database.db import connect

WEIGHTS = {'intent':35, 'product_fit':25, 'engagement':20, 'business_potential':20}

def score_lead(lead):
    contributions = {}
    for key, weight in WEIGHTS.items():
        value = lead.get(key)
        if value is None:
            contributions[key] = None
        elif type(value) is not int or not 0 <= value <= 100:
            raise ValueError(f'{key} must be an integer from 0 to 100 or unknown')
        else:
            contributions[key] = round(value * weight / 100, 2)
    missing = [k for k,v in contributions.items() if v is None]
    coverage = sum(WEIGHTS[k] for k in WEIGHTS if k not in missing)
    subtotal = round(sum(v for v in contributions.values() if v is not None),2)
    score = None if missing else subtotal
    priority = None if score is None else 'High' if score >= 75 else 'Medium' if score >= 45 else 'Low'
    return dict(score=score, priority=priority, contributions=contributions, missing=missing,
                data_completeness=100-25*len(missing), weighted_coverage=coverage,
                lower_bound=subtotal, upper_bound=round(subtotal+100-coverage,2))

def _qualify(conn, row, factors=None):
    if row['status'] not in ('New','Qualified'):
        raise ValueError('Only New or Qualified leads may be qualified here')
    row = dict(row)
    if factors is not None:
        if set(factors) != set(WEIGHTS):
            raise ValueError('Supply all four factors; use None for unknown')
        row.update(factors)
    result = score_lead(row)
    status = 'New' if result['score'] is None else 'Qualified'
    conn.execute('UPDATE leads SET intent=?,product_fit=?,engagement=?,business_potential=?,score=?,priority=?,status=? WHERE id=?',
                 (*(row[k] for k in WEIGHTS), result['score'],result['priority'],status,row['id']))
    return dict(result, id=row['id'], status=status)

def qualify_lead(lead_id, factors=None, path=None):
    with connect(path) as conn:
        conn.execute('BEGIN IMMEDIATE')
        row = conn.execute('SELECT * FROM leads WHERE id=?',(lead_id,)).fetchone()
        if row is None:
            raise ValueError('Lead not found')
        return _qualify(conn,row,factors)

def qualify_batch(path=None):
    """Recompute eligible leads atomically; preserve later pipeline stages."""
    with connect(path) as conn:
        conn.execute('BEGIN IMMEDIATE')
        rows = conn.execute("SELECT * FROM leads WHERE status IN ('New','Qualified') ORDER BY id").fetchall()
        results = [_qualify(conn,row) for row in rows]
        return {'qualified':sum(r['score'] is not None for r in results),
                'incomplete':sum(r['score'] is None for r in results),
                'skipped':conn.execute("SELECT count(*) FROM leads WHERE status NOT IN ('New','Qualified')").fetchone()[0]}
