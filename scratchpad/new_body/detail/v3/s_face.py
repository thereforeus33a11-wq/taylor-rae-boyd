"""Stage 1: face freckles, natural. Remove A's stamped dots (rebuild T5 + A's flush there), paint clustered, irregular ones."""
import numpy as np, cv2
from PIL import Image
from common import *
rng = np.random.default_rng(31012)
# (orig x, orig y) -> (new x, new y, size, opacity, terracotta mix)
BRIDGE_KEEP = [(935.3, 380.0, 935.3, 380.0, 2.4, 0.36, 0.45), (945.3, 377.0, 945.3, 378.4, 2.3, 0.32, 0.30),
               (943.7, 387.3, 943.7, 387.3, 2.2, 0.34, 0.55), (941.7, 380.2, 941.2, 381.0, 1.6, 0.30, 0.40)]

def face_stage(OUT):
    # A's face = T5 + flush (+ freckles). Reconstruct flush-only where A's freckles were.
    fl = np.array(Image.open(os.path.join(DET, 'A2', 'work', 'flush.png'))).astype(np.float32) / 255 / 4
    FL = hexc('#f08a80')
    Rf = T + fl[..., None] * (FL - T)
    oldf = np.load(os.path.join(DET, 'A2', 'work', 'face_frk_mask.npy'))
    oldf = cv2.dilate(oldf.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
    oldf &= box(830, 330, 1100, 440)
    OUT = OUT.copy(); OUT[oldf] = Rf[oldf]

    # ---- density: band under the lower lids, peaks on the nose bridge and inner upper cheeks ----
    def lid(x): return np.interp(x, [866, 900, 930, 960, 1000, 1060], [366, 366, 366, 360, 356, 352])
    def dens(x, y):
        l = lid(x)
        if y < l + 7 or y > 412 or x < 862 or x > 1062: return 0.0
        yc = l + 19 + 0.0006 * (x - 950) ** 2
        py = np.exp(-((y - yc) / 9.0) ** 2)
        px = 0.25 * np.exp(-((x - 950) / 62.0) ** 2)
        px += 0.75 * np.exp(-((x - 936) / 13.0) ** 2) * np.exp(-((y - 374) / 9) ** 2) / max(py, 1e-3) * py  # bridge
        px += 0.70 * np.exp(-((x - 907) / 17.0) ** 2)     # image-left inner cheek
        px += 0.85 * np.exp(-((x - 984) / 19.0) ** 2)     # image-right inner cheek
        px += 0.30 * np.exp(-((x - 1022) / 18.0) ** 2)    # outer right cheek, thinner
        return float(np.clip(px * py, 0, 1))
    # clustered process: parents from density, children around them (no grid, no even spacing)
    pts = []
    def ok(x, y, d):
        return all((x - q[0]) ** 2 + (y - q[1]) ** 2 >= ((d + q[2]) / 2 * 1.15 + 0.6) ** 2 for q in pts)
    def size(p):
        d = rng.lognormal(np.log(2.75), 0.36)
        if rng.uniform() < 0.08: d = rng.uniform(3.8, 5.4)          # a few larger ones
        return float(np.clip(d * (0.78 + 0.3 * p), 1.5, 6.0))
    parents = [(938, 372, 0.9), (941, 381, 0.8)]   # nose bridge (lit plane between the nose line and the strand)
    while len(parents) < 14:
        x, y = rng.uniform(862, 1062), rng.uniform(360, 412)
        p = dens(x, y)
        if rng.uniform() < p ** 1.3: parents.append((x, y, p))
    for (px_, py_, p) in parents:
        nkid = int(rng.integers(2, 6))
        for _ in range(nkid * 4):
            if nkid <= 0: break
            x = px_ + rng.normal(0, 5.5); y = py_ + rng.normal(0, 3.5)
            q = dens(x, y)
            if q < 0.05: continue
            d = size(q)
            if ok(x, y, d): pts.append((x, y, d, q)); nkid -= 1
    tries = 0
    while len(pts) < 58 and tries < 8000:      # sparse singles fill the band and thin out toward the edges
        tries += 1
        x, y = rng.uniform(862, 1062), rng.uniform(360, 412)
        q = dens(x, y)
        if rng.uniform() > q * 0.8: continue
        d = size(q)
        if ok(x, y, d): pts.append((x, y, d, q))
    # palette: terracotta (SPEC) to warm brown, picked per dot
    terr = [hexc('#f0a08c'), hexc('#de877d'), hexc('#cf8068'), hexc('#bd6763')]
    brown = [hexc('#c88f74'), hexc('#b47a62'), hexc('#a26a55'), hexc('#8f5d4b')]
    SS = 4; x0, y0, x1, y1 = 840, 340, 1080, 430
    w, h = (x1 - x0) * SS, (y1 - y0) * SS
    acc_a = np.zeros((h, w), np.float32); acc_c = np.zeros((h, w, 3), np.float32)
    info = []
    for (x, y, d, q) in pts:
        t = rng.uniform(0.25, 1.0)
        k = int(np.clip(rng.normal(1.3 + 1.2 * q, 0.8), 0, 3))
        col = (1 - t) * terr[k] + t * brown[k]
        col = np.clip(col + rng.normal(0, 4, 3), 0, 255)
        al = float(np.clip(rng.uniform(0.32, 0.7) * (0.7 + 0.45 * q), 0.2, 0.74))
        if d > 4.0: al *= 0.68; k = min(k, 1); col = (1 - t) * terr[k] + t * brown[k]
        shadow = x < 928
        if shadow: al *= 0.72; col = np.clip(col * 1.06 + 6, 0, 255)   # lighter on the shadowed cheek
        soft = float(rng.uniform(0.25, 0.9)) * (1.0 if d > 2.2 else 0.7)
        ecc = float(rng.uniform(1.0, 1.45)); ang = float(rng.uniform(0, 180))
        m = np.zeros((h, w), np.uint8)
        c = (int(round((x - x0) * SS)), int(round((y - y0) * SS)))
        ax = (max(1, int(round(d * SS / 2 * ecc))), max(1, int(round(d * SS / 2 / ecc))))
        cv2.ellipse(m, c, ax, ang, 0, 360, 255, -1, cv2.LINE_AA)
        if d > 3.4 and rng.uniform() < 0.45:          # irregular outline: a small offset lobe or a bite
            a_ = rng.uniform(0, 2 * np.pi); r_ = d * 0.33
            c2 = (int(round(c[0] + np.cos(a_) * r_ * SS)), int(round(c[1] + np.sin(a_) * r_ * SS)))
            if rng.uniform() < 0.6:
                cv2.circle(m, c2, max(1, int(d * SS * 0.27)), 255, -1, cv2.LINE_AA)
            else:
                cv2.circle(m, c2, max(1, int(d * SS * 0.22)), 0, -1, cv2.LINE_AA)
        # fix1: thin the nose-bridge cluster (on T5's near-white highlight) to 4 light terracotta dots, all
        # below y 376 so none is cut by the eye box; rng draws above are unchanged so every other dot stays put
        if 925 <= x <= 951 and 366 <= y <= 393:
            kp = [k_ for k_ in BRIDGE_KEEP if abs(k_[0] - x) < 0.06 and abs(k_[1] - y) < 0.06]
            if not kp: continue
            _, _, nx, ny, nd, nal, nt = kp[0]
            x, y, d, al, soft = nx, ny, nd, nal, 0.55
            col = (1 - nt) * hexc('#de877d') + nt * hexc('#cf8068')
            m = np.zeros((h, w), np.uint8)
            c = (int(round((x - x0) * SS)), int(round((y - y0) * SS)))
            cv2.ellipse(m, c, (max(1, int(round(d * SS / 2 * ecc))), max(1, int(round(d * SS / 2 / ecc)))), ang, 0, 360, 255, -1, cv2.LINE_AA)
        mf = gblur(m / 255.0, SS * soft)
        mf = mf / max(mf.max(), 1e-3) * al
        acc_c = acc_c * (1 - mf[..., None]) + col * mf[..., None]
        acc_a = acc_a + mf * (1 - acc_a)
        info.append((round(x, 1), round(y, 1), round(d, 2), round(al, 2), int(shadow)))
    a = cv2.resize(acc_a, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)
    num = cv2.resize(acc_c, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)
    colm = num / np.maximum(a[..., None], 1e-5)
    fa = np.zeros((H, W), np.float32); fc = np.zeros((H, W, 3), np.float32)
    fa[y0:y1, x0:x1] = a; fc[y0:y1, x0:x1] = colm
    face_ok = skin_now(OUT) * (~(EYES | NOSE_STUD | BROW_STUD)) * box(830, 230, 1100, 470)
    fa = fa * gblur(face_ok, 0.6) * face_ok
    fa[EYES | NOSE_STUD | BROW_STUD] = 0
    fa *= NOSE_SOFT
    BASEF = hexc('#f9e1d5')
    # mostly multiply (takes the skin's own light/shadow), some normal so the hue reads
    OUT = OUT * (1 - fa[..., None]) + (0.7 * (OUT * fc / BASEF) + 0.3 * fc) * fa[..., None]
    return OUT, fa, info
