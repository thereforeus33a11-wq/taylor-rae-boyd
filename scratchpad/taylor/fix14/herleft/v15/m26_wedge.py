"""hair tips behind the arm: the arm's back outline and the hair's edge line had merged into one 5-7 px black wedge;
keep the arm outline at its normal ~3.4 px (smooth AA right edge) and turn the extra width into occluded hair"""
from common import *
from lib import _g1d
Y0,Y1=776,840
def fix(src,dst):
    im=load(src).astype(np.float32); L=lum(im)
    ys=np.arange(Y0,Y1); a=[]
    for y in ys:
        r=L[y,944:968]; k=int(np.argmax(r<110))
        x=944+k
        prev=r[k-1] if k>0 else r[k]
        a.append(x-1+(prev-110)/max(prev-r[k],1e-3))
    a=_g1d(np.array(a),3.0)
    e=a+3.4
    reg=np.zeros(L.shape,bool)
    for j,y in enumerate(ys):
        for x in range(int(np.floor(e[j]-0.5)),int(e[j])+9):
            if L[y,x]<140 or x<e[j]+0.5: reg[y,x]=True
            else: break
    valid=box(944,768,985,848)&~reg&(L>=140)&(xx>950)
    F=harmonic_fill(im,reg,valid,iters=600)
    out=im.copy()
    ink=np.array(INK,np.float32)
    for j,y in enumerate(ys):
        # fade the effect in/out over the first/last rows
        fw=min(1.0,(y-Y0+1)/4.0,(Y1-y)/4.0)
        for x in range(int(np.floor(e[j]-0.5)),int(e[j])+9):
            if not reg[y,x]: continue
            c=np.clip(e[j]-x+0.5,0,1)
            occ=0.80+0.20*np.clip((x-e[j])/4.0,0,1)
            new=c*ink+(1-c)*F[y,x]*occ
            out[y,x]=im[y,x]*(1-fw)+new*fw
    save(out,dst)
fix('w/m22_b.png','w/m26_b.png'); fix('w/m25_c.png','w/m26_c.png')
# the hair strand that used to run into the wedge now stops short: carry it on to the outline as a thin line
from tools15 import draw_stroke
for nm in ['w/m26_b.png','w/m26_c.png']:
    o=load(nm).astype(np.float32)
    o=draw_stroke(o,[(958.4,786),(957.6,794),(956.6,800),(955.8,804)],lambda t:0.95-0.25*t,lambda t:(42,30,26),lambda t:1.0)
    save(o,nm)
