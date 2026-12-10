import sys, numpy as np
from PIL import Image
from lib import *
src, dst = sys.argv[1], sys.argv[2]
a = load(src).astype(float); o = a.copy()
L = lum(a)
CX, CY = float(sys.argv[3]) if len(sys.argv)>3 else 776.6, float(sys.argv[4]) if len(sys.argv)>4 else 1055.1
R_RO, R_RI = 7.2, 6.1        # dark ring outer / inner radius (interior ink edge ~9.2)
CRES = 3.0                    # crescent offset (left third)
RIM = h2r('#E4E4EA'); RING = h2r('#3A3A44'); DOME = h2r('#A8A6AA'); CRC = h2r('#D6D6DC')
x0,y0,x1,y1 = 764,1043,790,1068
S = 4
yy, xx = np.mgrid[0:(y1-y0)*S, 0:(x1-x0)*S]
px = x0 + (xx+0.5)/S - 0.5; py = y0 + (yy+0.5)/S - 0.5
r = np.hypot(px-CX, py-CY)
rc = np.hypot(px-(CX+CRES), py-CY)
col = np.zeros(r.shape+(3,)); al = np.zeros(r.shape)
ring = (r < R_RO) & (r >= R_RI); dome = r < R_RI
col[ring] = RING; col[dome] = DOME
cres = dome & (rc >= R_RI)
col[cres] = CRC
al[ring|dome] = 1.0
# premultiplied LANCZOS down
def down(ch):
    im = Image.fromarray(ch.astype(np.float32), mode='F').resize((x1-x0, y1-y0), Image.LANCZOS)
    return np.array(im, float)
A = np.clip(down(al), 0, 1)
P = np.stack([down(col[...,k]*al) for k in range(3)], -1)
C = np.where(A[...,None] > 1e-3, P/np.maximum(A[...,None],1e-3), 0)
C = np.clip(C, 0, 255)
# rim: light interior pixels and the top-left fleck -> #E4E4EA
fleck = [(771,1048),(772,1048),(770,1049),(769,1050),(768,1051),(769,1051),(768,1052),(768,1053)]
n=0
for y in range(y0,y1):
    for x in range(x0,x1):
        d = np.hypot(x-CX, y-CY)
        if (d < 9.9 and L[y,x] >= 205) or (d < 9.5 and L[y,x] >= 180) or (x,y) in fleck:
            o[y,x] = RIM
        aa = A[y-y0, x-x0]
        if aa > 0.002 and d < R_RO+1.5:
            o[y,x] = aa*C[y-y0,x-x0] + (1-aa)*o[y,x]
save(o, dst)
ch = np.any(np.round(o)!=a, axis=2); ys,xs = np.nonzero(ch)
print('changed', ch.sum(), 'x', xs.min(), xs.max(), 'y', ys.min(), ys.max())
