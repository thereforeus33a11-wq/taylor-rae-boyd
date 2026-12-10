# Builds clothed_hisright_v2: source crop + tone-corrected r1_b face (face mask) + r2_fix_a brow/lid and neck (small masks) + iris tint.
import numpy as np, colorsys, json
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi
X0, Y0 = 540, 50
SRC = '../../final/clothed_hisright.png'
full = Image.open(SRC).convert('RGB')
S = np.asarray(full.crop((X0, Y0, X0+640, Y0+640))).astype(float)
A = np.asarray(Image.open('work/comp_b2.png').convert('RGB')).astype(float)          # source + face from r1_b (tone corrected)
F = np.asarray(Image.open('r2_fix_a.png').convert('RGB').resize((640, 640), Image.LANCZOS)).astype(float)
def pmask(poly, feather):
    M = Image.new('L', (640, 640), 0); ImageDraw.Draw(M).polygon(poly, fill=255)
    return np.asarray(M.filter(ImageFilter.GaussianBlur(feather))).astype(float)[..., None] / 255
brow = [(333,232),(372,222),(418,226),(420,262),(404,292),(340,292),(333,262)]
neck = [(258,360),(330,398),(350,410),(354,440),(348,470),(346,490),(300,490),(258,472)]
Mb, Mn = pmask(brow, 3), pmask(neck, 3)
Mf = np.maximum(Mb, Mn)
O = F*Mf + A*(1-Mf)
# iris tint: brighten the darker generated iris toward the canon plum-violet (lower part more)
box = (360, 262, 400, 305)   # crop coords around the iris
x0,y0,x1,y1 = box
R = O[y0:y1, x0:x1]
hsv = np.zeros(R.shape)
for j in range(R.shape[0]):
    for i in range(R.shape[1]):
        hsv[j,i] = colorsys.rgb_to_hsv(*(R[j,i]/255))
m = (hsv[...,0]>0.70)&(hsv[...,0]<0.95)&(hsv[...,1]>0.25)&(hsv[...,2]>0.12)&(hsv[...,2]<0.6)
m = ndi.binary_opening(m, iterations=1)
w = ndi.gaussian_filter(m.astype(float), 0.8)
grad = np.linspace(0.6, 1.0, R.shape[0])[:, None]
gain = np.array([1.38, 1.22, 1.38])
Rt = np.clip(R*(1 + (gain-1)*(w*grad)[..., None]), 0, 255)
O[y0:y1, x0:x1] = Rt
print('iris px tinted', int(m.sum()))
# union mask of everything that may differ from the source
Mface = np.asarray(Image.open('work/mask_face.png')).astype(float)[..., None] / 255
U = np.maximum(Mface, Mf)
O = np.where(U > 0, O, S)
Oc = Image.fromarray(np.round(O).astype(np.uint8))
Oc.save('work/final_crop.png')
out = full.copy(); out.paste(Oc, (X0, Y0))
out.save('../final/clothed_hisright_v2.png')
# diff check
a = np.asarray(full).astype(int); b = np.asarray(out).astype(int)
d = np.abs(a-b).sum(2) > 0
ys, xs = np.where(d)
print('changed px', d.sum(), 'bbox x', xs.min(), xs.max(), 'y', ys.min(), ys.max())
dm = Image.fromarray((d*255).astype(np.uint8)).convert('RGB'); dr = ImageDraw.Draw(dm)
dr.rectangle([xs.min(), ys.min(), xs.max(), ys.max()], outline=(255,0,0), width=3)
dm.resize((416,624)).save('work/diffmask_small.png')
json.dump({'crop_origin':[X0,Y0], 'brow_poly':brow, 'neck_poly':neck, 'changed_px':int(d.sum()), 'bbox':[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())]}, open('work/final_meta.json','w'))
