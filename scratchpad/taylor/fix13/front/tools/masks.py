import numpy as np, cv2
from PIL import Image

def edt_out(m):
    # distance from each pixel to the nearest True pixel of m
    return cv2.distanceTransform((~m).astype(np.uint8),cv2.DIST_L2,5)
def label(m):
    n,lab=cv2.connectedComponents(m.astype(np.uint8),connectivity=8); return lab,n-1
def garment_masks(layer_path):
    a=np.asarray(Image.open(layer_path))[...,3]>127
    n,lab,st,cen=cv2.connectedComponentsWithStats(a.astype(np.uint8),8)
    M={k:np.zeros(a.shape,bool) for k in ['visor','shirt','shorts','gloveL','gloveR','ffL','ffR']}
    for i in range(1,n):
        x,y,w,h,ar=st[i]; cx,cy=cen[i]
        if ar<30: 
            # attach small bits to nearest big item later
            continue
        if cy<300: k='visor'
        elif cy<800: k='shirt'
        elif cy<1300 and 550<cx<1100: k='shorts'
        elif cy<1300: k='gloveL' if cx<800 else 'gloveR'
        else: k='ffL' if cx<800 else 'ffR'
        M[k]|=lab==i
    # small bits: assign to nearest
    small=a.copy()
    for k in M: small&=~M[k]
    if small.any():
        dist={k:edt_out(M[k]) for k in M}
        ys,xs=np.nonzero(small)
        for y,x in zip(ys,xs):
            k=min(dist,key=lambda kk:dist[kk][y,x]); M[k][y,x]=True
    return M
def pale_bands(c, gm, maxd=34):
    R,G,B=c[...,0],c[...,1],c[...,2]
    gr=G/np.maximum(R,1); br=B/np.maximum(R,1)
    cand=(gr>0.755)&(gr<0.885)&(br>0.6)&(br<0.78)&(R>203)
    near=edt_out(gm)<=maxd
    cand&=near
    seed=cv2.dilate(gm.astype(np.uint8),np.ones((5,5),np.uint8)).astype(bool)&cand
    lab,n=label(cand)
    keep=np.unique(lab[seed]); keep=keep[keep>0]
    return np.isin(lab,keep)

def glove_full(C, M):
    """layer glove masks plus red/maroon glove pixels the layer missed (finger tubes)."""
    R, G, B = C[..., 0], C[..., 1], C[..., 2]
    red = (R - G > 55) & (G < 115) & (R > 60) & (B < 110)
    out = {}
    for k in ('gloveL', 'gloveR'):
        g = M[k]
        ys, xs = np.nonzero(g)
        box = np.zeros(g.shape, bool); box[ys.min()-10:ys.max()+40, xs.min()-20:xs.max()+20] = True
        r = red & box
        # keep red components touching the glove
        lab, n = label(r | g)
        keep = np.unique(lab[g]); keep = keep[keep > 0]
        gg = np.isin(lab, keep)
        gg = cv2.morphologyEx(gg.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)).astype(bool)
        out[k] = gg
    return out
