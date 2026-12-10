"""v14 stage 5: ink-preserving background clean on both images, then the tuft (after the clean, so it cannot
be flood-filled away), then the last local cleanups. Output: pre-freckle images."""
import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/herleft/tools')
from lib14 import *
import fixes14 as fx
os=__import__('os'); os.chdir(F14)
c=load('w/s4a_c.png'); b=load('w/s4a_b.png')
c,bgc=newclean(c); b,bgb=newclean(b)
np.save('w/bg_c.npy',bgc); np.save('w/bg_b.npy',bgb)
save(c,'w/s5a_c.png'); save(b,'w/s5a_b.png')
print('stage5a ok')
# ---------------- tuft (after the clean) ----------------
import tuft14 as tf
cy,cx,ry,rx=tf.measure(b)
wisps=tf.layout(cy,cx,ry,rx)
# old v13 tuft haze inside the mons V (light streaks): pulled back to the smoothed skin under it
Vr=np.zeros((H,W),bool)
for y in range(1062,1164):
    x0=np.interp(y,cy,cx)+6.5
    x1=np.interp(y,ry,rx)-2.5 if y>=1088 else 712
    Vr[y,int(np.ceil(x0)):int(x1)]=True
Lb=lum(b)
med=cv2.medianBlur(np.clip(b,0,255).astype(np.uint8),31).astype(np.float32)
S=np.where(Vr[...,None],med,b)
ex=np.clip((Lb-lum(S)-1.5)/3.0,0,1)*Vr
b=b*(1-ex[...,None])+S*ex[...,None]
print('tuft haze px touched',int((ex>0).sum()))
Lb0=lum(b)
b=tf.render(b,wisps,Lref=Lb0)
# clothed: the old cream specks above the waistband go (skin there is identical to the bare's), then the same
# wisps clipped at the waistband's top outline
kq,xs_,ys_=tf.waist_edge(c)
print('waist edge resid',round(float(np.abs(np.polyval(kq,xs_)-ys_).max()),2))
yy,xx=fx.yy,fx.xx
edge=np.polyval(kq,np.clip(xx,678,716))
sd=yy+0.5-edge
b0=load('w/s5a_b.png')
reg=(xx>=676)&(xx<=716)&(yy>=1036)&(sd<-1.2)&(np.abs(lum(c)-lum(b0))>0)
reg&=(xx>=fx.xx*0+0)   # placeholder
reg&=~fx.box(0,0,676,H)
c[reg]=b0[reg]
print('clothed px restored from bare above the waistband',int(reg.sum()))
clip=lambda gx,gy: np.clip(-(gy-np.polyval(kq,np.clip(gx,678,716)))-0.6,0,1)*(gx<716)+(gx>=716)*0
c=tf.render(c,wisps,clipfn=clip,Lref=lum(c))
save(c,'w/s5b_c.png'); save(b,'w/s5b_b.png')
print('stage5b ok')
# ---------------- post: local cleanups found in the sweep ----------------
import garm14 as gm
from lib import despeckle
def lightspeck(a, region, thr=8, k=9, maxarea=20):
    L=lum(a); med=cv2.medianBlur(np.clip(a,0,255).astype(np.uint8),k).astype(np.float32)
    cand=((L-lum(med))>thr)&region
    n,lab,st,_=cv2.connectedComponentsWithStats(cand.astype(np.uint8),8)
    sm=np.zeros_like(cand)
    for i in range(1,n):
        if st[i,4]<=maxarea: sm|=(lab==i)
    sm=fx.dil(sm,1)&region
    w=cv2.GaussianBlur(sm.astype(np.float32),(0,0),0.6)[...,None]
    return a*(1-w)+med*w, int(sm.sum())
def post_common(a, tag):
    # faint speck on the thigh below the fingers
    a,n=despeckle(a,fx.box(842,1256,862,1276),thr=5,maxarea=30,k=9); print(tag,'thigh speck',int(n))
    return a
c=post_common(c,'clothed'); b=post_common(b,'bare')
# bare: dark specks in the heel sole band, pale specks on the far foot's band edge, buttock rim ghost line
b,n=despeckle(b,fx.box(946,2338,964,2358),thr=10,maxarea=12,k=7); print('bare heel specks',int(n))
b,n=lightspeck(b,fx.box(718,2304,736,2314),thr=8,k=9); print('bare far-foot pale specks',n)
b,_=gm.rim_rebuild(b,1003,1136,930,1030,hw=1.8,rim_w=7.0)
dot=fx.box(977,1065,983,1071)
b=harmonic_fill(b,dot,fx.dil(dot,3)&~dot,iters=150)
# clothed: light chip in the glove's lower-left corner ink
L=lum(c)
chip=fx.box(834,1197,840,1203)&(L>150)
c[chip]=INK*0.85+c[chip]*0.15; print('glove chip px',int(chip.sum()))
# clothed: small tan tick with a light streak on the crescent beside the glove (from the base composite)
tick=fx.box(950,1112,955,1127)
c=harmonic_fill(c,tick,fx.dil(tick,3)&~tick&(lum(c)>195),iters=200)
# both: 1-row jog in the back-thigh outline at y 1400 (left by the old stray-line removal)
import s4fix as s4
c=s4.morph_rows(c,1395,1405,956,972); b=s4.morph_rows(b,1395,1405,956,972)
# both: gluteal fold follow-ups (warm fold shadow, smooth rim taper below the fold)
import foldfix as ff
c=ff.rim_edge(ff.fold_chroma(c)); b=ff.rim_edge(ff.fold_chroma(b))
# both: spur left on the shin front line below the knee where the far-leg line used to branch off
import vline
c=vline.redraw(c,1758,1781,785,812); b=vline.redraw(b,1758,1781,785,812)
# bare: near sole bottom line (lumps, a light gap at x 929, a brown strip above it) re-drawn smooth, same weight
import feet14 as ft
b=vline.sole_redraw(b,770,946,[(x,float(ft.ysl(x))) for x in range(760,951,10)],hw=1.75)
# bare: nub where the far foot's top line joins the near leg line
b=vline.sole_redraw(b,708,742,[(704,2275.5),(708,2274.5),(716,2272.5),(724,2270),(732,2266.5),(740,2263.5),(746,2261)],
                    hw=1.75,bodyw=1.5,bgw=3.0,sig=4.0,body='below')
# bare: the arm's back contour ended in a stub at y 562 (cut by the shoulder-band fix); it now runs on and
# merges into the shoulder contour, tapering (as in v12/v13 and under the clothed sleeve)
pts=catmull([(946.9,582),(947.4,572),(948.6,564),(950.4,557),(952.8,550),(955.6,543.5),(958.3,538.5),(960.2,535.0)],n=20)
ln=stroke(pts,np.interp(np.linspace(0,1,len(pts)),[0,0.3,0.7,1],[2.7,2.5,1.9,1.2]))
b=b*(1-ln[...,None])+INK*ln[...,None]
# bare: the hard-edged highlight oval on the upper chest (from the base, sharpened by the form-preserving pale map)
# gets a soft edge (DECISIONS C)
import softhl
b=softhl.soften(b,692,545,765,592,sig=5.5,amt=0.85)
save(c,'w/pre_c.png'); save(b,'w/pre_b.png')
print('stage5 post ok')
