"""Summarise youth-meter JSON lines: per file age, p_child_max, p_female, flag. Usage: msum13.py TAG [--all]"""
import json, glob, sys
rows = []
for f in sorted(glob.glob(f'/workspace/taylor/voice13/res/meter/{sys.argv[1]}_*.jsonl')):
    for l in open(f):
        if l.strip():
            j = json.loads(l); d = j.get('dnn') or {}
            rows.append((j['file'].replace('/workspace/taylor/voice13/', ''), d.get('dnn_age_years'), d.get('dnn_p_child_max'), d.get('dnn_p_female'),
                         (d.get('dnn_p_child_max') or 0) > 0.30 or (d.get('dnn_age_years') or 99) < 18))
rows.sort(key=lambda r: -(r[2] or 0))
print('n', len(rows), 'flagged', sum(r[4] for r in rows), 'max p_child_max', rows[0][2] if rows else None, 'min age', min((r[1] for r in rows if r[1]), default=None))
for r in (rows if '--all' in sys.argv else rows[:6]): print(r)
