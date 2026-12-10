"""Every metal piece in the figure, as code geometry (final 1x coordinates of final_E2_MB.png, 1936x2903).
- Items inside the five judged crops: trial C's measured geometry (run_C.CFG), exactly as trial G / G3 used it.
- Items outside the five crops: the right wrist cuff (A2), re-measured for this master (see measure_rcuff.py and
  look/inv_rcuff_items.png): two dome studs and two side spikes. No other metal exists in the figure (inventory in
  NOTES.md: jeans show no rivets or button, the boots have no hardware, the belt holes and loops are leather).
G2_ITEMS: the whole figure, G2's settings (lock_G: interiors from the original through the bilateral clean,
          src 'cugan' = that source, smooth 0.5; frame and bar halo 1).
HEAD_ITEMS: lock_G3.head_items() (brow stud, nose stud not desaturated, both ear hoops, ear ball)."""
import sys
CL = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean'
for p in (CL + '/trial_G3/code', CL + '/trial_G/code', CL + '/trial_D/code', CL + '/trial_C/code'):
    if p not in sys.path: sys.path.insert(0, p)
import run_C
SRC_DEFAULT = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/detail/mouth/final_E2_MB.png'
METAL_SMOOTH = 0.5
# right wrist cuff, measured on final_E2_MB (measure_rcuff.py: half-level radius in 16 directions for the studs, 6x
# overlay for the spikes); the upper stud measured 8.42 (code 8.4/8.1, kept), the lower 7.8 (set); same kinds as A1
RCUFF = [dict(name='right cuff stud upper (A2)', kind='sphere', c=(1535.3, 1199.3), rx=8.4, ry=8.1, trust=1.5, halo=2),
         dict(name='right cuff stud lower (A2)', kind='sphere', c=(1493.2, 1228.6), rx=7.8, ry=7.8, trust=1.5, halo=2),   # measured r 7.8 (was 8.3/8.4)
         dict(name='right cuff side spike R (A2)', kind='tri', pts=[(1548.0, 1171.5), (1566.0, 1176.0), (1555.0, 1187.0)], halo=2),
         dict(name='right cuff side spike L (A2)', kind='tri', pts=[(1461.0, 1240.0), (1471.0, 1250.0), (1456.0, 1257.0)], halo=2)]


def all_items(rcuff=None):
    """Union of every crop's items (deduplicated by name) + the right cuff, with G2's lock settings."""
    seen, out = set(), []
    src = [dict(it) for k in run_C.CFG for it in run_C.CFG[k]['items']] + [dict(it) for it in (rcuff or RCUFF)]
    for it in src:
        if it['name'] in seen: continue
        seen.add(it['name'])
        if it['kind'] in ('frame', 'bar'): it['halo'] = 1
        it['src'] = 'cugan'; it['smooth'] = METAL_SMOOTH
        out.append(it)
    return out


def bbox(it, pad=0.0):
    """1x bounding box of an item's geometry (x0, y0, x1, y1)."""
    if it['kind'] in ('sphere', 'ring'):
        cx, cy = it['c']; r = max(it['rx'], it['ry']); return (cx - r - pad, cy - r - pad, cx + r + pad, cy + r + pad)
    if it['kind'] in ('tri', 'spline'):
        xs = [p[0] for p in it['pts']]; ys = [p[1] for p in it['pts']]
        return (min(xs) - pad, min(ys) - pad, max(xs) + pad, max(ys) + pad)
    if it['kind'] == 'cone':
        xs = [it['tip'][0], it['c'][0] - it['rx'], it['c'][0] + it['rx']]; ys = [it['tip'][1], it['c'][1] - it['ry'], it['c'][1] + it['ry']]
        return (min(xs) - pad, min(ys) - pad, max(xs) + pad, max(ys) + pad)
    if it['kind'] == 'frame':
        x0, y0, x1, y1 = it['outer']; return (x0 - pad, y0 - pad, x1 + pad, y1 + pad)
    if it['kind'] == 'bar':
        x0, y0, x1, y1 = it['rect']; return (x0 - pad, y0 - pad, x1 + pad, y1 + pad)
    raise ValueError(it['kind'])
