import sys, pickle, numpy as np, cv2
FR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/freckles"
sys.path.insert(0, FR)
import freckles14 as F
sys.path.insert(0, FR + "/work/v14b")
W14 = FR + "/work/v14b"
def dens_ov(img, d, vmax=50):
    col = cv2.applyColorMap(np.clip(d / vmax * 255, 0, 255).astype(np.uint8), cv2.COLORMAP_JET)[..., ::-1]
    ov = np.where((d > 0.2)[..., None], img * 0.45 + col * 0.55, img).astype(np.float32)
    for lev in range(5, 80, 5):
        cnts, _ = cv2.findContours((d >= lev).astype(np.uint8), cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
        cv2.drawContours(ov, cnts, -1, (255, 255, 255) if lev % 10 == 0 else (40, 40, 40), 1)
    return np.clip(ov, 0, 255).astype(np.uint8)
if __name__ == "__main__":
    v, tag, x0, y0, x1, y1, k = sys.argv[1:8]
    x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1); k = float(k)
    R = pickle.load(open(f"{W14}/run_{v}_{tag}.pkl", "rb"))
    tot = sum(R["dens"].values())
    tiles = [R["clothed"][y0:y1, x0:x1], R["bare"][y0:y1, x0:x1], dens_ov(R["bare"][y0:y1, x0:x1].astype(np.float32), tot[y0:y1, x0:x1], 50 if tot.max() > 20 else 15)]
    if len(sys.argv) > 8 and sys.argv[8] == "nodens": tiles = tiles[:2]
    interp = cv2.INTER_AREA if k < 1 else cv2.INTER_NEAREST
    row = []
    for t in tiles:
        row += [cv2.resize(t, None, fx=k, fy=k, interpolation=interp), np.full((int(round((y1 - y0) * k)), 6, 3), 255, np.uint8)]
    F.save_rgb(np.concatenate(row[:-1], 1), f"{W14}/vc_{v}_{tag}_{x0}_{y0}_{k}.png")
    print(f"{W14}/vc_{v}_{tag}_{x0}_{y0}_{k}.png")
