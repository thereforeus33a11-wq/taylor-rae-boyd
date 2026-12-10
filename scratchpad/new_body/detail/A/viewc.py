import sys
from PIL import Image
T=Image.open('../../tall5/T5.png').convert('RGB'); C=Image.open('../cand_A.png').convert('RGB')
x0,y0,x1,y1,sc=map(float,sys.argv[1:6]); name=sys.argv[6]
bx=tuple(map(int,(x0,y0,x1,y1))); w,h=int((x1-x0)*sc),int((y1-y0)*sc)
a=T.crop(bx).resize((w,h),Image.LANCZOS); b=C.crop(bx).resize((w,h),Image.LANCZOS)
vert = len(sys.argv)>7
c=Image.new('RGB',(w,h*2+8) if vert else (w*2+8,h),(255,255,255)); c.paste(a,(0,0)); c.paste(b,(0,h+8) if vert else (w+8,0)); c.save('view/'+name)
