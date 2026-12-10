import numpy as np
from util import *
img = load('s3_mouth.png'); base = img.copy()
H, W = img.shape[:2]
R, G, B = img[..., 0], img[..., 1], img[..., 2]
L = lum(img)
hair = (B < R - 12) & (G / np.maximum(R, 1) > 0.78) & (L > 140) & (R > 160)
white = hexc('FAF8F1'); dkh = hexc('755A41'); khaki = hexc('B1916F')

# crown outline (centre of the ink) measured per column
ox = np.array([715, 725, 735, 745, 755, 765, 775, 785, 795, 805, 815, 825, 835, 845, 855, 865, 875, 885, 895, 905, 915, 925, 935], float)
oy = np.array([139, 126, 117, 109, 102.5, 97, 92.5, 88.5, 85, 82.5, 80.5, 79.5, 79.5, 79.5, 80.5, 83, 86, 89, 93, 98.5, 104, 110.5, 118.5], float)
def inner(x, off):
    y = np.interp(x, ox, oy)
    dy = (np.interp(x + 1, ox, oy) - np.interp(x - 1, ox, oy)) / 2
    n = np.array([-dy, 1.0]); n /= np.linalg.norm(n)   # inward normal (pointing down)
    return (x + n[0] * off, y + n[1] * off)

def regionclip(cv):
    return hair[cv.y0:cv.y1, cv.x0:cv.x1].astype(np.float32)

# --- khaki lobe above the visor top edge, x 722-772: hard-edged cel shadow fin pointing up-right
from util import catmull
vx = [722, 725, 735, 745, 750, 755, 760, 765, 770, 772]
vy = [160.5, 158, 152, 146.5, 141.5, 138.5, 135.5, 133.5, 131.5, 130.5]
left = catmull([(722, 160.5), (731, 150.0), (744, 138.5), (760, 127.0)], 10)      # concave rise to the tip
right = catmull([(760, 127.0), (765, 129.6), (769, 130.8), (772.5, 130.6)], 10)   # short drop back to the visor
vbase = [(x, y + 4) for x, y in zip(vx, vy)][::-1]
cv = Canvas(700, 110, 800, 175)
cv.poly([tuple(p) for p in left] + [tuple(p) for p in right[1:]] + vbase)
comp(img, cv, khaki, region=regionclip(cv))

# --- strand lines (#755A41), 1-2 px, tapered both ends, radiating from the crown near the ahoge root
lines = [
    ([(781, 103), (770, 111), (758, 123), (749, 135), (745.5, 143)], [0.2, 1.1, 1.5, 1.3, 0.3]),
    ([(790, 107), (782, 114), (775, 121), (771, 128)], [0.2, 1.1, 1.2, 0.3]),
    ([(801, 92), (822, 97), (840, 106), (851, 118), (855, 128.5)], [0.2, 1.2, 1.6, 1.3, 0.3]),
    ([(810, 89), (838, 92), (862, 101), (878, 117), (884.5, 136.5)], [0.2, 1.1, 1.6, 1.4, 0.3]),
]
for ctrl, w in lines:
    cv = Canvas(730, 80, 900, 150)
    cv.stroke(ctrl, w, n=20)
    comp(img, cv, dkh, region=regionclip(cv))

# --- white streaks following the crown arc, 3-4 px thick, pointed at both ends
def streak(x0, x1, off, wmax, n=9):
    xs = np.linspace(x0, x1, n)
    ctrl = [inner(x, off) for x in xs]
    w = [wmax * (np.sin(np.pi * t) ** 0.8) + 0.15 for t in np.linspace(0, 1, n)]
    return ctrl, w
cv = Canvas(700, 70, 950, 140)
c, w = streak(741, 774, 10.0, 3.0); cv.stroke(c, w, n=10)
c, w = streak(833, 912, 9.5, 3.8, n=11); cv.stroke(c, w, n=10)
comp(img, cv, white, region=regionclip(cv))

# --- face lock: 2 px white stripe down the middle of the lock (lock centre measured per row)
ly = [236, 246, 258, 270, 282, 294, 306, 318, 330, 342, 350]
lx = [807.5, 804.5, 800.5, 795.5, 790.0, 783.5, 776.0, 768.5, 760.0, 753.0, 748.5]
cv = Canvas(730, 225, 820, 360)
def lockpt(y): return (float(np.interp(y, ly, lx)), y)
seg1 = [lockpt(y) for y in np.linspace(236, 297, 7)]
seg2 = [lockpt(y) for y in np.linspace(305, 351, 6)]
cv.stroke(seg1, [0.15, 1.5, 2.1, 2.2, 2.0, 1.4, 0.15], n=14)
cv.stroke(seg2, [0.15, 1.6, 2.1, 1.9, 1.2, 0.15], n=14)
comp(img, cv, white, region=regionclip(cv))

save(img, 's4_hairhl.png')
d = np.abs(img - base).max(2) > 0.5
reg = np.zeros((H, W), bool); reg[70:165, 700:945] = True; reg[225:365, 735:825] = True
print('changed', d.sum(), 'outside', (d & ~reg).sum())
