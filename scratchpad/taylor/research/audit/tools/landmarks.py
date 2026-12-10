"""Cross-view landmark scan for RULES_J J1.5 (revision 2).

Prints, per view, the bare sole row, the crown row, and the tan/pale transitions in the columns used
for the J1.5 table, as heights above the bare sole. Run from the scratchpad/taylor folder:

    python3 research/audit/tools/landmarks.py

Pale vs tan is classified by G/R (pale > 0.75, which keeps pale in shade (G/R ≈0.775), tan < 0.745) on skin-coloured pixels. Columns crossing
the forearm or hand (her right, x 700-800 at hip height) read the arm, not the body: check against the
gridded crops before trusting a value there.
"""
import numpy as np
from PIL import Image

VIEWS = {
    'front': 'fix14/front/repose/work_b3.png',
    'back': 'fix14/back/bare_v14a.png',
    'herright': 'fix14/herright/bare_v14a.png',
    'herleft_v13': 'fix13/herleft/bare_v13.png',
}

# (label, view, columns, y0, y1, which) -- which: 'first_pale' = first pale row (top of a band),
# 'pale_runs' = every pale run longer than 6 px
PROBES = [
    ('waist line, front view', 'front', [620, 700, 720, 800, 848, 900, 960, 980], 950, 1060, 'first_pale'),
    ('waist line, back view', 'back', list(range(620, 1060, 40)), 900, 1060, 'first_pale'),
    ('waist and leg lines, her right', 'herright', list(range(800, 1000, 15)), 900, 1350, 'pale_runs'),
    ('rear crescent, back view', 'back', [640, 700, 760, 900, 960, 1000], 1050, 1300, 'pale_runs'),
]


def load(p):
    return np.asarray(Image.open(p).convert('RGB')).astype(float)


def masks(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    skin = (r > 150) & (r > g) & (g > b) & (r - b > 40)
    gr = g / np.maximum(r, 1)
    fg = (np.abs(r - g) > 12) | (r < 120)
    return skin & (gr > 0.75), skin & (gr < 0.745), fg


def crown_sole(fg):
    w = fg.sum(1)
    return int(np.where(w > 60)[0][0]), int(np.where(w > 3)[0].max())


def runs(col, y0, minlen=7):
    out, start = [], None
    for i, v in enumerate(col):
        if v and start is None:
            start = i
        if not v and start is not None:
            if i - start >= minlen:
                out.append((y0 + start, y0 + i - 1))
            start = None
    if start is not None:
        out.append((y0 + start, y0 + len(col) - 1))
    return out


def main():
    cache = {}
    for name, path in VIEWS.items():
        a = load(path)
        pale, tan, fg = masks(a)
        crown, sole = crown_sole(fg)
        cache[name] = (pale, sole)
        print(f'{name}: crown y {crown}, bare sole y {sole}, crown-to-sole {sole - crown} px')
    for label, view, cols, y0, y1, which in PROBES:
        pale, sole = cache[view]
        print(f'\n{label} (heights above the sole y {sole}):')
        for x in cols:
            col = pale[y0:y1, x]
            if which == 'first_pale':
                ys = np.where(col)[0]
                y = int(y0 + ys[0]) if len(ys) else None
                print(f'  x {x}: y {y}, h {sole - y if y else None}')
            else:
                rr = runs(col, y0)
                print(f'  x {x}: ' + ', '.join(f'y {a}-{b} (h {sole - b}-{sole - a})' for a, b in rr))


if __name__ == '__main__':
    main()
