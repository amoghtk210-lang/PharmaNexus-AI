"""Validate lead input and import CSV batches atomically."""
import csv
import io
import re
from database.db import connect, insert_record, update_record, LEAD_FIELDS

FIELDS = ('organization','organization_type','contact_name','email','city','territory','product_interest','source','inquiry_text','consent_status')
FACTORS = ('intent','product_fit','engagement','business_potential')
OPTIONAL_SEED_COLUMNS = set(FACTORS) | {'score','priority'}
MAX_BYTES = 2 * 1024 * 1024
MAX_ROWS = 1000


def validate_lead(raw):
    if set(raw) - set(FIELDS) - set(FACTORS):
        raise ValueError('Unsupported lead fields')
    result = {}
    for key in FIELDS:
        value = str(raw.get(key) or '').strip()
        if len(value) > (5000 if key == 'inquiry_text' else 250):
            raise ValueError(f'{key}: text too long')
        result[key] = value or None
    for key in ('organization','city','product_interest'):
        if not result[key]:
            raise ValueError(f'{key} is required')
    result['territory'] = result['territory'] or result['city']
    result['consent_status'] = (result['consent_status'] or 'unknown').lower()
    if result['consent_status'] not in ('unknown','verified','denied'):
        raise ValueError('Consent must be unknown, verified or denied')
    if result['email'] and not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+', result['email']):
        raise ValueError('Invalid email format')
    for key in FACTORS:
        if key in raw:
            value = raw[key]
            if value is None or str(value).strip() == '':
                result[key] = None
            elif re.fullmatch(r'\d{1,3}', str(value).strip()) and 0 <= int(value) <= 100:
                result[key] = int(value)
            else:
                raise ValueError(f'{key} must be an integer from 0 to 100')
    return result


def identity(row):
    return tuple(' '.join(str(row.get(k) or '').casefold().split()) for k in ('organization','city','product_interest','email','contact_name'))


def parse_csv(content):
    """Return validated records and row errors; never write to the database."""
    if len(content) > MAX_BYTES:
        return [], ['File exceeds 2 MB']
    records, errors = [], []
    try:
        reader = csv.DictReader(io.StringIO(content.decode('utf-8-sig'), newline=''), strict=True)
        headers = reader.fieldnames or []
        if len(headers) != len(set(headers)) or set(headers) - set(FIELDS) - OPTIONAL_SEED_COLUMNS:
            return [], ['Unknown or repeated CSV column names']
        if not {'organization','city','product_interest'} <= set(headers):
            return [], ['Required columns: organization, city, product_interest']
        for i, row in enumerate(reader, 1):
            if i > MAX_ROWS:
                return [], ['Maximum 1000 records per import']
            try:
                if None in row or any(v is None for v in row.values()):
                    raise ValueError('Wrong number of columns')
                # Never trust a score or priority supplied by a spreadsheet.
                cleaned = {k:v for k,v in row.items() if k not in ('score','priority')}
                records.append(validate_lead(cleaned))
            except ValueError as exc:
                errors.append(f'CSV record {i}: {exc}')
    except (UnicodeError, csv.Error) as exc:
        return [], [f'Cannot read CSV: {exc}']
    if not records and not errors:
        errors.append('CSV has no data records')
    return records, errors


def import_leads(records, path=None):
    """Atomic batch: reject invalid inputs, skip exact identity matches."""
    records = [validate_lead(row) for row in records]
    if not records or len(records) > MAX_ROWS:
        raise ValueError('Provide 1 to 1000 records')
    inserted, skipped = 0, 0
    with connect(path) as conn:
        conn.execute('BEGIN IMMEDIATE')
        seen = {identity(dict(r)) for r in conn.execute('SELECT * FROM leads')}
        for row in records:
            key = identity(row)
            if key in seen:
                skipped += 1
                continue
            insert_record(conn, 'leads', row, LEAD_FIELDS)
            seen.add(key)
            inserted += 1
    return {'inserted': inserted, 'skipped': skipped}


def edit_lead(lead_id, raw, path=None):
    """Preserve seed scores unless qualification-relevant fields change."""
    row = validate_lead(raw)
    with connect(path) as conn:
        conn.execute('BEGIN IMMEDIATE')
        old = conn.execute('SELECT * FROM leads WHERE id=?', (lead_id,)).fetchone()
        if old is None:
            raise ValueError('Lead no longer exists')
        if row['consent_status'] != old['consent_status']:
            raise ValueError('Use Compliance Center to change recorded consent')
        for other in conn.execute('SELECT * FROM leads WHERE id<>?', (lead_id,)):
            if identity(dict(other)) == identity(row):
                raise ValueError('An identical lead already exists')
        # Until assignment/requalification workflow exists, protect assigned/history records from edits.
        if any(conn.execute(f'SELECT 1 FROM {t} WHERE lead_id=? LIMIT 1', (lead_id,)).fetchone() for t in ('assignments','interactions','opportunities','compliance_logs','notifications')):
            raise ValueError('Lead has business history; editing is deferred to the relevant workflow')
        if any(old[k] != row[k] for k in ('organization_type','product_interest','inquiry_text','source', *FACTORS) if k in row):
            row.update(score=None, priority=None)
            conn.execute("UPDATE leads SET status='New' WHERE id=? AND status='Qualified'", (lead_id,))
        return update_record(conn, 'leads', lead_id, row, LEAD_FIELDS)


def filter_leads(records, query='', city='', product='', priority='', consent=''):
    query = query.strip().casefold()
    return [r for r in records if (not query or any(query in str(r.get(k) or '').casefold() for k in ('organization','contact_name','email','city','product_interest'))) and (not city or r.get('city') == city) and (not product or r.get('product_interest') == product) and (not priority or (r.get('priority') or 'Unscored') == priority) and (not consent or r.get('consent_status') == consent)]
