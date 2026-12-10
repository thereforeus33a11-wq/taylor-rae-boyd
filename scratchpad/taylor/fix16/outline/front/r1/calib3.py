import sys, numpy as np
exec(open('calib.py').read().split("out = {}")[0])
import importlib; g = importlib.import_module("gate_front_r1_tmp")
def arc(cx, cy, r, a0, a1, n=200):
    a = np.linspace(a0, a1, n); return np.column_stack([cx + r * np.cos(a), cy + r * np.sin(a)])
th = dict(pos=0.0782, curv=0.02097, wj=0.119, wjump=1.0)
def judge(img, marks):
    bgm,_,_=background_model(img); H,W,_=img.shape
    region=np.ones((H,W),bool); region[:4]=region[-4:]=False; region[:,:4]=region[:,-4:]=False
    ws=g.region_windows(img,bgm,(0,0,W,H),region,marks=marks)
    ex=sum(1 for w in ws if w.get('exempt')); ws=[w for w in ws if not w.get('exempt')]
    bad=[(round(w['cx']),round(w['cy']),{k:round(w[k],3) for k in th if np.isfinite(w[k]) and w[k]>th[k]}) for w in ws if any(np.isfinite(w[k]) and w[k]>th[k] for k in th)]
    return len(ws), ex, bad
for wl in (2.5,3.0,3.5):
  for widths in ([20,22,22,24,36],[18,20,21,22,32]):
    x=40; pts=[[40,30]]; marks=[]
    for i,wd in enumerate(widths):
        r=wd/2; c=(x+r,120-(4-i)*1.5); pts+=arc(c[0],c[1],r,np.pi,0,60).tolist(); x+=wd
        if i<4: marks.append(dict(pt=[x,120-(4-i)*1.5-0.0],r=14))
    pts+=[[x,30]]; img=render(np.array(pts),170,x+40,wl)
    # the two outer foot corners where the toe row meets the vertical sides
    marks += [dict(pt=[40,120-6],r=14), dict(pt=[x,120],r=14)]
    print(wl, widths, judge(img, marks))
# corners
for A in (90,120,150):
    t=np.deg2rad(A); apex=np.array([100.,100.])
    p1=apex-90*np.array([np.cos(np.pi/2+t/2),np.sin(np.pi/2+t/2)]); p2=apex-90*np.array([np.cos(np.pi/2-t/2),np.sin(np.pi/2-t/2)])
    img=render(np.array([p1,apex,p2,[p2[0],0],[p1[0],0]]),160,200,3.5)
    print('corner',A, judge(img,[dict(pt=[100,100],r=14)]))
# fingers with a tip mark
for wd in (12,14,18):
  for ang in (60,90):
    r=wd/2; Lf=50; th_=np.deg2rad(ang); d=np.array([np.cos(th_),np.sin(th_)]); n=np.array([-d[1],d[0]]); base=np.array([60.,20.]); tipc=base+d*Lf
    a0=np.arctan2(n[1],n[0])
    poly=np.vstack([base+n*r,tipc+n*r,arc(tipc[0],tipc[1],r,a0,a0-np.pi,80),tipc-n*r,base-n*r,[base[0]-40,0],[base[0]+40,0]])
    img=render(poly,110,140,2.5)
    print('finger',wd,ang, judge(img,[dict(pt=list(tipc+d*r),r=r*1.6+12)]))
