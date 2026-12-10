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
import math
import os

import numpy as np
from PIL import Image


def _flat_pairs(a):
    return np.asarray(a, dtype=np.float64).reshape(-1, 2)


class Piece:
    __slots__ = ('id', 'view', 'kind', 'bone', 'garment', 'state', 'variant', 'z', 'zswitch', 'depth',
                 'rest_visible', 'page', 'rect', 'frame_rect', 'tex_scale', 'v', 'uv', 'tri', 'skin_bones',
                 'j', 'w', 'overlaps', 'raw')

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
    __slots__ = ('id', 'group', 'unit', 'min', 'max', 'min2d', 'max2d', 'rest', 'art', 'comfort', 'draw', 'drives', 'raw')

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

    def lo2d(self):
        return max(self.min, self.min2d) if self.min2d is not None else self.min

    def hi2d(self):
        return min(self.max, self.max2d) if self.max2d is not None else self.max


class Limits:
    def __init__(self, doc):
        if isinstance(doc, list):
            rows, cons = doc, []
        else:
            rows = doc.get('channels') or doc.get('rows') or []
            cons = doc.get('constraints') or []
        self.channels = {}
        for r in rows:
            c = Channel(r)
            self.channels[c.id] = c
        self.constraints = cons

    def art(self, cid, part=None):
        if part and cid in part:
            return float(part[cid])
        c = self.channels[cid]
        return float(c.art if c.art is not None else c.rest)


def load_limits(path):
    with open(path) as f:
        return Limits(json.load(f))


_DRAW_MODE = {'R': 'rot', 'F': 'fore', 'P': 'depth'}


def drive_map(limits, rig, extra=None):
    """channel id -> list of {bone, mode, gain, carry} drives.

    mode: rot (in-plane rotation, deg), fore (toward the viewer, deg: foreshortens and changes depth),
    depth (mm toward the viewer), tx / ty (px, root moves). Gains split one channel over several
    bones (trunk bend: lumbar 45 / chest 25 of 70)."""
    out = {}
    extra = extra or {}
    for cid, ch in limits.channels.items():
        drives = extra.get(cid) or ch.drives
        if not drives and '.' in cid:
            bone = cid.split('.')[0]
            mode = _DRAW_MODE.get((ch.draw or 'R')[0])
            if bone in rig.bones and mode:
                drives = [{'bone': bone, 'mode': mode}]
        if not drives:
            continue
        norm = []
        for d in drives:
            norm.append({'bone': d['bone'], 'mode': d.get('mode', 'rot'), 'gain': float(d.get('gain', 1.0)),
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
