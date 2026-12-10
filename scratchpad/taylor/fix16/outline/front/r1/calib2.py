import sys, numpy as np
sys.argv=['x']
exec(open('calib.py').read().split("out = {}")[0])
from silhouette import edge_chains
from metrics import chain_metrics
def arc(cx, cy, r, a0, a1, n=200):
    a = np.linspace(a0, a1, n); return np.column_stack([cx + r * np.cos(a), cy + r * np.sin(a)])
widths=[20,22,22,24,36]; x=40; pts=[[40,30]]; notches=[]
for i,wd in enumerate(widths):
    r=wd/2; c=(x+r,120-(4-i)*1.5); pts+=arc(c[0],c[1],r,np.pi,0,60).tolist(); x+=wd
    if i<4: notches.append([x, 120-(4-i)*1.5])
pts+=[[x,30]]; poly=np.array(pts)
img=render(poly,170,x+40,3.0)
bgm,_,_=background_model(img)
for c in edge_chains(img,{"bg_model":bgm},roi=(0,0,img.shape[1],img.shape[0])):
    m=chain_metrics(img,bgm,c["pts"],c["out"],c["closed"])
    if m is None: continue
    P=m["P"]; N=np.array(notches)
    d=np.min(np.hypot(P[:,0:1]-N[:,0][None],P[:,1:2]-N[:,1][None]),1)
    for R in (4,6,8,10,12,14):
        sel=(d>R)&(P[:,1]>60)
        print(R, 'curv p95 %.4f max %.4f'%(np.percentile(np.abs(m['curv_res'][sel]),95),np.abs(m['curv_res'][sel]).max()), 'pos max %.3f'%np.abs(m['pos_res'][sel]).max(), 'n',sel.sum())
