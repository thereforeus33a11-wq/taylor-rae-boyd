"""Second-pass jobs: for readers whose first late clip scored >= THR (and had no minor flag), score up to 2 more late
sections from other projects (prefer fiction-like titles), plus her EARLIEST solo section (to check she sounded adult then).
python -I jobs2.py THR out.json"""
import json, gzip, glob, re, sys
F = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice8/find_librivox'
THR, OUT = float(sys.argv[1]), sys.argv[2]
d = json.load(gzip.open(F + '/work/readers.json.gz', 'rt'))
rows = [json.loads(l) for f in glob.glob(F + '/work/screen1*.jsonl') for l in open(f)]
NONFIC = re.compile(r'(?i)report|history|letters|essay|sermon|bach|checkbook|manual|treatise|lecture|annual|proceedings|'
                    r'law|dictionary|journal|biography|life of|memoir|science|philosoph|psalm|commentary|expedition|myths|edda')
jobs = []
for x in rows:
    if x.get('score') is None or x['score'] < THR or x.get('minor'): continue
    r = d[x['rid']]
    first = r['first']
    late = [s for s in r['secs'] if s['date'] and s['date'] >= first + 8 and s['pt'] >= 300 and s['url'] and s['url'] != x['url']]
    used = {x['url'].split('/')[-2]}
    fic = [s for s in late if not NONFIC.search(s['title'])] + [s for s in late if NONFIC.search(s['title'])]
    picked = []
    for s in fic:
        ident = s['url'].split('/')[-2]
        if ident in used: continue
        used.add(ident); picked.append(s)
        if len(picked) == 2: break
    for s in picked:
        jobs.append([x['rid'], s['url'], s['date'], min(150, s['pt'] * 0.35), 'late'])
    early = sorted([s for s in r['secs'] if s['date'] and s['date'] <= first + 1 and s['pt'] >= 120 and s['url']], key=lambda s: s['date'])
    if early:
        s = early[0]
        jobs.append([x['rid'], s['url'], s['date'], min(60, s['pt'] * 0.3), 'earliest'])
json.dump(jobs, open(OUT, 'w'))
print(len(jobs), 'jobs for', len({j[0] for j in jobs}), 'readers')
