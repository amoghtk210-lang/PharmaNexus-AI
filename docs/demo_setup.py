"""Create a separate demo database and optionally launch Streamlit.
Run from project root: python -m docs.demo_setup --run
"""
import argparse
import os
import subprocess
import sys
from pathlib import Path
from database.db import ROOT, create_lead, create_representative, list_leads, list_representatives
from database.seed import seed_db
from core.scoring import qualify_lead

SHOWCASE = 'Demo Showcase Hospital'
DEFAULT = ROOT / 'data' / 'showcase.db'


def prepare(path=DEFAULT):
    path = Path(path).resolve()
    path.parent.mkdir(parents=True, exist_ok=True)
    # Exclusive create: never reset or overwrite an existing database.
    with path.open('xb'):
        pass
    try:
        assert seed_db(path)
        lead = create_lead(dict(organization=SHOWCASE, organization_type='Hospital',
            city='Mysuru', territory='Demo Territory', product_interest='Oncology',
            contact_name='Demo Contact', email='showcase@example.invalid',
            inquiry_text='Fictional oncology portfolio inquiry; requests a demonstration.',
            source='Demo', consent_status='unknown', intent=90, product_fit=100,
            engagement=80, business_potential=85), path)
        for name in ('Demo Showcase Primary', 'Demo Showcase Backup'):
            create_representative(dict(name=name, territory='Demo Territory',
                specialty='Oncology', segment='Hospital', capacity=1,
                available=1, authorized=1), path)
        qualify_lead(lead, path=path)
    except BaseException:
        # Only remove the fresh file created by this invocation.
        path.unlink(missing_ok=True)
        raise
    return {'database':str(path), 'leads':len(list_leads(path)),
            'representatives':len(list_representatives(path)), 'showcase_lead_id':lead}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--path',type=Path,default=DEFAULT)
    p.add_argument('--reuse',action='store_true',help='Launch existing showcase database without resetting it')
    p.add_argument('--run',action='store_true',help='Launch Streamlit against this separate database')
    args=p.parse_args(); path=args.path.resolve()
    if args.reuse:
        if not path.is_file(): p.error('No existing showcase database')
    else:
        try: print(prepare(path))
        except FileExistsError: p.error('Database already exists; use --reuse or choose a new --path')
    if args.run:
        env=dict(os.environ, DATABASE_PATH=str(path))
        subprocess.run([sys.executable,'-m','streamlit','run','app.py'],cwd=ROOT,env=env,check=True)

if __name__=='__main__': main()
