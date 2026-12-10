import numpy as np
from PIL import Image
D='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
def widths(f,step=7,win=16,minamp=120):
    a=np.asarray(Image.open(D+f).convert('L'),dtype=float); h,w=a.shape
    out=[]
    for arr in (a, a.T):
        for y in range(0,arr.shape[0],step):
            row=arr[y]
            d=np.diff(row)
            # candidate: local max of |d|
            idx=np.where((np.abs(d)>25))[0]
            last=-100
            for i in idx:
                if i-last<win or i<win or i>len(row)-win-1: continue
                seg=row[i-win:i+win+1]
                lo,hi=seg.min(),seg.max()
                if hi-lo<minamp: continue
                # monotone transition check: use segment between argmin and argmax
                a1,a2=np.argmin(seg),np.argmax(seg)
                s=seg[min(a1,a2):max(a1,a2)+1]
                if len(s)<2: continue
                if a1>a2: s=s[::-1]
                # require mostly monotone
                if np.sum(np.diff(s)<-3)>0: continue
                t10=lo+0.1*(hi-lo); t90=lo+0.9*(hi-lo)
                x10=np.interp(t10,s,np.arange(len(s))); x90=np.interp(t90,s,np.arange(len(s)))
                out.append(x90-x10); last=i
    out=np.array(out)
    return len(out), np.percentile(out,[10,25,50,75,90])
for f in ['9a2d88df-image.jpg','f0e82b9e-image.png','33a7fbe2-image.jpg','af7a4a11-image.png','7570699c-image.png','dbcb6747-image.png']:
    print(f[:8], widths(f))
