# sheet_panels.py LANDMARKS MEAS OUT : annotate the original panels with landmark lines (read-only on the sources)
import json, math, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
U='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
L=json.load(open(sys.argv[1])); M=json.load(open(sys.argv[2])); OUT=sys.argv[3]
HHPX=250  # display pixels per head height
def font(sz):
    for f in ['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf']:
        try: return ImageFont.truetype(f,sz)
        except: pass
    return ImageFont.load_default()
F=font(17); FS=font(14); FT=font(20)
COL={'crown':(236,70,71),'eye':(0,184,148),'chin':(244,114,48),'vneck':(170,170,170),'shoulder':(106,76,226),
     'nipple':(238,127,172),'navel':(242,166,0),'button':(37,125,224),'crotch':(0,138,23),'knee':(120,200,40)}
CONF={'A':'confidence: HIGH for head..crotch (standing; 32 deg sideways lean measured along the midline)',
      'B':'confidence: MEDIUM (head tipped back + low camera inflate body ratios ~5%); crotch on the saddle LOW; knee projected (thigh foreshortened)',
      'C':'confidence: head/eye MEDIUM; torso LOW (leaning back ~40 deg: chin-navel foreshortened to 1.07 HH)',
      'D':'confidence: MEDIUM (front, shrug lifts shoulders and bust slightly); cut under the bust'}
def unit(a): a=np.array(a,float); return a/np.linalg.norm(a)
panels=[]
for k in ['A','B','C','D']:
    P=L[k]; m=M[k]; H=m['H_px']; s=HHPX/H
    x0,y0,x1,y1=P['crop']
    im=Image.open(U+P['src']).convert('RGB').crop((x0,y0,x1,y1))
    im=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS)
    # dim slightly so lines read
    im=Image.blend(im,Image.new('RGB',im.size,(255,255,255)),0.18)
    d=ImageDraw.Draw(im)
    T=lambda p:((p[0]-x0)*s,(p[1]-y0)*s)
    crown,chin=np.array(P['crown'],float),np.array(P['chin'],float)
    eye=(np.array(P['eyeR'])+np.array(P['eyeL']))/2
    a=math.radians(m['head_tilt_deg']); up=np.array([math.sin(a),-math.cos(a)])
    if 'navel' in P: dd=unit(np.array(P['navel'])-np.array(P['vneck']))
    else:
        nl=unit(np.array(P['nipL'])-np.array(P['nipR'])); dd=np.array([-nl[1],nl[0]]); dd=dd if dd[1]>0 else -dd
    placed=[]; labels=[]
    def line(pt,direction,name,val,half=0.75,lab=True,side=1):
        p=np.array(T(pt)); perp=np.array([-direction[1],direction[0]])
        a1=p-perp*half*HHPX; a2=p+perp*half*HHPX
        d.line([tuple(a1),tuple(a2)],fill=(0,0,0),width=6); d.line([tuple(a1),tuple(a2)],fill=COL[name],width=3)
        d.ellipse([p[0]-6,p[1]-6,p[0]+6,p[1]+6],outline=(0,0,0),width=4); d.ellipse([p[0]-5,p[1]-5,p[0]+5,p[1]+5],outline=COL[name],width=2)
        if lab: labels.append((a1,a2,name,val,side))
    def draw_label(a1,a2,name,val,side):
        if True:
            e=a2 if side>0 else a1
            t=f'{name} {val:.2f}'
            tx,ty=e[0]+(6 if side>0 else -d.textlength(t,font=F)-6),e[1]-10
            tx=min(max(tx,2),im.width-d.textlength(t,font=F)-2)
            tw=d.textlength(t,font=F)
            for _ in range(40):
                hit=[r for r in placed if not (tx+tw+3<r[0] or tx-3>r[2] or ty+20<r[1] or ty-2>r[3])]
                if not hit: break
                ty=max(r[3] for r in hit)+3
            placed.append((tx-3,ty-2,tx+tw+3,ty+20))
            d.rectangle([tx-3,ty-2,tx+d.textlength(t,font=F)+3,ty+20],fill=(255,255,255))
            d.text((tx,ty),t,fill=(20,20,20),font=F)
    hd=-up  # head axis pointing down
    line(P['crown'],hd,'crown',0.0)
    line(tuple(eye),hd,'eye',m['eye'])
    line(P['chin'],hd,'chin',1.0)
    line(P['vneck'],dd,'vneck',m['vneck'],half=0.35,side=-1)
    for s_ in ['shoulderR','shoulderL']:
        if s_ in P: line(P[s_],dd,'shoulder',m[s_],half=0.2,lab=(s_=='shoulderR'),side=-1)
    line(P['nipR'],dd,'nipple',m['nipR'],half=0.3,side=-1); line(P['nipL'],dd,'nipple',m['nipL'],half=0.3)
    if 'navel' in P:
        line(P['navel'],dd,'navel',m['navel'])
        dl=unit(np.array(P['crotch'])-np.array(P['navel']))
        line(P['button'],dl,'button',m['button'])
        line(P['crotch'],dl,'crotch',m['crotch'])
        # midline polyline
        d.line([T(P['chin']),T(P['vneck']),T(P['navel']),T(P['crotch'])],fill=(255,255,255),width=2)
    if 'knee' in P:
        dk=unit(np.array(P['knee'])-np.array(P['crotch']))
        line(P['knee'],dk,'knee',m['knee_projected'],half=0.45)
        d.line([T(P['crotch']),T(P['knee'])],fill=(255,255,255),width=2)
    d.line([T(P['crown']),T(P['chin'])],fill=(255,255,255),width=2)
    for lb in labels: draw_label(*lb)
    panels.append((k,im))
# T panel: no head, ratios only
P=L['T']; x0,y0,x1,y1=P['crop']; sT=2.2
im=Image.open(U+P['src']).convert('RGB').crop((x0,y0,x1,y1)); im=im.resize((int(im.width*sT),int(im.height*sT)),Image.LANCZOS)
im=Image.blend(im,Image.new('RGB',im.size,(255,255,255)),0.18); d=ImageDraw.Draw(im)
mT=M['T']
for name,val in [('navel','0'),('button',f"{mT['navel_to_button_px']:.0f} px"),('crotch',f"+{mT['button_to_crotch_px']:.0f} px")]:
    x,y=P[name]; X,Y=(x-x0)*sT,(y-y0)*sT
    d.line([(X-120,Y),(X+120,Y)],fill=(0,0,0),width=6); d.line([(X-120,Y),(X+120,Y)],fill=COL[name],width=3)
    t=f'{name} {val}'; d.rectangle([4,Y-24,8+d.textlength(t,font=F),Y-3],fill=(255,255,255)); d.text((6,Y-24),t,fill=(20,20,20),font=F)
t=f"button-crotch / navel-button = {mT['ratio_bc_over_nb']:.2f}"; d.rectangle([4,im.height-26,8+d.textlength(t,font=FS),im.height-4],fill=(255,255,255)); d.text((6,im.height-24),t,fill=(20,20,20),font=FS)
panels.append(('T',im))
CONF['T']='no head in frame: scale-free ratio only (spec 0.72, A 0.44, B 0.28)'
L['T']['name']="T: 'THROB' panel, seated on the saddle, seen from below (page 33a7fbe2)"
# layout: 2 rows: A B / C D with titles
pad=24; tit=96
def wrap(t,width,fnt):
    words=t.split(); out=[]; cur=''
    for w in words:
        if d0.textlength(cur+' '+w,font=fnt)>width and cur: out.append(cur); cur=w
        else: cur=(cur+' '+w).strip()
    out.append(cur); return out
d0=ImageDraw.Draw(Image.new('RGB',(10,10)))
row1=[p for p in panels if p[0] in 'AB']; row2=[p for p in panels if p[0] in 'CD']; rowT=[p for p in panels if p[0]=='T']
W=max(1500,max(sum(i.width for _,i in row1),sum(i.width for _,i in row2))+pad*3)
H1=max(i.height for _,i in row1)+tit; H2=max(i.height for _,i in row2)+tit
head=150
# T goes under D in row 2
Dw=[i for k,i in row2 if k=='D'][0]; Tim=rowT[0][1]
H2=max(H2, max(i.height for k,i in row2 if k=='C')+tit, Dw.height+tit+Tim.height+tit+pad)
sheet=Image.new('RGB',(W,head+H1+H2+pad*3),(250,250,248))
d=ImageDraw.Draw(sheet)
d.text((pad,14),'Taylor: proportions measured in the ORIGINAL comic panels (renders af7a4a11 / 2ce65b02 not used)',fill=(20,20,20),font=FT)
d.text((pad,44),'Numbers = head heights (HH) below the crown, measured along the head axis and the body midline (white). All panels shown at 1 HH = 250 px.',fill=(60,60,60),font=FS)
d.text((pad,66),'crown = top of hair outline (no ahoge); eye = iris-centre midpoint; chin = chin skin bottom; nipple = shirt bump cluster; navel = cavity centre;',fill=(60,60,60),font=FS)
d.text((pad,86),'button = shorts button; crotch = gusset bottom where the thighs meet (bare crotch ~0.03-0.06 HH higher); knee = patella centre (B: projected, thigh foreshortened).',fill=(60,60,60),font=FS)
d.text((pad,110),'Spec canvas for comparison: eye 0.54, chin 1.00, shoulder 1.20, V-neck 1.44, navel 2.43, button 3.04, crotch 3.48, knee 4.92, sole 7.10.',fill=(150,40,40),font=FS)
y=head
for row,Hr in [(row1,H1),(row2,H2)]:
    x=pad
    for k,im in row:
        yy=y
        for ln in wrap(L[k]['name'],im.width,F): d.text((x,yy),ln,fill=(20,20,20),font=F); yy+=21
        for ln in wrap(CONF[k],im.width,FS): d.text((x,yy),ln,fill=(90,90,90),font=FS); yy+=17
        sheet.paste(im,(x,y+tit))
        if k=='D':
            yt=y+tit+im.height+pad; yy=yt
            for ln in wrap(L['T']['name'],Tim.width+200,F): d.text((x,yy),ln,fill=(20,20,20),font=F); yy+=21
            for ln in wrap(CONF['T'],Tim.width+200,FS): d.text((x,yy),ln,fill=(90,90,90),font=FS); yy+=17
            sheet.paste(Tim,(x,yt+tit))
        x+=im.width+pad
    y+=Hr+pad
sheet.save(OUT); print(OUT,sheet.size)
