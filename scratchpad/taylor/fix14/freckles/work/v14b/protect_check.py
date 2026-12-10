import sys, numpy as np, cv2, json
FR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/freckles"
sys.path.insert(0, FR)
import freckles14 as F
FIX13 = FR + "/../../fix13"
PROT = json.loads(sys.argv[1])
for v, box in (("back", (540, 410, 1130, 760)), ("front", (590, 410, 1130, 740)), ("herleft", (800, 410, 980, 740)), ("herright", (684, 410, 864, 740))):
    b = F.load_rgb(f"{FIX13}/{v}/bare_v13.png").astype(np.float32)
    m = np.zeros(b.shape[:2], bool)
    for p in PROT.get(v, []):
        m |= F.poly_mask(b.shape, p)
    o = b.copy()
    o[m] = o[m] * 0.5 + np.array([0, 255, 0]) * 0.5
    x0, y0, x1, y1 = box
    k = 2 if v in ("back", "front") else 3
    F.save_rgb(cv2.resize(o[y0:y1, x0:x1], None, fx=k, fy=k, interpolation=cv2.INTER_NEAREST), f"prot_{v}.png")
