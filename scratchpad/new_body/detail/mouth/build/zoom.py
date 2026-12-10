import sys, os
from PIL import Image
D=sys.argv[1]; box=tuple(map(int,sys.argv[2].split(','))); s=int(sys.argv[3]); out=sys.argv[4]; names=sys.argv[5].split(',')
DET=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ims=[Image.open(os.path.join(DET,'v3','T7_E2.png')) if n=='base' else Image.open(os.path.join(D,'mouth_%s.png'%n)) for n in names]
w,h=box[2]-box[0],box[3]-box[1]
sh=Image.new('RGB',(len(ims)*(w*s+8),h*s),(40,40,40))
for i,im in enumerate(ims): sh.paste(im.convert('RGB').crop(box).resize((w*s,h*s),Image.NEAREST if s>=6 else Image.LANCZOS),(i*(w*s+8),0))
sh.save(os.path.join(D,out))
