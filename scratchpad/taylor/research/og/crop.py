import sys
from PIL import Image
U='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
src,x0,y0,x1,y1,out=sys.argv[1],*map(int,sys.argv[2:6]),sys.argv[6]
sc=float(sys.argv[7]) if len(sys.argv)>7 else 1
import glob
p=glob.glob(U+src+'*')[0]
im=Image.open(p).convert('RGB').crop((x0,y0,x1,y1))
if sc!=1: im=im.resize((int(im.width*sc),int(im.height*sc)),Image.LANCZOS)
im.save('crops/'+out)
print(im.size)
