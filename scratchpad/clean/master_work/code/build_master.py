"""Build the clean masters (method F) for all four finals.
Shared art built once from final_E2_MB; the E1 eyes and MA mouth are built once from final_E1_MA (with its own
Venice tile) over the face, then pasted only inside the eye box / mouth box where the finals differ.
Writes clean/master_2x/final_<V>_2x.png (3872x5806) and clean/master_1x/final_<V>_1x.png (1936x2903), no metadata."""
import sys, os, json, time, numpy as np, cv2
from scipy import ndimage as ndi
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean/master_work/code')
import run_F as F
from c_outline import full_masks
CL = F.CL; MW = F.MW
O2D, O1D = CL + '/master_2x', CL + '/master_1x'
os.makedirs(O2D, exist_ok=True); os.makedirs(O1D, exist_ok=True)
EYE = (881, 313, 1060, 362)     # x0,y0,x1,y1 exclusive: E1 vs E2 differ only inside 881..1059 x 313..361
MOUTH = (905, 417, 1000, 464)   # MA vs MB differ only inside 905..999 x 417..463
FACE = (840, 280, 1100, 500)    # region rebuilt for the variant

log = open(MW + '/build_log.txt', 'a')
def rd(v): return cv2.imread(F.FIN.format(v))[:, :, ::-1].astype(np.float32)
fin = rd('E2_MB'); bg, core = full_masks(fin)
t = time.time()
base_path = MW + '/base_E2_MB_2x.png'
if os.path.exists(base_path) and '--rebuild' not in sys.argv:
    base2 = cv2.imread(base_path)[:, :, ::-1].copy()
else:
    base2 = F.build_full(fin, bg, core, log=log, ckdir=MW + '/ck')
    cv2.imwrite(base_path, base2[:, :, ::-1])
print('base built', round(time.time() - t), 's', file=log, flush=True)

fv = rd('E1_MA')
t = time.time()
var2 = F.build_full(fv, bg, core, region=FACE, variant='E1_MA', log=log, ckdir=MW + '/ck')
print('variant face built', round(time.time() - t), 's', file=log, flush=True)

def paste_mask(fa, fb, box):
    x0, y0, x1, y1 = box
    d = np.abs(fa - fb).max(-1) > 2
    d = ndi.binary_closing(d, iterations=3)
    m = ndi.gaussian_filter(ndi.binary_dilation(d, iterations=6).astype(np.float32), 2.0)
    m = np.clip(m * 1.5, 0, 1)
    clip = np.zeros_like(m); clip[y0:y1, x0:x1] = 1
    return m * clip

mE = paste_mask(fin, fv, EYE); mM = paste_mask(fin, fv, MOUTH)
fx0, fy0, fx1, fy1 = FACE
info = {}
for V, masks in [('E2_MB', []), ('E1_MB', [mE]), ('E2_MA', [mM]), ('E1_MA', [mE, mM])]:
    out2 = base2.astype(np.float32).copy()
    orig1 = rd(V)
    for m in masks:
        m2 = cv2.resize(m, (m.shape[1] * 2, m.shape[0] * 2), interpolation=cv2.INTER_NEAREST)[2 * fy0:2 * fy1, 2 * fx0:2 * fx1, None]
        sub = out2[2 * fy0:2 * fy1, 2 * fx0:2 * fx1]
        out2[2 * fy0:2 * fy1, 2 * fx0:2 * fx1] = sub * (1 - m2) + var2.astype(np.float32) * m2
    o2 = np.round(np.clip(out2, 0, 255)).astype(np.uint8)
    o1 = np.round(np.clip(F.one_x(o2.astype(np.float32), orig1), 0, 255)).astype(np.uint8)
    cv2.imwrite(f'{O2D}/final_{V}_2x.png', o2[:, :, ::-1])
    cv2.imwrite(f'{O1D}/final_{V}_1x.png', o1[:, :, ::-1])
    info[V] = dict(size_2x=list(o2.shape[:2][::-1]), size_1x=list(o1.shape[:2][::-1]))
    print(V, info[V], file=log, flush=True)
json.dump(dict(params=F.P, venice_tiles=F.PLAN['tiles'], items=[i['name'] for i in F.ITEMS], eye_box=EYE, mouth_box=MOUTH,
               face_region=FACE, outputs=info), open(MW + '/build_info.json', 'w'), indent=1)
print('done', file=log, flush=True)
