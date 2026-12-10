import json, re, sys
S="/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad"
KW=re.compile(r"chest|bust|breast|boob|a-cup|\bAA\b|\bcups?\b|pudding|\bpecs?\b|flat",re.I)
d=json.load(open('work/patch_rows.json'))
cov={}
for r in d['rows']:
    t=open(r['file'],encoding='utf-8').read()
    if t.count(r['old'])==1:
        i=t.index(r['old']); a=t.count('\n',0,i)+1; b=a+r['old'].count('\n')
        for n in range(a,b+1): cov.setdefault(r['file'],{}).setdefault(n,[]).append(r['id'])
files=sys.argv[1:]
for f in files:
    L=open(f,encoding='utf-8',errors='replace').read().split('\n')
    hits=[(i+1,l) for i,l in enumerate(L) if KW.search(l)]
    print(f"=== {f.replace(S+'/','S/')}  raw={len(hits)}")
    for n,l in hits:
        c=cov.get(f,{}).get(n)
        if c: continue
        ms=[m.start() for m in KW.finditer(l)]
        snips=' || '.join(l[max(0,m-60):m+70] for m in ms[:3])
        print(f"  {n}: {snips[:400]}")
