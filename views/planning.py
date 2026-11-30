import streamlit as st
from core import planning as p
from core.assignment import eligible
from views.design import table


def render():
    st.caption('Read-only executive planning. Hypothetical changes never update representatives or approve assignments.')
    leads,reps,relationships,risk=p.read_context()
    gaps=p.coverage(leads,reps)
    a,b,c=st.columns(3)
    a.metric('Qualified demand',len(leads)); b.metric('Uncovered demand',sum(x['gap'] for x in gaps)); c.metric('Active leads with flags',sum(x['flag_count']>0 for x in risk))
    st.subheader('Specialist coverage gaps'); table(gaps)
    st.subheader('What-if specialist planning')
    if gaps:
        group=st.selectbox('Territory / product',gaps,format_func=lambda x:f"{x['territory']} / {x['product']} — gap {x['gap']}")
        capacity=st.number_input('Hypothetical new specialist capacity',1,1000,12)
        if st.button('Simulate additional specialist'):
            try:
                result=p.scenario(leads,reps,relationships,additions=[dict(territory=group['territory'],specialty=group['product'],segment='Hospital',capacity=int(capacity))])
                table([dict(case=k,**result[k]) for k in ('baseline','simulated')]); table(result['coverage'])
            except ValueError as exc: st.error(str(exc))
    if reps:
        rep=st.selectbox('Existing representative scenario',reps,format_func=lambda x:x['name'])
        cap=st.number_input('Scenario total capacity',min_value=rep['workload'],max_value=max(1000,rep['capacity']),value=rep['capacity'],key=f"plan_cap_{rep['id']}")
        available=st.checkbox('Scenario availability',value=bool(rep['available']),key=f"plan_avail_{rep['id']}")
        if st.button('Simulate existing representative'):
            try:
                result=p.scenario(leads,reps,relationships,{rep['id']:dict(capacity=int(cap),available=int(available))})
                table([dict(case=k,**result[k]) for k in ('baseline','simulated')])
            except ValueError as exc: st.error(str(exc))
    st.subheader('Counterfactual assignment')
    if leads:
        lead=st.selectbox('Lead to investigate',leads,format_func=lambda x:x['organization'])
        candidates=[r for r in reps if eligible(lead,r)]
        if candidates:
            alternative=st.selectbox('Force eligible alternative',candidates,format_func=lambda x:x['name'])
            if st.button('Compare forced allocation'):
                try: st.json(p.counterfactual(leads,reps,relationships,lead['id'],alternative['id']))
                except ValueError as exc: st.error(str(exc))
        else: st.info('No eligible alternative; review coverage gaps.')
    st.subheader('Opportunity attention flags'); table(risk)
    st.caption('Flags are deterministic operational checks, not conversion predictions. Planning covers unassigned qualified leads only; existing workloads stay fixed.')
