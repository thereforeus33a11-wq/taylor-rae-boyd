import sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import map_coordinates
SRC, DST = sys.argv[1], sys.argv[2]
A = np.asarray(Image.open(SRC).convert('RGB'), dtype=np.float32)
X0, X1, Y0, Y1 = 740, 970, 430, 600
# new->old horizontal sampling offset f(x): left neck edge 790->795, right edge 920->908
xs = np.array([X0, 768, 792, 800, 903, 912, 931, X1], dtype=np.float32)
fs = np.array([0, 0, -5, -5, 12, 12, 0, 0], dtype=np.float32)
def smooth(t): t = np.clip(t, 0, 1); return t*t*(3-2*t)
yy, xx = np.mgrid[Y0:Y1, X0:X1].astype(np.float32)
f = np.interp(xx[0], xs, fs)[None, :].repeat(Y1-Y0, 0)
w = smooth((yy-455)/60.0) * (1 - smooth((yy-548)/20.0))
# protect the face (above the jaw/chin line, a few px below it)
m = Image.new('L', (X1-X0, Y1-Y0), 255); d = ImageDraw.Draw(m)
jaw = [(740,430),(740,452),(772,473),(782,479),(788,487),(800,493),(810,498),(817,503),(825,508),(840,512),(860,508),(870,503),(877,498),(882,493),(886,488),(896,481),(902,473),(908,461),(910,430)]
d.polygon([(x-X0, y-Y0) for x, y in jaw], fill=0)
m = np.asarray(m.filter(ImageFilter.GaussianBlur(1.5)), dtype=np.float32)/255.0
u = f*w*m
ox = xx + u; oy = yy
out = A.copy()
for c in range(3):
    out[Y0:Y1, X0:X1, c] = map_coordinates(A[..., c], [oy, ox], order=3, mode='nearest')
Image.fromarray(np.clip(out, 0, 255).round().astype(np.uint8)).save(DST)
Image.fromarray((np.abs(u)*20).clip(0,255).astype(np.uint8)).save('warp_field.png')
print('max |u|', float(np.abs(u).max()))
