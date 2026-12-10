import json,sys
from collections import Counter
W=int(sys.argv[2]) if len(sys.argv)>2 else 160
def brief(r,depth=0):
    if isinstance(r,dict):
        out=[]
        for k,v in r.items():
            if isinstance(v,list):
                sev=Counter(x.get('severity') for x in v if isinstance(x,dict) and 'severity' in x)
                ex=''
                if v and isinstance(v[0],dict):
                    f=v[0]; ex=' e.g. '+json.dumps({kk:(str(vv)[:90]) for kk,vv in list(f.items())[:4]})
                elif v: ex=' e.g. '+str(v[0])[:W]
                out.append(f"{k}:[{len(v)}]{dict(sev) if sev else ''}{ex if depth==0 else ''}")
            elif isinstance(v,dict): out.append(f"{k}:{{{brief(v,depth+1)}}}")
            elif isinstance(v,str): out.append(f"{k}:{v[:W]!r}")
            else: out.append(f"{k}:{v}")
        return ' | '.join(out)
    if isinstance(r,str): return r[:W*3]
    return str(r)[:W]
lab={}
for l in open(sys.argv[1]):
    d=json.loads(l)
    if d['type']=='started': lab[d['key']]=d['label']
    elif d['type']=='result':
        print('>>',lab.get(d['key']),'::',brief(d['result']))
    elif d['type']!='launched': print('--',json.dumps(d)[:300])
