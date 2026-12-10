import numpy as np, sys
from PIL import Image
from scipy import ndimage as ndi
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
def load(p):
    im=Image.open(p); print(p.split('/')[-1], im.mode, im.size); return np.array(im.convert('RGB')).astype(int), im
pairs=[(S+'/chest_restore/now_B.png',S+'/new_body/detail/mouth/final_E2_MB.png'),
       (S+'/chest_restore/h32_B.png',S+'/new_body/head_sweep/h32.png')]
for a,b in pairs:
    A,ia=load(a); B,ib=load(b)
    if A.shape!=B.shape: print('SHAPE MISMATCH'); continue
    d=np.abs(A-B).max(2)
    ch=d>0
    print('changed px',ch.sum())
    ys,xs=np.nonzero(ch); print('bbox x',xs.min(),xs.max(),'y',ys.min(),ys.max())
    lab,n=ndi.label(ch,structure=np.ones((3,3)))
    print('components',n)
    sl=ndi.find_objects(lab)
    sizes=ndi.sum(ch,lab,range(1,n+1))
    order=np.argsort(-sizes)
    for i in order[:20]:
        s=sl[i]; print(' comp',i+1,'size',int(sizes[i]),'x',s[1].start,s[1].stop-1,'y',s[0].start,s[0].stop-1)
    # dilate merged regions
    big=ndi.binary_dilation(ch,iterations=10)
    lab2,n2=ndi.label(big); print('regions (10px merge)',n2)
    for s in ndi.find_objects(lab2): print('  region x',s[1].start,s[1].stop-1,'y',s[0].start,s[0].stop-1, 'changed', int(ch[s].sum()))
    print('max diff',d.max(),'hist >0 :', [(t,int((d>t).sum())) for t in [0,2,5,10,20,50]])
