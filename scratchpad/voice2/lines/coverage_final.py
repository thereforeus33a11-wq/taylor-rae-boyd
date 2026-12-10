"""Coverage check: final v2 phone ids vs the old v1 set (diphone types, token-weighted coverage, phone units)."""
import json, collections, sys
sys.path.insert(0, '.')
import assemble as A
V1 = '/home/user/kyoko-agent/taylor/voice_pod/phone_ids.tsv'; V2 = '/home/user/kyoko-agent/taylor/voice_pod/phone_ids_v2.tsv'
LN = '/home/user/kyoko-agent/taylor/voice_pod/taylor_lines_v2.tsv'
def load(p): return [l.rstrip('\n').split('\t') for l in open(p, encoding='utf-8') if l.strip()]
a, b = load(V1), load(V2)
v1 = collections.Counter(d for r in a for d in A.diph(r[2])); v2 = collections.Counter(d for r in b for d in A.diph(r[2]))
u1 = {u for r in a for u in A.units(r[2])}; u2 = {u for r in b for u in A.units(r[2])}
t1, t2 = set(v1), set(v2)
mood = {r[0]: r[1] for r in load(LN)}
per = collections.defaultdict(set)
for r in b: per[mood[r[0]]].update(A.diph(r[2]))
plain = {r[0]: r[1] for r in load('final_ids_plain.tsv')}
rep = {'lines_v1': len(a), 'lines_v2': len(b), 'diphone_types_v1': len(t1), 'diphone_types_v2': len(t2),
       'v1_types_covered_by_v2': len(t1 & t2),
       'v1_token_weighted_coverage': round(sum(c for d, c in v1.items() if d in t2) / sum(v1.values()), 4),
       'v1_types_count>=2_missing': sorted([d for d, c in v1.items() if c >= 2 and d not in t2], key=lambda d: -v1[d]),
       'v1_types_missing_total': len(t1 - t2), 'new_types_in_v2': len(t2 - t1),
       'phone_units_v1': len(u1), 'phone_units_v2': len(u2), 'units_missing_in_v2': sorted(u1 - u2),
       'diphone_types_per_mood': {m: len(s) for m, s in per.items()},
       'lines_whose_ids_change_with_normalizer': sum(1 for r in b if plain[r[0]] != r[1]),
       'phone_tokens_v1': sum(len(A.units(r[2])) for r in a), 'phone_tokens_v2': sum(len(A.units(r[2])) for r in b),
       'diphone_types_seen_once_v2': sum(1 for c in v2.values() if c == 1)}
json.dump(rep, open('final_coverage.json', 'w'), indent=1, ensure_ascii=False)
print(json.dumps(rep, ensure_ascii=False))
