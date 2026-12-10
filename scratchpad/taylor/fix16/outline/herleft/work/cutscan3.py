"""cutscan3.py KIND: silhouette boundary pixels where v14 had dark ink within r px but v16 has none (faded / cut line)."""
import sys, numpy as np
from scipy import ndimage as ndi
sys.path.insert(0, "../../tools")
from common import load_rgb, background_model
SCR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor"
k = sys.argv[1]; r = int(sys.argv[2]) if len(sys.argv) > 2 else 2
a = load_rgb(f"{SCR}/fix14/herleft/{k}_v14.png"); b = load_rgb(f"{SCR}/fix16/outline/herleft/{k}_v16outline.png")
La = a.astype(float) @ [0.2126, 0.7152, 0.0722]; Lb = b.astype(float) @ [0.2126, 0.7152, 0.0722]
fp = np.zeros((2 * r + 1, 2 * r + 1), bool); yy, xx = np.mgrid[-r:r + 1, -r:r + 1]; fp[(xx ** 2 + yy ** 2) <= r * r] = True
ma = ndi.minimum_filter(La, footprint=fp); mb = ndi.minimum_filter(Lb, footprint=fp)
out = []
for img, L in ((b, Lb),):
    _, bg, _ = background_model(img)
    bd = ~bg & ndi.binary_dilation(bg)
bad = bd & (mb > 75) & (ma < 45)
bad[:453] = False
lab, n = ndi.label(bad, structure=np.ones((3, 3)))
for i, sl in enumerate(ndi.find_objects(lab)):
    print(f"x {sl[1].start}-{sl[1].stop} y {sl[0].start}-{sl[0].stop} n={(lab[sl]==i+1).sum()} v16min={mb[sl][lab[sl]==i+1].min():.0f}")
print("total", int(bad.sum()))
