import sys
from PIL import Image
# usage: cmp.py out.png [out2.png ...] -> sheet with canon face zoom + each output face zoom (same region)
ins=Image.open('in_head_640.png')
box=(150,230,490,520)  # in 640 crop coords: face+neck
tiles=[ins.crop(box)]
for f in sys.argv[2:]:
    o=Image.open(f).convert('RGB').resize((640,640),Image.LANCZOS); tiles.append(o.crop(box))
w,h=box[2]-box[0],box[3]-box[1]; sc=1.5
W=Image.new('RGB',(int(w*sc)*len(tiles),int(h*sc)),'white')
for k,t in enumerate(tiles): W.paste(t.resize((int(w*sc),int(h*sc)),Image.LANCZOS),(k*int(w*sc),0))
W.save(sys.argv[1])
