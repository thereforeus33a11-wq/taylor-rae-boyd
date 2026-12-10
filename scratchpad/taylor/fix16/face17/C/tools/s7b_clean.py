"""s7b_clean.py KIND SRC DST - remove small leftover marks found at 3x-6x:
 * a 1x3 px dark tick above the visor top (848,144) (an r1 strand end cut by the new visor) -> hair fill
 * clothed: white glints left by the exposed-old-visor fill under the visor's left end (665-690, 220-235)."""
import os, sys
import numpy as np
from scipy import ndimage as ndi
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cl
kind, src, dst = sys.argv[1:4]
img = cl.load_rgb(src)
Y = cl.luma(img)
hole = np.zeros(Y.shape, bool)
if kind == 'clothed':
    b = np.zeros_like(hole); b[140:145, 846:852] = True     # tick only: rows above the visor outline (top ~146.5)
    hole |= b & (Y < 150)
    b = np.zeros_like(hole); b[219:236, 662:692] = True
    hole |= b & (Y > 228)
    hole = ndi.binary_dilation(hole, iterations=1) & (b | hole)
rgb = img.astype(float)
hairlike = (Y > 140) & (Y <= 228) & ((rgb[..., 0] - rgb[..., 1]) < 50)
known = ~hole & hairlike
# both kinds: a stray 4x2 px dark dash right of the nose tip (804-807, 330-331; present from s4b on, not in v14 / v15face)
nb = np.zeros_like(hole); nb[328:334, 801:811] = True
nose_hole = ndi.binary_dilation(nb & (Y < 120), iterations=1) & nb
skinlike = (Y > 120) & ((rgb[..., 0] - rgb[..., 2]) > 50)
if nose_hole.any():
    img = cl.fill_from(img, nose_hole, ~nose_hole & skinlike, iters=300, pad=5)
    print(kind, 'nose dash px', int(nose_hole.sum()))
if hole.any():
    img = cl.fill_from(img, hole, known, iters=400, pad=6)
cl.save_rgb(dst, img)
print(kind, 'cleaned px', int(hole.sum()))
