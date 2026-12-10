"""A7.4 restated: per-row outline core (min luma in the 9 px from the front edge) of his-left after vs his-right
mirrored. Rows 1180-1292 carry the outline transplanted from S (his-right mirrored, x-5): bar = equal to his-right
mirrored +-1 luma. Rows 1293-1302 are his-left's own line: bar = min luma <= 14.
usage: proof_bulge_outline_restated.py HISLEFT_AFTER HISRIGHT OUT_JSON"""
import sys, json
import numpy as np
from PIL import Image
def L(p, m=False):
    a = np.asarray(Image.open(p).convert('RGB')).astype(float)
    if m: a = a[:, ::-1]
    return 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]
A = L(sys.argv[1]); R = L(sys.argv[2], True)
def core(I, y):
    row = I[y, 620:760]; x = 620 + int(np.argmax(row < 150))
    return float(I[y, x - 1:x + 8].min()), x
rows = []
for y in range(1180, 1303):
    a, xa = core(A, y); r, xr = core(R, y)
    rows.append({'y': y, 'after_min': round(a, 1), 'hisright_m_min': round(r, 1), 'front_x_after': xa, 'front_x_hisright_m': xr})
s = [r for r in rows if r['y'] <= 1292]; o = [r for r in rows if r['y'] >= 1293]
dmax = max(abs(r['after_min'] - r['hisright_m_min']) for r in s)
omax = max(r['after_min'] for r in o)
out = {'bar': 'rows 1180-1292 (outline from S): min luma equal to his-right mirrored +-1; rows 1293-1302 (his-left own line): min luma <= 14',
       'rows_1180_1292_max_abs_diff_vs_hisright_m': round(dmax, 2),
       'rows_1180_1292_max_min_luma_after': max(r['after_min'] for r in s),
       'rows_1180_1292_max_min_luma_hisright_m': max(r['hisright_m_min'] for r in s),
       'rows_1293_1302_max_min_luma_after': omax,
       'pass': bool(dmax <= 1.0 and omax <= 14), 'rows': rows}
json.dump(out, open(sys.argv[3], 'w'), indent=1)
print({k: v for k, v in out.items() if k != 'rows'})
