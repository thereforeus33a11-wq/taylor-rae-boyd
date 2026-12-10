"""bare mons/groin rebuild (master): convex mons contour rounding into the crotch, one continuous tapered
V-line -> groin-crease fold, old wisps/beads/ghosts removed. Tuft is drawn afterwards (m9)."""
from common import *
from contour import redraw_contour, dense
from tools15 import *
from scipy.interpolate import CubicSpline
b=load('w/m7_b.png')
L=lum(b)
# --- geometry ---
MONS=[(663.9,990),(664.6,995),(665.3,1000),(666.8,1010),(668.2,1020),(669.6,1030),(670.9,1040),(672.2,1050),(673.4,1060),
      (674.4,1070),(675.3,1080),(676.1,1090),(676.9,1100),(677.9,1110),(679.3,1120),(681.0,1130),(683.0,1140),
      (685.2,1150),(687.6,1160),(690.0,1168),(692.0,1174.5),(693.0,1181),(693.4,1186),(693.4,1191)]
FOLD=[(713.5,962),(711.6,975),(710.0,988),(708.3,1000),(706.4,1012),(705.0,1024),(704.6,1035),(705.4,1048),(706.8,1062),
      (708.1,1075),(708.6,1087),(707.8,1099),(706.0,1109),(704.2,1118),(702.0,1127),(700.0,1136),(698.3,1145),
      (697.0,1153),(695.8,1161),(694.6,1167.5),(693.4,1173.0),(692.6,1176)]
OLDV=[(714,960),(712,970),(711,980),(709.5,990),(708,1000),(706,1010),(704.5,1020),(704,1026)]
OLDC=[(716,1068),(714,1078),(711,1090),(708,1100),(705.5,1110),(703,1120),(701,1130),(699,1140),(697.5,1150),(696,1160),(694.5,1170)]
ys_m=np.array([p[1] for p in MONS]); xs_m=np.array([p[0] for p in MONS])
xm=lambda y: np.interp(y,ys_m,xs_m)
ys_f=np.array([p[1] for p in FOLD]); xs_f=np.array([p[0] for p in FOLD])
xf=lambda y: np.interp(y,ys_f,xs_f)
# tan line (crisp step) through the fill area
tc=tan_curve_from(b,list(range(684,700,2))+list(range(712,740,2)),985,1050)
tcx=np.concatenate([[600],tc[:,0],[800]]); 
sl0=(tc[3,1]-tc[1,1])/(tc[3,0]-tc[1,0]); sl1=(tc[-1,1]-tc[-4,1])/(tc[-1,0]-tc[-4,0])
tc2=tc[1:]   # drop the 684 sample (rim band, not the tan line)
tcx=np.concatenate([[600],tc2[:,0],[800]]); tcy=np.concatenate([[tc2[0,1]+sl0*(600-tc2[0,0])],tc2[:,1],[tc2[-1,1]+sl1*(800-tc2[-1,0])]])
class _TC:
    def __call__(self,x,d=0):
        if d==0: return np.interp(x,tcx,tcy)
        return np.interp(x,0.5*(tcx[1:]+tcx[:-1]),np.diff(tcy)/np.diff(tcx))
tcs=_TC()
print('tan curve',np.round(tc,1).tolist())
# tan coverage map: signed distance to the curve (vertical approx corrected by slope)
slope=tcs(xx,1); dy=(yy+0.5-tcs(xx+0.5))/np.sqrt(1+slope**2)
tanside=np.clip(0.5-dy,0,1).astype(np.float32)     # 1 above (tan), 0 below (pale)
BX=(655,950,740,1200)
# --- erase region ---
Dv,_,_,_=poly_dist(OLDV,BX); Dc,_,_,_=poly_dist(OLDC,BX)
E=np.zeros((H,W),bool)
E|=(Dv<4.5)&(yy>=984)&(yy<=1040)
E|=(Dc<3.6)&(yy>=1060)
# the faint old fold remnants in the pale between the V-line end and the crease top
E|=box(700,1024,722,1072)&(np.abs(xx-xf(yy))<6)
# mons interior: between the contours, below the tan line (old wisps, old rim beads)
interior=(xx>xm(yy)+1.0)&(xx<xf(yy)-0.5)&(yy>=1000)&(yy<=1176)
E|=interior&(tanside<0.5)&(yy>=1036)
E|=interior&(yy>=1036)&(xx<xm(yy)+9)   # include the old contour's rim band near the line (redrawn below)
E&=box(*BX)
E&=~((xx<xm(yy)-1.5))     # never the background side
print('erase px',E.sum())
b1=split_fill(b,E,tanside)
save(b1,'w/m8a_b.png')
# --- mons contour ---
pts=MONS
r0,mk=redraw_contour(b1,pts,1.5,inside_pt=(700,1100),ref_frac=(0.03,0.12),rmax=8.0,taper=(6,5),rim=False,return_masks=True)
# rim light band (absolute colour, as on the belly above): ~5.5 px on tan, ~2.5 px on pale, gone toward the crotch
Dm=mk['D']; din=-Dm-1.5
wid=np.interp(yy,[985,1030,1046,1100,1135,1160],[5.5,5.0,2.6,2.3,1.2,0.0])
wid=wid*(1-0.55*(1-tanside))*0+wid
RIM1=np.array([207,205,212],np.float32); RIM2=np.array([190,188,195],np.float32)
k1=np.clip(1.6-din,0,1)
rc=RIM1*k1[...,None]+RIM2*(1-k1[...,None])
wv=np.clip(wid+0.5-din,0,1)*np.clip(din+1.0,0,1)*(din>-0.6)*mk['zone']*(wid>0.05)
wtop=np.clip((yy-990)/8,0,1)       # above: the existing rim stays
wv=wv*wtop
b2=r0*(1-wv[...,None])+rc*wv[...,None]
save(b2,'w/m8b_b.png')
# --- fold (V-line -> groin crease) ---
P,tt=dense(FOLD); Ltot=tt[-1]
def ty(y):  # arclength fraction at height y
    j=np.argmin(np.abs(P[:,1]-y)); return tt[j]/Ltot
t_end_v=ty(1024); t_pale0=ty(1032); t_pale1=ty(1080); t_cr=ty(1098)
def hw(t):
    return float(np.interp(t,[0,0.03,t_end_v,t_pale0,0.5*(t_pale0+t_pale1),t_pale1,t_cr,ty(1150),ty(1168),1.0],
                              [0.55,0.95,0.95,0.7,0.55,0.75,1.15,1.2,1.0,0.6]))
def al(t):
    return float(np.interp(t,[0,0.03,t_end_v,t_pale0,0.5*(t_pale0+t_pale1),t_pale1,t_cr,1.0],
                              [0.0,0.92,0.9,0.55,0.38,0.6,1.0,1.0]))
VCOL=np.array([80,36,24],np.float32); FCOL=np.array([112,72,56],np.float32); CCOL=np.array([24,10,8],np.float32)
def col(t):
    if t<t_end_v: return VCOL
    if t<t_pale1: 
        k=(t-t_end_v)/(t_pale1-t_end_v); return VCOL*(1-k)+FCOL*k if k<0.5 else FCOL*(1.5-k)*1+VCOL*0+(FCOL)*(k-1.5)*0 if False else (FCOL if k<0.8 else FCOL*(1-(k-0.8)/0.2)+CCOL*((k-0.8)/0.2))
    if t<t_cr: k=(t-t_pale1)/(t_cr-t_pale1); return CCOL*k+ (FCOL*(1-k)*0+CCOL*(1-k))
    return CCOL
# the top of the new stroke must merge into the existing V-line: weight ramps in over y 962-985
b3=draw_stroke(b2,FOLD,hw,col,al)
wtop=np.clip((yy-964)/18,0,1)[...,None]
b3=b2*(1-wtop)+b3*wtop
save(b3,'w/m8c_b.png')
np.save('w/mons_geo.npy',dict(MONS=MONS,FOLD=FOLD),allow_pickle=True)
