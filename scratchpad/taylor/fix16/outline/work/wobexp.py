import sys, numpy as np
sys.path.insert(0, sys.argv[1])
from scipy.signal import savgol_filter
from common import load_rgb, background_model, gsmooth1d, OG
from silhouette import edge_chains
from metrics import sky_background
from measure_style import OG_CLEAN_BOXES, in_boxes
from common import resample_polyline
def devs(P, closed):
    out = {}
    G3 = gsmooth1d(P, 3.0, closed); G12 = gsmooth1d(P, 12.0, closed)
    out['g12'] = np.hypot(*(G3 - G12).T)
    for wl in (31, 41):
        if len(P) > wl:
            out[f'sg{wl}'] = np.hypot(*(G3 - savgol_filter(P, wl, 3, axis=0, mode='wrap' if closed else 'interp')).T)
    if not closed:
        for k in out:
            out[k][:16] = 0; out[k][-16:] = 0
    return out
def run(img, A, roi, boxes=None):
    res = []
    for c in edge_chains(img, A, roi=roi):
        P, _ = resample_polyline(c['pts'], 1.0, closed=c['closed'])
        if len(P) < 45: continue
        D = devs(P, c['closed'])
        for a in range(0, len(P) - 40 + 1, 20):
            cx, cy = P[a:a+40].mean(0)
            if boxes is None or in_boxes(cx, cy, boxes):
                res.append((cx, cy, {k: float(v[a:a+40].max()) for k, v in D.items()}))
    return res
og = load_rgb(OG['af7a']); bgm, _ = sky_background(og)
R = run(og, dict(bg_model=bgm, bg_tol=22.0, bg_chroma=255.0), None, OG_CLEAN_BOXES)
for k in R[0][2]:
    v = np.array([d[k] for *_, d in R]); print('OG', k, 'p50 %.2f p90 %.2f p97 %.2f max %.2f' % (np.median(v), np.percentile(v, 90), np.percentile(v, 97), v.max()))
for name, path, roi in (('heel_res', sys.argv[2], (880, 2285, 1065, 2425)), ('heel_v14', sys.argv[3], (880, 2285, 1065, 2425)),
                        ('ankle_res', sys.argv[4], (582, 2060, 640, 2366)), ('ankle_v14', sys.argv[5], (582, 2060, 640, 2366))):
    img = load_rgb(path); b, _, _ = background_model(img)
    R = run(img, dict(bg_model=b), roi)
    print(name, {k: (round(float(np.median([d[k] for *_, d in R])), 2), round(float(max(d[k] for *_, d in R)), 2)) for k in R[0][2]})
