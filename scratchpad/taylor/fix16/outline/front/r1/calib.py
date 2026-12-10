"""Ideal-shape calibration for the gate's extremity / corner zones: perfectly smooth anti-aliased renders of toe rows,
fingers and corners, measured with the gate's own window metrics."""
import sys, json, numpy as np
TOOLS = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/tools"
sys.path.insert(0, TOOLS)
import gate
from common import background_model
from skimage.measure import points_in_poly

SS = 8
SKIN = np.array([222, 150, 120.0]); INK = np.array([14, 10, 10.0]); BG = 201.0

def render(poly, H, W, w):
    """poly: closed polygon (dense) of the shape; ink band of width w inside its boundary."""
    from scipy.spatial import cKDTree
    ys, xs = np.mgrid[0:H * SS, 0:W * SS]
    P = np.column_stack([(xs.ravel() + 0.5) / SS - 0.5, (ys.ravel() + 0.5) / SS - 0.5])
    inside = points_in_poly(P, poly)
    # dense boundary for distance
    seg = np.vstack([poly, poly[:1]])
    pts = []
    for a, b in zip(seg[:-1], seg[1:]):
        n = max(2, int(np.hypot(*(b - a)) * 8))
        t = np.linspace(0, 1, n, endpoint=False)[:, None]
        pts.append(a + (b - a) * t)
    d, _ = cKDTree(np.vstack(pts)).query(P)
    cls = np.where(~inside, 0, np.where(d < w, 1, 2))
    f = [(cls == c).reshape(H, SS, W, SS).mean((1, 3)) for c in range(3)]
    rng = np.random.default_rng(1)
    bg = BG + rng.normal(0, 0.8, (H, W))
    img = f[0][..., None] * bg[..., None] + f[1][..., None] * INK + f[2][..., None] * SKIN
    return img.astype(np.float32)

def measure(img):
    bgm, _, _ = background_model(img)
    H, W, _ = img.shape
    region = np.ones((H, W), bool)
    region[:4] = region[-4:] = False; region[:, :4] = region[:, -4:] = False
    ws = gate.region_windows(img, bgm, (0, 0, W, H), region)
    return {k: round(float(np.nanmax([x[k] for x in ws])), 4) for k in ("pos", "curv", "wj", "wjump")}, len(ws)

out = {}
def arc(cx, cy, r, a0, a1, n=200):
    a = np.linspace(a0, a1, n)
    return np.column_stack([cx + r * np.cos(a), cy + r * np.sin(a)])

# toe rows: 5 toes, tip radii and widths in the range of the bare front toes (big toe ~34 px wide, small ~18-22)
for wline in (2.5, 3.0, 3.5):
    for name, widths in (("toesL", [20, 22, 22, 24, 36]), ("toesS", [18, 20, 21, 22, 32])):
        xs = 40; y_base = 120
        pts = [[xs, 30]]
        x = xs
        for i, wd in enumerate(widths):
            r = wd / 2
            drop = 6 if i < 4 else 2  # little toes sit higher
            c = (x + r, y_base - (4 - i) * 1.5)
            pts += arc(c[0], c[1], r, np.pi, 0, 60)[::-1][::-1].tolist()
            x += wd
        pts += [[x, 30]]
        poly = np.array(pts)
        # arcs go from angle pi (left) to 0 (right) through pi/2 (bottom, +y)
        img = render(poly, 170, x + 40, wline)
        out[f"{name}_w{wline}"] = measure(img)
# fingers: capsules (width 12-18) at angles
for wline in (2.5, 3.0):
    for wd in (12, 14, 18):
        for ang in (60, 75, 90):
            r = wd / 2; Lf = 50
            th = np.deg2rad(ang)
            d = np.array([np.cos(th), np.sin(th)]); n = np.array([-d[1], d[0]])
            base = np.array([60.0, 20.0]); tipc = base + d * Lf
            a0 = np.arctan2(n[1], n[0])
            poly = np.vstack([base + n * r, tipc + n * r, arc(tipc[0], tipc[1], r, a0, a0 - np.pi, 80), tipc - n * r, base - n * r])
            # close it at the top with a wide rect so the top edge is outside the measured region
            poly = np.vstack([poly, [base[0] - 40, 0], [base[0] + 40, 0]])
            img = render(poly, 110, 140, wline)
            out[f"finger_w{wd}_a{ang}_l{wline}"] = measure(img)
# corners: wedge with interior angle A (a garment junction / notch)
for wline in (3.0, 4.0):
    for A in (90, 120, 150):
        th = np.deg2rad(A)
        apex = np.array([100.0, 100.0])
        p1 = apex + 90 * np.array([np.cos(np.pi / 2 + th / 2), np.sin(np.pi / 2 + th / 2)]) * -1
        p2 = apex + 90 * np.array([np.cos(np.pi / 2 - th / 2), np.sin(np.pi / 2 - th / 2)]) * -1
        poly = np.array([p1, apex, p2, [p2[0], 0], [p1[0], 0]])
        img = render(poly, 160, 200, wline)
        out[f"corner_A{A}_w{wline}"] = measure(img)
# straight / gentle reference
img = render(np.array([[20, 0], [20, 150], [180, 150], [180, 0]]), 170, 200, 3.0)
out["straight"] = measure(img)
for k, v in out.items():
    print(k, v)
json.dump(out, open("calib_zones.json", "w"), indent=1)
