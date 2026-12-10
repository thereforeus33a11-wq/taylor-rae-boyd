"""lostink.py KIND IMG: v14 ink (L<60) with no ink (L<90) within 2 px in the result -> erased line pieces."""
import sys, numpy as np
from scipy import ndimage as ndi
sys.path.insert(0, "../../tools")
from common import load_rgb
SCR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor"
k = sys.argv[1]
a = load_rgb(f"{SCR}/fix14/herleft/{k}_v14.png"); b = load_rgb(sys.argv[2])
La = a.astype(float) @ [0.2126, 0.7152, 0.0722]; Lb = b.astype(float) @ [0.2126, 0.7152, 0.0722]
lost = (La < 60) & ~ndi.binary_dilation(Lb < 90, iterations=2)
lost[:453] = False
lab, n = ndi.label(lost, structure=np.ones((3, 3)))
rows = []
for i, sl in enumerate(ndi.find_objects(lab)):
    c = int((lab[sl] == i + 1).sum())
    rows.append((c, sl[1].start, sl[0].start, sl[1].stop, sl[0].stop))
rows.sort(reverse=True)
for r in rows[:40]:
    print(f"n={r[0]} box ({r[1]},{r[2]})-({r[3]},{r[4]})")
print("total", int(lost.sum()), "components", n)
