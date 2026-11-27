import json, csv, collections
prod = {r['id']: int(r['category_id']) for r in csv.DictReader(open(r'data\seed\products.csv', encoding='utf-8-sig'))}
last = {}
for line in open(r'data\seed\indices.jsonl', encoding='utf-8'):
    q = json.loads(line)
    pid = str(q['product_id'])
    if pid not in last or q['period_start'] >= last[pid]['period_start']:
        last[pid] = q
agg = collections.defaultdict(lambda: collections.defaultdict(list))
for pid, q in last.items():
    cid = prod.get(pid)
    if cid is None:
        continue
    for d in q['dims']:
        agg[cid][d['code']].append(d['score'])
with open(r'data\seed\category_dim_avg.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f)
    w.writerow(['category_id', 'code', 'avg_score', 'n'])
    for cid, m in sorted(agg.items()):
        for code, vals in m.items():
            w.writerow([cid, code, round(sum(vals)/len(vals), 4), len(vals)])
print('categories', len(agg), 'rows', sum(len(v) for v in agg.values()))
