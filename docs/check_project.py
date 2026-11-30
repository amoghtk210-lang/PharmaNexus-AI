"""Check project dependencies and database consistency, without modifying data."""
import importlib
import importlib.metadata as metadata
import json
from database.db import connect, database_path, ROOT
from core.assignment import snapshot
from core.scoring import score_lead


def inspect(path):
    if not path.is_file(): raise ValueError('Database does not exist; initialize it first')
    with connect(path) as conn:
        conn.execute('BEGIN')
        issues=[]
        for row in conn.execute('PRAGMA foreign_key_check'): issues.append(f'Foreign key: {tuple(row)}')
        for row in conn.execute('PRAGMA integrity_check'):
            if row[0]!='ok': issues.append(row[0])
        for row in conn.execute('SELECT * FROM leads'):
            l=dict(row)
            try: scored=score_lead(l)
            except ValueError as exc: issues.append(f"Lead {l['id']}: {exc}"); continue
            if l['score'] is not None and (l['score']!=scored['score'] or l['priority']!=scored['priority']): issues.append(f"Lead {l['id']}: stored score inconsistent")
        checks={
            'stage_mismatch':"SELECT count(*) FROM opportunities o JOIN leads l ON l.id=o.lead_id WHERE o.stage<>l.status",
            'closed_active_assignments':"SELECT count(*) FROM assignments a JOIN leads l ON l.id=a.lead_id WHERE a.status='active' AND l.status IN ('Converted','Closed lost')",
            'active_stage_without_assignment':"SELECT count(*) FROM leads l WHERE l.status IN ('Assigned','Engaged','Proposal') AND NOT EXISTS (SELECT 1 FROM assignments a WHERE a.lead_id=l.id AND a.status='active')",
            'over_capacity':"SELECT count(*) FROM representatives r WHERE r.capacity < (SELECT count(*) FROM assignments a WHERE a.rep_id=r.id AND a.status='active')"}
        for k,q in checks.items():
            n=conn.execute(q).fetchone()[0]
            if n: issues.append(f'{k}: {n}')
        affected,*_=snapshot(conn,'reassign')
        return dict(issues=issues, needs_reassignment=len(affected))


def dependencies():
    packages={'streamlit':'streamlit','pandas':'pandas','numpy':'numpy','scipy':'scipy','rapidfuzz':'rapidfuzz','plotly':'plotly','python-dotenv':'dotenv','requests':'requests','pytest':'pytest'}
    result={}
    for distribution,module in packages.items():
        try:
            importlib.import_module(module)
            result[distribution]=metadata.version(distribution)
        except Exception as exc: result[distribution]=f'UNAVAILABLE: {type(exc).__name__}'
    return result

if __name__=='__main__':
    print(json.dumps({'dependencies':dependencies(),'database':inspect(database_path()) if database_path().is_file() else 'not initialized'},indent=2))
