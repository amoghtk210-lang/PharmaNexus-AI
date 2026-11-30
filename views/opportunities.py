import sqlite3
from datetime import date
import pandas as pd
import streamlit as st
from views.design import pipeline as pipeline_chart, table
from database.db import list_leads
from core import opportunities as o, compliance


def render():
    st.caption('Fictional sales lifecycle. No external communication is sent.')
    o.refresh_alerts()
    leads={r['id']:r for r in list_leads()}
    rows={r['lead_id']:r for r in o.list_opportunities()}
    pipeline, manage, history, alerts=st.tabs(['Pipeline','Manage opportunity','Interaction history','Notifications'])
    with pipeline:
        m=o.metrics()
        for col,k in zip(st.columns(3),['active','overdue','unread']): col.metric(k.title(),m[k])
        st.caption('Current lead stages, not cumulative conversion rates.')
        pipeline_chart(m['stages'])
        st.dataframe(pd.DataFrame(list(rows.values())),hide_index=True)
    with manage:
        choices=[i for i,l in leads.items() if l['status'] in o.ACTIVE or i in rows]
        if not choices: st.info('Qualify and assign a lead first.')
        else:
            lid=st.selectbox('Lead',choices,format_func=lambda i:f"{i}: {leads[i]['organization']}")
            current=rows.get(lid,{})
            stage=leads[lid]['status']
            st.write('Stage:',stage)
            if stage in o.ACTIVE:
                with st.form(f'op_meta_{lid}'):
                    unknown=st.checkbox('Estimated value unknown',value=current.get('estimated_value') is None)
                    val=st.number_input('Estimated value (INR)',min_value=0.0,value=float(current.get('estimated_value') or 0))
                    deadline=st.text_input('Follow-up date (YYYY-MM-DD; blank for none)',value=current.get('follow_up_date') or '')
                    if st.form_submit_button('Save opportunity' if current else 'Create opportunity'):
                        try:
                            (o.update_opportunity if current else o.create_opportunity)(lid,None if unknown else val,deadline)
                            st.rerun()
                        except (ValueError,sqlite3.Error) as e: st.error(str(e))
                if current:
                    approvals=[r['id'] for r in compliance.audit() if r['lead_id']==lid and r['decision']=='approved']
                    if approvals:
                        with st.form(f'op_engage_{lid}'):
                            aid=st.selectbox('Compliance approval ID',approvals)
                            note=st.text_area('Simulated interaction notes',max_chars=1000)
                            confirmed=st.checkbox('Confirm fictional completed interaction')
                            if st.form_submit_button('Record interaction'):
                                try: o.record_engagement(lid,aid,note,confirmed); st.rerun()
                                except (ValueError,sqlite3.Error) as e: st.error(str(e))
                    else: st.info('Obtain an approved request in Compliance Center before recording engagement.')
                    allowed={'Assigned':['Closed lost'],'Engaged':['Proposal','Closed lost'],'Proposal':['Converted','Closed lost']}[stage]
                    with st.form(f'op_stage_{lid}'):
                        target=st.selectbox('Internal stage update',allowed)
                        note=st.text_area('Reason for stage update',max_chars=1000)
                        confirmed=st.checkbox('Confirm internal update; no message sent')
                        if st.form_submit_button('Update stage'):
                            try: o.transition(lid,target,note,confirmed); st.rerun()
                            except (ValueError,sqlite3.Error) as e: st.error(str(e))
            else: st.info('Closed opportunity — history only.')
    with history:
        if leads:
            lid=st.selectbox('History lead',list(leads),format_func=lambda i:f"{i}: {leads[i]['organization']}")
            st.dataframe(pd.DataFrame(o.interactions(lid)),hide_index=True)
    with alerts:
        unread=st.checkbox('Unread only',value=True)
        items=o.notifications(unread_only=unread)
        st.caption('Overdue alerts refresh on page load. Historical alerts may refer to resolved deadlines.')
        table(items,['id','organization','category','message','created_at','is_read'])
        if items:
            nid=st.selectbox('Notification ID',[r['id'] for r in items])
            if st.button('Mark as read'): o.mark_read(nid); st.rerun()
