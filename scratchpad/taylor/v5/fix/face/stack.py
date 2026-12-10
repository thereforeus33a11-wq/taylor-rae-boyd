import sys
from PIL import Image
b,a=sys.argv[1],sys.argv[2]; x0,y0,x1,y1,s=map(int,sys.argv[3:8]); out=sys.argv[8]
B=Image.open(b).convert('RGB').crop((x0,y0,x1,y1)); A=Image.open(a).convert('RGB').crop((x0,y0,x1,y1))
w,h=B.size
c=Image.new('RGB',(w*s,h*s*2+8),(255,255,255))
c.paste(B.resize((w*s,h*s),Image.NEAREST),(0,0)); c.paste(A.resize((w*s,h*s),Image.NEAREST),(0,h*s+8))
c.save(out)
