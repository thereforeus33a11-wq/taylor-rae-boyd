"""Part / theta / density overlays for checking the view jsons (work script)."""
import sys, os, json, pickle, numpy as np, cv2
FR = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles'
sys.path.insert(0, FR)
import freckles15 as F
W15 = FR + '/work15/'
v = sys.argv[1]
what = sys.argv[2] if len(sys.argv) > 2 else 'parts'
view = json.load(open(FR + '/maps/%s.json' % v))
c = F.load_rgb(W15 + 'in/%s_clothed.png' % v)[..., :3]
b = F.load_rgb(W15 + 'in/%s_bare.png' % v)[..., :3]
cache = W15 + 't/masks_%s.pkl' % v
if os.path.exists(cache) and os.path.getmtime(cache) > max(os.path.getmtime(FR + '/maps/%s.json' % v), os.path.getmtime(FR + '/freckles15.py')) and 'nocache' not in sys.argv:
    m = pickle.load(open(cache, 'rb'))
else:
    m = F.view_masks15(c, b, view)
    pickle.dump(m, open(cache, 'wb'))
dd = F.density15(view, m)
parts = dd['parts']
H, W = b.shape[:2]
pal = np.array([(0, 0, 0), (230, 160, 40), (60, 200, 60), (60, 120, 240), (220, 60, 200), (240, 60, 60), (60, 220, 220)], np.uint8)
o = (b * 0.5).astype(np.uint8)
lab = parts['label']
th = parts['theta']
shade = 0.55 + 0.45 * np.cos(np.radians(th))  # bright = anterior
col = pal[np.clip(lab, 0, 6)].astype(np.float32)
col = col * (0.5 + 0.5 * ((np.cos(np.radians(th)) + 1) / 2))[..., None]
o = np.where((lab > 0)[..., None], (0.55 * col + 0.45 * b).astype(np.uint8), o)
o[m['ink']] = 0
# seg boundaries
seg = parts['seg']
edge = (cv2.dilate(seg.astype(np.uint8) + 1, np.ones((3, 3), np.uint8)) != (seg.astype(np.uint8) + 1)) & (lab > 0)
o[edge] = (255, 255, 255)
for cut in view.get('cuts', []):
    cv2.polylines(o, [np.array(cut, np.int32)], False, (255, 0, 0), 2)
# density heat
D = dd['dens']
hm = cv2.applyColorMap(np.clip(D / 100 * 255, 0, 255).astype(np.uint8), cv2.COLORMAP_JET)[..., ::-1]
o2 = np.where((D > 0.05)[..., None], (0.75 * hm + 0.25 * b).astype(np.uint8), (b * 0.35).astype(np.uint8))
o2[dd['fold']] = (255, 255, 255)
y0, y1, x0, x1 = 380, H - 40, 360, W - 360
s = 0.42
A = cv2.resize(o[y0:y1, x0:x1], None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
B = cv2.resize(o2[y0:y1, x0:x1], None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
F.save_rgb(np.concatenate([A, B], 1), W15 + 't/viz_%s.png' % v)
np.save(W15 + 't/dens_%s.npy' % v, D.astype(np.float32))
print(v, 'dens max %.1f' % D.max(), 'patch max %.1f' % dd['patch'].max(), 'fold px', int(dd['fold'].sum()), dd['patch_info'])
