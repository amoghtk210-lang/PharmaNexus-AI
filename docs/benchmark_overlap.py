"""Separate stress scenario: original 100 leads; expanded fictional rep pool.
Never writes the live DB or changes the original dataset.
"""
import json
from collections import Counter
from database.seed import generate_records, CITIES, PRODUCTS, SEGMENTS
from core.assignment import allocate, metrics, eligible


def run():
    raw, _ = generate_records()
    leads = [dict(row, id=i) for i, row in enumerate(raw, 1)]
    reps = []
    # Two specialists per territory/product; competing segment expertise,
    # finite available capacities, and some simulated prior relationships.
    for city in CITIES:
        for product in PRODUCTS:
            group = [l for l in leads if l['city'] == city and l['product_interest'] == product]
            segments = Counter(l['organization_type'] for l in group).most_common()
            for j in range(2):
                rep_id = len(reps) + 1
                segment = segments[j][0] if j < len(segments) else SEGMENTS[j]
                reps.append(dict(id=rep_id, name=f'Overlap Rep {rep_id:02}', territory=city,
                                 specialty=product, segment=segment, capacity=3, workload=0,
                                 available=1, authorized=1))
    relationships = [(l['organization'].casefold(), l['city'].casefold(), r['id'])
                     for l in leads for r in reps if l['id'] % 4 == 0 and r['id'] % 2 == 1 and eligible(l,r)]
    results = {}
    by_lead = {l['id']:l for l in leads}; by_rep = {r['id']:r for r in reps}
    for method in ('round_robin','greedy','optimal'):
        rows = allocate(leads,reps,relationships,method)
        assigned = [r for r in rows if r['rep_id'] is not None]
        counts = Counter(r['rep_id'] for r in assigned)
        violations = sum(not eligible(by_lead[r['lead_id']],by_rep[r['rep_id']]) for r in assigned)
        violations += sum(counts[r['id']] > r['capacity'] - r['workload'] for r in reps)
        results[method] = dict(metrics(rows), constraint_violations=violations,
                               high_priority_assigned=sum(by_lead[r['lead_id']]['score']>=75 for r in assigned))
    return dict(leads=len(leads), representatives=len(reps), available_slots=sum(r['capacity'] for r in reps),
                simulated_relationships=len(relationships), results=results)

if __name__ == '__main__':
    print(json.dumps(run(),indent=2))
