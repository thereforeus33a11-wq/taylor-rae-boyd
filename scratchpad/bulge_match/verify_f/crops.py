import sys
from PIL import Image, ImageOps
R='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/'
B=Image.open(R+'fly_closed/final/clothed_hisright.png').convert('RGB')
A=Image.open(R+'bulge_match/final/clothed_hisright.png').convert('RGB')
L=ImageOps.mirror(Image.open(R+'fly_closed/final/clothed_hisleft.png').convert('RGB'))
def trip(box,scale,out,imgs=(B,A,L)):
    cs=[im.crop(box) for im in imgs]
    w,h=cs[0].size
    W=int(w*scale);H=int(h*scale)
    canvas=Image.new('RGB',(W*len(cs)+8*(len(cs)-1),H),(255,255,255))
    for i,c in enumerate(cs):
        canvas.paste(c.resize((W,H),Image.LANCZOS if scale<1 else Image.NEAREST),(i*(W+8),0))
    canvas.save(R+'bulge_match/verify_f/'+out)
x0,y0,x1,y1=[int(v) for v in sys.argv[1:5]]; s=float(sys.argv[5]); out=sys.argv[6]
which=sys.argv[7] if len(sys.argv)>7 else 'BAL'
m={'B':B,'A':A,'L':L}
trip((x0,y0,x1,y1),s,out,[m[c] for c in which])
