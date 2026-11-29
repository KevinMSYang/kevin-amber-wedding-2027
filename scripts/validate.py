import json,re
from pathlib import Path
root=Path(__file__).resolve().parents[1]
d={p.stem:json.loads(p.read_text()) for p in (root/'data').glob('*.json')}
p=d['planning'];s=d['shared']
assert sum(x['actual'] for x in p['Payments'])==p['totalPaid']==sum(x['paid'] or 0 for x in p['Budget'])
assert len({q['id'] for q in p['Questions']})==len(p['Questions'])
assert all(set(g)<= {'event','side','entries','confirmed','pending'} for g in p['Guest List'])
assert len(s['events'])==2 and len(s['itinerary'])==3
for f in (root/'data').glob('*.json'):
 obj=json.loads(f.read_text())
 if f.stem=="planning":
  for q in obj["Questions"]: q.pop("id",None)
 t=json.dumps(obj,ensure_ascii=False);assert not re.search(r'https?://|(?<!\d)09\d{8}(?!\d)|(?<!\d)\d{12,}(?!\d)',t),f.name
assert all((root/x).exists() for x in ['index.html','planning/index.html','guest/index.html'])
print('PASS: payment reconciliation, question IDs, guest aggregation, event structure, basic sensitive-pattern scan and entry files')
