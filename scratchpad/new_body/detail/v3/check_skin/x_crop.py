import sys
from PIL import Image, ImageDraw
P={'T':'../../../tall5/T5.png','A':'../../cand_A.png','X':'../cand_A3.png'}
I={k:Image.open(v).convert('RGB') for k,v in P.items()}
def trip(name,box,s,which='TAX',nearest=False):
    ims=[I[k].crop(box) for k in which]
    w,h=ims[0].size; W=int(w*s); Hh=int(h*s)
    out=Image.new('RGB',(W*len(ims)+6*(len(ims)-1),Hh),(40,160,40))
    for i,im in enumerate(ims):
        out.paste(im.resize((W,Hh),Image.NEAREST if nearest else Image.LANCZOS),(i*(W+6),0))
    out.save(name)
if __name__=='__main__':
    name=sys.argv[1]; box=tuple(map(int,sys.argv[2:6])); s=float(sys.argv[6]); which=sys.argv[7] if len(sys.argv)>7 else 'TAX'
    trip(name,box,s,which)
