import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
F=S+'/fix14/front'
C = load(S+'/fix13/front/clothed_v13.png')
# her right leg (image-left): outer contour = first dark run in 590-640, body to +x
cl = [(2118, None), (2170, 616.6), (2195, 616.4), (2218, 613.6), (2240, 609.4), (2260, 606.6), (2278, 607.6), (2296, 608.2), (2310, 607.6)]
def fill_ends(ctrl, m, ys0, ys1):
    out = []
    for y, x in ctrl:
        if x is None:
            ks = [k for k in m if abs(k - y) <= 3]; x = np.mean([m[k][0] for k in ks])
        out.append((y, x))
    return out
y0, y1 = 2118, 2316
m = measure_line(C, y0, y1, 590, 640, 'first'); cl = fill_ends(cl, m, y0, y1)
C, cur, tgt, w = reline(C, y0, y1, 590, 640, 'first', cl, +1)
print('L outer', np.round(cur[::8], 1), np.round(tgt[::8], 1))
# her right leg inner contour (image-right side of that leg): last dark run in 675-720, body to -x
ci = [(2118, None), (2170, 691.4), (2192, 692.6), (2210, 695.6), (2228, 699.4), (2246, 698.8), (2263, 696.8), (2278, 697.0), (2292, 699.0), (2304, 701.3), (2312, None)]
m = measure_line(C, y0, y1, 675, 720, 'last'); ci = fill_ends(ci, m, y0, y1)
C, cur, tgt, w = reline(C, y0, y1, 675, 720, 'last', ci, -1)
print('L inner', np.round(cur[::8], 1), np.round(tgt[::8], 1))
# her left leg (image-right): inner contour = first dark run 890-935, body +x
ri = [(2118, None), (2165, 916.9), (2186, 915.0), (2204, 912.4), (2218, 909.8), (2230, 908.8), (2245, 909.9), (2259, 911.0), (2272, 910.0), (2286, 907.2), (2298, 904.5), (2312, None)]
m = measure_line(C, y0, y1, 890, 935, 'first'); ri = fill_ends(ri, m, y0, y1)
C, cur, tgt, w = reline(C, y0, y1, 890, 935, 'first', ri, +1)
print('R inner', np.round(cur[::8], 1), np.round(tgt[::8], 1))
ro = [(2118, None), (2175, 991.6), (2200, 993.2), (2222, 995.6), (2242, 999.0), (2258, 1001.4), (2274, 1000.6), (2290, 1000.6), (2304, 1001.6), (2314, None)]
m = measure_line(C, y0, y1, 975, 1015, 'last'); ro = fill_ends(ro, m, y0, y1)
C, cur, tgt, w = reline(C, y0, y1, 975, 1015, 'last', ro, -1)
print('R outer', np.round(cur[::8], 1), np.round(tgt[::8], 1))
save(C, F+'/work/c_s1.png')
# rim bands: her right leg outer (image-left leg), her left leg inner (image-right leg)
C = rim_render(C, 2096, 2316, 590, 640, 'first', +1, (7.0, 8.0))
C = rim_render(C, 2096, 2312, 890, 935, 'first', +1, np.interp(np.arange(2096, 2312), [2096, 2160, 2230, 2312], [3.8, 3.8, 3.2, 2.6]))
# specks: ghost diagonal (her right ankle), pale speck (her left ankle)
skin = (C[..., 0] > 170) & (C[..., 0] - C[..., 2] > 50)
g = L(C)
m = np.zeros(g.shape, bool)
for (x0, y0_, x1, y1_) in [(630, 2240, 648, 2270), (978, 2262, 996, 2282)]:
    sub = g[y0_:y1_, x0:x1]
    med = cv2.medianBlur(np.clip(sub, 0, 255).astype(np.uint8), 7).astype(np.float32)
    m[y0_:y1_, x0:x1] = np.abs(sub - med) > 2.5
C = erase(C, m, grow=1, valid=skin & ~dil(m, 1), feather=0.8)
save(C, F+'/work/c_s1.png')
