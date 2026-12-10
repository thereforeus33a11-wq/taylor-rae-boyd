import json, re, sys, statistics
d = json.load(open(sys.argv[1]))
OPEN = re.compile(r'<\s*(think|say|feel|look|do|wait)\s*>', re.I)
EXPRS = set('neutral smile grin laugh angry annoyed sad shy smug surprised think worried pout'.split())
ACTIONS = ['search','read','remember','me','gossip','told','notebook','activity','temp','sleep','wake','quiet']
def parse(t):
    out=[]; buf=t; 
    while True:
        m=OPEN.search(buf)
        if not m: break
        tag=m.group(1).lower(); buf=buf[m.end():]
        c=re.search(r'<\s*/\s*%s\s*>'%tag, buf, re.I)
        if not c:
            out.append(('LOST_UNCLOSED',tag+': '+buf[:40].replace('\n',' ')))
            if tag=='say': out.append(('say',re.sub(r'<[^>]*$','',buf)))
            break
        out.append((tag,buf[:c.start()].strip())); buf=re.sub(r'^<\s*/\s*\w+\s*>','',buf[c.start():])
    return out
stats={}
for sc,ans in d['answers'].items():
    for k,v in sorted(ans.items()):
        p=parse(v['text']); m=k[0]
        s=stats.setdefault(m,{'n':0,'empty':0,'lost':0,'says':0,'saywords':[],'badfeel':0,'feels':0,'dos':0,'baddo':0,'waits':0,'nowait':0,'waitlow':0,'secs':[],'search':0,'temp':0})
        s['n']+=1; s['secs'].append(v['sec'])
        if not v['text'].strip(): s['empty']+=1
        issues=[]
        nw=0
        for tag,body in p:
            if tag=='LOST_UNCLOSED': s['lost']+=1; issues.append('UNCLOSED '+body)
            elif tag=='say': s['says']+=1; s['saywords'].append(len(body.split()))
            elif tag=='feel':
                s['feels']+=1; parts=re.split(r'[\s,]+',body)
                if parts[0].lower() not in EXPRS: s['badfeel']+=1; issues.append('feel '+body)
            elif tag=='do':
                for line in body.split('\n'):
                    line=line.strip()
                    if not line: continue
                    s['dos']+=1
                    mm=re.match(r'^([a-z]+)\s*:?\s*([\s\S]*)$',line,re.I)
                    verb=mm.group(1).lower() if mm else ''
                    arg=mm.group(2) if mm else ''
                    bad = verb not in ACTIONS
                    if verb=='me' and (not re.match(r'^(like|hate|want|interest|habit)s?\s*:?\s*[^|]',arg,re.I)): bad=True
                    if verb=='activity' and ('@' not in arg or '·' in arg): bad=True
                    if verb=='search': s['search']+=1
                    if verb=='temp': s['temp']+=1
                    if bad: s['baddo']+=1; issues.append('do '+line[:60])
            elif tag=='wait':
                nw+=1
                try:
                    if float(body)<30: s['waitlow']+=1; issues.append('wait '+body)
                except: issues.append('wait? '+body)
        if nw==0: s['nowait']+=1
        s['waits']+=nw
        print(f"{sc:12} {k}  {v['sec']:>4}s  tags={[t for t,_ in p]}  issues={issues}")
print()
for m,s in sorted(stats.items()):
    print(m, {k:(round(statistics.mean(v),2) if isinstance(v,list) and v else v) for k,v in s.items()})
