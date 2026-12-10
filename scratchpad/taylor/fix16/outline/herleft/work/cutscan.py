"""cutscan.py IMG [BASE]: silhouette boundary pixels with no ink (L<60) within 2 px (L1) -> runs (possible cuts)."""
import sys, numpy as np
from scipy import ndimage as ndi
sys.path.insert(0, "../../tools")
from common import load_rgb, background_model
def scan(p):
    img = load_rgb(p); L = img.astype(float) @ [0.2126, 0.7152, 0.0722]
    _, bg, _ = background_model(img)
    lab, n = ndi.label(bg); 
    # main background = largest component
    sizes = ndi.sum(bg, lab, range(1, n + 1)); main = lab == (1 + int(np.argmax(sizes)))
    fig = ~main
    bd = fig & ndi.binary_dilation(main)
    ink = L < 60
    near = ndi.binary_dilation(ink, iterations=2)
    miss = bd & ~near
    miss[:453] = False
    return miss
m = scan(sys.argv[1])
if len(sys.argv) > 2:
    mb = scan(sys.argv[2]); m_new = m & ~ndi.binary_dilation(mb, iterations=2)
else:
    m_new = m
lab, n = ndi.label(m_new, structure=np.ones((3, 3)))
for i, sl in enumerate(ndi.find_objects(lab)):
    c = int((lab[sl] == i + 1).sum())
    if c >= 2:
        print(f"run n={c} x {sl[1].start}-{sl[1].stop} y {sl[0].start}-{sl[0].stop}")
