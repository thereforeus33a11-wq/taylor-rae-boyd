import json, numpy as np, cv2, sys
sys.path.insert(0,'tools')
from figmask import P
from PIL import Image, ImageDraw, ImageFont
D=json.load(open('landmarks.json'))
a,f=D['af7'],D['fb']
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',13)
FB=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',15)
LM=['crown','eye','chin','shoulder','nipple','navel','waistband','crotch','knee','ankle','sole']
A=cv2.imread(P['af7']); B=cv2.imread(P['fb'])
H_OUT=2401+40; S=0.36  # display scale
def edges(img):
    g=cv2.cvtColor(img,cv2.COLOR_BGR2GRAY)
    return (g<62)
def place(img, s, sole_src, sole_dst, xc_src, xc_dst, W=1696, H=2528):
    # uniform scale about (xc_src, sole_src) -> (xc_dst, sole_dst)
    M=np.float32([[s,0,xc_dst-s*xc_src],[0,s,sole_dst-s*sole_src]])
    return cv2.warpAffine(img,M,(W,H),flags=cv2.INTER_LINEAR,borderValue=(255,255,255))
xa=788.5; xf=804   # hip-run centres
def panel(base_bgr, over_bgr=None, lines=(), title='', sub=''):
    g=cv2.cvtColor(base_bgr,cv2.COLOR_BGR2GRAY)
    if over_bgr is not None:
        img=cv2.cvtColor(((g*0.55)+115).astype(np.uint8),cv2.COLOR_GRAY2BGR)
        e=edges(over_bgr); img[e]=(0,0,230)
        eb=edges(base_bgr); img[eb&~e]=(60,60,60)
    else:
        img=base_bgr.copy()
    crop=img[0:H_OUT,380:1260]
    im=Image.fromarray(cv2.cvtColor(crop,cv2.COLOR_BGR2RGB)).resize((int(880*S),int(H_OUT*S)),Image.LANCZOS)
    W=im.width+150; o=Image.new('RGB',(W,im.height+70),'white'); o.paste(im,(0,70))
    d=ImageDraw.Draw(o); d.text((4,2),title,fill='black',font=FB); d.text((4,22),sub,fill=(60,60,60),font=F)
    for (y,lab,col,side) in lines:
        Y=70+y*S
        if side=='L': d.line([(0,Y),(im.width,Y)],fill=col,width=1); d.text((im.width+3,Y-7),lab,fill=col,font=F)
        else: d.line([(0,Y),(im.width,Y)],fill=col,width=1); d.text((im.width+3,Y-7),lab,fill=col,font=F)
    return o
SOLE=2401
def hy(d,k): return d['sole']-d[k]
panels=[]
# 1: af7 native, shifted so its toe-tip sole sits on y 2401, 1:1 scale
a1=place(A,1.0,a['sole'],SOLE,xa,xf)
panels.append(panel(a1,lines=[(SOLE-hy(a,k),f"{k} h{hy(a,k)}",(200,0,0),'L') for k in LM],title='1. Render af7a4a11, 1:1 px',sub='sole = toe tips (feet hang); h above sole'))
# 2: v14 front bare
panels.append(panel(B,lines=[(f[k] if k!='sole' else SOLE,f"{k} h{hy(f,k)}",(0,70,200),'L') for k in LM],title='2. v14 front (bare), 1:1 px',sub='sole = bare toe tips, y 2401'))
# 3: sole+crown registration
s=hy(f,'crown')/hy(a,'crown')
a3=place(A,s,a['sole'],SOLE,xa,xf)
ln=[]
for k in LM:
    ya=SOLE-s*hy(a,k); yf=f[k] if k!='sole' else SOLE
    ln.append((yf,f"{k} {int(round((SOLE-yf)-(SOLE-ya))):+d}",(0,70,200),'L'))
    ln.append((ya,'',(200,0,0),'L'))
panels.append(panel(B,a3,ln,title=f'3. Sole+crown registration (s={s:.3f})',sub='red = render outline; blue line = v14; label = v14 h minus render h'))
s2=hy(f,'eye')/hy(a,'eye')
a4=place(A,s2,a['sole'],SOLE,xa,xf)
ln=[]
for k in LM:
    ya=SOLE-s2*hy(a,k); yf=f[k] if k!='sole' else SOLE
    ln.append((yf,f"{k} {int(round((SOLE-yf)-(SOLE-ya))):+d}",(0,70,200),'L'))
    ln.append((ya,'',(200,0,0),'L'))
panels.append(panel(B,a4,ln,title=f'4. Sole+eye registration (s={s2:.3f})',sub='red = render outline; label = v14 h minus render h'))
# 5: 1:1 overlay, aligned on the navel (no scaling) -> shows the torso trace
dy=f['navel']-a['navel']
M=np.float32([[1,0,xf-xa],[0,1,dy]]); a5=cv2.warpAffine(A,M,(1696,2528),borderValue=(255,255,255))
ln=[]
for k in LM:
    ya=a[k]+dy; yf=f[k] if k!='sole' else SOLE
    if k=='sole': ya=a['sole']+dy
    ln.append((yf,f"{k} {int(round(yf-ya)):+d}px",(0,70,200),'L')); ln.append((ya,'',(200,0,0),'L'))
panels.append(panel(B,a5,ln,title='5. 1:1 px, aligned on the navel',sub='label = v14 y minus render y (+ = v14 lower)'))
W=sum(p.width for p in panels)+10*(len(panels)-1); Hh=max(p.height for p in panels)
o=Image.new('RGB',(W,Hh+40),'white'); x=0
for p in panels: o.paste(p,(x,0)); x+=p.width+10
d=ImageDraw.Draw(o)
d.text((6,Hh+8),"v14 front vs the render it was built from. Red = render af7a4a11 ink lines, dark grey = v14 front ink, blue lines = v14 landmarks, red lines = render landmarks. Knee = patella centre, crotch = thigh-gap apex, ankle = malleolus.",fill='black',font=F)
o.save('G1_render_vs_front.png'); print(o.size, s, s2)
