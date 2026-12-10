"""Mechanical voice markers over the first reply of each situation, per run. Output: samples/markers.json + table on stdout."""
import json, re
V = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/alive3'
d = json.load(open(V + '/voice/samples/first_replies.json'))
doc = open(V + '/live/persona/Taylor_ID.txt').read().lower()
def grams(t, n=6):
    w = re.findall(r"[a-z']+", t.lower()); return {' '.join(w[i:i+n]) for i in range(len(w)-n+1)}
docg = grams(doc)
PAT = {
 'planner_ill': r"\b(i'?ll|i will|let'?s|we'?ll) (make|give|tell|be|let|see|play|check|keep|ask)\b|\bi want to see if\b|\bwe'?ll see\b",
 'they_want': r"\bthey want\b|\bthey'?ll want\b",
 'bracket_narration': r"\bthey'?re (looking|smiling|staring|just sitting|sitting there|facing)\b|\bcamera'?s on\b|\b(looking|staring) at the screen\b|\blooking away\b",
 'clothes': r"\b(mesh|boots?|skirt|cargos?|platforms?|got on|earrings?|fit|collar|nails|choker|fringe|lipstick|wing|shirt|hair|outfit|cardigans?|waist|pockets|yohji|wearing|wore|tank)\b",
 'home': r"\b(grandma|tupperware|church|cat drug|supper|porch|engine|truck|dogs?|hound|chicken|broke|biscuits?|gravy|weather|storm|hardware store|laundry|homemade|sewing machine|microwave|eaten|plate|dinner table|stray|paint)\b",
 'regional': r"\b(sugar|hon|darling|bless (your|their) heart|y'?all|fixing to|ain'?t|welp|reckon|hell|drug in|poor thing|my foot)\b",
}
out = {}
rows = []
for run, sits in d.items():
    m = {k: 0 for k in PAT}; m.update(emdash=0, lowercase_say_start=0, doc_6gram_copies=0, think_words=[], say_words=[], restated_cuts=0, past_cuts=0, other_cuts=0, empty_think=0, empty_say=0, n=0)
    for sid, s in sits.items():
        m['n'] += 1
        t, sy = s['thought'] or '', s['said'] or ''
        for k, p in PAT.items():
            src = t if k in ('planner_ill', 'they_want', 'bracket_narration') else t + ' ' + sy
            m[k] += len(re.findall(p, src, re.I))
        m['emdash'] += (t + sy).count('—') + (t + sy).count('–')
        m['lowercase_say_start'] += sum(1 for line in re.split(r'(?<=[.?!])\s+', sy) if line and line[0].islower())
        m['doc_6gram_copies'] += len((grams(t) | grams(sy)) & docg)
        m['think_words'].append(len(t.split())); m['say_words'].append(len(sy.split()))
        m['empty_think'] += 0 if t.strip() else 1; m['empty_say'] += 0 if sy.strip() else 1
        for c in s.get('cuts', []):
            k = 'restated_cuts' if c['why'] == 'restated' else 'past_cuts' if c['why'] == 'past' else 'other_cuts'
            m[k] += 1
    out[run] = m
json.dump(out, open(V + '/voice/samples/markers.json', 'w'), indent=1)
cols = ['n','planner_ill','they_want','bracket_narration','clothes','home','regional','emdash','lowercase_say_start','doc_6gram_copies','restated_cuts','past_cuts','other_cuts','empty_think','empty_say']
print('run'.ljust(20) + ' '.join(c[:9].rjust(9) for c in cols) + '  think_w(median)  say_w(median)')
import statistics
for r, m in out.items():
    print(r.ljust(20) + ' '.join(str(m[c]).rjust(9) for c in cols) + f"  {statistics.median(m['think_words'])!s:>8}  {statistics.median(m['say_words'])!s:>8}")
