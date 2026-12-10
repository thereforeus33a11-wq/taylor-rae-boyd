from PIL import Image, ImageDraw
from sheet import get
U='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
og={'af7a':Image.open(U+'af7a4a11-image.png').convert('RGB'),'p3':Image.open(U+'9a2d88df-image.jpg').convert('RGB'),
    '05b4':Image.open(U+'05b4bed0-image.png').convert('RGB'),'p2':Image.open(U+'f0e82b9e-image.png').convert('RGB'),'p1':Image.open(U+'33a7fbe2-image.jpg').convert('RGB')}
def row(items,out,H=700):
    ims=[]
    for lab,im in items:
        s=H/im.size[1]; ims.append((lab,im.resize((max(1,int(im.size[0]*s)),H),Image.LANCZOS)))
    W=Image.new('RGB',(sum(i.size[0]+6 for _,i in ims),H+18),'white'); d=ImageDraw.Draw(W); x=0
    for lab,i in ims: W.paste(i,(x,18)); d.text((x+3,3),lab,fill='black'); x+=i.size[0]+6
    W.save(out)
def v(n,b): return ('%s %s'%(n,b),get(n).crop(b))
def o(k,b): return ('OG %s %s'%(k,b),og[k].crop(b))
row([o('af7a',(560,560,1100,1000)),o('p3',(1800,780,2240,1380)),v('v12c',(780,600,1015,1010)),v('v14ac',(780,600,1015,1010)),v('v14c',(780,600,1015,1010)),v('v14b',(780,600,1015,1010))],'og_vs_v14_torso.png')
row([o('05b4',(0,1890,1020,2816)),o('05b4',(380,2270,700,2816)),v('v12c',(600,1170,860,1320)),v('v14c',(600,1170,860,1320)),v('v12b',(560,960,1010,1330)),v('v14b',(560,960,1010,1330))],'og_vs_v14_hips_buttock.png')
row([o('af7a',(380,1000,1100,1800)),o('p2',(0,3150,900,3950)),o('p1',(300,1100,480,1455)),v('v12c',(570,1250,1020,1830)),v('v14c',(570,1250,1020,1830))],'og_vs_v14_thigh_knee.png')
row([o('af7a',(420,1750,1100,2496)),o('05b4',(0,0,900,660)),v('v12b',(560,1780,1080,2410)),v('v14b',(560,1780,1080,2410))],'og_vs_v14_calf_ankle.png')
