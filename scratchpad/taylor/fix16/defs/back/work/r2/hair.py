import sys, numpy as np
from PIL import Image
from scipy import ndimage as ndi
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
sys.path.insert(0,T+'/fix16/defs/tools')
import deflib as dl
for kind in ('bare','clothed'):
    b=dl.load_rgb(T+f'/fix14/back/{kind}_v14.png'); a=b.astype(float); R,G,B=a[...,0],a[...,1],a[...,2]
    fm=dl.figure_masks(b)
    L=dl.luma(a)
    hairtest=(G/np.maximum(R,1)>0.78)&(B/np.maximum(G,1)<0.9)&~fm['rim']
    print(kind,'rim px in region', fm['rim'][440:930,640:1020].sum())
    # pale skin above 925?
    pale=fm['skin']&~fm['tan']
    ys,xs=np.nonzero(pale[440:960,640:1020]); 
    print(' pale skin min y', ys.min()+440 if len(ys) else None)
    for y in (915,920,925,928,930,935):
        row=pale[y,640:1020]; print('  pale at y',y, row.sum(), (np.nonzero(row)[0][[0,-1]]+640) if row.sum() else '')
    # hair-test pixels on skin mask region y<930
    m=hairtest&fm['skin']; m[:440]=False; m[930:]=False; m[:, :640]=False; m[:,1020:]=False
    print(' hairtest & skin px (y 440-930):', m.sum())
    ys,xs=np.nonzero(m); print('  bbox', xs.min(),ys.min(),xs.max(),ys.max())
    # rows 860-930 counts
    for y0 in range(840,930,10):
        print('   y',y0,m[y0:y0+10].sum())
