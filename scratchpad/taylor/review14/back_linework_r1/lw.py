import numpy as np, sys
from PIL import Image
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/'
bg=np.array([203,202,202])
def load(p):
    A=np.array(Image.open(p).convert('RGB')).astype(float)
    return A
def edges(A):
    L=A.mean(2)
    fig=np.abs(A-bg).max(2)>8
    res=[]
    for y in range(30,2440):
        r=fig[y]
        d=np.diff(r.astype(int))
        for x in np.where(d==1)[0]+1:   # bg->fig at x (left edge)
            seg=L[y,x:x+16]; 
            w=0; k=0
            while k<4 and k<len(seg) and seg[k]>=150: w+=max(0,(200-seg[k])/170); k+=1
            for v in seg[k:]:
                if v<150: w+= min(1,(200-v)/170)
                else: w+=max(0,(200-v)/170) if v<195 else 0; break
            res.append((y,x,'L',w))
        for x in np.where(d==-1)[0]:   # fig at x, bg at x+1 (right edge)
            seg=L[y,max(0,x-15):x+1][::-1]
            w=0; k=0
            while k<4 and k<len(seg) and seg[k]>=150: w+=max(0,(200-seg[k])/170); k+=1
            for v in seg[k:]:
                if v<150: w+= min(1,(200-v)/170)
                else: w+=max(0,(200-v)/170) if v<195 else 0; break
            res.append((y,x,'R',w))
    return res
def tracks(res):
    T=[]  # each: list of (y,x,w)
    open_={}
    from collections import defaultdict
    by=defaultdict(list)
    for y,x,s,w in res: by[(y,s)].append((x,w))
    act=[]
    for y in range(30,2440):
        for s in 'LR':
            pts=by.get((y,s),[])
            used=set()
            for t in act:
                if t['s']!=s or t['y']!=y-1: continue
                best=None
                for i,(x,w) in enumerate(pts):
                    if i in used: continue
                    if abs(x-t['x'])<=6 and (best is None or abs(x-t['x'])<abs(pts[best][0]-t['x'])): best=i
                if best is not None:
                    used.add(best); x,w=pts[best]; t['pts'].append((y,x,w)); t['x']=x; t['y']=y
            for i,(x,w) in enumerate(pts):
                if i not in used:
                    t={'s':s,'x':x,'y':y,'pts':[(y,x,w)]}; act.append(t); T.append(t)
    return [t for t in T if len(t['pts'])>15]
if __name__=='__main__':
    for p in sys.argv[1:]:
        A=load(p); res=edges(A); T=tracks(res)
        print(p.split('/')[-1], len(T))
        for t in T:
            P=np.array(t['pts'],float)
            ys,xs,ws=P[:,0],P[:,1],P[:,2]
            # slope
            k=5
            out=[]
            for i in range(len(P)):
                a=max(0,i-k); b=min(len(P)-1,i+k)
                if b==a: continue
                s=(xs[b]-xs[a])/(ys[b]-ys[a])
                if abs(s)>1.5: out.append(np.nan); continue
                out.append(ws[i]/np.sqrt(1+s*s))
            out=np.array(out)
            print(t['s'],'y',int(ys[0]),'-',int(ys[-1]),'x',int(xs[0]),'->',int(xs[-1]),'med w %.2f'%np.nanmedian(out))
