import sys
from PIL import Image
# usage: ba.py before after x0 y0 x1 y1 scale out
b,a=sys.argv[1],sys.argv[2]; x0,y0,x1,y1,s=map(int,sys.argv[3:8]); out=sys.argv[8]
B=Image.open(b).convert('RGB').crop((x0,y0,x1,y1)); A=Image.open(a).convert('RGB').crop((x0,y0,x1,y1))
w,h=B.size
Bs=B.resize((w*s,h*s),Image.NEAREST); As=A.resize((w*s,h*s),Image.NEAREST)
W=w*s*2+w*2+40; H=max(h*s,h)+10
c=Image.new('RGB',(W,H),(255,255,255))
c.paste(Bs,(0,0)); c.paste(As,(w*s+10,0)); c.paste(B,(w*s*2+20,0)); c.paste(A,(w*s*2+30+w,0))
c.save(out)
