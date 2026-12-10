import sys
from PIL import Image
# usage: viewc.py x0 y0 x1 y1 scale name img1 [img2 ...]  (paths relative to detail/)
x0,y0,x1,y1,sc=map(float,sys.argv[1:6]); name=sys.argv[6]; ims=sys.argv[7:]
bx=tuple(map(int,(x0,y0,x1,y1))); w,h=int((x1-x0)*sc),int((y1-y0)*sc)
parts=[Image.open('../'+p).convert('RGB').crop(bx).resize((w,h),Image.NEAREST if sc>=3 else Image.LANCZOS) for p in ims]
c=Image.new('RGB',(w*len(parts)+8*(len(parts)-1),h),(255,255,255))
for i,p in enumerate(parts): c.paste(p,(i*(w+8),0))
c.save('view/'+name)
