import json, statistics as st, collections, sys
D='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice3/'
u=json.load(open(D+'unblind.json')); j=json.load(open(D+'judged.json'))
rows=[]
for b,m in u.items():
    t=j[b+'|total']; a=t['avg']
    sc=[j[k] for k in j if k.startswith(b+'|gemini')]
    pitches=collections.Counter(x.get('pitch') for x in sc)
    hi_acc=max(x['accent_authenticity'] for x in sc)
    rows.append(dict(b=b,aud=m['audition'],model=m['model'],var=m['variant'],text=m['text_kind'],
      tot=t['total'],ovr=a['overall_fit'],acc=a['accent_authenticity'],exp=a['expressiveness'],per=a['personality_fit'],
      nat=a['naturalness'],age=a['age_fit'],cons=a['consistency'],bland=m['meter']['blandness'],f0=m['meter']['f0_median_hz'],
      l0f0=m.get('l0_f0_hz'),pitch=pitches,hiacc=hi_acc,probs=t['problems'], ln=m['lines_1_6']))
def grp(key):
    g=collections.defaultdict(list)
    for r in rows: g[key(r)].append(r)
    print(f"\n{'group':38s} n  tot(mean/best) ovr(m/b) acc(m/b) exp(m/b) cons(m) BLAND(m/min) F0(m) pitchlabels  girl/cartoon/breathy tags")
    for k,v in sorted(g.items(), key=lambda kv:-st.mean(r['tot'] for r in kv[1])):
        f=lambda s: (st.mean(r[s] for r in v), max(r[s] for r in v))
        pc=collections.Counter(); 
        for r in v: pc.update(r['pitch'])
        tg=collections.Counter()
        for r in v: tg.update({t:c for t,c in r['probs'].items() if t in('girlish-giggly','cartoon-accent','breathy-sultry','rasp-old-motherly','general-american')})
        print(f"{str(k):38s} {len(v):2d} {f('tot')[0]:5.2f}/{f('tot')[1]:5.2f} {f('ovr')[0]:.2f}/{f('ovr')[1]:.1f} {f('acc')[0]:.2f}/{f('acc')[1]:.2f} {f('exp')[0]:.2f}/{f('exp')[1]:.2f} {st.mean(r['cons'] for r in v):.2f} {st.mean(r['bland'] for r in v):5.1f}/{min(r['bland'] for r in v):4.1f} {st.mean(r['f0'] for r in v):5.0f} {dict(pc)} {dict(tg)}")
grp(lambda r:r['model'])
grp(lambda r:(r['model'],r['var']))
grp(lambda r:(r['model'],r['text']))
grp(lambda r:r['text'])
print('\nmax single-judge accent per audition (top):')
for r in sorted(rows,key=lambda r:-r['hiacc'])[:10]: print(r['b'],r['aud'],r['hiacc'],round(r['acc'],2))
# all individual judge accent scores distribution
allacc=collections.Counter(j[k]['accent_authenticity'] for k in j if '|gemini' in k)
print('accent score distribution', sorted(allacc.items()))
allovr=collections.Counter(j[k]['overall_fit'] for k in j if '|gemini' in k)
print('overall dist', sorted(allovr.items()))
allexp=collections.Counter(j[k]['expressiveness'] for k in j if '|gemini' in k)
print('exp dist', sorted(allexp.items()))
# accent heard phrases tally
ah=collections.Counter()
for k in j:
    if '|gemini' in k:
        s=j[k].get('accent_heard','').lower()
        cat='general american' if 'general american' in s or 'neutral' in s else ('southern' if 'southern' in s or 'drawl' in s or 'twang' in s or 'texas' in s else s)
        ah[cat]+=1
print(ah.most_common(12))
# per judge mean accent
pj=collections.defaultdict(list)
for k in j:
    if '|gemini' in k: pj[k.split('|')[1]].append(j[k]['accent_authenticity'])
print({m:round(st.mean(v),2) for m,v in pj.items()})
# L0 vs cloned: does the accent survive? meter only; judges heard full audition
