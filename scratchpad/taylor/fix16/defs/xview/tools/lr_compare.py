"""Compare her-left and her-right definition work. herright is mirrored (u = 1663 - x) onto herleft.
For every line item of either view, sample normal profiles in both delta maps (v14 luma - v16defs luma)
and report the peak depth and its offset from the stroke path."""
import json, sys
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
T = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
W = 1664
def luma(p):
    a = np.asarray(Image.open(p).convert('RGB')).astype(float)
    return a @ [0.299, 0.587, 0.114]
def catmull(pts, n=12):
    P = np.array(pts, float)
    if len(P) < 3: return np.linspace(P[0], P[-1], 20)
    P = np.vstack([P[0], P, P[-1]]); out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i-1:i+3]
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(0.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t**3))
    out.append(P[-2]); return np.array(out)
def profile(delta, path, half=7):
    res = []
    for i in range(2, len(path)-2):
        p = path[i]; t = path[i+1] - path[i-1]; t /= (np.linalg.norm(t) + 1e-9)
        nrm = np.array([-t[1], t[0]])
        offs = np.arange(-half, half+0.01, 0.25)
        xs = p[0] + offs*nrm[0]; ys = p[1] + offs*nrm[1]
        v = map_coordinates(delta, [ys, xs], order=1)
        j = np.argmax(v); res.append((v[j], offs[j]))
    r = np.array(res); return r
out = {}
for kind in ['bare', 'clothed']:
    dl = luma(f'{T}/fix14/herleft/{kind}_v14.png') - luma(f'{T}/fix16/defs/herleft/{kind}_v16defs.png')
    dr = luma(f'{T}/fix14/herright/{kind}_v14.png') - luma(f'{T}/fix16/defs/herright/{kind}_v16defs.png')
    drm = dr[:, ::-1]  # mirrored herright in herleft coordinates (x' = 1663 - x)
    rows = []
    for view, other in [('herleft', None), ('herright', None)]:
        d = json.load(open(f'{T}/fix16/defs/{view}/{kind}_strokes.json'))
        items = d['items'] if isinstance(d, dict) else d
        for it in items:
            if it.get('type') != 'line' or not it.get('points'): continue
            pts = it['points']
            if view == 'herright': pts = [[W-1-x, y] for x, y in pts]
            path = catmull(pts) if it.get('curve', 'spline') != 'polyline' else np.array(pts, float)
            if len(path) < 6:
                path = np.array([path[0] + (path[-1]-path[0])*t for t in np.linspace(0, 1, 30)])
            a = profile(dl, path); b = profile(drm, path)
            rows.append(dict(src=view, name=it['name'], y=[round(min(p[1] for p in pts),1), round(max(p[1] for p in pts),1)],
                             op=it.get('opacity', 1.0), color=it.get('color'),
                             herleft_depth_med=round(float(np.median(a[:,0])),1), herleft_depth_max=round(float(a[:,0].max()),1),
                             herleft_offset_med=round(float(np.median(a[:,1])),2),
                             herright_depth_med=round(float(np.median(b[:,0])),1), herright_depth_max=round(float(b[:,0].max()),1),
                             herright_offset_med=round(float(np.median(b[:,1])),2)))
    out[kind] = rows
    print('==', kind)
    print('%-9s %-26s %-14s | %-22s | %-22s' % ('src', 'item', 'y', 'herleft depth med/max off', 'herright(m) depth med/max off'))
    for r in rows:
        print('%-9s %-26s %-14s | %5.1f %5.1f %6.2f        | %5.1f %5.1f %6.2f' % (r['src'], r['name'], r['y'], r['herleft_depth_med'], r['herleft_depth_max'], r['herleft_offset_med'], r['herright_depth_med'], r['herright_depth_max'], r['herright_offset_med']))
json.dump(out, open(f'{T}/fix16/defs/xview/lr_compare.json', 'w'), indent=1)
