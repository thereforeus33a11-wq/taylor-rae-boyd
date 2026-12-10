"""v14 stage 3: feet. The old (v12, stair-stepped) sole bands go back to tan; one new smooth sole band in both
images (same edge), far-foot toe rim, and the pale Y-strap marks on the bare feet."""
import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/herleft/tools')
from lib14 import *
import feet14 as ft, pickle
os=__import__('os'); os.chdir(F14)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); X=np.arange(W,dtype=np.float32)
Kc=load('w/Kc2.png'); Kb=load('w/Kb2.png')
mm=pickle.load(open('w/feet_masks.pkl','rb'))
ysl=ft.ysl(X)
regN=(yy>=ysl[None,:]-34)&(yy<=ysl[None,:]+2)&(xx>=652)&(xx<=970)
regN|=(xx>=900)&(xx<=970)&(yy>=2296)&(yy<=2370)
fsx=ft.fs(np.clip(X,651.5,742))
regF=(yy>=fsx[None,:]-14)&(yy<=fsx[None,:]+2)&(xx>=646)&(xx<=746)&(yy<2330)
reg=(regN|regF)&(yy>=2280)
def revert(img):
    o,old=ft.revert_old_band(img,reg)
    return o,old
Kc3,oc=revert(Kc); Kb3,ob=revert(Kb)
print('old band px clothed',int(oc.sum()),'bare',int(ob.sum()))
near,far=ft.band_masks()
cov=np.maximum(near,far)
Kc3=ft.paint_pale(Kc3,cov); Kb3=ft.paint_pale(Kb3,cov)
s=ft.strap_marks(mm)
Kb3=ft.paint_pale(Kb3,s*(1-cov),pink=False)
from lib import _g1d
import fixes14 as fx
# ---- bare: stray stub right of the far big-toe nail ----
L=lum(Kb3)
stub=fx.box(673,2290,688,2298)&(L<150)
stub=fx.dil(stub,1)&fx.box(672,2290,689,2298)
Kb3=harmonic_fill(Kb3,stub,fx.box(664,2289,705,2306)&~stub&(skinness(Kb3)>0.5)&(L>120),iters=300)
print('stub px',int(stub.sum()))
# ---- bare: brown wedge inside the heel corner -> band colour, heel line re-stroked ----
hcp=[(935,float(ysl[935])),(946,float(ysl[946])-0.4),(955,2357.5),(961,2350.5),(963.6,2342),(964.2,2332),(963.6,2318)]
hc=catmull(hcp,n=30)
inside=poly([(920,2300),(963.6,2300)]+[tuple(p) for p in hc[::-1]]+[(920,float(ysl[920])-0.5)])>0.5
L=lum(Kb3)
near_hc=stroke(hc,12.0)>0.5
wedge=inside&fx.box(920,2334,968,2368)&(L>55)&(L<150)&near_hc
good=inside&fx.box(915,2330,968,2370)&(L>=185)
Kb3=harmonic_fill(Kb3,wedge,good,iters=300)
ink=stroke(hc,np.interp(np.linspace(0,1,len(hc)),[0,0.6,1],[2.9,3.3,3.3]))
Kb3=Kb3*(1-ink[...,None])+INK*ink[...,None]
print('heel wedge px',int(wedge.sum()))
# ---- both: heel-back rim band rebuilt with a smooth (sub-pixel) inner edge ----
def heel_rim(K, y0=2284, y1=2338):
    L=lum(K); out=K.copy()
    ys=np.arange(y0,y1); es=[]
    for y in ys:
        r=np.nonzero(L[y,930:972]<100)[0]
        x=930+r[0]
        e=x-1+(L[y,x-1]-100)/max(L[y,x-1]-L[y,x],1)+0.5
        es.append(e)
    es=_g1d(np.array(es,np.float32),2.0)
    for y,e in zip(ys,es):
        row=K[y]; Lr=L[y]
        rimpx=[row[x] for x in range(int(e)-6,int(e)) if Lr[x]>185]
        if not rimpx: continue
        rc=np.mean(rimpx,0)
        sk=K[y,int(e)-9]
        f=np.clip(min((y-y0)/6.0,(y1-y)/6.0),0,1)
        for x in range(int(e)-7,int(np.ceil(e))):
            d=e-(x+0.5)
            if d<=0: continue
            a=float(np.clip(3.4-d,0,1))
            new=rc*a+sk*(1-a)
            out[y,x]=out[y,x]*(1-f)+new*f
    return out
Kb3=heel_rim(Kb3); Kc3=heel_rim(Kc3)
save(Kc3,'w/Kc3.png'); save(Kb3,'w/Kb3.png')
print('stage3 ok')
