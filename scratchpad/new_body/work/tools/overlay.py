import sys;sys.path.insert(0,sys.argv[0].rsplit('/',1)[0])
from fig import *
o=figure_mask(load(sys.argv[1]))
edge=o^ndi.binary_erosion(o,iterations=3)
outs=[]
for p in sys.argv[3:]:
    a=load(p).copy(); m=figure_mask(a); e2=m^ndi.binary_erosion(m,iterations=3)
    a[e2]=[0,255,255]; a[edge]=[255,0,0]
    outs.append(Image.fromarray(a.astype(np.uint8)).crop((150,350,1514,2496)))
w,h=outs[0].size; s=Image.new('RGB',(w*len(outs),h))
for i,im in enumerate(outs): s.paste(im,(i*w,0))
s.resize((w*len(outs)*2//5,h*2//5)).save(sys.argv[2],quality=88)
