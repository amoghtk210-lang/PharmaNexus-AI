import pytest
from database.db import init_db, create_lead, create_representative, update_representative, list_representatives, get_lead, connect, get_dashboard_metrics
from core.scoring import qualify_lead, qualify_batch
from core.assignment import allocate, preview, approve, compare, history, compatibility
from database.seed import seed_db

def lead(i,score=80,segment='Hospital'):
    return dict(id=i,organization=f'Demo {i}',city='Mysuru',territory='Mysuru',product_interest='Oncology',organization_type=segment,score=score)
def rep(i,**kw):
    return dict(dict(id=i,name=f'Rep {i}',territory='Mysuru',specialty='Oncology',segment='Hospital',capacity=1,workload=0,available=1,authorized=1),**kw)

@pytest.mark.parametrize('change',[{'available':0},{'authorized':0},{'capacity':0},{'workload':1},{'territory':'Hubballi'},{'specialty':'Vaccines'}])
def test_ineligible(change):
    assert allocate([lead(1)],[rep(1,**change)])[0]['rep_id'] is None

def test_priority_capacity():
    rows=allocate([lead(1,40),lead(2,90)],[rep(1)])
    assert [(r['lead_id'],r['rep_id']) for r in rows]==[(2,1),(1,None)]

def test_global_beats_greedy():
    leads=[lead(1,90,'Hospital'),lead(2,80,'Clinic')]
    reps=[rep(1,segment='Clinic'),rep(2,segment='Hospital')]
    # Lead 1 has a prior relationship with Rep 1, but both methods still prefer Rep 2.
    # Construct a tie on first lead: both reps have same segment, second has history with Rep 1.
    reps=[rep(1),rep(2)]
    relationships=[('demo 2','mysuru',1)]
    g=allocate(leads,reps,relationships,'greedy'); o=allocate(leads,reps,relationships)
    assert sum(r['utility'] for r in o)>sum(r['utility'] for r in g)

def test_contributions():
    score,points=compatibility(lead(1),rep(1),[('demo 1','mysuru',1)])
    assert score==100 and sum(points.values())==100

def setup(path):
    init_db(path)
    lid=create_lead(dict(organization='Demo Hospital',city='Mysuru',territory='Mysuru',product_interest='Oncology',organization_type='Hospital',intent=90,product_fit=90,engagement=90,business_potential=90),path)
    qualify_lead(lid,path=path)
    ids=[create_representative({k:v for k,v in rep(i).items() if k not in ('id','workload')},path) for i in (1,2)]
    return lid,ids

def test_approval_and_stale(tmp_path):
    p=tmp_path/'db'; lid,ids=setup(p); plan=preview(path=p)
    with pytest.raises(ValueError): approve(plan,path=p)
    assert not history(p)
    assert approve(plan,True,p)['assigned']==1
    assert get_lead(lid,p)['status']=='Assigned'
    assert get_dashboard_metrics(p)['assigned']==1
    with pytest.raises(ValueError): approve(plan,True,p)

def test_availability_stale(tmp_path):
    p=tmp_path/'db'; lid,ids=setup(p); plan=preview(path=p)
    update_representative(ids[0],{'available':0},p)
    with pytest.raises(ValueError): approve(plan,True,p)
    assert not history(p)

def test_reassign_preserves_history_and_stage(tmp_path):
    p=tmp_path/'db'; lid,ids=setup(p); approve(preview(path=p),True,p)
    old=history(p)[0]['rep_id']; update_representative(old,{'available':0},p)
    with connect(p) as c: c.execute("UPDATE leads SET status='Engaged' WHERE id=?",(lid,))
    plan=preview('reassign',p); assert approve(plan,True,p)['assigned']==1
    h=history(p); assert len(h)==2 and h[0]['status']=='active' and h[1]['status']=='ended' and h[0]['rep_id']!=old
    assert get_lead(lid,p)['status']=='Engaged'
    assert sum(r['workload'] for r in list_representatives(p))==1

def test_unmatched_reassignment(tmp_path):
    p=tmp_path/'db'; lid,ids=setup(p); approve(preview(path=p),True,p)
    for i in ids: update_representative(i,{'available':0},p)
    plan=preview('reassign',p); assert plan['rows'][0]['rep_id'] is None
    approve(plan,True,p); assert len(history(p))==1 and history(p)[0]['status']=='active'

def test_rollback(tmp_path):
    p=tmp_path/'db'; setup(p); plan=preview(path=p)
    with connect(p) as c: c.execute("CREATE TRIGGER fail_notice BEFORE INSERT ON notifications BEGIN SELECT RAISE(ABORT,'test'); END")
    import sqlite3
    with pytest.raises(sqlite3.IntegrityError): approve(plan,True,p)
    assert not history(p)

def test_synthetic_benchmark(tmp_path):
    p=tmp_path/'db'; seed_db(p); qualify_batch(p); results=compare(p)
    assert results['optimal']['weighted_objective']>=max(results[m]['weighted_objective'] for m in ('greedy','round_robin'))
    assert not history(p)
    plan=preview(path=p); approve(plan,True,p)
    assert all(r['workload']<=r['capacity'] for r in list_representatives(p))



def test_mystery_high_priority_assignment(tmp_path):
    p = tmp_path / 'mystery.db'
    init_db(p)

    lead_ids = {}

    for score in (90, 75, 60, 30):
        lid = create_lead(dict(
            organization=f'Mystery Lead {score}',
            city='Mysuru',
            territory='Mysuru',
            product_interest='Oncology',
            organization_type='Hospital',
            intent=score,
            product_fit=score,
            engagement=score,
            business_potential=score
        ), p)

        qualify_lead(lid, path=p)
        lead_ids[score] = lid

    rep_ids = []

    for i in range(1, 5):
        values = {
            k: v for k, v in rep(
                i, capacity=1
            ).items()
            if k not in ('id', 'workload')
        }

        rep_ids.append(create_representative(values, p))

    # Verify normal mode still includes all priorities.
    normal = preview(path=p)
    assert len(normal['rows']) == 4

    # Assign only high-priority leads.
    plan = preview(path=p, high_priority_only=True)

    assert {
        r['lead_id'] for r in plan['rows']
    } == {lead_ids[90], lead_ids[75]}

    assert approve(plan, True, p)['assigned'] == 2

    # Both assigned representatives go on leave.
    active = [
        r for r in history(p)
        if r['status'] == 'active'
    ]

    unavailable = {r['rep_id'] for r in active}

    assert len(unavailable) == 2

    for rid in unavailable:
        update_representative(
            rid, {'available': 0}, p
        )

    # Rescue both affected high-priority leads.
    rescue = preview(
        'reassign', p, high_priority_only=True
    )

    assert len(rescue['rows']) == 2

    for row in rescue['rows']:
        assert row['rep_id'] is not None
        assert row['rep_id'] not in unavailable

    assert approve(rescue, True, p)['assigned'] == 2

    # Verify assignment history and capacity.
    records = history(p)

    assert sum(
        r['status'] == 'ended' for r in records
    ) == 2

    assert all(
        r['workload'] <= r['capacity']
        for r in list_representatives(p)
    )

    # Lower-priority leads remain untouched.
    assert get_lead(
        lead_ids[60], p
    )['status'] == 'Qualified'

    assert get_lead(
        lead_ids[30], p
    )['status'] == 'Qualified'


def test_mystery_priority_filter_tampering(tmp_path):
    p = tmp_path / 'filter.db'
    setup(p)

    plan = preview(
        path=p, high_priority_only=True
    )

    # Changing the filter must invalidate the preview.
    plan['high_priority_only'] = False

    with pytest.raises(ValueError):
        approve(plan, True, p)

    assert not history(p)
