import streamlit as st
import pandas as pd
import sqlite3
import json
from views.design import contributions, table
from core.assignment import WEIGHTS
from core.assignment import preview, approve, compare, history, metrics
from database.db import list_representatives, update_representative


def render():
    st.caption('Internal allocation only — does not authorize outreach. Manager approval is a demo confirmation, not authentication.')
    plan_tab, reps_tab, history_tab, benchmark_tab, planning_tab = st.tabs(['Optimize / reassign','Representatives','History','Compare algorithms','Executive planning'])
    with plan_tab:
        mode = st.radio('Workflow',['new','reassign'],format_func=lambda x:'New qualified leads' if x=='new' else 'Representative no longer eligible')
        
        high_priority_only = st.checkbox(
            "High priority only (score >= 75)",
            value=False,
            key="assignment_high_priority",
            help="Restrict optimization to high-priority leads."
        )

        
        if st.button('Generate preview'):
            try:
                st.session_state.assignment_plan = preview(
                    mode,
                    high_priority_only=high_priority_only
                )
                st.session_state.pop('assignment_confirm', None)
            except (ValueError, sqlite3.Error) as exc:
                st.session_state.pop('assignment_plan', None)
                st.error(str(exc))

        plan = st.session_state.get('assignment_plan')

        if (
            plan
            and plan['mode'] == mode
            and plan.get('high_priority_only', False)
            == high_priority_only
        ):

            summary=metrics(plan['rows'])
            for col,(label,value) in zip(st.columns(4),summary.items()): col.metric(label.replace('_',' ').title(),value)
            st.caption('Match reason JSON lists the points contributed by each factor: product, territory, workload, segment and relationship.')
            table(plan['rows'])
            matched=[r for r in plan['rows'] if r['rep_id'] is not None]
            if matched:
                chosen=st.selectbox('Inspect match explanation',matched,format_func=lambda r:f"{r['organization']} → {r['representative']}")
                contributions(json.loads(chosen['reason']),WEIGHTS)
            st.caption('Unmatched reassignment cases retain their old assignment for manual escalation. Do not contact them through an unavailable representative.')
            confirmed = st.checkbox('I reviewed all recommendations, including active customer relationships',key='assignment_confirm')
            if st.button('Approve recommended assignments',disabled=not confirmed or not any(r['rep_id'] is not None for r in plan['rows'])):
                try:
                    result=approve(plan,confirmed)
                    st.session_state.pop('assignment_plan',None)
                    st.success(f"Saved {result['assigned']} assignments. Generate a fresh preview for further changes.")
                except (ValueError, sqlite3.Error) as exc:
                    st.error(str(exc))
    with reps_tab:
        reps = list_representatives()
        st.dataframe(pd.DataFrame(reps),hide_index=True)
        if reps:
            selected = st.selectbox('Representative',reps,format_func=lambda r:r['name'])
            with st.form(f"rep_{selected['id']}"):
                available=st.checkbox('Available',value=bool(selected['available']))
                authorized=st.checkbox('Authorized (demo)',value=bool(selected['authorized']))
                capacity=st.number_input('Capacity',min_value=0,max_value=max(1000,selected['capacity']),value=selected['capacity'],step=1)
                if st.form_submit_button('Save representative'):
                    try:
                        update_representative(selected['id'],dict(available=int(available),authorized=int(authorized),capacity=int(capacity)))
                        st.rerun()
                    except (ValueError, sqlite3.Error) as exc: st.error(str(exc))
    with history_tab:
        st.dataframe(pd.DataFrame(history()),hide_index=True)
    with benchmark_tab:
        st.caption('Read-only comparison on current unassigned qualified leads; identical eligibility and starting workload.')
        if st.button('Run comparison'):
            try: st.dataframe(pd.DataFrame(compare()).T)
            except (ValueError, sqlite3.Error) as exc: st.error(str(exc))

    with planning_tab:
        from views.planning import render as planning_render
        planning_render()
