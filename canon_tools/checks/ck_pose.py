"""Pose the 2D skeleton: governor (lite), forward kinematics with depth, z-switches and variants.

The governor here is a stand-in for js/rig2/limits.js (spec §3.3 steps 1-3: sanitise, gate, project
into the legal set). Sweeps drive target poses, not motion over time, so the speed step (4) and the
group step (5) do not apply. `check` constraints (collisions, balance) are reported, not enforced.
"""
import math

import numpy as np


# ---------------------------------------------------------------- governor (lite)

class Governor:
    def __init__(self, limits, two_d=True):
        self.limits = limits
        self.two_d = two_d

    def range_of(self, cid):
        c = self.limits.channels[cid]
        return (c.lo2d(), c.hi2d()) if self.two_d else (c.min, c.max)

    def apply(self, pose, effort=True, last=None):
        """pose: dict channel -> value. Returns (applied dict, notes list)."""
        out = {}
        notes = []
        for cid, val in pose.items():
            if cid not in self.limits.channels:
                out[cid] = val
                continue
            if val is None or not math.isfinite(val):
                held = (last or {}).get(cid, self.limits.art(cid))
                notes.append({'channel': cid, 'why': 'sanitise', 'from': val, 'to': held})
                val = held
            lo, hi = self.range_of(cid)
            c = self.limits.channels[cid]
            if not effort and c.comfort:
                lo, hi = max(lo, c.comfort[0]), min(hi, c.comfort[1])
            v2 = min(max(val, lo), hi)
            if v2 != val:
                notes.append({'channel': cid, 'why': 'range', 'from': val, 'to': v2})
            out[cid] = v2
        for _ in range(2):
            for con in self.limits.constraints:
                kind = con.get('kind')
                if kind != 'linear':
                    continue
                chans = con['channels']
                a = np.asarray(con.get('a', con.get('coef')), dtype=np.float64)
                b = float(con['b'])
                if any(ch not in out for ch in chans):
                    continue
                x = np.array([out[ch] for ch in chans])
                viol = float(a @ x - b)
                if viol <= 1e-9:
                    continue
                yl = con.get('yield') or chans
                mask = np.array([ch in yl for ch in chans], dtype=np.float64)
                ay = a * mask
                n2 = float(ay @ ay)
                if n2 <= 0:
                    continue
                x2 = x - viol / n2 * ay
                for ch, nv, ov in zip(chans, x2, x):
                    if abs(nv - ov) > 1e-9:
                        notes.append({'channel': ch, 'why': con.get('id', 'linear'), 'from': ov, 'to': float(nv)})
                        lo, hi = self.range_of(ch)
                        out[ch] = float(min(max(nv, lo), hi))
        return out, notes


# ---------------------------------------------------------------- forward kinematics

def _rot(deg):
    r = math.radians(deg)
    c, s = math.cos(r), math.sin(r)
    return np.array([[c, -s], [s, c]])


class Posed:
    """Per bone: 2x3 affine (rest frame px -> posed frame px), depth (mm) at pivot and at mid-bone."""

    def __init__(self):
        self.M = {}
        self.depth_pivot = {}
        self.depth_mid = {}
        self.pivot = {}
        self.axis = {}      # posed unit vector along the bone
        self.plen = {}      # posed projected length, px
        self.dend = {}      # depth change from pivot to the bone's end, mm (rest-relative)

    def depth_at(self, bid, q):
        """Depth (mm, + toward the viewer) of the bone at the frame point nearest q along its axis."""
        L = self.plen[bid]
        if L <= 1e-6:
            return self.depth_pivot[bid]
        t = float((np.asarray(q, float) - self.pivot[bid]) @ self.axis[bid]) / L
        return self.depth_pivot[bid] + min(max(t, 0.0), 1.0) * self.dend[bid]

    def apply(self, bid, pts):
        M = self.M[bid]
        return pts @ M[:, :2].T + M[:, 2]


def forward(rig, dmap, pose, part):
    """pose and part: channel -> value. Moves are deltas from P_art (spec §2.2: deformers move by P - P_art)."""
    rot = {b: 0.0 for b in rig.bones}
    fore = {b: 0.0 for b in rig.bones}
    dep = {b: 0.0 for b in rig.bones}
    tx = {b: 0.0 for b in rig.bones}
    ty = {b: 0.0 for b in rig.bones}
    for cid, drives in dmap.items():
        if cid not in pose:
            continue
        delta = pose[cid] - part.get(cid, pose[cid])
        for d in drives:
            if d['bone'] not in rig.bones:
                continue
            g = d['gain'] * d['sign'] * delta
            m = d['mode']
            if m == 'rot':
                rot[d['bone']] += g
            elif m == 'fore':
                fore[d['bone']] += g
            elif m == 'depth':
                dep[d['bone']] += g
            elif m == 'tx':
                tx[d['bone']] += g
            elif m == 'ty':
                ty[d['bone']] += g
    P = Posed()
    theta = {}
    pitch = {}
    ppm = rig.px_per_mm
    for bid in rig.order:
        b = rig.bones[bid]
        par = b.parent
        if par:
            piv = P.apply(par, b.pivot[None])[0]
            th = theta[par] + rot[bid]
            pa = pitch[par] + fore[bid]
            pb = rig.bones[par]
            # depth where this pivot sits along the parent bone
            ax = np.array([math.cos(math.radians(pb.axis)), math.sin(math.radians(pb.axis))])
            t = float((b.pivot - pb.pivot) @ ax)
            L3 = 1.0 / max(math.cos(math.radians(pb.lean)), 0.05)
            d0 = P.depth_pivot[par] + (t / ppm) * L3 * (math.sin(math.radians(pb.lean + pitch[par])))
            d0 -= (t / ppm) * L3 * math.sin(math.radians(pb.lean))  # rest-relative: the art is depth 0
        else:
            piv = b.pivot + np.array([tx[bid], ty[bid]])
            th = rot[bid]
            pa = fore[bid]
            d0 = 0.0
        d0 += dep[bid]
        lean = b.lean
        s = math.cos(math.radians(lean + pa)) / max(math.cos(math.radians(lean)), 0.05)
        s = max(s, 0.02)
        phi = b.axis
        A = _rot(th) @ _rot(phi) @ np.diag([s, 1.0]) @ _rot(-phi)
        Mt = piv - A @ b.pivot
        P.M[bid] = np.hstack([A, Mt[:, None]])
        theta[bid] = th
        pitch[bid] = pa
        P.pivot[bid] = piv
        P.depth_pivot[bid] = d0
        L3 = b.length / ppm / max(math.cos(math.radians(lean)), 0.05)
        P.dend[bid] = L3 * (math.sin(math.radians(lean + pa)) - math.sin(math.radians(lean)))
        P.depth_mid[bid] = d0 + 0.5 * P.dend[bid]
        P.axis[bid] = _rot(th) @ np.array([math.cos(math.radians(phi)), math.sin(math.radians(phi))])
        P.plen[bid] = s * b.length
    return P


def skin_vertices(rig, piece, posed):
    v = piece.v
    out = np.zeros_like(v)
    for k in range(2):
        jj = piece.j[:, k]
        ww = piece.w[:, k]
        for bi in np.unique(jj[jj >= 0]):
            sel = jj == bi
            bid = piece.skin_bones[bi]
            out[sel] += ww[sel, None] * posed.apply(bid, v[sel])
    return out


def piece_depth(rig, piece, posed):
    return posed.depth_mid[piece.bone] + piece.depth


# ---------------------------------------------------------------- switches

class ZSwitch:
    """SCHEMA.md §4: draw at z while channel > at + h (dir above); back once < at - h; keep the last between."""

    def __init__(self, piece_id, d, value0):
        self.piece = piece_id
        self.channel = d['channel']
        self.at = float(d['at'])
        self.h = float(d['hysteresis'])
        self.z = d['z']
        self.below = d.get('dir', 'above') == 'below'
        self.on = (value0 < self.at) if self.below else (value0 > self.at)

    def update(self, v):
        if self.below:
            if not self.on and v < self.at - self.h:
                self.on = True
            elif self.on and v > self.at + self.h:
                self.on = False
        else:
            if not self.on and v > self.at + self.h:
                self.on = True
            elif self.on and v < self.at - self.h:
                self.on = False
        return self.on


class VariantSwitch:
    """A variant shown past a switch angle (`at` number) or inside a band (`at` [lo, hi]).

    Number: on once v > at + h, off once v < at - h. Band: on once lo + h <= v <= hi - h, off once
    v < lo - h or v > hi + h (adjacent bands then hand over at the same angle each way, no gap).
    Pose variants (`pose: true`) are off unless a pose turns them on."""

    def __init__(self, d, value0):
        self.id = d['id']
        self.channel = d['channel']
        self.h = float(d['hysteresis'])
        self.pose_only = bool(d.get('pose'))
        at = d['at']
        self.band = list(at) if isinstance(at, (list, tuple)) else None
        self.at = None if self.band else float(at)
        self.pieces = list(d['pieces'])
        self.replaces = list(d.get('replaces') or [])
        if self.pose_only:
            self.on = False
        elif self.band:
            self.on = self.band[0] <= value0 <= self.band[1]
        else:
            self.on = value0 > self.at

    def update(self, v):
        if self.pose_only:
            return self.on
        h = self.h
        if self.band:
            lo, hi = self.band
            if not self.on and lo + h <= v <= hi - h:
                self.on = True
            elif self.on and (v < lo - h or v > hi + h):
                self.on = False
        else:
            if not self.on and v > self.at + h:
                self.on = True
            elif self.on and v < self.at - h:
                self.on = False
        return self.on


class SwitchState:
    """All z-switches and variants of a rig, advanced along a path of poses."""

    def __init__(self, rig, pose0):
        self.z = []
        for p in rig.pieces:
            for d in p.zswitch:
                self.z.append(ZSwitch(p.id, d, pose0.get(d['channel'], 0.0)))
        self.var = [VariantSwitch(v, pose0.get(v['channel'], 0.0)) for v in rig.variants]

    def update(self, pose):
        for s in self.z:
            if s.channel in pose:
                s.update(pose[s.channel])
        for s in self.var:
            if s.channel in pose:
                s.update(pose[s.channel])

    def z_of(self, piece):
        z = piece.z
        for s in self.z:
            if s.piece == piece.id and s.on:
                z = s.z
        return z

    def hidden_by_variants(self, rig):
        """(pieces to hide, pieces shown by variants)."""
        var_pieces = set()
        shown = set()
        hide = set()
        for s in self.var:
            var_pieces |= set(s.pieces)
            if s.on:
                shown |= set(s.pieces)
                hide |= set(s.replaces)
        hide |= (var_pieces - shown)
        return hide - shown, shown

    def snapshot(self):
        return {'z': {f'{s.piece}:{s.channel}@{s.at}': s.on for s in self.z},
                'variants': {s.id: s.on for s in self.var}}
