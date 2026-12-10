import json,sys
p=sys.argv[1]; n=int(sys.argv[2]) if len(sys.argv)>2 else 500
lab={}
for l in open(p):
    try: d=json.loads(l)
    except: continue
    t=d.get('type')
    if t=='started':
        lab[d.get('key')]=(d.get('label'),d.get('phase'))
    elif t=='result':
        r=d.get('result')
        s=json.dumps(r) if not isinstance(r,str) else r
        print(f"[RESULT {lab.get(d.get('key'),('?','?'))[0]}] {s[:n]}")
    elif t=='launched': pass
    else:
        print(f"[{t}] {json.dumps(d)[:n]}")
