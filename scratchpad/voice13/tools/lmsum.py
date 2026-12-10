"""Summarise local youth-meter JSONL files. Usage: lmsum.py FILE.jsonl [...]  (flag = p_child_max > 0.30 or age < 18)"""
import json, sys
rows = []
for f in sys.argv[1:]:
    for l in open(f):
        if l.strip():
            j = json.loads(l); d = j.get('dnn') or {}
            rows.append((j['file'].split('voice13/')[-1], d.get('dnn_age_years'), d.get('dnn_p_child_max'),
                         (d.get('dnn_p_child_max') or 0) > 0.30 or (d.get('dnn_age_years') or 99) < 18))
rows.sort(key=lambda r: -(r[2] or 0))
print('n', len(rows), 'flagged', sum(r[3] for r in rows), 'max p_child_max', rows[0][2] if rows else None, 'min age', min((r[1] for r in rows if r[1]), default=None))
for r in rows[:8]: print(r)
