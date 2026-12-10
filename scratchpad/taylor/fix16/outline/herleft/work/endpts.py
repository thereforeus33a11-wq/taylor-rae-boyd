"""endpts.py KIND IMG [THR]: ink skeleton endpoints in the result with no v14 endpoint within 4 px (possible new cuts)."""
import sys, numpy as np
from scipy import ndimage as ndi
from skimage.morphology import skeletonize
sys.path.insert(0, "../../tools")
from common import load_rgb
SCR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor"
k = sys.argv[1]; thr = float(sys.argv[3]) if len(sys.argv) > 3 else 90
def ends(img):
    L = img.astype(float) @ [0.2126, 0.7152, 0.0722]
    ink = L < thr
    ink = ndi.binary_opening(ink, structure=np.ones((2, 2))) | ink  # keep thin lines
    sk = skeletonize(ink)
    nb = ndi.convolve(sk.astype(int), np.ones((3, 3), int), mode="constant") - sk
    return sk & (nb == 1), ink
a = load_rgb(f"{SCR}/fix14/herleft/{k}_v14.png"); b = load_rgb(sys.argv[2])
ea, ia = ends(a); eb, ib = ends(b)
new = eb & ~ndi.binary_dilation(ea, iterations=4)
chg = (a != b).any(-1)
new &= ndi.binary_dilation(chg, iterations=2)
new[:453] = False
ys, xs = np.nonzero(new)
for x, y in sorted(zip(xs.tolist(), ys.tolist()), key=lambda t: (t[1], t[0])):
    print(x, y)
print("n", len(xs))
