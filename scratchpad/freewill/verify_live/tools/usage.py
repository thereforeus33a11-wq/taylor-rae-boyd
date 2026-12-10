"""Sum Venice billing usage in a time window, by model/sku (the key is injected by the proxy; nothing here reads it).
Prints only aggregate amounts and counts, never a header or a key.

  python3 -I usage.py START_ISO END_ISO
"""
import json, sys, urllib.request, urllib.parse
start, end = sys.argv[1], sys.argv[2]
rows, page = [], 1
while page <= 20:
    q = urllib.parse.urlencode({'startDate': start, 'endDate': end, 'limit': 500, 'page': page, 'sortOrder': 'asc'})
    r = urllib.request.Request('https://api.venice.ai/api/v1/billing/usage?' + q, headers={'Accept': 'application/json'})
    try:
        j = json.load(urllib.request.urlopen(r, timeout=60))
    except Exception as e:
        print('usage API error:', type(e).__name__, str(e)[:120]); sys.exit(1)
    data = j.get('data', [])
    rows += data
    pg = j.get('pagination') or {}
    if not data or page >= int(pg.get('totalPages') or 1):
        break
    page += 1
agg = {}
for d in rows:
    if str(d.get('currency', 'USD')).upper() not in ('USD',):
        continue
    k = d.get('sku') or '?'
    a = agg.setdefault(k, {'usd': 0.0, 'n': 0})
    try:
        a['usd'] += abs(float(d.get('amount') or 0))
    except Exception:
        pass
    a['n'] += 1
tot = sum(a['usd'] for a in agg.values())
print(json.dumps({'window': [start, end], 'rows': len(rows), 'total_usd': round(tot, 4),
                  'by_sku': {k: {'usd': round(v['usd'], 4), 'n': v['n']} for k, v in sorted(agg.items(), key=lambda x: -x[1]['usd'])}}, indent=1))
