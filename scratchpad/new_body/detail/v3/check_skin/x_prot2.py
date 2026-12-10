import numpy as np
from PIL import Image
from scipy import ndimage as ndi
L=lambda p: np.array(Image.open(p).convert('RGB')).astype(int)
T=L('../../../tall5/T5.png'); A=L('../../cand_A.png'); X=L('../cand_A3.png')
dA=np.abs(X-A).max(2); dT=np.abs(X-T).max(2)
g=T.mean(2); sat=T.max(2)-T.min(2)
sil=lambda I: I.mean(2)>40
print('sil flips vs A',(sil(X)!=sil(A)).sum(), 'A vs T5', (sil(A)!=sil(T)).sum())
m=(dA>0)&(g<90)
ys,xs=np.nonzero(m)
lab,n=ndi.label(m); print('g<90 changed comps',n)
for i,s in enumerate(ndi.find_objects(lab)[:40]):
    ys,xs=s; sub=lab[s]==i+1
    print(i, xs.start,ys.start,xs.stop,ys.stop, sub.sum(), 'maxdA',dA[s][sub].max(), 'T5', T[s][sub][0], 'A', A[s][sub][0], 'X', X[s][sub][0])
m2=(dA>0)&(sat<20)&(g<120)
lab,n=ndi.label(m2); print('lowsat comps',n)
for i,s in enumerate(ndi.find_objects(lab)[:30]):
    ys,xs=s; sub=lab[s]==i+1
    print(i, xs.start,ys.start, sub.sum(), dA[s][sub].max(), T[s][sub][0], X[s][sub][0])
