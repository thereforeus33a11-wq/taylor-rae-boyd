"""Candidate pool from the GLOBE_V2 metadata index (built in round 7 from the dataset's own label columns):
gender label female only, age label 'twenties' only (no 'teens', no mixed labels), accent label US English or a
self-described US accent, >= 300 s under that id. Drops the round-7 speakers and their duplicate ids, and ids that
round 7 found to be duplicates of another id. Drops ids whose round-7 clip-median F0 check showed two people or a
male-range voice. Writes work/pool.json."""
import json, re, sys
G = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice7/find_globe/work/'
idx = json.load(open(G + 'index.json'))
skip = set(json.load(open(G + 'dupe_skip.json'))) | {'S_002191', 'S_008023', 'S_007685', 'S_020205'}
one = {}
for f in ('onespk.jsonl', 'onespk2.jsonl'):
    for l in open(G + f):
        if l.strip(): d = json.loads(l); one[d['spk']] = d
US = re.compile(r'(?i)united states|american|southern|texas|georgia|alabama|tennessee|carolina|kentucky|virginia|mississippi|louisiana|oklahoma|arkansas|midwest|new orleans')
pool, why = [], {}
for s, d in idx.items():
    if d['gender'] != ['female'] or d['age'] != ['twenties'] or d['dur'] < 300: continue
    acc = ' | '.join(d['acc'])
    if not US.search(acc) or re.search(r'(?i)india|england|canad|austral|non.native', acc):
        why[s] = 'accent ' + acc; continue
    if s in skip: why[s] = 'round-7 speaker or duplicate id'; continue
    o = one.get(s)
    if o and (o['iqr_st'] > 3 or o['share_off_4st'] > 0.15): why[s] = f"two voices under one id (clip F0 IQR {o['iqr_st']} st)"; continue
    if o and o['f0_median_of_clips'] < 150: why[s] = f"male-range F0 {o['f0_median_of_clips']} Hz"; continue
    pool.append({'spk': s, 'minutes': round(d['dur'] / 60, 2), 'accent': d['acc'], 'age': d['age'], 'gender': d['gender'],
                 'n_clips': len(d['rows']), 'r7_f0': o and o['f0_median_of_clips']})
pool.sort(key=lambda r: -r['minutes'])
json.dump({'pool': pool, 'dropped': why}, open('work/pool.json', 'w'), indent=1)
print('pool', len(pool), 'dropped', len(why))
import collections; print(collections.Counter(v.split(' ')[0] for v in why.values()))
