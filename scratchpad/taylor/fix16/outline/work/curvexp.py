import sys, numpy as np
sys.path.insert(0, sys.argv[1])
from scipy.signal import savgol_filter
from common import load_rgb, background_model, gsmooth1d, curvature, OG
from silhouette import edge_chains
from metrics import chain_metrics, sky_background
from measure_style import OG_CLEAN_BOXES, in_boxes
def defs(m, closed):
    P=m['P']; kap=curvature(gsmooth1d(P,1.5,closed),closed)
    mode="wrap" if closed else "interp"
    r={}
    r['g10']=kap-gsmooth1d(kap,10.0,closed)
    for wl in (15,21,31):
        if len(kap)>wl: r[f'sg{wl}']=kap-savgol_filter(kap,wl,3,mode=mode)
    return r
def wins(r,P,win=40,step=20):
    N=len(P); out=[]
    for a in range(0,max(1,N-win+1),step):
        out.append((P[a:a+win,0].mean(),P[a:a+win,1].mean(),{k:float(np.std(v[a:a+win])) for k,v in r.items()}))
    return out
def run(img, A, roi, tol, chm, boxes=None, minlen=60):
    bgm=A['bg_model']; res=[]
    for c in edge_chains(img,A,roi=roi):
        if len(c['pts'])<minlen: continue
        m=chain_metrics(img,bgm,c['pts'],c['out'],c['closed'],bg_tol=tol,bg_chroma=chm)
        if m is None: continue
        for cx,cy,d in wins(defs(m,c['closed']),m['P']):
            if boxes is None or in_boxes(cx,cy,boxes): res.append((cx,cy,d))
    return res
og=load_rgb(OG['af7a']); bgm,_=sky_background(og)
R=run(og,dict(bg_model=bgm,bg_tol=22.0,bg_chroma=255.0),None,22.0,255.0,OG_CLEAN_BOXES)
keys=R[0][2].keys()
th={}
for k in keys:
    v=np.array([d[k] for _,_,d in R]); th[k]=1.25*np.percentile(v,75); print('OG',k,'p50 %.4f p75 %.4f p90 %.4f thr %.4f'%(np.median(v),np.percentile(v,75),np.percentile(v,90),th[k]))
for name,path in (('heel_res',sys.argv[2]),('heel_base',sys.argv[3])):
    img=load_rgb(path); b,_,_=background_model(img)
    R=run(img,dict(bg_model=b),(880,2285,1065,2425),4.5,8.0,minlen=20)
    for k in keys:
        v=np.array([d[k] for _,_,d in R]); bad=[(round(cx),round(cy)) for cx,cy,d in R if d[k]>th[k]]
        print(name,k,'max %.4f med %.4f nbad %d'%(v.max(),np.median(v),len(bad)),bad[:6])
