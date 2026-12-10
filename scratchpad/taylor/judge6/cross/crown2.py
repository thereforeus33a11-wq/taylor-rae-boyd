import numpy as np
from PIL import Image
exec(open('meas.py').read().split('for k,f')[0])
def longest_run(row):
    best=0;cur=0
    for v in row:
        cur=cur+1 if v else 0
        best=max(best,cur)
    return best
for k,f in files.items():
    a=np.asarray(Image.open(f).convert('RGB')).astype(int)
    bg=np.median(a[:20,:20].reshape(-1,3),axis=0)
    m=np.abs(a-bg).sum(2)>40
    crown=None
    for y in range(0,500):
        if longest_run(m[y])>=120: crown=y;break
    rows=np.where(m.sum(1)>2)[0]; ground=int(rows.max())
    print(k,'crown(run>=120)',crown,'ground',ground,'H',ground-crown)
