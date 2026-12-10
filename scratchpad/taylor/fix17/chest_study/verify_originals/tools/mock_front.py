# Quick, rough paint of the fix17 target onto v14 front clothed, ONLY to judge how the target reads at 1x.
# Not production art. Geometry read from target.json.
import json, numpy as np
from PIL import Image, ImageDraw, ImageFilter
B='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/'
T=json.load(open(B+'fix17/chest_study/target/target.json'))
f=T['front']
def interp(pts, xs):
    p=np.array(pts,float); o=np.argsort(p[:,0]); return np.interp(xs,p[o,0],p[o,1])
def mock(kind='clothed', crisp=False, logo=True):
    im=Image.open(B+'fix14/front/clothed_v14.png').convert('RGB')
    a=np.array(im).astype(float)
    xs=np.arange(640,961)
    top=interp(f['hem']['top_edge_points'],xs); bot=interp(f['hem']['bottom_edge_points'],xs)
    # logo: move/scale into G7 box
    if logo:
        L=a[536:592,836:956].copy(); m=((L[:,:,0]-L[:,:,1])>25)
        mm=np.array(Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)))>0; a[536:592,836:956][mm]=(240,237,237)
        bx=f['logo_box_after_G7']; w,h=bx[2]-bx[0],bx[3]-bx[1]
        Li=Image.fromarray(L.astype(np.uint8)).resize((w,h),Image.LANCZOS)
        Mi=Image.fromarray((m*255).astype(np.uint8)).resize((w,h),Image.LANCZOS)
        reg=a[bx[1]:bx[3],bx[0]:bx[2]]; al=np.array(Mi)[:,:,None]/255.
        a[bx[1]:bx[3],bx[0]:bx[2]]=reg*(1-al)+np.array(Li)*al
    TAN=np.array((227,160,136.)); MED=np.array((239,181,161.)); PALE=np.array((248,197,181.))
    for i,x in enumerate(xs):
        t,b=top[i],bot[i]
        shirt=a[588,x].copy()
        for y in range(586,int(np.ceil(t))): a[y,x]=shirt
        for y in range(int(t),int(np.ceil(b))+1):
            if y<t+2: a[y,x]=(80,0,34)
            elif y>b-2: a[y,x]=(53,6,3)
            else: a[y,x]=(198,40,34)
        for y in range(int(np.ceil(b))+1,658):
            d=y-b; tl=9 if abs(x-800)>30 else 4+5*(1-np.cos(np.pi*abs(x-800)/30))/2
            if crisp: c=PALE if d<tl else TAN
            else:
                s=np.clip((d-tl)/12+0.5,0,1); c=MED*(1-s)+TAN*s
            a[y,x]=c
        for y in range(658,664):
            w=(y-657)/7; a[y,x]=a[y,x]*w+TAN*(1-w) if y<664 else a[y,x]
    img=Image.fromarray(np.clip(a,0,255).astype(np.uint8)); d=ImageDraw.Draw(img)
    for side in ('her_right','her_left'):
        cv=f['under_curve'][side+'_visible']; lo=f['under_curve']['ink_lost_x'][side]
        # core shadow band above the crease (5-8 px), clipped below hem bottom
        for k in range(len(cv)-1):
            (x0,y0),(x1,y1)=cv[k],cv[k+1]
            for o in range(1,7):
                d.line([(x0,y0-o),(x1,y1-o)],fill=(208,138,112))
        # lit oval
        cx,cy=f['under_curve']['lowest_point'][side][0]-0, 627
        if side=='her_right': cx=713.5
        else: cx=1600-713.5
        ov=Image.new('L',img.size,0); ImageDraw.Draw(ov).ellipse([cx-18.5,cy-7,cx+18.5,cy+7],fill=150)
        ov=ov.filter(ImageFilter.GaussianBlur(3)); img=Image.composite(Image.new('RGB',img.size,(235,176,150)),img,ov); d=ImageDraw.Draw(img)
        # ink, tapered, lost section
        n=len(cv)
        for k in range(n-1):
            (x0,y0),(x1,y1)=cv[k],cv[k+1]
            if lo[0]<=(x0+x1)/2<=lo[1]: continue
            u=k/(n-2); wdt=1 if (u<0.08 or u>0.92) else (3 if 0.2<u<0.8 else 2)
            d.line([(x0,y0),(x1,y1)],fill=(45,6,0),width=wdt)
    # redraw hem bottom ink over shadow
    for i,x in enumerate(xs):
        b=bot[i]
        for y in range(int(b)-1,int(np.ceil(b))+1): img.putpixel((int(x),y),(53,6,3))
    # K5 bumps
    for side in ('her_right','her_left'):
        k=f['k5']['clothed'][side]
        for (x,y),(w,h) in [(k['nipple'],f['k5']['clothed']['nipple_bump_wh'])]+[(bb,f['k5']['clothed']['ball_bump_wh']) for bb in k['balls']]:
            d.ellipse([x-w/2,y-h/2,x+w/2,y+h/2],fill=(238,238,240))
            d.chord([x-w/2,y-h/2,x+w/2,y+h/2],20,160,fill=(169,186,203))
            d.arc([x-w/2,y-h/2,x+w/2,y+h/2],10,170,fill=(20,11,14),width=1)
    return img
if __name__=='__main__':
    import sys
    out=sys.argv[1]
    m=mock(crisp=False); m.crop((560,480,1040,700)).save(out+'_soft.png')
    m=mock(crisp=True); m.crop((560,480,1040,700)).save(out+'_crisp.png')
def lineup(out):
    U='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
    W,H,NY=420,190,62   # tile size at @333, nipple row at y=NY
    def tile(img, cx, ny, hh):
        s=333/hh; x0=cx-W/2/s; y0=ny-NY/s
        c=img.crop((int(x0),int(y0),int(x0+W/s),int(y0+H/s))).resize((W,H),Image.LANCZOS); return c
    o=lambda n: Image.open(U+n).convert('RGB')
    tiles=[
     ('ORIGINAL 7570699c, frontal (HH 410)', tile(o('7570699c-image.png'),740,706,410)),
     ('ORIGINAL 6df88b20 bike (HH 275)', tile(o('6df88b20-image.png'),582,505,275)),
     ('ORIGINAL 58a6821a sitting (HH 335)', tile(o('58a6821a-image.png'),697,505,335)),
     ('TARGET mock (rough paint, crisp option O)', tile(mock(crisp=True),800,579,333)),
     ('TARGET mock (rough paint, soft default)', tile(mock(crisp=False),800,579,333)),
     ('OURS v14 clothed (now)', tile(Image.open(B+'fix14/front/clothed_v14.png').convert('RGB'),800,579,333)),
    ]
    sheet=Image.new('RGB',(3*W+40,2*(H+22)+44),(255,255,255)); d=ImageDraw.Draw(sheet)
    d.text((10,4),'1x, every tile at 1 HH = 333 px, nipple row on the white tick (y=%d). Rough mock only, to judge the read.'%NY,fill=(0,0,0))
    for i,(lab,t) in enumerate(tiles):
        X=10+(i%3)*(W+10); Y=22+(i//3)*(H+22)
        d.text((X,Y),lab,fill=(120,0,0) if 'ORIG' in lab else (0,0,120)); sheet.paste(t,(X,Y+14))
        d.line([(X,Y+14+NY),(X+12,Y+14+NY)],fill=(255,255,255),width=2); d.line([(X+W-12,Y+14+NY),(X+W,Y+14+NY)],fill=(255,255,255),width=2)
    sheet.save(out,quality=80)
