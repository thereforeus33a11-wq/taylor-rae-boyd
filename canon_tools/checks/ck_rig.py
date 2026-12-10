"""Load a rig2.json (format v1, canon_tools/SCHEMA.md), its pages, a limits table and a drive map.

Everything the checks need from the files goes through here, so a format change is fixed in one place.

Inputs
- rig2.json: W0a's format (SCHEMA.md). Read as plain JSON; the structure is not re-validated here
  (canon_tools/validate_rig2.py does that). Only what the checks use is touched.
- limits.json: the governor's table (ARTICULATION_SPEC §3.2): a list of channel records, or
  {"channels": [...], "constraints": [...]}. See NOTES_W0b.md §Inputs.
- drive map: how each channel moves the 2D skeleton (which bone, which drawing method). Not part of
  rig2.json v1. Taken from, in order: limits rows that carry `drives`; a separate drive-map JSON;
  channel names of the form `<bone>.<dof>` with the row's `draw` letter (R rot, F fore, P depth).
"""
import hashlib
import json
import re
import math
import os

import numpy as np
from PIL import Image


def _flat_pairs(a):
    return np.asarray(a, dtype=np.float64).reshape(-1, 2)


class Piece:
    __slots__ = ('id', 'view', 'kind', 'bone', 'garment', 'state', 'variant', 'z', 'zswitch', 'depth',
                 'rest_visible', 'page', 'rect', 'frame_rect', 'tex_scale', 'v', 'uv', 'tri', 'skin_bones',
                 'j', 'w', 'overlaps', 'raw', 'clip', 'stencil')

    def __init__(self, d):
        self.raw = d
        self.id = d['id']
        self.view = d.get('view', 'front')
        self.kind = d.get('kind', 'skin')
        self.bone = d['bone']
        self.garment = d.get('garment')
        self.state = d.get('state')
        self.variant = d.get('variant')
        self.z = d['z']
        self.zswitch = list(d.get('zSwitch') or [])
        self.depth = float(d.get('depth', 0.0))
        self.rest_visible = d.get('restVisible', self.kind not in ('hidden', 'map', 'variant'))
        self.page = d['page']
        self.rect = list(d['rect'])
        self.frame_rect = list(d['frameRect'])
        self.tex_scale = d.get('texScale', 1)
        m = d['mesh']
        self.v = _flat_pairs(m['v'])
        self.uv = _flat_pairs(m['uv'])
        self.tri = np.asarray(m['tri'], dtype=np.int64).reshape(-1, 3)
        sk = d['skin']
        self.skin_bones = list(sk['bones'])
        self.j = np.asarray(sk['j'], dtype=np.int64).reshape(-1, 2)
        self.w = np.asarray(sk['w'], dtype=np.float64).reshape(-1, 2)
        self.overlaps = list(d.get('overlaps') or [])
        # W0a SCHEMA §4 (R5, optional): clip {stencil: eye_L | eye_R | mouth, invert}: drawn only inside that face stencil
        self.clip = d.get('clip') if isinstance(d.get('clip'), dict) else None
        self.stencil = None

    @property
    def is_body(self):
        return self.kind != 'outfit'


class Bone:
    __slots__ = ('id', 'parent', 'kind', 'pivot', 'rest', 'lean', 'length', 'children', 'axis')

    def __init__(self, d):
        self.id = d['id']
        self.parent = d.get('parent')
        self.kind = d.get('kind', 'body')
        self.pivot = np.asarray(d['pivot'], dtype=np.float64)
        self.rest = dict(d.get('rest') or {})
        self.lean = float(d.get('restLean', 0.0))
        self.length = float(d.get('length', 0.0))
        self.children = []
        self.axis = 90.0  # 2D direction of the bone in degrees (0 = +x, 90 = down); set in Rig


# Which child gives a bone its 2D axis when it has several (the main chain, spec §2.14).
_AXIS_CHILD = {'pelvis': 'lumbar', 'chest': 'neckLow', 'hand': 'middle1', 'palmArch': 'ring1', 'foot': 'toes'}


class Rig:
    def __init__(self, doc, root_dir=None, view='front'):
        self.doc = doc
        self.root = root_dir or '.'
        self.view = view
        v = doc['views'][view]
        self.frame = tuple(v['frame'])  # (w, h)
        self.bg = tuple(v.get('bg', (0, 0, 0)))
        self.base_name = v.get('base')
        self.part = dict(v.get('pArt') or {})
        sc = doc.get('scales', {})
        self.px_per_mm = float(sc.get('bodyPxPerMm', 1.0))
        self.bones = {}
        self.order = []
        for bd in doc['bones']:
            b = Bone(bd)
            piv = (bd.get('pivots') or {}).get(view)
            if piv is not None:
                b.pivot = np.asarray(piv, dtype=np.float64)
            self.bones[b.id] = b
        for b in self.bones.values():
            if b.parent:
                self.bones[b.parent].children.append(b.id)
        seen = set()

        def visit(bid):
            if bid in seen:
                return
            seen.add(bid)
            self.order.append(bid)
            for c in self.bones[bid].children:
                visit(c)
        for b in self.bones.values():
            if not b.parent:
                visit(b.id)
        for b in self.bones.values():
            b.axis = self._axis_of(b)
        self.pieces = [Piece(p) for p in doc.get('pieces', []) if p.get('view', 'front') == view]
        self.piece_by_id = {p.id: p for p in self.pieces}
        self.garments = {g['id']: g for g in doc.get('garments', [])}
        self.variants = [vv for vv in doc.get('variants', [])]
        self.pages_meta = {p['id']: p for p in doc.get('pages', [])}
        self._pages = {}
        self._tex = {}

    def _axis_of(self, b):
        kids = b.children
        pick = None
        if _AXIS_CHILD.get(b.id.split('_')[0]) :
            want = _AXIS_CHILD[b.id.split('_')[0]] + (('_' + b.id.split('_')[1]) if '_' in b.id else '')
            if want in kids:
                pick = want
        if pick is None:
            body_kids = [k for k in kids if self.bones[k].kind == 'body']
            if len(body_kids) == 1:
                pick = body_kids[0]
        if pick is not None:
            d = self.bones[pick].pivot - b.pivot
            if np.hypot(*d) > 1e-6:
                return math.degrees(math.atan2(d[1], d[0]))
        if b.parent:
            return self._axis_of(self.bones[b.parent])
        return -90.0

    # pages -------------------------------------------------------------
    def page_rgba(self, page_id):
        if page_id not in self._pages:
            meta = self.pages_meta[page_id]
            arr = meta.get('_array')
            if arr is None:
                path = os.path.join(self.root, meta['file'])
                arr = np.array(Image.open(path).convert('RGBA'))
            self._pages[page_id] = arr
        return self._pages[page_id]

    def piece_texture(self, p):
        """The piece's pixels (rect on its page) as float32 RGBA 0..1, plus the rect origin."""
        t = self._tex.get(p.id)
        if t is None:
            x, y, w, h = p.rect
            t = self.page_rgba(p.page)[y:y + h, x:x + w].astype(np.float32) / 255.0
            self._tex[p.id] = t
        return t

    def base_image(self):
        b = (self.doc.get('bases') or {}).get(self.base_name)
        if not b:
            return None
        path = os.path.join(self.root, b['file'])
        if not os.path.exists(path):
            return None
        return np.array(Image.open(path).convert('RGB'))


def load_rig(path, view='front'):
    with open(path) as f:
        doc = json.load(f)
    return Rig(doc, os.path.dirname(os.path.abspath(path)), view)


# ---------------------------------------------------------------- limits

class Channel:
    __slots__ = ('id', 'group', 'unit', 'min', 'max', 'min2d', 'max2d', 'rest', 'art', 'comfort', 'draw', 'drives', 'raw',
                 'max_active', 'carry2d')

    def __init__(self, d):
        self.raw = d
        self.id = d['id']
        self.group = d.get('group')
        self.unit = d.get('unit', 'deg')
        self.min = float(d['min'])
        self.max = float(d['max'])
        self.min2d = d.get('min2d')
        self.max2d = d.get('max2d')
        self.rest = float(d.get('rest', 0.0))
        self.art = d.get('art')
        self.comfort = d.get('comfort')
        self.draw = d.get('draw')
        self.drives = d.get('drives')
        self.max_active = d.get('maxActive')
        self.carry2d = d.get('carry2d')

    def lo2d(self):
        return max(self.min, self.min2d) if self.min2d is not None else self.min

    def hi2d(self):
        hi = self.max if self.max_active is None else min(self.max, self.max_active)
        return min(hi, self.max2d) if self.max2d is not None else hi

    def carry_sides(self):
        """The sides of the 2D carry the `carry2d` words state, as (lo or None, hi or None). "forward about 20°, back
        about 15°" -> (-15, 20); "about 45–50° (a knee lift)" -> (None, 45): one side, its low end; "about ±15–20°" ->
        (-15, 15). Nothing is invented for a side the words do not state."""
        t = self.carry2d if isinstance(self.carry2d, str) else ''
        if not t:
            return None, None
        num = r'(\d+(?:\.\d+)?)'
        lo = hi = None
        m = re.search(r'back about ' + num, t)
        if m:
            lo = -float(m.group(1))
        m = re.search(r'(?:forward )?(?:to )?about (±)?' + num, t)
        if m:
            hi = float(m.group(2))
            if m.group(1):
                lo = -hi
        return lo, hi

    def carry(self):
        """The 2D carry [lo, hi]: R0b's `carry2dRange` when the table has it; else the sides the `carry2d` words state,
        the other side staying at the 2D range. None when neither says anything."""
        rng = self.raw.get('carry2dRange')
        if isinstance(rng, (list, tuple)) and len(rng) == 2:
            return [float(rng[0]), float(rng[1])]
        lo, hi = self.carry_sides()
        if lo is None and hi is None:
            return None
        return [self.lo2d() if lo is None else lo, self.hi2d() if hi is None else hi]


class Limits:
    def __init__(self, doc):
        if isinstance(doc, list):
            rows, cons = doc, []
        else:
            rows = doc.get('channels') or doc.get('rows') or []
            cons = doc.get('constraints') or []
        self.doc = doc if isinstance(doc, dict) else {'channels': rows}
        self.channels = {}
        for r in rows:
            c = Channel(r)
            self.channels[c.id] = c
        self.constraints = cons
        self.levels = (doc.get('levels') or []) if isinstance(doc, dict) else []
        self.path = None

    def art(self, cid, part=None):
        if part and cid in part:
            return float(part[cid])
        c = self.channels[cid]
        return float(c.art if c.art is not None else c.rest)


def load_limits(path):
    with open(path) as f:
        L = Limits(json.load(f))
    L.path = os.path.abspath(path)
    return L


_DRAW_MODE = {'R': 'rot', 'F': 'fore', 'P': 'depth'}

# R0's channel names (limits.json) -> the ARTICULATION_SPEC §2.14 bone each moves. Patterns over R0's naming, so every
# channel is read from the table itself; a channel that matches none moves no bone (face, eyes, physiology).
_R0_BONE = [
    (r'^shoulder(Abd|Flex|Rot)_([LR])$', 'upperArm'),
    (r'^elbowFlex_([LR])$', 'forearm'),
    (r'^forearmSup_([LR])$', 'forearm'),
    (r'^wrist(Flex|Dev)_([LR])$', 'hand'),
    (r'^finger(MCP|PIP|DIP)_(index|middle|ring|little)_([LR])$', None),
    (r'^palmCup_([LR])$', 'palmArch'),
    (r'^thumbCMC(Abd|Flex)_([LR])$', 'thumb1'),
    (r'^thumbMP_([LR])$', 'thumb2'),
    (r'^thumbIP_([LR])$', 'thumb3'),
    (r'^hip(Flex|Abd|Rot)_([LR])$', 'thigh'),
    (r'^kneeFlex_([LR])$', 'shin'),
    (r'^ankle(Plantar|Inv)_([LR])$', 'foot'),
    (r'^toe_([LR])$', 'toes'),
    (r'^clav(Elev|Prot)_([LR])$', 'clav'),
    (r'^pelvis(Drop|Turn|Shift)$', 'pelvis'),
]
# Which way + goes in the front view (image px, y down: + rot is clockwise on screen). In-plane signs are for his
# right (image left) and mirror for his left; toward-the-viewer signs do not mirror. R0 meta.signs gives the anatomy.
_ROT_SIGN_R = {'shoulderAbd': 1, 'elbowFlex': -1, 'wristDev': 1, 'hipAbd': 1, 'ankleInv': -1, 'clavElev': 1,
               'pelvisDrop': 1, 'trunkSide': 1, 'neckRoll': 1}
_FORE_SIGN = {'shoulderFlex': 1, 'hipFlex': 1, 'kneeFlex': -1, 'anklePlantar': -1, 'toe': 1, 'wristFlex': -1,
              'fingerMCP': -1, 'fingerPIP': -1, 'fingerDIP': -1, 'thumbCMCFlex': -1, 'thumbMP': -1, 'thumbIP': -1,
              'palmCup': -1, 'clavProt': 1, 'trunkFlex': 1, 'neckPitch': 1}


def _motion(cid):
    return re.sub(r'_(index|middle|ring|little)?_?[LR]$', '', cid).rstrip('_')


def r0_drives(limits, rig):
    """Drives for R0's body channels, read from the table: bone by name, method by `draw`, splits by `levels`."""
    out = {}
    levels = {lv['channel']: lv for lv in limits.levels}
    for cid, ch in limits.channels.items():
        mode = _DRAW_MODE.get((ch.draw or 'X')[0])
        mot = _motion(cid)
        side = cid[-1] if re.search(r'_[LR]$', cid) else None
        if cid == 'pelvisShift':
            if 'pelvis' in rig.bones:
                sg = 1.0
                out[cid] = [{'bone': 'pelvis', 'mode': 'tx', 'gain': rig.px_per_mm, 'sign': sg, 'explicit': True}]
            continue
        if mode not in ('rot', 'fore'):
            continue
        table = _ROT_SIGN_R if mode == 'rot' else _FORE_SIGN
        explicit = mot in table
        sign = (table.get(mot, 1) * (-1 if side == 'L' else 1)) if mode == 'rot' else table.get(mot, 1)
        if cid in levels:
            lv = levels[cid]
            ps, ns = sum(lv['pos']) or 1, sum(lv['neg']) or 1
            dr = []
            for k, b in enumerate(lv['bones']):
                if b in rig.bones:
                    dr.append({'bone': b, 'mode': mode, 'sign': sign, 'pos': lv['pos'][k] / ps, 'neg': lv['neg'][k] / ns,
                               'explicit': explicit})
            if dr:
                out[cid] = dr
            continue
        bone = None
        for pat, b in _R0_BONE:
            m = re.match(pat, cid)
            if m:
                if b is None:  # finger joints: MCP, PIP, DIP -> <finger>1, 2, 3
                    b = m.group(2) + {'MCP': '1', 'PIP': '2', 'DIP': '3'}[m.group(1)]
                bone = b + ('_' + side if side else '')
                break
        if bone and bone in rig.bones:
            out[cid] = [{'bone': bone, 'mode': mode, 'sign': sign, 'explicit': explicit}]
    return out


_AXIS = {'rot': 'rot', 'inplane': 'rot', 'plane': 'rot', 'r': 'rot', 'roll': 'rot', 'z': 'rot', 'inpicture': 'rot',
         'fore': 'fore', 'toward': 'fore', 'towardviewer': 'fore', 'depth': 'fore', 'f': 'fore', 'pitch': 'fore',
         'tx': 'tx', 'ty': 'ty', 'x': 'tx', 'y': 'ty', 'shift': 'tx'}


def declared_drives(limits, rig):
    """R0b's `drives` per body channel ({bone, axis, signFront}, one or a list) in our drive form, plus problems.
    A drive with an axis this reader does not know is a problem, and that channel gets no drive at all (fail closed:
    it is not swept on an inferred drive)."""
    out = {}
    problems = []
    for cid, ch in limits.channels.items():
        dd = ch.raw.get('drives')
        if not dd:
            continue
        lst = dd if isinstance(dd, list) else [dd]
        norm = []
        for d in lst:
            mode = _AXIS.get(str(d.get('axis', d.get('mode', ''))).replace('_', '').replace('-', '').lower())
            if mode is None or d.get('bone') not in rig.bones:
                problems.append((cid, f"unknown axis {d.get('axis')!r}" if mode is None else f"unknown bone {d.get('bone')!r}"))
                norm = None
                break
            e = {'bone': d['bone'], 'mode': mode, 'sign': float(d.get('signFront', d.get('sign', 1)))}
            for k in ('gain', 'pos', 'neg', 'carry'):
                if k in d:
                    e[k] = d[k]
            if mode == 'tx' and 'gain' not in e:
                e['gain'] = rig.px_per_mm
            norm.append(e)
        out[cid] = norm  # None: refused
    return out, problems


def _drive_key(d):
    g = float(d.get('gain', 1.0))
    return (d['bone'], d['mode'], float(d['sign']), round(g, 6), round(float(d.get('pos', g)), 6), round(float(d.get('neg', g)), 6))


def drive_conflicts(limits, rig):
    """Where R0b's declared drives and the reading of R0's names disagree (bone, method, sign, gain or the +/- split):
    [(channel, what)]. Never resolved quietly: the declared ones are used, and every disagreement is reported."""
    declared, problems = declared_drives(limits, rig)
    inferred = r0_drives(limits, rig)
    out = list(problems)
    for cid, dl in declared.items():
        if dl is None:
            continue
        il = inferred.get(cid)
        if not il:
            out.append((cid, 'declared, but the names give no drive'))
            continue
        a = sorted(_drive_key(d) for d in dl)
        b = sorted(_drive_key(d) for d in il)
        if a != b:
            out.append((cid, f'declared {a}, names give {b}'))
    if declared:
        for cid in inferred:
            if cid not in declared:
                out.append((cid, 'the names give a drive, the table declares none'))
    return out


def body_channels(limits, rig=None):
    """R0's body channels drawn by moving a bone: draw R or F, in the constraint groups of the channels R0's names map
    to bones (arms, hands, trunk, neck, stance), read from the table."""
    groups = set()
    for cid, ch in limits.channels.items():
        if any(re.match(pat, cid) for pat, _ in _R0_BONE) or cid in {lv['channel'] for lv in limits.levels}:
            groups.add(ch.group)
    return [cid for cid, ch in limits.channels.items()
            if ch.group in groups and (ch.draw or '')[:1] in ('R', 'F') and ch.unit in ('deg', 'mm')]


def missing_drives(limits, rig):
    """Body channels with no declared drive, and with no inferred drive or no explicit sign for it."""
    declared, _ = declared_drives(limits, rig)
    inferred = r0_drives(limits, rig)
    out = []
    for cid in body_channels(limits):
        if declared.get(cid):
            continue
        if cid not in inferred:
            out.append((cid, 'no drive'))
        elif any(not d.get('explicit') for d in inferred[cid]):
            out.append((cid, 'no explicit sign'))
    return out


def drive_map(limits, rig, extra=None):
    """channel id -> list of {bone, mode, gain, sign, pos, neg, carry} drives.

    mode: rot (in-plane rotation, deg), fore (toward the viewer, deg: foreshortens and changes depth),
    depth (mm toward the viewer), tx / ty (px, root moves). `pos`/`neg` split a channel over bones by its sign
    (R0 `levels`, the proportional rule). Order of sources: the drive map file, R0b's declared `drives` per channel,
    R0's names, `<bone>.<dof>` names with the row's draw letter. drive_conflicts() reports where the declared ones and
    the names disagree."""
    out = {}
    extra = extra or {}
    r0 = r0_drives(limits, rig)
    dec, _ = declared_drives(limits, rig)
    for cid, ch in limits.channels.items():
        if cid in dec and dec[cid] is None and not extra.get(cid):
            continue  # a declared drive this reader refused: not swept on an inferred one
        drives = extra.get(cid) or dec.get(cid) or r0.get(cid)
        if not drives and '.' in cid:
            bone = cid.split('.')[0]
            mode = _DRAW_MODE.get((ch.draw or 'R')[0])
            if bone in rig.bones and mode:
                drives = [{'bone': bone, 'mode': mode}]
        if not drives:
            continue
        norm = []
        for d in drives:
            g = float(d.get('gain', 1.0))
            norm.append({'bone': d['bone'], 'mode': d.get('mode', 'rot'), 'gain': g,
                         'pos': float(d.get('pos', g)), 'neg': float(d.get('neg', g)),
                         'sign': float(d.get('sign', 1.0)), 'carry': d.get('carry')})
        out[cid] = norm
    return out


def load_drive_map(path):
    if not path:
        return None
    with open(path) as f:
        d = json.load(f)
    return d.get('drives', d)


def md5_bytes(b):
    return hashlib.md5(b).hexdigest()
