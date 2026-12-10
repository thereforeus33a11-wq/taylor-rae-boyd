import sys
from PIL import Image, ImageDraw
# usage: crops.py out x0 y0 x1 y1 img... ; same box on each image (all 1664x2496), tiled, height 1000
out=sys.argv[1]; box=tuple(int(v) for v in sys.argv[2:6]); tiles=[]
for p in sys.argv[6:]:
    im=Image.open(p).convert('RGB')
    if im.size!=(1664,2496): im=im.resize((1664,2496),Image.LANCZOS)
    c=im.crop(box); sc=1000/c.size[1]; tiles.append(c.resize((int(c.size[0]*sc),1000),Image.LANCZOS))
W=sum(t.size[0] for t in tiles)+8*(len(tiles)-1); cv=Image.new('RGB',(W,1000),'white'); x=0
for t in tiles: cv.paste(t,(x,0)); x+=t.size[0]+8
cv.save(out); print(out,cv.size)
