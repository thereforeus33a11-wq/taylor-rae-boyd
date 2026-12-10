"""meter_sum.py file.jsonl: compact table of youth meter lines."""
import json, os, sys
for l in open(sys.argv[1]):
    if not l.strip(): continue
    d = json.loads(l); dn = d.get('dnn') or {}
    km = d.get('key_measures') or {}
    print(f"{os.path.basename(d.get('path', d.get('file', '?'))):26s} score {d.get('youth_score')} {d.get('verdict'):10s} age {dn.get('dnn_age_years', km.get('dnn_age_years'))} "
          f"child {dn.get('dnn_p_child_max', dn.get('dnn_p_child'))} pfem {dn.get('dnn_p_female')} minor {any('MINOR' in f for f in d.get('flags', []))}")
