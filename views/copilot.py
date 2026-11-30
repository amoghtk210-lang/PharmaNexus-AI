import streamlit as st
from database.db import list_leads
from core import copilot


def render():
    st.caption('Read-only assistant · fictional records only · no messages sent')
    leads=list_leads()
    if not leads:
        st.info('Create or import a lead first.'); return
    names={r['id']:r['organization'] for r in leads}
    lead_id=st.selectbox('Select lead',list(names),format_func=lambda i:f'{i} · {names[i]}')
    mode=st.radio('Task',copilot.MODES,format_func=lambda x:{'summary':'Lead summary','meeting':'Internal meeting brief','email':'Reviewed email draft'}[x])
    approval_id=None
    if mode=='email':
        from core.compliance import audit
        ids=[r['id'] for r in audit() if r['lead_id']==lead_id and r['decision']=='approved' and r['action']=='email']
        approval_id=st.selectbox('Email approval ID',[None]+ids)
    elif mode=='meeting':
        st.info('Internal preparation only; compliance approval is required before recording engagement.')
    use_llm=st.checkbox('Use optional local language model',disabled=mode=='email')
    if st.button('Generate',type='primary'):
        try:
            result=copilot.generate(lead_id,mode,use_llm,approval_id)
            st.caption('Source: '+result['source'])
            if result['notice']: st.info(result['notice'])
            if result['text']:
                with st.container(border=True):
                    st.text(result['text'])
            st.subheader('Next best action (deterministic)')
            st.info(result['next_action'])
        except (ValueError, OSError) as exc:
            st.error(str(exc))
