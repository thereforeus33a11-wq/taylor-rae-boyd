import sys,re
arch=open(sys.argv[1],encoding='utf-8').read().split('\n')
drafts={n:open(f"{sys.argv[2]}/draft_{n}/04_prompt.txt",encoding='utf-8').read() for n in ['ives-spine','human-first']}
lds={n:open(f"{sys.argv[2]}/draft_{n}/03_long_description.txt",encoding='utf-8').read() for n in drafts}
# split Ives prompt lines (36-79) into sentences
for ln in list(range(36,80)):
    t=arch[ln-1].replace('Ives','Taylor Rae Boyd') if ln==36 else arch[ln-1]
    if not t.strip(): continue
    sents=re.split(r'(?<=[.!?"])\s+(?=[A-Z•])',t)
    for s in sents:
        s=s.strip()
        if len(s)<4: continue
        res={n:(s in d) for n,d in drafts.items()}
        if not all(res.values()):
            print(f"L{ln}", {k:('Y' if v else 'MISSING') for k,v in res.items()}, '|', s[:110])
