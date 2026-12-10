"""Synthetic test figure: a made-up body of ellipses and capsules, written as a schema-true rig2.json (v1).

It has the 53 body bones of SCHEMA.md §2 (pieces on the main ones), joints painted past their pivots and
skinned with two-bone blends, two hidden parts (armpits), z-switches (arms behind the body, thighs over the
pelvis), palm-state variants on his right hand, and two made-up garments:
- `tube`: a band top over the torso (states `down`, `up`)
- `pants`: waist plus two leg tubes (states `fastened`, `unfastened`), with a rip window in the right leg.

Also writes the matching limits.json (spec §3.2 rows) and drive map, a pose library and a wardrobe stack
list. `fault=` injects one known defect so the tests can prove each check catches it.

    python3 synth.py OUT_DIR [--fault NAME]

No image of anyone is used: every pixel is drawn here from geometry.
"""
import argparse
import hashlib
import json
import math
import os
import shutil
import sys

import numpy as np
from PIL import Image

PAGE = 2048
TILE = 32
FRAME = (420, 760)
PPM = 0.4  # body px per mm: a 760 px frame is a 1.9 m figure
BG = (236, 236, 240)
GRID = 8  # lattice step of blended pieces

FAULTS = ('gap_elbow', 'tear_elbow', 'hidden_visible', 'no_zswitch', 'unreachable_switch', 'narrow_band',
          'poke_tube', 'sink_pants', 'recomp_uv', 'atlas_budget', 'missing_hidden', 'library_clamp',
          'late_switch', 'double_variant', 'library_only', 'late_gap', 'tiny_hysteresis')

# ---------------------------------------------------------------- skeleton (SCHEMA.md §2 names)

TRUNK = [('pelvis', None, (210, 400)), ('lumbar', 'pelvis', (210, 350)), ('chest', 'lumbar', (210, 290)),
         ('neckLow', 'chest', (210, 182)), ('head', 'neckLow', (210, 148))]


def _arm(side, sx):
    # sx = -1 for his right (image left), +1 for his left
    c = 210
    def X(dx):
        return c + sx * dx
    bones = [('clav', 'chest', (X(15), 182)), ('upperArm', 'clav', (X(50), 192)), ('forearm', 'upperArm', (X(58), 292)),
             ('hand', 'forearm', (X(64), 382)), ('palmArch', 'hand', (X(66), 396))]
    for f, dx in (('index', 70), ('middle', 66), ('ring', 62), ('little', 58)):
        par0 = 'palmArch' if f in ('ring', 'little') else 'hand'
        bones.append((f + '1', par0, (X(dx), 404)))
        bones.append((f + '2', f + '1', (X(dx), 412)))
        bones.append((f + '3', f + '2', (X(dx), 419)))
    bones += [('thumb1', 'hand', (X(56), 388)), ('thumb2', 'thumb1', (X(53), 396)), ('thumb3', 'thumb2', (X(51), 403))]
    return [(n + '_' + side, (p + '_' + side) if p != 'chest' else 'chest', xy) for n, p, xy in bones]


def _leg(side, sx):
    c = 210
    def X(dx):
        return c + sx * dx
    return [('thigh_' + side, 'pelvis', (X(25), 410)), ('shin_' + side, 'thigh_' + side, (X(27), 560)),
            ('foot_' + side, 'shin_' + side, (X(28), 700)), ('toes_' + side, 'foot_' + side, (X(36), 728))]


def bone_list():
    return TRUNK + _arm('R', -1) + _arm('L', 1) + _leg('R', -1) + _leg('L', 1)


# ---------------------------------------------------------------- shapes (supersampled coverage)

SS = 4


def _grid(W, H):
    ys, xs = np.mgrid[0:H * SS, 0:W * SS]
    return (xs + 0.5) / SS, (ys + 0.5) / SS


class Shape:
    def __init__(self, fn):
        self.fn = fn

    def __or__(self, o):
        return Shape(lambda x, y: self.fn(x, y) | o.fn(x, y))

    def __and__(self, o):
        return Shape(lambda x, y: self.fn(x, y) & o.fn(x, y))

    def __sub__(self, o):
        return Shape(lambda x, y: self.fn(x, y) & ~o.fn(x, y))


def ellipse(cx, cy, rx, ry):
    return Shape(lambda x, y: ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1)


def capsule(p0, p1, r, caps=(True, True)):
    p0 = np.asarray(p0, float)
    p1 = np.asarray(p1, float)

    def f(x, y):
        d = p1 - p0
        L2 = float(d @ d)
        t = ((x - p0[0]) * d[0] + (y - p0[1]) * d[1]) / L2
        lo = -np.inf if caps[0] else 0.0
        hi = np.inf if caps[1] else 1.0
        inside_t = (t >= lo) & (t <= hi)
        tc = np.clip(t, 0, 1)
        qx = p0[0] + tc * d[0]
        qy = p0[1] + tc * d[1]
        dist2 = (x - qx) ** 2 + (y - qy) ** 2
        return inside_t & (dist2 <= r * r)
    return Shape(f)


def halfplane_y(lo=None, hi=None):
    return Shape(lambda x, y: ((y >= lo) if lo is not None else True) & ((y <= hi) if hi is not None else True))


def poly(pts):
    pts = np.asarray(pts, float)

    def f(x, y):
        inside = np.zeros(x.shape, bool)
        n = len(pts)
        j = n - 1
        for i in range(n):
            xi, yi = pts[i]
            xj, yj = pts[j]
            cond = ((yi > y) != (yj > y)) & (x < (xj - xi) * (y - yi) / (yj - yi + 1e-12) + xi)
            inside ^= cond
            j = i
        return inside
    return Shape(f)


def paint(shape, color, bbox, shade=True):
    """Coverage-antialiased RGBA (uint8) of the shape inside bbox (x0, y0, x1, y1), frame px."""
    x0, y0, x1, y1 = bbox
    W, H = x1 - x0, y1 - y0
    xs, ys = _grid(W, H)
    m = shape.fn(xs + x0, ys + y0).astype(np.float32)
    a = m.reshape(H, SS, W, SS).mean(axis=(1, 3))
    out = np.zeros((H, W, 4), np.uint8)
    col = np.asarray(color, float)
    if shade:
        # a gentle vertical ramp so pixels differ and misplacement shows in the recomposite
        yy = np.linspace(-1, 1, H)[:, None]
        xx = np.linspace(-1, 1, W)[None, :]
        rgb = col[None, None, :] * (1 + 0.06 * yy[..., None] - 0.04 * xx[..., None])
    else:
        rgb = np.broadcast_to(col, (H, W, 3))
    out[..., :3] = np.clip(np.round(rgb), 0, 255).astype(np.uint8)
    out[..., 3] = np.clip(np.round(a * 255), 0, 255).astype(np.uint8)
    out[out[..., 3] == 0] = 0
    return out


def bbox_of(rgba, x0, y0):
    ys, xs = np.nonzero(rgba[..., 3])
    if len(xs) == 0:
        return None
    return x0 + xs.min(), y0 + ys.min(), x0 + xs.max() + 1, y0 + ys.max() + 1


# ---------------------------------------------------------------- the figure

def figure(fault=None):
    """Piece specs: id, kind, bone, z, shape, colour, joints for skin blending, extras. Ids follow W0a's scheme:
    `skin.<part>` for body paint, `<garment>.<part>` for clothes (ids are unique across bones, garments and pieces)."""
    B = {n: np.array(xy, float) for n, _, xy in bone_list()}
    SKIN = (214, 170, 150)
    SKIN2 = (204, 160, 142)
    P = []

    def add(pid, kind, bone, z, shape, color, joints=(), **kw):
        d = dict(id=pid, kind=kind, bone=bone, z=z, shape=shape, color=color, joints=list(joints))
        d.update(kw)
        P.append(d)

    def sw(channel, at, z, why, h=2.0, below=False):
        d = {'channel': channel, 'at': at, 'hysteresis': h, 'z': z, 'why': why}
        if below:
            d['dir'] = 'below'
        return d

    add('skin.pelvis', 'skin', 'pelvis', 400, ellipse(210, 410, 70, 42), SKIN, joints=['lumbar'])
    add('skin.torsoLower', 'skin', 'lumbar', 440, ellipse(210, 330, 42, 48), SKIN2, joints=['lumbar', 'chest'])
    add('skin.torsoUpper', 'skin', 'chest', 450, ellipse(210, 236, 46, 66), SKIN, joints=['chest'])
    add('skin.neck', 'skin', 'neckLow', 530, capsule(B['neckLow'] + (0, 8), B['head'] - (0, 6), 14), SKIN2, rigid=True)
    add('skin.head', 'skin', 'head', 540, ellipse(210, 112, 36, 42), SKIN, rigid=True)
    # the mouth interior: hidden paint drawn over the head but clipped to the mouth stencil (the region between the
    # inner lip lines), so with the lips closed it shows nothing
    add('skin.mouthInside', 'hidden', 'head', 545, ellipse(210, 138, 10, 5), (90, 30, 40), rigid=True, clip={'stencil': 'mouth'})
    for side, sx in (('R', -1), ('L', 1)):
        o = 0 if side == 'R' else 10
        ua, fa, hd = B['upperArm_' + side], B['forearm_' + side], B['hand_' + side]
        L5 = 5 if side == 'L' else 0

        def back(z, why, fault_off=False):
            """The arm drawn behind the body whenever it ends up behind it: arm back, shoulders back, arched back.
            Fires 1.5 deg past the art (h 2): a hand 450 mm from the shoulder is 15 mm back after 2 deg."""
            at = -10 if (fault == 'late_switch' and side == 'R') else 0.5
            s0 = [] if fault_off else [sw('shoulderFlex_' + side, at, z + L5, 'arm back: ' + why, below=True)]
            return s0 + [sw('clavProt_' + side, 0.5, z + L5, 'shoulders back: ' + why, below=True),
                         sw('trunkFlex', 0.5, z + L5, 'arched back: ' + why, below=True)]
        nz = fault == 'no_zswitch' and side == 'R'
        add('skin.clavCap_' + side, 'skin', 'clav_' + side, 550 + o,
            ellipse(ua[0] - sx * 2, ua[1] - 2, 17, 15) | capsule(B['clav_' + side], ua, 12), SKIN, rigid=True,
            zSwitch=[sw('clavProt_' + side, 0.5, 132 + L5, 'shoulders back: the cap goes behind the chest, over the arm', below=True)])
        caps_u = (True, True)
        caps_f = (True, True)
        if fault == 'gap_elbow' and side == 'R':
            caps_u = (True, False)
            caps_f = (False, True)
        add('skin.upperArm_' + side, 'skin', 'upperArm_' + side, 600 + o, capsule(ua, fa, 13, caps_u), SKIN,
            rigid=True, zSwitch=back(130, 'behind the body', nz))
        add('skin.forearm_' + side, 'skin', 'forearm_' + side, 620 + o, capsule(fa, hd, 11, caps_f), SKIN2,
            rigid=True, tear=(fault == 'tear_elbow' and side == 'R'),
            zSwitch=back(120, 'behind the body, under the upper arm', nz))
        hand_shape = ellipse(hd[0] - sx * 1, hd[1] + 16, 11, 20)
        add('skin.hand_' + side, 'skin', 'hand_' + side, 640 + o, hand_shape, SKIN, rigid=True,
            zSwitch=back(110, 'behind the body, under the forearm', nz)
            + [sw('wristFlex_' + side, 7, 110 + L5, 'wrist bent toward the palm: the fingers go back, behind the hip and the forearm',
                  h=0.01 if (fault == 'tiny_hysteresis' and side == 'R') else 2.0)])
        # armpit: hidden paint on the torso side, under the upper arm at rest
        ar = (5, 10) if fault != 'hidden_visible' else (12, 14)
        add('skin.armpit_' + side, 'hidden', 'chest', 510 + o, ellipse(ua[0] + sx * 5, 202, ar[0], ar[1]), (190, 140, 125),
            joints=[], empty=(fault == 'missing_hidden' and side == 'R'))
        th, sh, ft = B['thigh_' + side], B['shin_' + side], B['foot_' + side]
        fwd = 20 if (fault == 'late_switch' and side == 'R') else 0  # fires at ±2: within 13 mm either side
        add('skin.thigh_' + side, 'skin', 'thigh_' + side, 200 + o, capsule(th, sh, 30), SKIN, rigid=True,
            zSwitch=[sw('hipFlex_' + side, fwd, 470 + o, 'knee lift: thigh over the pelvis and the other leg')]
            + ([sw('hipFlex_L', 0, 195, 'leg back: his left thigh goes behind his right', below=True)] if side == 'L' else []))
        add('skin.shin_' + side, 'skin', 'shin_' + side, 160 + o, capsule(sh, ft, 20), SKIN2, rigid=True,
            zSwitch=[sw('hipFlex_' + side, 0, 468 + o, 'leg lifted: shin over the other leg')])
        add('skin.foot_' + side, 'skin', 'foot_' + side, 140 + o, ellipse(ft[0] + sx * 4, ft[1] + 22, 16, 26), SKIN, rigid=True,
            zSwitch=[sw('hipFlex_' + side, 10, 469 + o, 'leg lifted: the foot reaches past the ankle toward the viewer', h=3.0)])
    # palm states of his right hand (spec §4.5): edge-on and palm-forward variants replace the back-of-hand piece
    hd = B['hand_R']
    add('skin.handEdge_R', 'variant', 'hand_R', 645, ellipse(hd[0] + 1, hd[1] + 16, 7, 20), (196, 150, 134), rigid=True,
        variant='palmEdge_R')
    add('skin.handPalm_R', 'variant', 'hand_R', 646, ellipse(hd[0] + 1, hd[1] + 16, 11, 20), (226, 182, 168), rigid=True,
        variant='palmFront_R')
    if fault == 'late_gap':
        # a painted bent-arm variant past about 103 deg of elbow flexion, cut flat at the elbow (not painted past it):
        # the gap opens only late in the range, where R0's armHip hook would have stopped a hooked sweep
        ua, fa = B['upperArm_R'], B['forearm_R']
        add('skin.upperArmBent_R', 'variant', 'upperArm_R', 601, capsule(ua, fa, 13, (True, False)), SKIN, rigid=True,
            variant='elbowBent_R')
        add('skin.forearmBent_R', 'variant', 'forearm_R', 621, capsule(fa, hd, 11, (False, True)), SKIN2, rigid=True,
            variant='elbowBent_R')
    # a pose variant (chosen by a library pose, never by an angle): his right fist
    dy = 45 if fault == 'library_only' else 0
    add('skin.fist_R', 'variant', 'hand_R', 647, ellipse(hd[0], hd[1] + 12 + dy, 12, 14), (200, 156, 140), rigid=True,
        variant='fist_R')

    # garments ---------------------------------------------------------
    TUBE = (90, 96, 104)
    DEN = (88, 110, 140)
    torso = ellipse(210, 236, 48, 68) | ellipse(210, 330, 44, 50)
    add('tube.down', 'outfit', 'chest', 460, torso & halfplane_y(214, 300), TUBE, joints=['chest'], garment='tube', state='down',
        rigid_to=('lumbar' if fault == 'poke_tube' else None))
    add('tube.up', 'outfit', 'chest', 465, torso & halfplane_y(204, 270), TUBE, joints=['chest'], garment='tube', state='up')
    waist = ellipse(210, 410, 73, 45) & halfplane_y(388, None)
    vcut = poly([(196, 386), (224, 386), (210, 428)])
    add('pants.waist', 'outfit', 'pelvis', 410, waist, DEN, joints=['lumbar'], garment='pants', state='fastened')
    add('pants.waistOpen', 'outfit', 'pelvis', 420, waist - vcut, DEN, joints=['lumbar'], garment='pants',
        state='unfastened')
    for side, sx in (('R', -1), ('L', 1)):
        o = 0 if side == 'R' else 10
        th, sh, ft = B['thigh_' + side], B['shin_' + side], B['foot_' + side]
        legT = capsule(th, sh, 33)
        if side == 'R':
            legT = legT - ellipse(th[0] - 6, 480, 6, 10)  # rip window: skin shows through on purpose
        zs = [] if (fault == 'sink_pants' and side == 'R') else [sw('hipFlex_' + side, 0, 490 + o, 'leg over the waist with the thigh')]
        if side == 'L':
            zs = zs + [sw('hipFlex_L', 0, 255, 'leg back: behind his right pants leg', below=True)]
        add('pants.thigh_' + side, 'outfit', 'thigh_' + side, 260 + o, legT, DEN, rigid=True, garment='pants', zSwitch=zs)
        add('pants.shin_' + side, 'outfit', 'shin_' + side, 180 + (o // 2), capsule(sh, ft + (0, -8), 23), DEN, rigid=True,
            garment='pants', zSwitch=[sw('hipFlex_' + side, 0, 488 + o, 'leg lifted, with the shin')])
    return P, B


def _blend_weights(v, bone, joints, bones, rigid=False, band=12.0):
    """Per vertex (bone A, bone B, wB). Each listed joint J splits space along J's axis: the J side and its
    parent's side, with a linear blend `band` px either way of the pivot. A vertex takes the nearest joint.
    The weight is a function of position only, so skin and the garment over it get the same weights."""
    par = {n: p for n, p, _ in bone_list()}
    out = []
    for x, y in v:
        best = None
        if not rigid:
            for jn in joints:
                if jn not in bones or par.get(jn) is None:
                    continue
                piv = bones[jn]
                ax = bones.get(_axis_child(jn), piv + (0, 1)) - piv
                n = np.hypot(*ax)
                ax = ax / n if n > 0 else np.array([0.0, 1.0])
                proj = float((np.array([x, y]) - piv) @ ax)
                if best is None or abs(proj) < best[0]:
                    w_j = min(max(0.5 + proj / (2 * band), 0.0), 1.0)
                    best = (abs(proj), par[jn], jn, w_j)
        if best is None:
            out.append((bone, None, 0.0))
        else:
            out.append((best[1], best[2], best[3]))
    return out


def _axis_child(b):
    name, _, side = b.partition('_')
    nxt = {'pelvis': 'lumbar', 'lumbar': 'chest', 'chest': 'neckLow', 'neckLow': 'head', 'clav': 'upperArm',
           'upperArm': 'forearm', 'forearm': 'hand', 'hand': 'middle1', 'thigh': 'shin', 'shin': 'foot', 'foot': 'toes'}.get(name)
    if not nxt:
        return b
    return nxt + ('_' + side if side else '')


# ---------------------------------------------------------------- writing

def _tiles_md5(page):
    out = []
    for ty in range(PAGE // TILE):
        for tx in range(PAGE // TILE):
            t = page[ty * TILE:(ty + 1) * TILE, tx * TILE:(tx + 1) * TILE]
            out.append(None if not t.any() else hashlib.md5(np.ascontiguousarray(t).tobytes()).hexdigest())
    return out


class Packer:
    def __init__(self):
        self.x = 0
        self.y = 0
        self.row = 0

    def place(self, w, h):
        cw = int(math.ceil((w + 5) / TILE) * TILE)  # >= 2 px gutter each side (validate_rig2 E_RECT_OVERLAP)
        ch = int(math.ceil((h + 5) / TILE) * TILE)
        if self.x + cw > PAGE:
            self.x = 0
            self.y += self.row
            self.row = 0
        if self.y + ch > PAGE:
            raise RuntimeError('page full')
        r = (self.x, self.y)
        self.x += cw
        self.row = max(self.row, ch)
        return r


def build(out_dir, fault=None, cols=4, rows=6, write_pages=True, use_r0=True):
    if fault and fault not in FAULTS:
        raise ValueError(f'unknown fault {fault}; one of {FAULTS}')
    os.makedirs(out_dir, exist_ok=True)
    W, H = FRAME
    specs, B = figure(fault)
    bl = bone_list()
    pages = {'body': np.zeros((PAGE, PAGE, 4), np.uint8), 'tube': np.zeros((PAGE, PAGE, 4), np.uint8),
             'pants': np.zeros((PAGE, PAGE, 4), np.uint8)}
    packers = {k: Packer() for k in pages}
    pieces = []
    nude = np.zeros((H, W, 3)) + np.asarray(BG, float)
    for s in specs:
        page = s.get('garment') or 'body'
        rgba = paint(s['shape'], s['color'], (0, 0, W, H))
        if s.get('empty'):
            rgba[...] = 0
        bb = bbox_of(rgba, 0, 0)
        if bb is None:
            bb = (int(B[s['bone']][0]), int(B[s['bone']][1]), int(B[s['bone']][0]) + 4, int(B[s['bone']][1]) + 4)
        x0, y0, x1, y1 = bb
        x0, y0 = max(x0 - 1, 0), max(y0 - 1, 0)
        x1, y1 = min(x1 + 1, W), min(y1 + 1, H)
        blended = not s.get('rigid') and not s.get('rigid_to') and s['joints']
        if blended:
            # blended pieces sit on one frame-aligned 8 px lattice, so pieces that overlap share vertices
            # and deform identically there (skin and the garment over it)
            x0, y0 = int(x0 // GRID) * GRID, int(y0 // GRID) * GRID
            x1, y1 = int(min(-(-x1 // GRID) * GRID, W)), int(min(-(-y1 // GRID) * GRID, H))
        fw, fh = x1 - x0, y1 - y0
        px, py = packers[page].place(fw, fh)
        crop = rgba[y0:y1, x0:x1]
        pages[page][py:py + fh, px:px + fw] = crop
        # mesh: a lattice of cols x rows vertices over frameRect
        x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
        nc = cols if s['kind'] != 'outfit' else cols + 1
        nr = rows if fh > fw else max(3, rows // 2)
        if fh > 1.6 * fw:
            nr = rows + 4
        if blended:
            nc, nr = fw // GRID + 1, fh // GRID + 1
        gx = np.linspace(x0, x1, nc)
        gy = np.linspace(y0, y1, nr)
        V = np.array([(x, y) for y in gy for x in gx])
        UV = V - (x0, y0) + (px, py)
        if fault == 'recomp_uv' and s['id'] == 'skin.torsoUpper':
            UV = UV + (1.0, 0.0)
            UV[:, 0] = np.clip(UV[:, 0], px, px + fw)
        tri = []
        for r in range(nr - 1):
            for c in range(nc - 1):
                a = r * nc + c
                b = a + 1
                cc = a + nc
                d = cc + 1
                tri += [a, b, cc, b, d, cc]
        tri = np.array(tri).reshape(-1, 3)
        rigid_to = s.get('rigid_to')
        if rigid_to:
            wts = [(rigid_to, None, 0.0)] * len(V)
        else:
            wts = _blend_weights(V, s['bone'], s['joints'], B, rigid=s.get('rigid', False), band=s.get('band', 12.0))
        if s.get('tear'):
            # a torn mesh: two cells in the middle of the forearm, 14-26 px below the elbow, are missing: a hole
            piv = B[s['bone']]
            ax = B[_axis_child(s['bone'])] - piv
            ax = ax / np.hypot(*ax)

            def torn(c):
                d = c - piv
                along = float(d @ ax)
                across = abs(float(d[0] * ax[1] - d[1] * ax[0]))
                return 14 <= along <= 26 and across < 4
            keep = [t for t in tri if not torn(V[t].mean(axis=0))]
            tri = np.array(keep)
        sk_bones = [rigid_to or s['bone']]
        for a, b, wb in wts:
            for x in (a, b):
                if x and x not in sk_bones:
                    sk_bones.append(x)
        if s['bone'] not in sk_bones:
            sk_bones.insert(0, s['bone'])
        J, Wt = [], []
        for a, b, wb in wts:
            if b is None or wb <= 0:
                J += [sk_bones.index(a), -1]
                Wt += [1.0, 0.0]
            elif wb >= 1:
                J += [sk_bones.index(b), -1]
                Wt += [1.0, 0.0]
            else:
                J += [sk_bones.index(a), sk_bones.index(b)]
                Wt += [round(1 - wb, 6), round(wb, 6)]
        # make each pair sum to exactly 1
        Wt = np.array(Wt).reshape(-1, 2)
        Wt[:, 0] = np.where(np.array(J).reshape(-1, 2)[:, 1] >= 0, 1 - Wt[:, 1], 1.0)
        piece = {
            'id': s['id'], 'view': 'front', 'kind': s['kind'], 'bone': s['bone'], 'z': s['z'], 'depth': 0.0,
            'page': 'p_' + page, 'rect': [int(px), int(py), int(fw), int(fh)], 'frameRect': [int(x0), int(y0), int(fw), int(fh)],
            'texScale': 1,
            'mesh': {'type': 'lattice', 'cols': nc, 'rows': nr, 'v': [round(float(t), 4) for t in V.ravel()],
                     'uv': [round(float(t), 4) for t in UV.ravel()], 'tri': [int(t) for t in tri.ravel()]},
            'skin': {'bones': sk_bones, 'j': [int(t) for t in J], 'w': [float(t) for t in Wt.ravel()]},
            'base': {'name': 'synth_nude', 'md5': '0' * 32},
            'md5': hashlib.md5(np.ascontiguousarray(crop).tobytes()).hexdigest(),
        }
        if s.get('zSwitch'):
            piece['zSwitch'] = s['zSwitch']
        if s.get('clip'):
            piece['clip'] = s['clip']
        if s['kind'] in ('hidden', 'variant'):
            piece['restVisible'] = False
        if s.get('garment'):
            piece['garment'] = s['garment']
            if s.get('state'):
                piece['state'] = s['state']
        if s.get('variant'):
            piece['variant'] = s['variant']
        ov = []
        for jn in s['joints']:
            if jn != s['bone'] and jn in B:
                ov.append({'joint': jn, 'pastPx': 11.0, 'minPx': 6})
        if ov:
            piece['overlaps'] = ov
        pieces.append(piece)
        if s['kind'] in ('skin', 'hidden'):
            pass
    # the nude base picture: the rest composite of every body piece (what a cut reproduces)
    # clipped pieces (the mouth interior) show nothing at rest: the lips are closed
    order = sorted([p for p in pieces if p['kind'] not in ('outfit', 'variant', 'map') and not p.get('clip')], key=lambda p: p['z'])
    pg = {k: v for k, v in pages.items()}
    for p in order:
        page = pg[p['page'][2:]]
        x, y, w, h = p['rect']
        fx, fy = p['frameRect'][:2]
        t = page[y:y + h, x:x + w].astype(float) / 255
        a = t[..., 3:4]
        nude[fy:fy + h, fx:fx + w] = np.clip(np.round(np.round(t[..., :3] * 255) * a + nude[fy:fy + h, fx:fx + w] * (1 - a)), 0, 255)
    nude = nude.astype(np.uint8)
    os.makedirs(os.path.join(out_dir, 'bases'), exist_ok=True)
    os.makedirs(os.path.join(out_dir, 'pages'), exist_ok=True)
    nude_path = os.path.join(out_dir, 'bases', 'synth_nude.png')
    Image.fromarray(nude).save(nude_path)
    with open(nude_path, 'rb') as f:
        nude_md5 = hashlib.md5(f.read()).hexdigest()
    for p in pieces:
        p['base']['md5'] = nude_md5
    page_docs = []
    n_extra = 6 if fault == 'atlas_budget' else 0
    for k, arr in list(pages.items()) + [(f'extra{i}', np.zeros((PAGE, PAGE, 4), np.uint8)) for i in range(n_extra)]:
        fn = f'pages/page_{k}.png'
        path = os.path.join(out_dir, fn)
        if write_pages:
            Image.fromarray(arr).save(path, optimize=False, compress_level=1)
            with open(path, 'rb') as f:
                md5 = hashlib.md5(f.read()).hexdigest()
        else:
            md5 = '0' * 32
        doc = {'id': 'p_' + k, 'kind': 'outfit' if k in ('tube', 'pants') else 'body', 'file': fn, 'size': [PAGE, PAGE],
               'md5': md5, 'rgbaMd5': hashlib.md5(arr.tobytes()).hexdigest(),
               'tiles': {'cols': 64, 'rows': 64, 'md5': _tiles_md5(arr)},
               'load': {'worn': k} if k in ('tube', 'pants') else 'always'}
        if k in ('tube', 'pants'):
            doc['garment'] = k
        page_docs.append(doc)
    bones = []
    for n, par, xy in bl:
        ch = _axis_child(n)
        L = float(np.hypot(*(B[ch] - B[n]))) if ch in B and ch != n else 10.0
        rest = {}
        bn = n.split('_')[0]
        if bn in ('upperArm',):
            rest = {'abd': 10.0, 'flex': 0.0}
        elif bn in ('forearm',):
            rest = {'flex': 0.0, 'twist': -75.0}
        elif bn in ('thigh', 'shin', 'neckLow', 'lumbar', 'chest'):
            rest = {'flex': 0.0}
        bones.append({'id': n, 'parent': par, 'kind': 'body', 'pivot': [float(xy[0]), float(xy[1])], 'rest': rest,
                      'restLean': 0.0, 'length': round(L, 3)})
    variants = [
        {'id': 'palmEdge_R', 'channel': 'forearmSup_R', 'at': [-40, 30], 'hysteresis': 8, 'fadeMs': 80,
         'pieces': ['skin.handEdge_R'], 'replaces': ['skin.hand_R']},
        {'id': 'palmFront_R', 'channel': 'forearmSup_R',
         'at': {'narrow_band': [30, 44], 'double_variant': [10, 85]}.get(fault, [30, 85]),
         'hysteresis': 8, 'fadeMs': 80, 'pieces': ['skin.handPalm_R'], 'replaces': ['skin.hand_R']},
        {'id': 'fist_R', 'channel': 'fingerMCP_index_R', 'at': 60, 'hysteresis': 8, 'fadeMs': 80, 'pose': True,
         'pieces': ['skin.fist_R'], 'replaces': ['skin.hand_R']},
    ]
    if fault == 'late_gap':
        variants.append({'id': 'elbowBent_R', 'channel': 'elbowFlex_R', 'at': [95, 145], 'hysteresis': 8, 'fadeMs': 80,
                         'pieces': ['skin.upperArmBent_R', 'skin.forearmBent_R'],
                         'replaces': ['skin.upperArm_R', 'skin.forearm_R']})
    if fault == 'unreachable_switch':
        for p in pieces:
            if p['id'] == 'skin.thigh_R':
                p['zSwitch'][0]['at'] = 60  # fires at 62: past the 50 deg carry, never reached
    rig = {
        'format': 'rig2', 'version': 1, 'stage': 'test', 'note': 'synthetic test figure (canon_tools/checks/synth.py)',
        'tile': TILE, 'pageSize': PAGE,
        'skeleton': {'name': 'rig2-body-53', 'sides': {'R': 'his right (image left in the front view)',
                                                        'L': 'his left (image right in the front view)'}},
        'scales': {'bodyPxPerMm': PPM, 'facePxPerMm': 1.6, 'D': 34.5},
        'views': {'front': {'frame': [W, H], 'base': 'synth_nude', 'bg': list(BG), 'pArt': {}}},
        'bases': {'synth_nude': {'file': 'bases/synth_nude.png', 'md5': nude_md5}},
        'bones': bones, 'pages': page_docs,
        'garments': [
            {'id': 'pants', 'outfit': 'canon', 'layer': 3, 'pages': ['p_pants'], 'states': ['fastened', 'unfastened'], 'offNeeds': [],
             'wornWith': []},
            {'id': 'tube', 'outfit': 'canon', 'layer': 5, 'pages': ['p_tube'], 'states': ['down', 'up'], 'offNeeds': [], 'wornWith': []},
        ],
        'pieces': pieces, 'variants': variants, 'maps': [],
        'face': {'landmarks': {'chinTip': [210.0, 154.0]}, 'tmj': {'R': [196.0, 128.0], 'L': [224.0, 128.0]},
                 'labiomentalFold': [[204.0, 140.0], [216.0, 140.0]], 'outerIrisVerticals': {'R': 196.0, 'L': 224.0},
                 'lidSplines': {'L': {'upper': [[218.0, 104.0], [226.0, 102.0]], 'lower': [[218.0, 110.0], [226.0, 110.0]]},
                                'R': {'upper': [[194.0, 104.0], [202.0, 102.0]], 'lower': [[194.0, 110.0], [202.0, 110.0]]}},
                 # the inner lip lines meet: the lips are closed, so the mouth stencil is empty at rest
                 'lipColumns': {'upperInner': [[198.0, 138.0], [210.0, 138.0], [222.0, 138.0]],
                                'lowerInner': [[198.0, 138.0], [210.0, 138.0], [222.0, 138.0]]},
                 'stencils': {'mouth': {'upper': 'lipUpperInner', 'lower': 'lipLowerInner'}}},
    }
    for old in ('limits.json', 'limits.js', 'drives.json'):
        if os.path.exists(os.path.join(out_dir, old)):
            os.remove(os.path.join(out_dir, old))
    r0 = r0_table() if use_r0 else None
    if r0:
        # R0's own table and governor: the figure is checked with the real channel names, ranges and limits
        shutil.copy(r0[0], os.path.join(out_dir, 'limits.json'))
        shutil.copy(r0[1], os.path.join(out_dir, 'limits.js'))
        if r0[2]:
            shutil.copy(r0[2], os.path.join(out_dir, 'standin_body.mjs'))
        with open(r0[0]) as f:
            lim = json.load(f)
        for c in lim['channels']:
            if c.get('unit') in ('deg', 'mm') and not c['id'].startswith(('eye', 'jaw', 'tongue')):
                rig['views']['front']['pArt'][c['id']] = c['art']
    else:
        lim = limits_doc()
        for c in lim['channels']:
            rig['views']['front']['pArt'][c['id']] = c['art']
        with open(os.path.join(out_dir, 'limits.json'), 'w') as f:
            json.dump(lim, f, indent=1)
        with open(os.path.join(out_dir, 'drives.json'), 'w') as f:
            json.dump(drives_doc(), f, indent=1)
    with open(os.path.join(out_dir, 'rig2.json'), 'w') as f:
        json.dump(rig, f, indent=1)
    poses = poses_doc()
    if fault == 'library_clamp':
        # a library pose asking past what the governor allows (abduction past 120 deg needs outward rotation)
        poses['poses'].append({'id': 'armUpNoRotation_R', 'values': {'shoulderAbd_R': 170}})
    with open(os.path.join(out_dir, 'poses.json'), 'w') as f:
        json.dump(poses, f, indent=1)
    with open(os.path.join(out_dir, 'stacks.json'), 'w') as f:
        json.dump(stacks_doc(), f, indent=1)
    return out_dir


def r0_table():
    """(limits.json, limits.js, check-hook stand-in or None) of R0: $RIG2_LIMITS's folder, the app's copy, else the
    rig2 core snapshot; or None."""
    here = os.path.dirname(os.path.abspath(__file__))
    env = os.environ.get('RIG2_LIMITS')
    cands = ([os.path.dirname(env)] if env else []) + [os.path.join(here, '..', '..', 'app', 'js', 'rig2'),
                                                     os.path.join(here, '..', '..', '_work', 'canon', 'rig2_core', 'js', 'rig2')]
    for d in cands:
        j, s = os.path.join(d, 'limits.json'), os.path.join(d, 'limits.js')
        if os.path.exists(j) and os.path.exists(s):
            h = os.path.join(d, '..', '..', 'tests', 'unit', 'rig2', 'lib', 'standin_body.mjs')
            return os.path.abspath(j), os.path.abspath(s), (os.path.abspath(h) if os.path.exists(h) else None)
    return None


def limits_doc():
    """A small stand-in table with R0's channel names (spec §3.2 rows), used only when R0's table is not in the repo."""
    def row(cid, group, lo, hi, art, comfort, draw, v=300, min2d=None, max2d=None):
        r = {'id': cid, 'group': group, 'unit': 'deg', 'min': lo, 'max': hi, 'rest': 0.0, 'art': art, 'comfort': comfort,
             'vUp': v, 'vDown': v, 'uni': None, 'pair': None, 'draw': draw, 'src': 'synthetic', 'conf': 'E'}
        if min2d is not None:
            r['min2d'] = min2d
        if max2d is not None:
            r['max2d'] = max2d
        return r
    ch = [row('trunkSide', 'trunk', -30, 30, 0, [-10, 10], 'R', 150),
          row('neckRoll', 'neck', -40, 40, 0, [-15, 15], 'R', 780)]
    for s in ('R', 'L'):
        ch += [row('shoulderAbd_' + s, 'arm' + s, -40, 175, 10, [0, 120], 'R', 700),
               row('shoulderFlex_' + s, 'arm' + s, -55, 175, 0, [-30, 120], 'F', 700, max2d=60),
               row('elbowFlex_' + s, 'arm' + s, -5, 145, 0, [0, 140], 'R', 900),
               row('hipAbd_' + s, 'stance', -30, 45, 0, [-10, 20], 'R', 500),
               row('hipFlex_' + s, 'stance', -20, 120, 0, [0, 90], 'F', 500, max2d=50),
               row('kneeFlex_' + s, 'stance', -4, 135, 0, [0, 15], 'F', 600, max2d=45)]
    ch.append(row('forearmSup_R', 'armR', -80, 85, -75, [-80, 85], 'V', 900))
    cons = [{'id': 'straightLegHip_' + s, 'kind': 'linear', 'channels': ['hipFlex_' + s, 'kneeFlex_' + s],
             'a': [1.0, -40.0 / 135.0], 'b': 80.0, 'yield': ['hipFlex_' + s]} for s in ('R', 'L')]
    return {'channels': ch, 'constraints': cons}


def drives_doc():
    d = {'trunkSide': [{'bone': 'lumbar', 'mode': 'rot', 'gain': 0.5}, {'bone': 'chest', 'mode': 'rot', 'gain': 0.5}],
         'neckRoll': [{'bone': 'neckLow', 'mode': 'rot', 'gain': 0.8}, {'bone': 'head', 'mode': 'rot', 'gain': 0.2}]}
    for s, sg in (('R', 1.0), ('L', -1.0)):
        d['shoulderAbd_' + s] = [{'bone': 'upperArm_' + s, 'mode': 'rot', 'sign': sg}]
        d['shoulderFlex_' + s] = [{'bone': 'upperArm_' + s, 'mode': 'fore'}]
        d['elbowFlex_' + s] = [{'bone': 'forearm_' + s, 'mode': 'rot', 'sign': -sg}]
        d['hipAbd_' + s] = [{'bone': 'thigh_' + s, 'mode': 'rot', 'sign': sg}]
        d['hipFlex_' + s] = [{'bone': 'thigh_' + s, 'mode': 'fore'}]
        d['kneeFlex_' + s] = [{'bone': 'shin_' + s, 'mode': 'fore', 'sign': -1.0}]
    return {'drives': d}


def poses_doc():
    """Every pose legal under R0's governor (no value clamped): armsUp carries the outward rotation overhead needs."""
    return {'poses': [
        {'id': 'armsUp', 'values': {'shoulderAbd_R': 150, 'shoulderAbd_L': 150, 'shoulderRot_R': 30, 'shoulderRot_L': 30}},
        {'id': 'handsBack', 'values': {'shoulderFlex_R': -30, 'shoulderFlex_L': -30}},
        {'id': 'kneeLift_L', 'values': {'hipFlex_L': 45, 'kneeFlex_L': 40}},
        {'id': 'contrapposto', 'values': {'trunkSide': 6, 'neckRoll': -6, 'pelvisDrop': 5, 'hipAbd_R': 4, 'pelvisShift': -20,
                                          'kneeFlex_L': 12}},
        {'id': 'shrugPalms', 'values': {'forearmSup_R': 80, 'shoulderAbd_R': 60, 'shoulderAbd_L': 60, 'clavElev_R': 12,
                                        'clavElev_L': 12, 'elbowFlex_R': 90, 'elbowFlex_L': 90}},
        {'id': 'fist_R', 'values': {}, 'variants': ['fist_R']},
    ]}


def stacks_doc():
    return {'stacks': [
        {'name': 'nude', 'garments': []},
        {'name': 'pantsOnly', 'garments': [{'id': 'pants', 'style': 'fastened'}]},
        {'name': 'pantsOpen', 'garments': [{'id': 'pants', 'style': 'unfastened'}]},
        {'name': 'full', 'garments': ['pants', 'tube']},
        {'name': 'fullOpenTubeUp', 'garments': [{'id': 'pants', 'style': 'unfastened'}, {'id': 'tube', 'style': 'up'}]},
    ]}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('out')
    ap.add_argument('--fault', choices=FAULTS)
    ap.add_argument('--own-limits', action='store_true', help="write the small stand-in table instead of R0's")
    a = ap.parse_args(argv)
    build(a.out, a.fault, use_r0=not a.own_limits)
    print('wrote', os.path.join(a.out, 'rig2.json'))


if __name__ == '__main__':
    main()
