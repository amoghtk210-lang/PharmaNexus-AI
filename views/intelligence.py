"""Human-reviewed enrichment and duplicate candidate screening."""
import sqlite3
import pandas as pd
import streamlit as st
from core.enrichment import extract_inquiry
from core.duplicates import find_duplicates, save_reviewed_lead
from core.lead_capture import validate_lead
from database.db import list_leads

def render():
    st.caption('Offline keyword NLP · no external AI API · fictional data only')
    extract_tab, review_tab, qualification_tab = st.tabs(['Extract and review inquiry','Review existing leads','Qualification'])
    with extract_tab:
        text=st.text_area('Paste fictional business inquiry',max_chars=5000)
        if st.button('Extract fields'):
            try:
                st.session_state['extraction']=extract_inquiry(text)
                st.session_state['extraction_revision']=st.session_state.get('extraction_revision',0)+1
            except ValueError as e:
                st.error(str(e))
        result=st.session_state.get('extraction')
        if result and result['fields']['inquiry_text']==text.strip():
            rev=st.session_state['extraction_revision']
            st.write('Detected intent mentions:', ', '.join(result['intent_mentions']) or 'Unknown')
            st.caption('Mentions are not verified purchase intent; negation and context may be missed.')
            with st.expander('Extraction evidence',expanded=True):
                st.json(result['evidence'])
            for warning in result['warnings']:
                st.warning(warning)
            row={}
            for field in ('organization','organization_type','city','product_interest','contact_name','email'):
                row[field]=st.text_input(field.replace('_',' ').title(),value=result['fields'].get(field,''),key=f'enrich_{rev}_{field}',max_chars=250)
            row.update(inquiry_text=text.strip(),source='Text inquiry',consent_status='unknown')
            st.caption('Contact permission remains unknown. No outreach is performed.')
            try:
                valid=validate_lead(row)
                matches=find_duplicates(valid,list_leads())
                if matches:
                    st.warning('Potential duplicates: compare the records before proceeding.')
                    st.dataframe(pd.DataFrame(matches),hide_index=True)
                else:
                    st.info('No candidates at the default 85 similarity threshold.')
                # Tie approvals to current data and candidates, not a previous edit.
                import hashlib
                fingerprint=hashlib.sha256(repr((valid,matches)).encode()).hexdigest()[:20]
                verified=st.checkbox('I verified the extracted fields',key=f'verify_{fingerprint}')
                separate=st.checkbox('I reviewed all candidates and confirm a distinct opportunity',key=f'separate_{fingerprint}') if matches else False
                exact=any(m['exact'] for m in matches)
                if exact:
                    st.warning('Exact duplicate: use the existing record in Lead Inbox.')
                if st.button('Save reviewed lead',disabled=not verified or exact or (bool(matches) and not separate)):
                    try:
                        lead_id=save_reviewed_lead(valid,verified,separate,[m['id'] for m in matches])
                        st.success(f'Lead {lead_id} saved. Awaiting qualification.')
                    except (ValueError,sqlite3.Error) as e:
                        st.error(str(e))
            except ValueError as e:
                st.info(str(e))
    with review_tab:
        records=list_leads()
        if not records:
            st.info('No stored leads.')
        else:
            by_id={r['id']:r for r in records}
            selected=st.selectbox('Choose existing lead',list(by_id),format_func=lambda i:f"{i} · {by_id[i]['organization']}")
            threshold=st.slider('Name similarity threshold',60,100,85)
            matches=find_duplicates(by_id[selected],records,threshold,selected)
            if matches:
                st.dataframe(pd.DataFrame(matches),hide_index=True)
            else:
                st.info('No candidates found.')
            st.caption('Review only. No automatic merge or deletion; use Lead Inbox for permitted edits.')

    with qualification_tab:
        from views.qualification import render as render_qualification
        render_qualification()
