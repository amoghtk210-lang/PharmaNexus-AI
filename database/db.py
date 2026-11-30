"""SQLite access layer. All writes use transactions and bound parameters."""
import os
import json
from dotenv import dotenv_values
import sqlite3
from pathlib import Path
from contextlib import contextmanager

ROOT = Path(__file__).resolve().parents[1]

def database_path():
    path = Path(os.getenv('DATABASE_PATH') or dotenv_values(ROOT / '.env').get('DATABASE_PATH') or 'data/pharmanexus.db')
    return path if path.is_absolute() else ROOT / path

@contextmanager
def connect(path=None):
    path = Path(path) if path is not None else database_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA foreign_keys = ON')
    try:
        with conn:
            yield conn
    finally:
        conn.close()

def init_db(path=None):
    with connect(path) as conn:
        conn.executescript((ROOT / 'database/schema.sql').read_text(encoding='utf-8'))

LEAD_FIELDS = frozenset('organization organization_type contact_name email city territory product_interest source inquiry_text intent product_fit engagement business_potential score priority consent_status'.split())
REP_FIELDS = frozenset('name territory specialty segment capacity available authorized'.split())

def validate_fields(values, allowed):
    if not values or set(values) - allowed:
        raise ValueError('Empty data or unsupported fields')

def insert_record(conn, table, values, allowed):
    validate_fields(values, allowed)
    columns = ', '.join(values)
    placeholders = ', '.join('?' for _ in values)
    return conn.execute(f'INSERT INTO {table} ({columns}) VALUES ({placeholders})', tuple(values.values())).lastrowid

def create_lead(values, path=None):
    with connect(path) as conn:
        return insert_record(conn, 'leads', values, LEAD_FIELDS)

def create_representative(values, path=None):
    validate_rep(values)
    with connect(path) as conn:
        return insert_record(conn, 'representatives', values, REP_FIELDS)

def list_leads(path=None):
    with connect(path) as conn:
        return [dict(r) for r in conn.execute('SELECT * FROM leads ORDER BY id')]

def get_lead(lead_id, path=None):
    with connect(path) as conn:
        row = conn.execute('SELECT * FROM leads WHERE id=?', (lead_id,)).fetchone()
        return dict(row) if row else None

def list_representatives(path=None):
    with connect(path) as conn:
        return [dict(r) for r in conn.execute('''SELECT r.*, (SELECT count(*) FROM assignments a WHERE a.rep_id=r.id AND a.status='active') AS workload FROM representatives r ORDER BY r.id''')]

def get_representative(rep_id, path=None):
    return next((r for r in list_representatives(path) if r['id']==rep_id), None)

def update_record(conn, table, record_id, values, allowed):
    validate_fields(values, allowed)
    setters = ', '.join(f'{key}=?' for key in values)
    return conn.execute(f'UPDATE {table} SET {setters} WHERE id=?', (*values.values(), record_id)).rowcount == 1

def update_lead(lead_id, values, path=None):
    with connect(path) as conn:
        conn.execute('BEGIN IMMEDIATE')
        old = conn.execute('SELECT * FROM leads WHERE id=?', (lead_id,)).fetchone()
        if old is None: return False
        if 'consent_status' in values and values['consent_status'] != old['consent_status']:
            raise ValueError('Use Compliance Center to change recorded consent')
        if any(k in values and values[k] != old[k] for k in ('intent','product_fit','engagement','business_potential','product_interest','organization_type','inquiry_text','source')):
            if old['status'] not in ('New','Qualified'):
                raise ValueError('Use the lifecycle workflow to update active leads')
            values = dict(values, score=None, priority=None)
            conn.execute("UPDATE leads SET status='New' WHERE id=?", (lead_id,))
        return update_record(conn, 'leads', lead_id, values, LEAD_FIELDS)

def validate_rep(values):
    if 'capacity' in values and (type(values['capacity']) is not int or not 0 <= values['capacity'] <= 1000):
        raise ValueError('Capacity must be an integer from 0 to 1000')
    for key in ('available','authorized'):
        if key in values and (type(values[key]) is not int or values[key] not in (0,1)):
            raise ValueError(f'{key} must be 0 or 1')

def update_representative(rep_id, values, path=None):
    validate_rep(values)
    with connect(path) as conn:
        conn.execute('BEGIN IMMEDIATE')
        if 'capacity' in values:
            load = conn.execute("SELECT count(*) FROM assignments WHERE rep_id=? AND status='active'", (rep_id,)).fetchone()[0]
            if values['capacity'] < load:
                raise ValueError('Capacity cannot be below active workload')
        return update_record(conn, 'representatives', rep_id, values, REP_FIELDS)

def delete_lead(lead_id, path=None):
    with connect(path) as conn:
        return conn.execute('DELETE FROM leads WHERE id=?', (lead_id,)).rowcount == 1

def delete_representative(rep_id, path=None):
    with connect(path) as conn:
        return conn.execute('DELETE FROM representatives WHERE id=?', (rep_id,)).rowcount == 1

def get_dashboard_metrics(path=None):
    with connect(path) as conn:
        row = conn.execute('''SELECT count(*) AS total_leads,
        count(CASE WHEN score>=75 THEN 1 END) AS high_priority,
        count(CASE WHEN score IS NULL THEN 1 END) AS unscored,
        count(CASE WHEN EXISTS (SELECT 1 FROM assignments a WHERE a.lead_id=l.id AND a.status='active') THEN 1 END) AS assigned,
        count(CASE WHEN status NOT IN ('Converted','Closed lost') AND NOT EXISTS (SELECT 1 FROM assignments a WHERE a.lead_id=l.id AND a.status='active') THEN 1 END) AS pending
        FROM leads l''').fetchone()
        return dict(row)
