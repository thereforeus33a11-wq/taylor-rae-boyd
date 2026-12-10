import os,glob,fnmatch,sys,json,re
sys.path.insert(0,os.path.dirname(__file__))
from entries import E
def excluded(rel,ex):
    for p in ex:
        for q in (p, p[3:] if p.startswith('**/') else None):
            if q and fnmatch.fnmatch(rel,q): return True
    return False
def walk(src,ex):
    out=[]
    if os.path.isfile(src): return [src]
    for r,ds,fs in os.walk(src):
        for f in fs:
            full=os.path.join(r,f); rel=os.path.relpath(full,src)
            if not excluded(rel,ex): out.append(full)
    return out
missing=[]
for e in E:
    src=e['src']
    if ' (' in src: e['bytes']=None; continue
    g=glob.glob(src)
    if not g: missing.append((e['action'],src)); e['bytes']=None; continue
    if e['action']=='exclude':
        tot=0
        for x in g:
            if os.path.isfile(x): tot+=os.path.getsize(x)
            else:
                for r,ds,fs in os.walk(x):
                    for f in fs:
                        try: tot+=os.path.getsize(os.path.join(r,f))
                        except OSError: pass
        e['bytes']=tot
    else:
        fl=[f for x in g for f in walk(x,e['excludes_inside'])]
        e['_files']=fl; e['bytes']=sum(os.path.getsize(f) for f in fl)
print('missing:',missing)
inc=[e for e in E if e['action']!='exclude']
print('entries',len(E),'include',len(inc),'files',sum(len(e['_files']) for e in inc),'bytes',sum(e['bytes'] for e in inc))
for e in inc:
    if e['bytes']>2_000_000: print('big',e['dest'],e['bytes'])
json.dump(E,open(os.path.join(os.path.dirname(__file__),'_E.json'),'w'),default=str)
