"""Marching-cubes mesh of the proxy (binary PLY, Y up) + proportion check in real units. NOT CANON."""
from hull import *
from skimage import measure
import struct
z = np.load(OUT + 'proxy_4px.npz')
shape = tuple(z['shape']); V = np.unpackbits(z['V'], axis=2)[:, :, :shape[2]].astype(np.float32)
V = ndimage.gaussian_filter(V, 1.0)
verts, faces, _, _ = measure.marching_cubes(V, 0.5, step_size=1)
iy, ix, iz = verts[:, 0], verts[:, 1], verts[:, 2]
Y = Y0 + 4 * iy; X = XMIN + 4 * ix; Z = ZMIN + 4 * iz
xyz = np.stack([X, 2453 - Y, Z], 1).astype(np.float32)   # x = his left, y = up from the sole row, z = his front
with open(OUT + 'proxy_mesh.ply', 'wb') as f:
    f.write(('ply\nformat binary_little_endian 1.0\ncomment NOT CANON - Taylor 3D proxy (route B study). units: px of the 1664x2496 turnaround frames; '
             'y up from sole row 2453; x = his left; z = his front; ~13.6 px per cm (5ft2 barefoot = 7.2 heads x 297 px)\n'
             f'element vertex {len(xyz)}\nproperty float x\nproperty float y\nproperty float z\n'
             f'element face {len(faces)}\nproperty list uchar int vertex_indices\nend_header\n').encode())
    f.write(xyz.tobytes())
    fa = np.hstack([np.full((len(faces), 1), 3, np.int32), faces.astype(np.int32)])
    for row in fa: f.write(struct.pack('<B3i', 3, *row[1:]))
print('mesh', len(xyz), 'verts', len(faces), 'faces')

PX_PER_CM = 2138 / 157.48   # barefoot height (7.2 heads x 297 px) = 5'2"
def ring(y):
    sol, _, _ = row_solids(y)
    s = [t for t in sol if t['kind'] == 'central'] or [max(sol, key=lambda t: t['a'])]
    s = max(s, key=lambda t: t['a'])
    a, b = s['a'], s['b']
    h = ((a - b) / (a + b)) ** 2
    per = np.pi * (a + b) * (1 + 3 * h / (10 + np.sqrt(4 - 3 * h)))
    return dict(row=y, width_px=round(2 * a), depth_px=round(2 * b), width_cm=round(2 * a / PX_PER_CM, 1),
                depth_cm=round(2 * b / PX_PER_CM, 1), circumference_cm_ellipse=round(per / PX_PER_CM, 1))
meas = {'px_per_cm': round(PX_PER_CM, 2), 'neck_choker_529': ring(529), 'chest_744': ring(744), 'waist_905': ring(905),
        'hips_1274': ring(1274)}
# thigh: one leg below the crotch
sol, _, _ = row_solids(1450)
legs = [t for t in sol if t['kind'] == 'leg']
if legs:
    t = legs[0]; a, b = t['a'], t['b']; h = ((a - b) / (a + b)) ** 2
    meas['thigh_1450'] = dict(width_px=round(2 * a), depth_px=round(2 * b), circumference_cm_ellipse=round(np.pi * (a + b) * (1 + 3 * h / (10 + np.sqrt(4 - 3 * h))) / PX_PER_CM, 1))
save_json(meas, WORK + 'proportions_check.json'); print(json.dumps(meas, indent=1))
