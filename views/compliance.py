import streamlit as st
import pandas as pd
import sqlite3
from views.design import table
from database.db import list_leads, list_representatives
from core import compliance as c

def render():
    st.warning('Demo policy only. No messages are sent. Reviewer names are self-reported; approvals are historical, not reusable permission.')
    leads={r['id']:r for r in list_leads()}
    reps={r['id']:r for r in list_representatives()}
    check, review, consent, logs, catalog=st.tabs(['Check outreach','Human review','Consent records','Audit history','Product registry'])
    with check:
        if not leads: st.info('Add leads first.')
        else:
            lead=st.selectbox('Lead',list(leads),format_func=lambda i:f"{i}: {leads[i]['organization']}")
            rep=st.selectbox('Representative',[None,*reps],format_func=lambda i:reps[i]['name'] if i else 'None')
            channel=st.selectbox('Proposed channel',['email','meeting','phone','sms'])
            products=c.registry()['products']
            ids=['',*(p['information_id'] for p in products.values())]
            info=st.selectbox('Approved information ID',ids)
            result=c.preview(lead,rep,channel,info)
            passed=sum(result['checks'].values())
            st.progress(passed/len(result['checks']),text=f'{passed}/{len(result["checks"])} policy checks passed')
            if result['decision']=='blocked': st.error('Outreach blocked by configured policy')
            else: st.info('Checks passed — human review still required')
            if result['approved_text']: st.write('Registry information:',result['approved_text'])
            st.dataframe(pd.DataFrame([{'check':k,'passed':v} for k,v in result['checks'].items()]),hide_index=True)
            if st.button('Record policy check / submit for review'):
                try: st.success(f"Recorded audit ID {c.submit(result)}")
                except (ValueError, sqlite3.Error) as e: st.error(str(e))
    with review:
        requests=c.pending()
        if not requests: st.info('No pending requests.')
        else:
            choices={r['id']:r for r in requests}
            rid=st.selectbox('Request',list(choices),format_func=lambda i:f"#{i} · lead {choices[i]['lead_id']}")
            st.json(choices[rid])
            with st.form('policy_review'):
                reviewer=st.text_input('Demo reviewer name')
                note=st.text_area('Review note',max_chars=1000)
                verdict=st.radio('Decision',['Approve','Reject'])
                confirmed=st.checkbox('I reviewed the exact proposed information and policy results')
                if st.form_submit_button('Save review'):
                    try:
                        _,decision=c.review(rid,reviewer,verdict=='Approve',confirmed,note)
                        st.session_state['compliance_notice']=decision
                        st.rerun()
                    except (ValueError, sqlite3.Error) as e: st.error(str(e))
        if 'compliance_notice' in st.session_state: st.info('Last review: '+st.session_state.pop('compliance_notice'))
    with consent:
        if leads:
            lid=st.selectbox('Consent lead',list(leads),format_func=lambda i:f"{i}: {leads[i]['organization']}")
            st.caption('Current status: '+leads[lid]['consent_status'])
            with st.form('consent_form'):
                status=st.radio('Simulated permission',['unknown','verified','denied'])
                actor=st.text_input('Demo verifier')
                evidence=st.text_area('Fictional evidence reference',max_chars=1000)
                ok=st.checkbox('I reviewed the simulated permission evidence')
                if st.form_submit_button('Record permission'):
                    try: c.record_consent(lid,status,actor,evidence,ok); st.rerun()
                    except (ValueError, sqlite3.Error) as e: st.error(str(e))
    with logs:
        st.dataframe(pd.DataFrame(c.audit()),hide_index=True)
    with catalog:
        registry=c.registry()
        st.caption('Fictional product information registry · '+str(registry.get('version','Unknown')))
        for name,entry in registry['products'].items():
            with st.expander(name):
                st.write('Information ID:',entry['information_id'])
                st.write('Permitted channels:',', '.join(entry['channels']))
                st.write(entry['text'])
