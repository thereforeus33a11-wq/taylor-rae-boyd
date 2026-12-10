# Writes the mouth box and the lock masks named in MOUTH_SPEC.md (full-size 1936x2903 PNGs, 255 = true)
import sys, os, json, numpy as np
from PIL import Image
from scipy import ndimage as ndi
S=sys.argv[1]; MD=sys.argv[2]
img=np.array(Image.open(S+'/new_body/detail/v4/T8_E2.png').convert('RGB')).astype(float); L=img.mean(2)
H,W=L.shape
m=json.load(open(MD+'/measure.json'))
ch={int(k):v for k,v in m['chin_outline_top'].items() if not (913<=int(k)<=936)}   # fang tip pollutes 913-936
xs=np.array(sorted(ch)); ys=np.array([ch[k] for k in xs])
chin=np.interp(np.arange(W),xs,ys)
BOX=np.zeros((H,W),bool)
for x in range(902,1000):
    ymax=min(466,int(np.floor(chin[x]-5)))
    BOX[412:ymax+1,x]=True
# fangs as found (unit = outline + fill + the line segment over it), dilated 1 px for anti-aliasing
F=np.zeros((H,W),bool)
fl=np.load(MD+'/fang_left_mask.npy'); fr=np.load(MD+'/fang_right_mask.npy')
F[436:436+fl.shape[0],910:910+fl.shape[1]]|=fl; F[428:428+fr.shape[0],968:968+fr.shape[1]]|=fr
F1=ndi.binary_dilation(F,iterations=1)
# nose cel-shadow edge above the lip (keep T5's light/shadow boundary): x 930-942, y 412-428
NOSE=np.zeros((H,W),bool); NOSE[412:429,930:943]=True
LOCK_MA=(~BOX)|F1|NOSE
LOCK_MB=(~BOX)|NOSE
for n,a in {'box':BOX,'fangs_T5':F1,'lock_MA':LOCK_MA,'lock_MB_static':LOCK_MB}.items():
    Image.fromarray((a*255).astype('uint8')).save(MD+'/%s.png'%n)
print('box px',BOX.sum(),'bbox x902-999; bottom rows per x:', {x:int(np.where(BOX[:,x])[0].max()) for x in (902,930,950,970,990,995,999)})
print('fang px (dilated)',F1.sum(),'left bbox',np.argwhere(F1[:,:950]).min(0),np.argwhere(F1[:,:950]).max(0),'right bbox',np.argwhere(F1[:,950:]).min(0)+[0,950],np.argwhere(F1[:,950:]).max(0)+[0,950])
print('chin outline top y at x 902..999 every 8:',[(x,int(chin[x])) for x in range(902,1000,8)])
# check previews stay in box
for f in ['MA_tone_full.png','MB_tone_full.png']:
    p=os.path.join(os.path.dirname(MD),'preview',f)
    if os.path.exists(p):
        b=np.array(Image.open(p).convert('RGB')).astype(float); d=np.abs(b-img).sum(2)>0
        yy,xx=np.where(d); print(f,'changed',d.sum(),'bbox x%d-%d y%d-%d'%(xx.min(),xx.max(),yy.min(),yy.max()),'outside box',(d&~BOX).sum(),'on T5 fang px (MA lock)',(d&F1).sum())
