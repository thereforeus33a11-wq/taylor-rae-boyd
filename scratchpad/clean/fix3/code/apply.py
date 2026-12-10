import sys; sys.path.insert(0,'code')
from z import *
import cv2
P='prev_masters/'; V=['E1_MA','E1_MB','E2_MA','E2_MB']
N=np.asarray(Image.open('work/E2_MB_fix3_2x.png')).astype(int)
O=np.asarray(Image.open(P+'final_E2_MB_2x.png')).astype(int)
d=np.abs(N-O).max(2)>0
ys,xs=np.nonzero(d); print('changed 2x px',d.sum(),'bbox',xs.min(),ys.min(),xs.max(),ys.max())
from scipy import ndimage as nd
lab,n=nd.label(nd.binary_dilation(d,iterations=6)); print('regions',[ (s[1].start,s[0].start,s[1].stop,s[0].stop) for s in nd.find_objects(lab)])
for v in V:
    o2=np.asarray(Image.open(P+f'final_{v}_2x.png')).astype(int)
    o1=np.asarray(Image.open(P+f'final_{v}_1x.png')).astype(int)
    # sanity: variant identical to E2_MB in changed zone
    assert (np.abs(o2-O)[nd.binary_dilation(d,iterations=8)]).max()==0, v
    ref1=o2.reshape(2903,2,1936,2,3).mean((1,3))
    print(v,'prev 1x vs block-mean of prev 2x: max',np.abs(ref1-o1).max(), 'rounded eq frac',(np.round(ref1+1e-6).astype(int)==o1).mean())
    n2=o2.copy(); n2[d]=N[d]
    nb=n2.reshape(2903,2,1936,2,3).mean((1,3))
    d1=np.zeros((2903,1936),bool); d1|=d.reshape(2903,2,1936,2).any((1,3))
    n1=o1.copy(); n1[d1]=np.clip(np.floor(nb[d1]+0.5),0,255).astype(int)
    Image.fromarray(n2.astype(np.uint8)).save(f'../master_2x/final_{v}_2x.png')
    Image.fromarray(n1.astype(np.uint8)).save(f'../master_1x/final_{v}_1x.png')
    print(v,'1x px changed',int((np.abs(n1-o1).max(2)>0).sum()))
