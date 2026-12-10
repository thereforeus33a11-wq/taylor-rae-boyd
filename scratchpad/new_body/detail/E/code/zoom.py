import sys
from PIL import Image
OX,OY,S=704,56,4
out,x0,x1,y0,y1,z=sys.argv[1],*map(float,sys.argv[2:7]); files=sys.argv[7:]
ims=[Image.open(f).crop((int((x0-OX)*S),int((y0-OY)*S),int((x1-OX)*S),int((y1-OY)*S))) for f in files]
W,H=ims[0].size; o=Image.new('RGB',(W,H*len(ims)))
for i,im in enumerate(ims): o.paste(im,(0,H*i))
o.resize((int(W*z),int(H*len(ims)*z)),Image.NEAREST).save(out)
