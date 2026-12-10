"""Grid overlay crops with derived hem / tan-step lines, for designing the maps."""
import sys, pickle, numpy as np, cv2
FR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/freckles"
sys.path.insert(0, FR)
import freckles14 as F

def derived(R):
    vb, vc = R['vis_bare'], R['vis_clothed']
    occ = vb & ~vc
    occ = cv2.morphologyEx(occ.astype(np.uint8), cv2.MORPH_OPEN, F.disk(1)).astype(bool)
    hem = vc & (F.edt(occ) <= 1.5)
    t = F.tan_map(R['clean_bare'], None) > 0.5
    sk = cv2.erode(F.fill_small_holes(F.skin_mask(R['clean_bare']), 60, R['clean_bare']).astype(np.uint8), F.disk(3)).astype(bool)
    edge = (t ^ cv2.erode(t.astype(np.uint8), F.disk(1)).astype(bool)) & sk
    return hem, edge, occ

def overlay(img, box, hem, edge, step=20, k=3, extra=None):
    x0, y0, x1, y1 = box
    a = img[y0:y1, x0:x1].copy()
    a[hem[y0:y1, x0:x1]] = (0, 200, 255)
    a[edge[y0:y1, x0:x1]] = (255, 230, 0)
    if extra is not None:
        for m, col in extra:
            a[m[y0:y1, x0:x1]] = col
    a = cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_NEAREST)
    for x in range((x0 // step + 1) * step, x1, step):
        c = (255, 255, 255) if x % 100 else (255, 0, 0)
        cv2.line(a, ((x - x0) * k, 0), ((x - x0) * k, a.shape[0]), c, 1)
        if x % 100 == 0 or x % 50 == 0:
            cv2.putText(a, str(x), ((x - x0) * k + 2, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 0), 1)
    for y in range((y0 // step + 1) * step, y1, step):
        c = (255, 255, 255) if y % 100 else (255, 0, 0)
        cv2.line(a, (0, (y - y0) * k), (a.shape[1], (y - y0) * k), c, 1)
        if y % 50 == 0:
            cv2.putText(a, str(y), (2, (y - y0) * k - 2), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 0), 1)
    return a

if __name__ == "__main__":
    view, x0, y0, x1, y1, k, which, out = sys.argv[1:9]
    R = pickle.load(open(FR + f"/check_look/run/{view}.pkl", "rb"))
    hem, edge, occ = derived(R)
    img = R['clean_bare'] if which == 'bare' else R['clean_clothed']
    F.save_rgb(overlay(img, tuple(int(v) for v in (x0, y0, x1, y1)), hem, edge, k=int(k)), out)
