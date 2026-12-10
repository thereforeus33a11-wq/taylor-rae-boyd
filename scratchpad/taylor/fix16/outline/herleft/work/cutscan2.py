"""cutscan2.py IMG: along every silhouette edge chain (rows > 452), the darkest luma across the line (0..5 px inward
from the edge); samples whose darkest value is > THR read as a cut / faded line."""
import sys, numpy as np
sys.path.insert(0, "../../tools")
from common import load_rgb, background_model
from silhouette import edge_chains
from metrics import chain_metrics, bilinear, LUMA
img = load_rgb(sys.argv[1]); THR = float(sys.argv[2]) if len(sys.argv) > 2 else 70
bgm, _, _ = background_model(img)
H, W = img.shape[:2]
seen = []
for y0 in range(440, H, 300):
    box = (0, y0, W, min(H, y0 + 340))
    for c in edge_chains(img, {"bg_model": bgm}, roi=box):
        m = chain_metrics(img, bgm, c["pts"], c["out"], c["closed"])
        if m is None: continue
        P, nin = m["P"], m["nin"]
        ts = np.linspace(-0.5, 5.0, 23)
        X = P[:, 0:1] + nin[:, 0:1] * ts[None]; Y = P[:, 1:2] + nin[:, 1:2] * ts[None]
        v = bilinear(img, X.ravel(), Y.ravel()).reshape(X.shape + (3,)) @ LUMA
        lmin = v.min(1)
        bad = (lmin > THR) & (P[:, 1] > 452)
        i = 0
        while i < len(P):
            if bad[i]:
                j = i
                while j + 1 < len(P) and bad[j + 1]: j += 1
                if j - i + 1 >= 2:
                    key = (round(P[i, 0]), round(P[i, 1]))
                    if key not in seen:
                        seen.append(key)
                        print(f"cut? n={j-i+1} from ({P[i,0]:.0f},{P[i,1]:.0f}) to ({P[j,0]:.0f},{P[j,1]:.0f}) lmin max {lmin[i:j+1].max():.0f}")
                i = j + 1
            else:
                i += 1
