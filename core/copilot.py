"""Read-only copilot: deterministic decisions, optional local LLM composition."""
import json
import os
import re
from datetime import date
import requests
from database.db import connect
from core import compliance, opportunities
from core.assignment import norm

MODES = ('summary', 'meeting', 'email')
URL = 'http://127.0.0.1:11434/api/chat'


def context(lead_id, path=None, approval_id=None):
    with connect(path) as conn:
        conn.execute('BEGIN')
        lead = conn.execute('SELECT * FROM leads WHERE id=?', (lead_id,)).fetchone()
        if not lead:
            raise ValueError('Lead not found')
        lead = dict(lead)
        rep = conn.execute("SELECT r.* FROM representatives r JOIN assignments a ON a.rep_id=r.id WHERE a.lead_id=? AND a.status='active'", (lead_id,)).fetchone()
        op = conn.execute('SELECT * FROM opportunities WHERE lead_id=?', (lead_id,)).fetchone()
        product = next(((k,v) for k,v in compliance.registry()['products'].items() if norm(k)==norm(lead['product_interest'])), None)
        checks = {}
        if product:
            for channel in ('email','meeting'):
                checks[channel] = compliance.evaluate(conn, lead_id, rep['id'] if rep else None, channel, product[1]['information_id'])
        approval_channel = None
        if approval_id is not None and op:
            try:
                approval_channel = opportunities._approval(conn, lead_id, approval_id)
            except (ValueError, KeyError, TypeError):
                pass
        count = conn.execute("SELECT count(*) FROM interactions WHERE lead_id=? AND event_type IN ('email','meeting')", (lead_id,)).fetchone()[0]
        return dict(lead=lead, rep=dict(rep) if rep else None, opportunity=dict(op) if op else None, product=product, checks=checks, approval_channel=approval_channel, interaction_count=count)


def next_action(c, today=None):
    l,r,o = c['lead'],c['rep'],c['opportunity']
    if l['status'] in opportunities.CLOSED:
        return 'Review closed opportunity history; no outreach.'
    if l['score'] is None or l['status']=='New':
        return 'Complete or review lead qualification.'
    if not r:
        return 'Request an eligible representative assignment.'
    if not r['available'] or not r['authorized'] or norm(r['specialty'])!=norm(l['product_interest']) or norm(r['territory'])!=norm(l['territory'] or l['city']):
        return 'Review representative eligibility and request reassignment.'
    if not o:
        return 'Create an internal opportunity record.'
    if l['consent_status']!='verified':
        return 'Review contact permission internally; do not initiate outreach.'
    if not any(x['decision']=='pending_review' for x in c['checks'].values()):
        return 'Resolve configured compliance restrictions before outreach.'
    if o['follow_up_date'] and o['follow_up_date'] < (today or date.today().isoformat()):
        return 'Review overdue follow-up internally and obtain current compliance review.'
    if c['approval_channel']:
        return 'Review the current simulated approval and prepare for human verification; no sending.'
    return 'Request a fresh compliance review for a permitted channel.'


def fact_bank(c, mode):
    """Only controlled facts go to the model. No raw names, notes or inquiry text."""
    l,o = c['lead'],c['opportunity']
    stage = l['status'] if l['status'] in ('New','Qualified','Assigned','Engaged','Proposal','Converted','Closed lost') else 'Unknown'
    score = l['score']
    score_text = f'{score:g}/100' if isinstance(score,(int,float)) and 0<=score<=100 else 'unknown'
    consent = l['consent_status'] if l['consent_status'] in ('verified','unknown','denied') else 'unknown'
    category = c['product'][0] if c['product'] and c['product'][0] in ('Oncology','Diagnostics','Cardiology','Vaccines') else 'unrecognized'
    bank = {'stage':f'The recorded lead stage is {stage}.', 'priority':f'The rule-based priority score is {score_text}.', 'permission':f'Recorded simulated contact permission is {consent}.', 'product':f'The configured product category is {category}.', 'assignment': 'An active assignment is recorded.' if c['rep'] else 'No active assignment is recorded.', 'interactions':f"Recorded simulated customer interactions: {c['interaction_count']}.", 'opportunity':'An opportunity record exists.' if o else 'No opportunity record exists.'}
    if mode=='meeting':
        bank.update(agenda='Review documented customer requirements internally.', questions='Identify missing business information for human review.', restrictions='Use only the configured demonstration information; do not make clinical claims.')
    return bank


def validate_output(raw, bank):
    if not isinstance(raw,str) or len(raw)>8000:
        raise ValueError('Invalid model output')
    def unique_pairs(pairs):
        result={}
        for k,v in pairs:
            if k in result: raise ValueError('Duplicate JSON key')
            result[k]=v
        return result
    obj=json.loads(raw,object_pairs_hook=unique_pairs)
    if not isinstance(obj,dict) or set(obj)!={'sentence_ids'}:
        raise ValueError('Unexpected output fields')
    ids=obj['sentence_ids']
    if not isinstance(ids,list) or any(not isinstance(i,str) for i in ids) or len(ids)!=len(bank) or set(ids)!=set(bank):
        raise ValueError('Model must return every approved sentence exactly once')
    return [bank[i] for i in ids]


def local_model(bank):
    model=os.getenv('LLM_MODEL','').strip()
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.:/-]{0,100}',model):
        raise ValueError('Configure a local model')
    # Fixed loopback endpoint, no redirects, no tools, no customer free text.
    payload={'model':model,'stream':False,'format':'json','options':{'temperature':0,'num_predict':256},'messages':[{'role':'system','content':'Arrange all supplied sentence IDs in a useful reading order. Return only JSON with one key sentence_ids, containing every ID exactly once. No other text.'},{'role':'user','content':json.dumps(bank)}]}
    with requests.Session() as session:
        session.trust_env=False
        response=session.post(URL,json=payload,timeout=(3,25),allow_redirects=False)
        if response.status_code!=200: raise ValueError('Model unavailable')
        return response.json()['message']['content']


def generate(lead_id, mode='summary', use_llm=False, approval_id=None, path=None):
    if mode not in MODES: raise ValueError('Unsupported copilot mode')
    c=context(lead_id,path,approval_id)
    action=next_action(c)
    result={'mode':mode,'source':'offline template','notice':'','next_action':action,'text':'','draft_allowed':False}
    if mode=='email':
        if c['approval_channel']!='email' or not c['opportunity'] or c['lead']['status'] not in opportunities.ACTIVE:
            result['notice']='Current unused email approval and active opportunity required; no draft generated.'
            return result
        result.update(draft_allowed=True,text='Subject: Fictional business information review\n\nHello,\nThank you for your business inquiry. We can review the configured demonstration portfolio information and clarify your requirements.\nRegards,\nDemo sales team',notice='Internal draft only. Human review and current approval required before any simulated interaction. No message sent.')
        return result
    bank=fact_bank(c,mode)
    sentences=list(bank.values())
    if use_llm:
        if os.getenv('COPILOT_LOCAL_LLM','false').lower()!='true':
            result['notice']='Local model disabled; offline template used.'
        else:
            try:
                sentences=validate_output(local_model(bank),bank)
                result['source']='local LLM-assisted composition'
            except (requests.RequestException,ValueError,KeyError,TypeError,AttributeError,RecursionError):
                result['notice']='Local model unavailable or invalid response; offline template used.'
    result['text']='\n'.join(sentences)
    if mode=='meeting':
        result['notice']=(result['notice']+' Internal preparation only; not permission to contact.').strip()
    return result
