"""List mined GLOBE_V2 ids that pass the cheap filters and have not been judged: one speaker (clip-median F0 IQR <= 3 st,
<= 15 % of clips > 4 st off), median clip F0 >= 160 Hz (female range; GLOBE gender labels are unreliable), >= 2 min.
python3 -I tools/eligible.py <out_key.json> [max_n]"""
import json, os, sys
idx = json.load(open('work/index.json')); skip = set(json.load(open('work/dupe_skip.json')))
mine = [s for s in json.load(open('work/want_mine.json')) if s not in skip]
one = {}
for f in ('work/onespk.jsonl', 'work/onespk2.jsonl'):
    if os.path.exists(f):
        for l in open(f):
            if l.strip(): d = json.loads(l); one[d['spk']] = d
judged = set()
for f in os.listdir('work'):
    if f.startswith(('judge_', 'triage_')) and f.endswith('.json'): judged |= {k.split('|')[0] for k in json.load(open('work/' + f))}
el = [s for s in mine if s in one and one[s]['iqr_st'] <= 3 and one[s]['share_off_4st'] <= 0.15
      and one[s]['f0_median_of_clips'] >= 160 and s not in judged]
n = int(sys.argv[2]) if len(sys.argv) > 2 else 999
el = sorted(el)[:n]
d = os.path.abspath('work/screen')
json.dump({s: {'wav': f'{d}/{s}.wav'} for s in el}, open(sys.argv[1], 'w'), indent=1)
fail_f0 = sum(1 for s in mine if s in one and one[s]['f0_median_of_clips'] < 160)
fail_one = sum(1 for s in mine if s in one and (one[s]['iqr_st'] > 3 or one[s]['share_off_4st'] > 0.15))
print('checked', len([s for s in mine if s in one]), 'of', len(mine), '| low F0', fail_f0, '| mixed', fail_one, '| new eligible', len(el))
print(' '.join(el))
