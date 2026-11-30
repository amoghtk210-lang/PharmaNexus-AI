"""Shared presentation helpers; no database mutations."""
import pandas as pd
import plotly.express as px


STAGES = ['New','Qualified','Assigned','Engaged','Proposal','Converted','Closed lost']
COLORS = [
    '#A855F7',
    '#E8DAC3',
    '#8B5CF6',
    '#579B79',
    '#C4B5FD',
    '#D9C7A8',
    '#668B7C'
]

def count_figure(values, label, order=None):
    frame=pd.DataFrame({'Category':list(values.keys()),'Count':list(values.values())})
    if frame.empty or not frame['Count'].sum():
        return None
    fig=px.bar(frame,x='Count',y='Category',orientation='h',text='Count',color='Category',color_discrete_sequence=COLORS,category_orders={'Category':order or list(values.keys())})
    fig.update_layout(showlegend=False,yaxis=dict(autorange='reversed'),xaxis_title=label,yaxis_title=None)
    return fig

def pipeline_figure(stages):
    return count_figure({s:stages.get(s,0) for s in STAGES},'Current lead count',STAGES)

def contribution_figure(points, maximum):
    frame=pd.DataFrame([{'Factor':k.replace('_',' ').title(),'Points':v,'Maximum':maximum[k]} for k,v in points.items() if v is not None])
    if frame.empty: return
    fig=px.bar(frame,x='Points',y='Factor',orientation='h',text='Points',color='Factor',color_discrete_sequence=COLORS,hover_data=['Maximum'])
    fig.update_layout(showlegend=False,xaxis_title='Weighted points',yaxis_title=None,yaxis=dict(autorange='reversed'))
    return fig

