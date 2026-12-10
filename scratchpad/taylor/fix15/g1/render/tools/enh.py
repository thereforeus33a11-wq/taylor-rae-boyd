# enhanced (CLAHE on L) ruler crop: enh.py img x0 y0 x1 y1 scale out step [hlines]
import sys, numpy as np, cv2, subprocess, os
p,x0,y0,x1,y1,s,out=sys.argv[1:8]; step=sys.argv[8] if len(sys.argv)>8 else '10'
hl=sys.argv[9] if len(sys.argv)>9 else ''
a=cv2.imread(p)
lab=cv2.cvtColor(a,cv2.COLOR_BGR2LAB)
cl=cv2.createCLAHE(clipLimit=4.0,tileGridSize=(16,16))
x0i,y0i,x1i,y1i=map(int,(x0,y0,x1,y1))
sub=lab[y0i:y1i,x0i:x1i].copy()
sub[...,0]=cl.apply(sub[...,0])
full=a.copy(); full[y0i:y1i,x0i:x1i]=cv2.cvtColor(sub,cv2.COLOR_LAB2BGR)
tmp=out+'.tmp.png'; cv2.imwrite(tmp,full)
subprocess.run(['python3',os.path.join(os.path.dirname(__file__),'rc.py'),tmp,x0,y0,x1,y1,s,out,step,hl])
os.remove(tmp)
