import sys, cv2, numpy as np
from PIL import Image
a=np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float)
y0,y1,x0,x1=[int(v) for v in sys.argv[2:6]]
lum=a.mean(2); ink=(lum<70).astype(np.uint8)
ink=cv2.GaussianBlur(ink.astype(float),(0,0),1.5)
best=[]
for ax2 in range(2*(x0+40), 2*(x1-40)):   # half-pixel axes
    axv=ax2/2; hw=int(min(axv-x0, x1-axv))
    L=ink[y0:y1, int(round(axv-hw)):int(round(axv))]; R=ink[y0:y1, int(round(axv)):int(round(axv+hw))][:, ::-1]
    n=min(L.shape[1],R.shape[1]); L=L[:,-n:]; R=R[:,-n:]
    sc=(L*R).sum()/np.sqrt((L*L).sum()*(R*R).sum()+1e-9)
    best.append((sc,axv))
best.sort(reverse=True); print(best[:3])
