import numpy as np
from PIL import Image
from scipy import ndimage as ndi
D='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
im=np.asarray(Image.open(D+'9a2d88df-image.jpg').convert('RGB')).astype(np.float32)
Y=0.2126*im[...,0]+0.7152*im[...,1]+0.0722*im[...,2]
R,G,B=im[...,0],im[...,1],im[...,2]
gr=G/np.maximum(R,1)
def profiles(xs,yguess,win=30):
    P=[];GR=[]
    for x,yg in zip(xs,yguess):
        col=ndi.uniform_filter1d(gr[yg-win-20:yg+win+20,x],5)
        # locate crossing gr=0.75 nearest to yg
        idx=np.where((col[:-1]>0.75)&(col[1:]<=0.75))[0]
        if len(idx)==0: continue
        i=idx[np.argmin(np.abs(idx-(win+20)))]; yc=yg-win-20+i
        P.append(Y[yc-win:yc+win+1,x]); GR.append(gr[yc-win:yc+win+1,x])
    P=np.array(P); return np.median(P,0), np.percentile(P,25,0), len(P), np.median(np.array(GR),0)
import re
pts={}
for line in open('c7_dt_out.txt'):
    m=re.match(r'(\w) (\d+) hem (\d+) tanline (\d+) vert (\d+) perp\(DT\) ([\d.]+)',line)
    if m:
        s,x,h,t,v,p=m.groups(); pts.setdefault(s,[]).append((int(x),int(t),float(p)))
for s,lo,hi in [('L',470,880),('R',1250,1400),('R',1060,1200)]:
    sel=[(x,t) for x,t,p in pts[s] if lo<=x<=hi and p>20]
    med,q25,n,grm=profiles([a for a,b in sel],[b for a,b in sel])
    print('side',s,lo,hi,'n',n)
    print(' offset: '+' '.join('%4d'%o for o in range(-30,31,3)))
    print(' Y med : '+' '.join('%4d'%v for v in med[::3]))
    print(' Y q25 : '+' '.join('%4d'%v for v in q25[::3]))
    print(' G/R   : '+' '.join('%.2f'%v for v in grm[::3]))
