"""v14 stage 4: clothed composite and garment-edge repairs, shared line repairs, then (later steps) clean, tuft,
post, freckles."""
import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/herleft/tools')
from lib14 import *
from lib import _g1d
import fixes14 as fx, garm14 as gm, compose14, garmfix, s4fix as s4
os=__import__('os'); os.chdir(F14)
yy,xx=fx.yy,fx.xx
Kc=load('w/Kc3.png'); Kb=load('w/Kb3.png')
# ---------------- clothed: garment over the skin layer ----------------
c,Ae=compose14.compose(Kc)
c=garmfix.run(c)
c=gm.cuff_fill(c)
c=gm.clean_edge(c,[(860,1104),(849.5,1130),(842,1150),(834.5,1170),(834.5,1190),(835,1200)],1105,1200,-1)
c=gm.clean_edge(c,[(940,1140),(942,1175),(944,1200),(945,1215)],1140,1214,+1)
c=s4.waist_corner(c)
# ---------------- near instep line (both): AA re-stroke along one shared centre line ----------------
L=lum(c)
sp=fx.box(739,2318,750,2323)&(L>226)
c=harmonic_fill(c,sp,fx.dil(sp,3)&~sp&(L>180)&(L<=226),iters=200)
ysc=gm.col_centres(c,[(752,2314),(765,2306),(780,2298),(792,2290),(804,2282),(816,2273),(828,2263),(840,2253)],745,836,thr=28)
lim=np.where((xx<762)&(yy>=2321.5),0,1).astype(np.float32)
c,_=gm.restroke_diag(c,None,745,836,hw=1.8,near_rim=4.6,far_from=777,limit=lim,end_taper=2.0,ys=ysc)
b,_=gm.restroke_diag(Kb,None,750,836,hw=1.8,near_rim=4.6,end_taper=3.0,ys=ysc[5:],far_mode='extrude')
# ---------------- clothed-only garment details ----------------
c=s4.sleeve_tip(c)
es=gm.edge_rows(c,[(735,532.5),(745,529),(755,525.5),(765,522),(775,518.5),(785,515),(800,510)],735,800)
c,_=gm.restroke_thin(c,None,735,800,hw=0.6,ys=es-1.0,col=np.array([118,32,34],np.float32),side_off=2.2)
g=[(716,2335.5),(730,2334.8),(744,2334.8),(750,2336),(760,2338.3),(770,2341.3),(780,2345.2),(790,2349.7),(800,2355.6),(806,2359.5)]
c=gm.restroke_edge(c,gm.col_centres(c,g,716,806,thr=40,win=3),716,806,hw=1.35,side=+1,shadow=0.08)
c[2373,755]=(c[2373,754]+c[2373,756])/2          # footbed: dark speck on the toe-pad arch
# ---------------- shared (both images) ----------------
xcn=s4.navel_geom(c)
def shared(a):
    a=s4.belly_line(a)
    a=s4.row_seam(a,929,655,760)
    a=s4.morph_rows(a,925,935,659,673)
    a=s4.navel(a,xcn); a=s4.piercing(a,xcn)
    return a
c=shared(c); b=shared(b)
save(c,'w/s4a_c.png'); save(b,'w/s4a_b.png')
print('stage4a ok')
