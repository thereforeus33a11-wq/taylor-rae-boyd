"""Find speckle defects in the shade: (a) holes = skin-coloured pixels left unshaded (or much less shaded)
inside a shaded area; (b) islands = isolated shaded pixels. Both read as light/dark specks."""
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
H=T+'/fix16/defs/herright'
L=lambda a:(0.299*a[...,0]+0.587*a[...,1]+0.114*a[...,2])
for k in ['bare','clothed']:
    b=np.asarray(Image.open(f'{T}/fix14/herright/{k}_v14.png').convert('RGB')).astype(float)
    c=np.asarray(Image.open(f'{H}/{k}_v16defs.png').convert('RGB')).astype(float)
    ink=np.asarray(Image.open(f'{H}/out/{k}_defs_ink.png').convert('RGBA'))[...,3]
    lb=L(b); d=lb-L(c)
    # relative drop (multiply strength) is smoother than absolute
    rel=np.where(lb>1,d/np.maximum(lb,1),0)
    # neighbour max of rel, 8-connectivity
    fp=np.ones((3,3),bool); fp[1,1]=False
    nb_med=ndi.generic_filter(rel,np.median,footprint=fp,mode='constant')
    nb_max=ndi.maximum_filter(np.where(fp.sum()>0,rel,0),footprint=fp)
    # colour similarity to neighbour mean (skin-coloured, not outline)
    mean_nb=np.stack([ndi.generic_filter(b[...,i],np.mean,footprint=fp,mode='nearest') for i in range(3)],-1)
    similar=np.abs(b-mean_nb).max(-1)<20
    hole=(nb_med>0.025)&(rel<0.35*nb_med)&similar&(ink==0)
    ys,xs=np.nonzero(hole)
    print(k,'holes:',len(xs))
    for y,x in zip(ys,xs):
        print(f'   ({x},{y}) v14 {b[y,x].astype(int).tolist()} drop {d[y,x]:.1f} nb median rel {nb_med[y,x]:.3f} (abs ~{nb_med[y,x]*lb[y,x]:.1f})')
    # islands: shaded pixel whose 8 neighbours all unshaded
    sh=(d>=2)&(ink==0)
    cnt=ndi.convolve(sh.astype(int),np.ones((3,3)),mode='constant')-sh
    isl=sh&(cnt==0)
    ys,xs=np.nonzero(isl); print(k,'isolated shaded pixels:',len(xs), [(int(x),int(y),round(float(d[y,x]),1)) for y,x in zip(ys,xs)][:20])
