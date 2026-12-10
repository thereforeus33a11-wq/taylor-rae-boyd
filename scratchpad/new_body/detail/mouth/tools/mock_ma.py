# ROUGH tone preview for MA (not the build): checks the spec's colours/opacities read matte and in his family.
import sys, os, numpy as np
from PIL import Image
from scipy import ndimage as ndi
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import geom
S=sys.argv[1]; OUT=sys.argv[2]; base_path=sys.argv[3] if len(sys.argv)>3 else S+'/new_body/detail/v4/T8_E2.png'
src=np.array(Image.open(S+'/new_body/detail/v4/T8_E2.png').convert('RGB')).astype(float)
img=np.array(Image.open(base_path).convert('RGB')).astype(float)
yfun=geom.yA if 'MB' not in os.environ.get('TAG','MA') else (lambda x: geom.yB(x))
XLt,XRt=(912.5,990.5) if yfun is geom.yA else (geom.XT,geom.XE)
X0,Y0,X1,Y1=900,410,1002,468
yy,xx=np.mgrid[Y0:Y1,X0:X1].astype(float)
Lsrc=img.mean(2)
fl=np.load(os.path.join(os.path.dirname(OUT),'measure','fang_left_mask.npy')); fr=np.load(os.path.join(os.path.dirname(OUT),'measure','fang_right_mask.npy'))
LOCK=np.zeros(img.shape[:2],bool)
if yfun is geom.yA:
    LOCK[436:436+fl.shape[0],910:910+fl.shape[1]]|=fl; LOCK[428:428+fr.shape[0],968:968+fr.shape[1]]|=fr
else:
    LOCK|=np.load(os.environ['FANGLOCK'])
def C(h): return np.array([int(h[1:3],16),int(h[3:5],16),int(h[5:7],16)],float)
lit=lambda x: np.clip((x-936)/6,0,1)   # cel: shadow side x<936, lit x>942 (approx, per row the real boundary is T5's)
# per-pixel lit factor from the image's own lightness (cel shading): 0 shadow .. 1 lit
Lc=img[Y0:Y1,X0:X1].mean(2); litf=np.clip((ndi.gaussian_filter(Lc,0.8)-185)/(222-185),0,1)
out=img[Y0:Y1,X0:X1].copy()
def lay(alpha,col_lit,col_sh):
    global out
    a=np.clip(alpha,0,1)[...,None]
    col=litf[...,None]*C(col_lit)+(1-litf[...,None])*C(col_sh)
    out=out*(1-a)+col*a
yc=np.vectorize(yfun)(np.clip(xx,XLt,XRt))
def hspan(x): # 0 at corners -> 1 inside
    return np.clip(np.minimum(x-XLt,XRt-x)/4.0,0,1)
t=np.where(xx<=950,(950-xx)/(950-XLt),(xx-950)/(XRt-950))
hu=np.vectorize(geom.hu)(np.clip(xx,XLt,XRt)); hd=np.vectorize(geom.hd)(np.clip(xx,XLt,XRt))
if yfun is not geom.yA:
    # smirk side: thinner upper lip and lower lip near the lifted corner
    k=np.clip((xx-965)/(XRt-965),0,1); hu=hu*(1-0.25*k); hd=hd*(1-0.2*k)
# 1. upper lip body: from line top up to yc-hu, soft top edge
d_up=yc-yy  # >0 above line centre
ua=np.clip((d_up-0.6)/0.8,0,1)*np.clip((hu-d_up)/0.7+0.5,0,1)*hspan(xx)
uop=0.40+0.38*np.clip(1-t/0.85,0,1)   # stronger in the middle, 0.40 at the corners
lay(uop*ua,'#EBB8AF','#CA8B83')
# 2. lower lip body: from line bottom down to 0.72*hd, fading
d_dn=yy-yc
la=np.clip((d_dn-0.8)/0.8,0,1)*np.clip((0.78*hd-d_dn)/1.6+0.5,0,1)*hspan(xx)
lay(0.72*la,'#F5C7BD','#D6988E')
# lower-lip roll: darker lower half gives the volume
rl=np.exp(-0.5*((d_dn-0.62*hd)/(0.16*hd+0.6))**2)*hspan(xx)*np.clip(hd/4,0,1)
lay(0.40*rl,'#EDBFB4','#CF9188')
# 3. matte highlight on lower lip (lit side)
hxc=957.0; hyc=yfun(957.0)+3.6
r=((xx-hxc)/5.5)**2+((yy-hyc)/1.5)**2
lay(0.60*np.exp(-r*1.4)*litf,'#FBDBD0','#FBDBD0')
# 4. under-lip shadow, lit side: band just below yc+hd for x 951..985
ub=np.exp(-0.5*((d_dn-(hd+0.8))/1.2)**2)*np.clip((xx-951)/4,0,1)*np.clip((985-xx)/5,0,1)
lay(0.42*ub*litf,'#EDCABC','#CA9388')
# 5. cupid bow rim light just above upper lip top (lit only)
rim=np.exp(-0.5*((d_up-(hu+0.9))/0.55)**2)*np.clip((xx-941)/3,0,1)*np.clip((962-xx)/4,0,1)
lay(0.35*rim*litf,'#FBE5D9','#FBE5D9')
# 6. philtrum groove: x ~ 950 -> 949 at top, y 414..(yc-hu-1)
gx=950-(yc-hu-yy)*0.06
pg=np.exp(-0.5*((xx-gx)/1.3)**2)*np.clip((yc-hu-1.0-yy)/2,0,1)*np.clip((yy-413)/5,0,1)
lay(0.45*pg,'#F6D8CC','#F6D8CC')
# 7. corner pits
for (cx,cy) in [(XLt+0.5,yfun(XLt)),(XRt-0.5,yfun(XRt))]:
    r=((xx-cx)/2.4)**2+((yy-cy)/1.4)**2
    lay(0.5*np.exp(-r*1.5),'#CC9A8F','#B87C72')
res=img.copy(); res[Y0:Y1,X0:X1]=np.where(LOCK[Y0:Y1,X0:X1,None],img[Y0:Y1,X0:X1],np.clip(out,0,255))
tag=os.environ.get('TAG','MA')
Image.fromarray(res.astype('uint8')).save(OUT+'/%s_tone_full.png'%tag)
def sheet(name,box,s):
    a=Image.fromarray(src.astype('uint8')).crop(box); b=Image.fromarray(res.astype('uint8')).crop(box)
    w,h=a.size; R=Image.NEAREST if s>=8 else Image.LANCZOS
    sh=Image.new('RGB',(w*s*2+8,h*s),(40,40,40)); sh.paste(a.resize((w*s,h*s),R),(0,0)); sh.paste(b.resize((w*s,h*s),R),(w*s+8,0)); sh.save(OUT+'/'+name)
sheet('%s_tone_1x.png'%tag,(780,220,1160,560),1); sheet('%s_tone_2x.png'%tag,(840,300,1080,520),2); sheet('%s_tone_4x.png'%tag,(895,405,1005,470),4); sheet('%s_tone_8x.png'%tag,(905,418,1000,462),8)
