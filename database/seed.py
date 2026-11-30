"""Explicit, repeat-safe initialization of a fresh demo database."""
import csv
import random
from database.db import ROOT, connect, init_db, insert_record, LEAD_FIELDS, REP_FIELDS

CITIES = ['Bengaluru','Mysuru','Shivamogga','Mangaluru','Hubballi']
PRODUCTS = ['Oncology','Diagnostics','Cardiology','Vaccines']
SEGMENTS = ['Hospital','Laboratory','Distributor','Clinic','Research institution']

def generate_records():
    rng = random.Random(42)
    leads, reps = [], []
    for i in range(100):
        city = CITIES[i % 5]
        segment = SEGMENTS[(i // 5) % 5]
        product = PRODUCTS[(i // 3) % 4]
        intent, fit, engagement, potential = [rng.choice(range(20,101,10)) for _ in range(4)]
        score = round(.35*intent + .25*fit + .20*engagement + .20*potential, 2)
        leads.append(dict(organization=f'Demo {segment} {i+1:03}', organization_type=segment,
            contact_name=f'Demo contact {i+1:03}', email=f'lead{i+1:03}@example.invalid', city=city, territory=city,
            product_interest=product, source=rng.choice(['Conference','Website','Webinar','Field sales']),
            inquiry_text=f'Fictional inquiry about {product}.', intent=intent, product_fit=fit,
            engagement=engagement, business_potential=potential, score=score,
            priority='High' if score>=75 else 'Medium' if score>=45 else 'Low',
            consent_status=rng.choice(['verified','unknown','denied'])))
    for i in range(10):
        reps.append(dict(name=f'Demo Rep {i+1:02}', territory=CITIES[i%5], specialty=PRODUCTS[i%4],
            segment=SEGMENTS[i%5], capacity=12, available=int(i!=9), authorized=1))
    return leads, reps

def seed_db(path=None):
    init_db(path)
    leads, reps = generate_records()
    with connect(path) as conn:
        conn.execute('BEGIN IMMEDIATE')
        # Never silently add demo records to an existing database.
        tables = ('leads','representatives','assignments','interactions','opportunities','compliance_logs','notifications')
        if any(conn.execute(f'SELECT EXISTS(SELECT 1 FROM {t})').fetchone()[0] for t in tables):
            return False
        for lead in leads:
            insert_record(conn,'leads',lead,LEAD_FIELDS)
        for rep in reps:
            insert_record(conn,'representatives',rep,REP_FIELDS)
    return True

def export_csv():
    for name, records in zip(('sample_leads.csv','sample_reps.csv'), generate_records()):
        with (ROOT/'data'/name).open('w',newline='',encoding='utf-8') as file:
            writer = csv.DictWriter(file,fieldnames=list(records[0]))
            writer.writeheader()
            writer.writerows(records)

if __name__ == '__main__':
    export_csv()
    print('Seeded 100 leads and 10 representatives.' if seed_db() else 'Existing records detected; database unchanged.')
