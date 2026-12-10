#!/usr/bin/env python3
"""unlock_check.py: reads the frames unlock_shots.mjs wrote and their unlock_shots.json.

    python3 unlock_check.py --shots B2/shots

Per state, pose and view, against the dressed frame in the same view and pose (feet states: the frames with the drop
held at 0):
  changed        canvas px whose largest channel step is over 2 levels
  outside        changed px outside the boxes of the parts that came off and of the parts drawn in their place
                 (rig.json bboxes through the view drawn; padded by 16 body px at rest, 40 with the head turned, at
                 least 6 canvas px)
  changed_box    the box of the changed px (canvas px)
  edge           the revealed band (inside the change, 2 px deep) and the two rings round it (1-2 px and 3-5 px out),
                 mean luma each, and ring1 - mean(edge, ring2): a line left behind round the piece shows here as a
                 ring darker or lighter than both sides of it
States with a boot off, in the feet and full views, also get the floor line: the lowest figure row in each boot's columns
(canvas px, figure = more than 12 levels from the backdrop) with the drop on, against the dressed soles.
Writes unlock_check.json and a sheet per state (unlock_sheet_<state>.png: dressed | off | change x8, top row at rest,
bottom row head turned; the close frame cut round every change, magnified up to 4x; boots, barefoot and all: their app
view).
"""
import argparse
import json
import os

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

ap = argparse.ArgumentParser()
ap.add_argument('--shots', required=True)
a = ap.parse_args()
S = a.shots
M = json.load(open(os.path.join(S, 'unlock_shots.json')))
RIG = json.load(open(os.path.join(M['app'], 'rig', 'rig.json')))['layers']
BB = {n: p['bbox'] for n, p in RIG['parts'].items() if p.get('bbox')}
DRESSED = set(M['states']['dressed']['parts'])
BG = np.array([201, 201, 203], float)


def load(f):
    return np.asarray(Image.open(os.path.join(S, f)).convert('RGB')).astype(float)


def luma(im):
    return im @ np.array([0.299, 0.587, 0.114])


def find(state, pose, view, nodrop=False):
    for f in M['frames']:
        if f['state'] == state and f['pose'] == pose and f['view'] == view and bool(f.get('nodrop')) == nodrop:
            return f
    return None


def to_canvas(f, b):
    vx, vy, vw, vh = f['viewNow']
    cw, chh = f['canvas']
    dr = f.get('drop') or 0
    return [(b[0] - vx) / vw * cw, (b[1] + dr - vy) / vh * chh, (b[2] - vx) / vw * cw, (b[3] + dr - vy) / vh * chh]


def boxmask(shape, boxes, pad):
    m = np.zeros(shape, bool)
    for b in boxes:
        x0, y0, x1, y1 = int(np.floor(b[0] - pad)), int(np.floor(b[1] - pad)), int(np.ceil(b[2] + pad)), int(np.ceil(b[3] + pad))
        m[max(0, y0):max(0, y1), max(0, x0):max(0, x1)] = True
    return m


def edge_rings(off, ch):
    if not ch.any():
        return None
    L = luma(off)
    inner = ch & ~ndi.binary_erosion(ch, iterations=2)
    d1 = ndi.binary_dilation(ch, iterations=2) & ~ch
    d2 = ndi.binary_dilation(ch, iterations=5) & ~ndi.binary_dilation(ch, iterations=2)
    e, r1, r2 = (float(L[m].mean()) if m.any() else None for m in (inner, d1, d2))
    step = None if None in (e, r1, r2) else round(r1 - (e + r2) / 2, 2)
    return {'edge': round(e, 1), 'ring1': round(r1, 1), 'ring2': round(r2, 1), 'ring_step': step}


def floor_rows(im, boxes):
    fig = np.abs(im - BG).max(axis=2) > 12
    out = {}
    for k, b in boxes.items():
        x0, x1 = max(0, int(b[0])), min(im.shape[1], int(np.ceil(b[2])))
        cols = fig[:, x0:x1]
        rows = np.where(cols.sum(axis=1) >= 3)[0]
        out[k] = int(rows.max()) if len(rows) else None
    return out


res = {'frames': [], 'floor': {}, 'summary': {}}
worst_out = 0
for f in M['frames']:
    if f['state'] == 'dressed' or (M['states'][f['state']].get('drop') and not f.get('nodrop')):
        continue
    d = find('dressed', f['pose'], f['view'])
    if d is None:
        continue
    A, B = load(d['file']), load(f['file'])
    diff = np.abs(A - B).max(axis=2)
    ch = diff > 2
    sc = f['scale']
    pad = max(6.0, (40 if f['pose'] == 'turn' else 16) * sc)
    swap = (DRESSED ^ set(M['states'][f['state']]['parts']))
    parts = [to_canvas(f, BB[n]) for n in sorted(swap) if n in BB]
    inside = boxmask(ch.shape, parts, pad)
    outside = ch & ~inside
    ys, xs = np.where(ch)
    r = {'state': f['state'], 'pose': f['pose'], 'view': f['view'], 'file': f['file'], 'vs': d['file'], 'scale': round(sc, 3),
         'swapped': sorted(swap),
         'changed': int(ch.sum()), 'outside': int(outside.sum()), 'max_step': int(diff.max()),
         'changed_box': [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())] if len(xs) else None,
         'edge': edge_rings(B, ch)}
    worst_out = max(worst_out, r['outside'])
    res['frames'].append(r)

# the floor line: states with a boot off, in the feet and full views, against the dressed soles
for name, st in M['states'].items():
    if name == 'dressed' or not any(c[0] == 'boots_combat' for c in st['changes']):
        continue
    for pose in M['poses']:
        for view in ('feet', 'full'):
            f, d = find(name, pose, view), find('dressed', pose, view)
            if f is None or d is None:
                continue
            boxes = {k: to_canvas(d, BB[k]) for k in ('boots_R', 'boots_L')}
            res['floor'].setdefault(name, {})[f'{pose}_{view}'] = {
                'drop': st['drop'], 'off': floor_rows(load(f['file']), boxes), 'dressed': floor_rows(load(d['file']), boxes)}

res['summary'] = {'frames': len(res['frames']), 'max_outside': worst_out,
                  'max_abs_ring_step': max((abs(r['edge']['ring_step']) for r in res['frames'] if r['edge'] and r['edge']['ring_step'] is not None), default=0)}


# sheets
def tile(im, k=2):
    return np.kron(im, np.ones((k, k, 1)))


def heat(A, B):
    d = np.abs(A - B).max(axis=2)
    h = np.clip(d * 8, 0, 255)
    return np.stack([h, h * 0.4, h * 0.1], axis=2)


for name in M['states']:
    if name == 'dressed':
        continue
    st = M['states'][name]
    view = 'close_' + name if 'close_' + name in M['close'] else st['view']
    # the crop: every change in this view (rest and turned) with 24 px round it, and room below for the drop
    bx = [r['changed_box'] for r in res['frames'] if r['state'] == name and r['view'] == view and r['changed_box']]
    rows = []
    for pose in M['poses']:
        f = find(name, pose, view)
        g = find(name, pose, view, nodrop=True) or f
        d = find('dressed', pose, view)
        if f is None or d is None or not bx:
            continue
        A, B, C = load(d['file']), load(f['file']), load(g['file'])
        H_, W_ = A.shape[:2]
        x0 = max(0, min(b[0] for b in bx) - 24)
        y0 = max(0, min(b[1] for b in bx) - 24)
        x1 = min(W_, max(b[2] for b in bx) + 25)
        y1 = min(H_, max(b[3] for b in bx) + 25 + int(np.ceil((st.get('drop') or 0) * f['scale'])))
        k = max(1, min(4, int(380 / max(x1 - x0, 1))))
        cut = lambda im: tile(im[y0:y1, x0:x1], k)
        gap = np.full(((y1 - y0) * k, 8, 3), 255.0)
        rows.append(np.concatenate([cut(A), gap, cut(B), gap, cut(heat(A, C))], axis=1))
    if rows:
        w = max(r.shape[1] for r in rows)
        sheet = np.concatenate([np.pad(r, ((0, 8), (0, w - r.shape[1]), (0, 0)), constant_values=255) for r in rows], axis=0)
        Image.fromarray(sheet.clip(0, 255).astype(np.uint8)).save(os.path.join(S, f'unlock_sheet_{name}.png'))

json.dump(res, open(os.path.join(S, 'unlock_check.json'), 'w'), indent=1)
print(json.dumps(res['summary']))
for r in res['frames']:
    print(r['state'], r['pose'], r['view'], 'changed', r['changed'], 'outside', r['outside'], 'max', r['max_step'],
          'ring', r['edge'] and r['edge']['ring_step'])
for n, v in res['floor'].items():
    print('floor', n, json.dumps(v))
