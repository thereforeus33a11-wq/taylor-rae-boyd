import sys
from PIL import Image
exec(open('meas.py').read().split('for k,f')[0])
k=sys.argv[1]; x0,y0,x1,y1=map(int,sys.argv[2:6]); sc=float(sys.argv[6]); out=sys.argv[7]
im=Image.open(files[k]).convert('RGB').crop((x0,y0,x1,y1))
im=im.resize((int(im.width*sc),int(im.height*sc)),Image.LANCZOS)
im.save(out); print(im.size)
