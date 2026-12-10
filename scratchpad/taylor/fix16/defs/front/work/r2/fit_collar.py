"""fit_collar.py - fit the outer-collarbone opacity profiles (bare) so the COMPOSITE darkness (darkest
pixel per column against the skin) fades steadily outward from the inner end, given v14's own faint
hairline underneath (which cannot be lightened, gate D). Iterates: render the two collar items alone
with defline, measure, scale the opacity nodes. Writes r2/collar_opacity.json (x nodes -> opacity)."""
import json, os, sys, subprocess
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.abspath(os.path.join(HERE, '..'))
T = os.path.abspath(os.path.join(WORK, '..', '..', '..', '..'))
F = os.path.join(T, 'fix16', 'defs', 'front')
TOOLS = os.path.join(T, 'fix16', 'defs', 'tools')
BASE = os.path.join(T, 'fix14', 'front', 'bare_v14.png')
sys.path.insert(0, WORK)
import build_strokes as bs  # noqa: E402

v = np.array(Image.open(BASE).convert('RGB')).astype(float)
Lv = 0.299 * v[..., 0] + 0.587 * v[..., 1] + 0.114 * v[..., 2]


def dark(L, x):
    bg = np.median(np.r_[Lv[445:449, x], Lv[459:463, x]])
    return bg - L[450:457, x].min()


NODES = {
    'L': (np.array([612, 616, 620, 625, 630, 635, 640, 645, 650, 654, 657.5]),
          lambda x: np.clip(70.0 * (x - 612) / (655 - 612), 0, 70)),
    'R': (np.array([930.5, 933, 936, 939, 942, 946, 950, 954, 958, 963, 968, 974, 980, 988]),
          lambda x: np.clip(60.0 * (988 - x) / (988 - 936), 0, 60)),
}
op = {'L': np.interp(NODES['L'][0], [612, 657.5], [0.0, 0.45]),
      'R': np.interp(NODES['R'][0], [930.5, 936, 988], [0.0, 0.4, 0.0])}
items = {it['name']: it for it in bs.build() if it['name'] in ('collar_outer_L', 'collar_outer_R')}
tmp = os.path.join(HERE, 'fitcol')
os.makedirs(tmp, exist_ok=True)
for itn in range(7):
    its = []
    for side in ('L', 'R'):
        it = dict(items[f'collar_outer_{side}'])
        it.pop('bare_only', None)
        xs, _ = NODES[side]
        it['opacities'] = bs.prof(it['points'], list(xs), list(np.clip(op[side], 0, 1)), 48, axis=0)
        its.append(it)
    js = os.path.join(tmp, 'col.json')
    json.dump(dict(view='front_bare', items=its), open(js, 'w'))
    subprocess.run(['python3', os.path.join(TOOLS, 'defline.py'), '--base', BASE, '--strokes', js, '--out',
                    os.path.join(tmp, 'col'), '--view', 'front', '--kind', 'bare', '--quiet',
                    '--protect', os.path.join(F, 'masks', 'protect_strand_L.png')], check=True,
                   capture_output=True)
    c = np.array(Image.open(os.path.join(tmp, 'col_composite.png')).convert('RGB')).astype(float)
    Lc = 0.299 * c[..., 0] + 0.587 * c[..., 1] + 0.114 * c[..., 2]
    err = 0
    for side in ('L', 'R'):
        xs, tgt = NODES[side]
        for i, x in enumerate(xs):
            xi = int(round(x))
            if side == 'L' and xi >= 656:
                xi = 655
            if side == 'R' and xi <= 935:
                continue
            xr = range(max(xi - 1, 0), xi + 2)
            d_new = np.mean([dark(Lc, k) for k in xr])
            d_old = np.mean([dark(Lv, k) for k in xr])
            t = max(float(tgt(x)), d_old)
            if t <= 0.5:
                op[side][i] = 0.0
                continue
            add_now = max(d_new - d_old, 0.5)
            add_tgt = max(t - d_old, 0.0)
            op[side][i] = float(np.clip(op[side][i] * (add_tgt / add_now) ** 0.8, 0, 0.9))
            err = max(err, abs(d_new - t))
    print('iter', itn, 'max err', round(err, 1))
for side in ('L', 'R'):
    xs, tgt = NODES[side]
    print(side, [(float(x), round(float(o), 3)) for x, o in zip(xs, op[side])])
json.dump({s: dict(x=[float(x) for x in NODES[s][0]], op=[round(float(o), 3) for o in op[s]]) for s in op},
          open(os.path.join(HERE, 'collar_opacity.json'), 'w'), indent=1)
c = np.array(Image.open(os.path.join(tmp, 'col_composite.png')).convert('RGB')).astype(float)
Lc = 0.299 * c[..., 0] + 0.587 * c[..., 1] + 0.114 * c[..., 2]
print('R', ' '.join('%d:%.0f/%.0f' % (x, dark(Lc, x), dark(Lv, x)) for x in range(936, 992, 3)))
print('L', ' '.join('%d:%.0f/%.0f' % (x, dark(Lc, x), dark(Lv, x)) for x in range(608, 658, 3)))
