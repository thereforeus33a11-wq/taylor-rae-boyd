# Vampire-bite audit of his rig: contact sheet + JSON of stud positions.
# usage: python3 -I audit.py <rig_dir> <out.png> <out.json> <title>
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comp import load, face
import studs
import numpy as np
from PIL import Image, ImageDraw

rig, out_png, out_json, title = sys.argv[1:5]
M, body = load(rig)
FACES = list(M['plates'])
MOUTHS = list(M['mouths'])
RED, GREEN, YEL, WHITE = (255, 90, 90), (120, 230, 120), (255, 230, 120), (240, 240, 240)

def judge(a):
    s = studs.pair(a)
    if len(s) == 2:
        L, R = s
        mL, mR = studs.metrics(a, L[0], L[1]), studs.metrics(a, R[0], R[1])
        ok = mR['glint'] > mL['glint']
        return ('OK 2 studs' if ok else 'glint on wrong side'), (GREEN if ok else YEL), s
    if len(s) < 2:
        miss = []
        if not any(t[0] < 120 for t in s): miss.append("his right (img-left)")
        if not any(t[0] >= 120 for t in s): miss.append("his left (img-right)")
        return 'MISSING ' + ' + '.join(miss), RED, s
    return f'{len(s)} studs (double)', RED, s

def tile(img, box, sc, label, status, col):
    c = img.crop(box).resize(((box[2] - box[0]) * sc, (box[3] - box[1]) * sc), Image.NEAREST)
    t = Image.new('RGB', (c.width, c.height + 28), (28, 28, 28))
    t.paste(c, (0, 28))
    d = ImageDraw.Draw(t)
    d.text((4, 2), label, fill=WHITE)
    d.text((4, 14), status, fill=col)
    return t

sections, report = [], {}
BOX = (84, 222, 160, 266)   # plate coords: body x 804..880, y 446..490

# 1. expression plates as they rest (no mouth sprite)
ts = []
for e in FACES:
    a = face(rig, M, body, e); st, col, s = judge(np.array(a))
    report[f'plate:{e}'] = dict(status=st, studs=[t[:2] for t in s]); ts.append(tile(a, BOX, 5, f'plates/{e}.png', st, col))
sections.append(('1. Expression plates at rest (no mouth sprite), x5', ts, 6))

# 2. mouth sprites over neutral, full strength
ts = []
for m in MOUTHS:
    a = face(rig, M, body, 'neutral', m); st, col, s = judge(np.array(a))
    report[f'mouth:{m}/neutral'] = dict(status=st, studs=[t[:2] for t in s]); ts.append(tile(a, BOX, 5, f'mouths/{m}.png over neutral', st, col))
sections.append(('2. Mouth sprites over neutral, full strength, x5 (open jaw: studs drop with the lower lip)', ts, 6))

# 3. every mouth sprite over every expression, full strength
ts = []
for e in FACES:
    for m in MOUTHS:
        a = face(rig, M, body, e, m); st, col, s = judge(np.array(a))
        report[f'mouth:{m}/{e}'] = dict(status=st, studs=[t[:2] for t in s]); ts.append(tile(a, BOX, 2, f'{e}+{m}', st.replace(' studs', ''), col))
sections.append(('3. Every mouth sprite over every expression, full strength, x2', ts, 12))

# 4. blink (closed_*) and eye-state (eye_*) overlays at full strength over their face: they never reach the mouth
ts = []
for k in M['closed']:
    a = face(rig, M, body, k, overlay=f'closed_{k}'); st, col, s = judge(np.array(a))
    report[f'closed:{k}'] = dict(status=st, studs=[t[:2] for t in s]); ts.append(tile(a, BOX, 2, f'closed_{k}', st.replace(' studs', ''), col))
for k in M['eyes']:
    a = face(rig, M, body, 'neutral', overlay=f'eye_{k}'); st, col, s = judge(np.array(a))
    report[f'eye:{k}'] = dict(status=st, studs=[t[:2] for t in s]); ts.append(tile(a, BOX, 2, f'eye_{k}', st.replace(' studs', ''), col))
sections.append(('4. Blink plates and eye states over their face (alpha 0 over the mouth: studs come from the face plate)', ts, 12))

# 5. note row: talking blends the sprite at 35-100% (body.js), so at partial strength both sets show
ts = []
for e, m in (('neutral', 'A'), ('smug', 'talk'), ('grin', 'O'), ('neutral', 'talk')):
    a = face(rig, M, body, e, m, amt=0.6); st, col, s = judge(np.array(a))
    report[f'partial60:{m}/{e}'] = dict(status='reference only', studs=[t[:2] for t in s]); ts.append(tile(a, BOX, 3, f'{e}+{m} at 60%', 'reference: faint plate + sprite studs', YEL))
sections.append(('5. For reference: sprite at 60% strength (mid-word crossfade in rig.js); plate and sprite studs both show (code-side blend, not plate art)', ts, 4))

# compose sheet
W = 1880
blocks = []
for name, ts, cols in sections:
    tw = max(t.width for t in ts); th = max(t.height for t in ts)
    cols = max(1, min(cols, (W - 8) // (tw + 6)))
    rows = (len(ts) + cols - 1) // cols
    B = Image.new('RGB', (W, rows * (th + 6) + 30), (14, 14, 14))
    ImageDraw.Draw(B).text((8, 8), name, fill=YEL)
    for i, t in enumerate(ts):
        B.paste(t, (8 + (i % cols) * (tw + 6), 30 + (i // cols) * (th + 6)))
    blocks.append(B)
H = sum(b.height for b in blocks) + 40
S = Image.new('RGB', (W, H), (8, 8, 8))
ImageDraw.Draw(S).text((8, 10), title, fill=WHITE)
y = 40
for b in blocks:
    S.paste(b, (0, y)); y += b.height
S.save(out_png, optimize=True)
bad = {k: v for k, v in report.items() if not k.startswith('partial') and not v['status'].startswith('OK')}
json.dump(dict(bad=bad, all=report), open(out_json, 'w'), indent=1, default=float)
print('checked', sum(1 for k in report if not k.startswith('partial')), 'composites; misses:', json.dumps(bad, default=float))
