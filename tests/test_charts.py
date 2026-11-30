from views.charts import count_figure, pipeline_figure, contribution_figure, STAGES

def test_empty_chart():
    assert count_figure({},'Leads') is None
    assert pipeline_figure({}) is None

def test_pipeline_keeps_all_stages():
    fig=pipeline_figure({'Assigned':43,'Qualified':57})
    assert sum(sum(trace.x) for trace in fig.data)==100
    assert set(trace.name for trace in fig.data)==set(STAGES)
    assert fig.to_json()

def test_contributions_omit_unknown_not_zero():
    fig=contribution_figure({'intent':31.5,'engagement':None,'product_fit':0},{'intent':35,'engagement':20,'product_fit':25})
    assert sum(sum(t.x) for t in fig.data)==31.5
    assert len(fig.data)==2
    assert fig.to_json()
