import sys, numpy as np
from PIL import Image
# fine alignment at 1280 scale: out(2048) -> resized to 1280*s, shift dx,dy (1280 px units); compare on hair-back + shirt regions
src = np.asarray(Image.open('work/in_side_1280.png').convert('L')).astype(float)
O = Image.open(sys.argv[1]).convert('L')
R = [(80,660,40,500),(900,1260,300,1000)]  # y0,y1,x0,x1 (1280 scale)
def crop_at(s, dx, dy):
    sz = round(1280*s); o = np.asarray(O.resize((sz,sz), Image.BILINEAR)).astype(float)
    P = np.full((sz+200, sz+200), 177.0); P[100:100+sz,100:100+sz] = o
    # out pixel at (X,Y) in 1280 frame comes from o at (X-dx, Y-dy) relative to scaled image anchored at top-left
    return P[100-dy:100-dy+1280, 100-dx:100-dx+1280]
def sc(c): return sum(np.abs(src[a:b,c0:c1]-c[a:b,c0:c1]).mean() for a,b,c0,c1 in R)
best=None
for s in np.arange(0.975,1.0151,0.005):
    for dx in range(-20,21,2):
        for dy in range(-20,21,2):
            c=crop_at(s,dx,dy); v=sc(c)
            if best is None or v<best[0]: best=(v,s,dx,dy)
v,s0,dx0,dy0=best
for s in np.arange(s0-0.004,s0+0.0041,0.001):
    for dx in range(dx0-2,dx0+3):
        for dy in range(dy0-2,dy0+3):
            c=crop_at(s,dx,dy); v=sc(c)
            if v<best[0]: best=(v,s,dx,dy)
print(sys.argv[1], 'best (err, scale, dx, dy) =', best, 'identity err', sc(crop_at(1.0,0,0)))
