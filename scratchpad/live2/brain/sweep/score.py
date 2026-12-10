import json, os, sys, re, statistics as st
HERE = os.path.dirname(os.path.abspath(__file__)); B = os.path.dirname(HERE)
sys.path.insert(0, B)
import analyze as A
M = 'e2ee-gemma-4-26b-a4b-uncensored-p'
P = {p['id']: p for p in A.PROMPTS}
HE = re.compile(r"\b(he|him|his|he's|he'll|she|her|she's)\b", re.I)
LOOKOPEN = re.compile(r"^\W*(look(in'?g?)? at|there (it is|they are|he is|she is)|they'?re lookin|he'?s lookin|poor thing)", re.I)
SIMILE = re.compile(r"\blike (a|an|some|someone|somebody)\b", re.I)
def score(res, parsed, label, keyfilter=None):
    rows = []
    for k, o in res.items():
        if not k.startswith(M + '|'): continue
        pid = k.split('|')[1]; p = P[pid]
        addressed = ('They say:' in p['event']) or ('They type:' in p['event'])
        v = A.validity(o.get('content', ''), parsed.get(k, {}), addressed)
        tr = ' / '.join(x.strip() for x in v['app_think'])
        ck = A.checks(tr, p['input']) if tr else None
        rows.append(dict(k=k, pid=pid, load=p['load'], core=p['core'], v=v, tr=tr, ck=ck, o=o))
    n = len(rows); th = [r for r in rows if r['ck']]
    passed = [r for r in th if r['ck']['passed']]
    fails = {}
    for r in th:
        c = r['ck']
        for name in ('restate', 'fmt', 'tidy', 'meta'):
            if c[name]: fails[name] = fails.get(name, 0) + 1
        if c['banned']: fails['banned'] = fails.get('banned', 0) + 1
    words = {L: st.median([r['ck']['words'] for r in th if r['load'] == L] or [0]) for L in ('light', 'medium', 'heavy')}
    # whose gender: count traces/says that use he/she pronouns for the person (crude: any he/him/his in think, excluding quotes of kiki = she)
    he = sum(1 for r in rows if re.search(r"\b(he|him|his|he's)\b", r['tr'] + ' ' + ' '.join(r['v']['app_said']), re.I))
    lookopen = sum(1 for r in th if LOOKOPEN.search(r['tr']))
    simile = sum(len(SIMILE.findall(r['tr'])) for r in th)
    sec = [float(r['o']['sec']) for r in rows]; ttft = [float(r['o']['ttft']) for r in rows if r['o'].get('ttft') is not None]
    fs = [float(r['o']['t_first_say']) for r in rows if r['o'].get('t_first_say') is not None]
    valid = sum(1 for r in rows if r['v']['valid'])
    print(f"{label}: n={n} think={len(th)} pass={len(passed)}/{len(th)} ({len(passed)/max(1,len(th)):.0%}) fails={fails} tagvalid={valid}/{n} "
          f"words L/M/H={words['light']}/{words['medium']}/{words['heavy']} he={he} lookopen={lookopen}/{len(th)} like-a={simile} "
          f"ttft={st.median(ttft):.2f} say={st.median(fs):.2f} total={st.median(sec):.2f}")
    return rows
orig = A.RES; origp = A.PARSED
s09 = score({k: v for k, v in orig.items() if k.startswith(M)}, origp, 'T0.9 (main run, 3 reps)')
s07 = score(json.load(open(os.path.join(HERE, 't07.json'))), json.load(open(os.path.join(HERE, 't07_parsed.json'))), 'T0.7 (2 reps)')
s10 = score(json.load(open(os.path.join(HERE, 't10.json'))), json.load(open(os.path.join(HERE, 't10_parsed.json'))), 'T1.0 (2 reps)')
for lab, rows in (('T0.7', s07), ('T1.0', s10)):
    print('---', lab, 'flagged traces')
    for r in rows:
        if r['ck'] and not r['ck']['passed']:
            c = r['ck']; print(' ', r['k'].split('|', 1)[1], 'restate' if c['restate'] else '', c['banned'], 'fmt' if c['fmt'] else '', 'tidy' if c['tidy'] else '', 'meta' if c['meta'] else '', '|', r['tr'][:160])
        if not r['v']['valid']:
            print('  TAG', r['k'].split('|', 1)[1], r['v']['problems'])
json.dump({lab: [dict(k=r['k'], tr=r['tr'], said=r['v']['app_said'], ck=r['ck'], problems=r['v']['problems']) for r in rows] for lab, rows in (('T0.7', s07), ('T1.0', s10))},
          open(os.path.join(HERE, 'sweep_rows.json'), 'w'), indent=1, ensure_ascii=False)
