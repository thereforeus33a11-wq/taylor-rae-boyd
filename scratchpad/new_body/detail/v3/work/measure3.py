"""Pixel measurement of the eye opening and iris on 1x images (T5, E1, E2), same rules for all three.
Per column: the upper edge is the last stroke pixel (dark, not red) -> opening pixel (iris = red with G~0, or light) transition,
searched in a window around T5's lid edge (-3..+6 px, so a lowered lid is still found); the lower edge is the
opening -> lower lid/skin transition searched in -5..+3 px around T5's lower edge."""
import numpy as np, json, sys
from PIL import Image
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/detail/v3/work/../../E/code'); from geom import EYES
def ip(p,x): return float(np.interp(x,p[:,0],p[:,1]))
def feats(a):
    R,G,B=[a[...,i].astype(float) for i in range(3)]
    L=.3*R+.59*G+.11*B; gr=(G+1)/(R+1); sat=a.max(-1).astype(float)-a.min(-1)
    iris=((gr<0.3)&(L<175))|((R-G>65)&(L<190))
    sclera=(L>=95)&(sat<26)&~iris
    openpx=iris|sclera|(L>=225)          # catchlight/highlight pixels count as opening
    stroke=(L<110)&(gr>=0.3)
    return openpx,stroke,iris,L
def measure(path):
    a=np.asarray(Image.open(path).convert('RGB')); op,st,iris,L=feats(a); out={}
    for eid,E in EYES.items():
        top,bot=E['top'],E['bot']; H={}; T={}; Bm={}
        for x in range(int(np.ceil(top[0,0])),int(top[-1,0])+1):
            yt=ip(top,x); yb=ip(bot,x)
            if yb-yt<1.5: continue
            t=None
            for y in range(int(yt-3),int(yt+7)):
                if st[y,x] and op[y+1,x] and op[min(y+2,a.shape[0]-1),x]: t=y+1; break
            b=None
            for y in range(int(yb+3),int(yb-6),-1):
                if op[y,x] and op[y-1,x] and not op[y+1,x]: b=y; break
            if t is not None and b is not None and b>=t: H[x]=b-t+1; T[x]=t; Bm[x]=b
        cx=int(round(E['iris'][0]))
        if eid=='R': H={x:v for x,v in H.items() if 879<=x<=914}
        xs=sorted(H)
        span=[x for x in range(cx-15,cx+16) if x in H]
        best=(0,None)
        for y in range(int(ip(top,cx))-2,int(ip(bot,cx))+2):
            lo,hi=(cx-24,cx+24) if eid=='L' else (max(cx-24,int(np.ceil(888.3-0.26*(y-308)))+1),917)
            pos=np.nonzero(iris[y,lo:hi])[0]+lo
            if len(pos)<6: continue
            segs=np.split(pos,np.nonzero(np.diff(pos)>8)[0]+1); seg=max(segs,key=len)
            if seg.max()-seg.min()+1>best[0]: best=(int(seg.max()-seg.min()+1),(y,int(seg.min()),int(seg.max())))
        hv=[H[x] for x in xs]
        out[eid]=dict(opening_height_max=int(max(hv)),opening_height_at_iris_centre=int(H.get(cx,-1)),
                      upper_edge_at_iris_centre=T.get(cx),lower_edge_at_iris_centre=Bm.get(cx),
                      opening_width=int(xs[-1]-xs[0]+1),opening_x=[int(xs[0]),int(xs[-1])],columns_found=len(xs),
                      opening_area_px=int(sum(hv)),mean_height_iris_cols=round(float(np.mean([H[x] for x in span])),2),
                      iris_width=best[0],iris_widest_row=best[1],iris_centre_x=(best[1][1]+best[1][2])/2)
    out['iris_spacing']=out['L']['iris_centre_x']-out['R']['iris_centre_x']
    return out
if __name__=='__main__':
    res={n:measure(p) for n,p in [('T5','/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/detail/v3/work/../../../tall5/T5.png'),('E1','/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/detail/v3/work/../eyes_E1.png'),('E2','/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/detail/v3/work/../eyes_E2.png'),('oldE1','/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/detail/v3/work/../../eyes_E1.png'),('oldE2','/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/detail/v3/work/../../eyes_E2.png')]}
    for n,r in res.items():
        for e in 'LR': print(n,e,r[e])
        print(n,'spacing',r['iris_spacing'])
    json.dump(res,open('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/detail/v3/work/measure3.json','w'),indent=1)
