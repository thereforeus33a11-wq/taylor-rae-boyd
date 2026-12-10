import sys, numpy as np, cv2
from lib import *
src, dst = sys.argv[1], sys.argv[2]
K = float(sys.argv[3]) if len(sys.argv)>3 else 0.85
X0,Y0,X1,Y1 = 720,982,834,1036
full = load(src).astype(float); out = full.copy()
a = full[Y0:Y1,X0:X1]
alpha = np.load('tuft_alpha.npy'); bg = np.load('tuft_bg.npy'); z = np.load('tuft_z.npy')
H,W = alpha.shape
LL = lum(a); other = (LL < 70) | (a[...,2] > a[...,0])
# structure tensor -> across-strand direction
As = cv2.GaussianBlur(alpha.astype(np.float32), (0,0), 0.7)
gx = cv2.Sobel(As, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(As, cv2.CV_32F, 0, 1, ksize=3)
Jxx = cv2.GaussianBlur(gx*gx,(0,0),1.2); Jxy = cv2.GaussianBlur(gx*gy,(0,0),1.2); Jyy = cv2.GaussianBlur(gy*gy,(0,0),1.2)
th = 0.5*np.arctan2(2*Jxy, Jxx-Jyy)
GX, GY = np.cos(th), np.sin(th)
flip = (GX < 0) | ((np.abs(GX) < 1e-6) & (GY < 0)); GX[flip] *= -1; GY[flip] *= -1
def bil(img, x, y):
    x = min(max(x,0),W-1.001); y = min(max(y,0),H-1.001)
    x0,y0 = int(x), int(y); fx,fy = x-x0, y-y0
    return img[y0,x0]*(1-fx)*(1-fy)+img[y0,x0+1]*fx*(1-fy)+img[y0+1,x0]*(1-fx)*fy+img[y0+1,x0+1]*fx*fy
anew = alpha.copy(); ncore=0; nred=0
for y in range(1,H-1):
    for x in range(1,W-1):
        if X0+x < 728 or X0+x > 828: continue
        if z[y,x] <= 0 or alpha[y,x] < 0.03 or other[y,x]: continue
        g = (GX[y,x], GY[y,x])
        a0 = alpha[y,x]; ap = bil(alpha, x+g[0], y+g[1]); am = bil(alpha, x-g[0], y-g[1])
        core = (a0 >= max(ap,am) - 0.02) and not (ap >= a0 - 0.02)
        if core: ncore+=1; continue
        anew[y,x] = a0*(1 - K*z[y,x]); nred+=1
ratio = np.where(alpha > 0.02, anew/np.maximum(alpha,1e-6), 1.0)
res = bg + (a - bg)*ratio[...,None]
chg = np.abs(anew-alpha) > 1e-6
sub = out[Y0:Y1,X0:X1]; sub[chg] = res[chg]
np.save('tuft_anew.npy', anew)
save(out, dst)
print('core', ncore, 'reduced', nred, 'coverage before', (alpha>0.5).mean(), 'after', (anew>0.5).mean())

# ---- S-kinks on two tall central strands (sub-pixel lateral shift of the hair layer only) ----
KA = float(sys.argv[4]) if len(sys.argv)>4 else 0.9
full2 = out.copy()
kinks = [(775, 989, 999, 773, 777), (796, 993, 1003, 793, 800)]   # (x centre, y top, y bottom, window x0, x1)
for xc, ya, yb, wx0, wx1 in kinks:
    for y in range(ya, yb+1):
        dx = KA*np.sin(2*np.pi*(y-ya)/(yb-ya))
        xs = np.arange(wx0, wx1+1)
        img = full2[y, xs]; bgr = bg[y-Y0, xs-X0]; al = anew[y-Y0, xs-X0]
        hl = np.where(al[:,None] > 0.03, img - bgr, 0.0)
        hl_new = np.stack([np.interp(xs - dx, xs, hl[:,k], left=0, right=0) for k in range(3)], -1)
        out[y, xs] = img + (hl_new - hl)
save(out, dst)
print('kinks applied', KA)
