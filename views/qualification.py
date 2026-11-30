"""Qualification UI; unknown evidence remains distinct from zero."""
import sqlite3
import pandas as pd
import streamlit as st
from views.design import contributions
from core.scoring import WEIGHTS, score_lead, qualify_lead, qualify_batch
from database.db import list_leads

LABELS = {'intent':'Purchase intent','product_fit':'Product compatibility','engagement':'Engagement','business_potential':'Business potential'}

def render():
    st.subheader('Explainable qualification')
    st.caption('Rule-based priority, not conversion probability. Enter verified business factors only.')
    records = {r['id']:r for r in list_leads() if r['status'] in ('New','Qualified')}
    if not records:
        st.info('No eligible leads. Register or import a lead first.')
        return
    selected = st.selectbox('Lead to qualify', list(records), format_func=lambda i:f"{i} · {records[i]['organization']}",key='qual_lead')
    row = records[selected]
    st.write('Inquiry:',row['inquiry_text'] or 'Not recorded')
    st.write('Consent:',row['consent_status'],'— independent of priority')
    factors = {}
    for k,w in WEIGHTS.items():
        choices = [None,*range(101)]
        factors[k] = st.selectbox(f'{LABELS[k]} ({w}%)',choices,index=choices.index(row[k]),format_func=lambda x:'Unknown' if x is None else str(x),key=f'qual_{selected}_{k}')
    result = score_lead(factors)
    st.metric('Priority score', 'Unscored' if result['score'] is None else f"{result['score']:.2f}/100")
    st.write('Priority:',result['priority'] or 'Awaiting evidence')
    st.progress(result['data_completeness']/100,text=f"Evidence completeness: {result['data_completeness']}%")
    contributions(result['contributions'],WEIGHTS)
    st.dataframe(pd.DataFrame([{'Factor':LABELS[k],'Weight (%)':w,'Input':factors[k],'Contribution':result['contributions'][k]} for k,w in WEIGHTS.items()]),hide_index=True)
    if result['missing']:
        st.warning(f"Missing evidence. Possible score range: {result['lower_bound']:.2f}–{result['upper_bound']:.2f}; no final priority assigned.")
    if st.button('Save qualification',key='qual_save'):
        try:
            saved = qualify_lead(selected,factors)
            st.success(f"Saved lead {selected}: {saved['status']}")
        except (ValueError,sqlite3.Error) as exc:
            st.error(str(exc))
    st.divider()
    st.subheader('Batch qualification')
    st.caption('Recalculate all New and Qualified records from their saved factors. Later stages are untouched.')
    if st.button('Qualify all eligible leads',key='qual_batch'):
        try:
            
            result = qualify_batch()

            st.success("Batch qualification completed!")

            c1, c2, c3 = st.columns(3)

            c1.metric("Qualified", result["qualified"])
            c2.metric("Incomplete", result["incomplete"])
            c3.metric("Skipped", result["skipped"])

        except (ValueError,sqlite3.Error) as exc:
            st.error(str(exc))
