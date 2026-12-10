"""The checks themselves. Each returns a list of findings: dicts with `check`, `kind`, `msg` and details.

Findings are failures unless `level` is "info".
"""
import math

import numpy as np
from scipy import ndimage

from ck_pose import Governor, R0Governor, find_limits_js, SwitchState, ZSwitch, VariantSwitch, forward
from ck_render import render, OPAQUE, select_pieces, _compose, Frame
from ck_rig import drive_map, drive_conflicts, missing_drives

BODY_KINDS = ('skin', 'face', 'hair', 'variant')  # what a joint's gap test looks at (hidden paint sits under them)
EIGHT = np.ones((3, 3), dtype=bool)


class Settings:
    """Check tolerances. Lengths are in mm on his body and become px through the rig's scales.bodyPxPerMm (0.4 on the
    synthetic figure, 1.5 on the front master); a patch threshold in px is its length in px (a strip one px wide).
    The defaults are tuned on the synthetic figure; tune them on the first real test cut (lead, 10 Dec)."""
    MM = ('joint_rmax_mm', 'joint_rmin_mm', 'min_hole_mm', 'min_overlap_mm', 'poke_edge_mm', 'poke_min_mm')

    def __init__(self, **kw):
        self.depth_tol_mm = 15.0      # pieces closer than this in depth may be drawn either way
        self.min_overlap_mm = 15.0    # z-order is judged only where two pieces overlap at least this much
        self.min_hole_mm = 5.0        # a hole this big inside a joint's pieces is a tear
        self.joint_cover = 0.995      # share of the joint disc the two sides must cover
        self.joint_rmax_mm = 100.0    # largest joint disc measured at rest
        self.joint_rmin_mm = 5.0      # joints whose rest disc is smaller are reported (no_overlap)
        self.poke_edge_mm = 2.5       # garment edge tolerance (antialiasing) for poke-through
        self.poke_min_mm = 7.5        # smallest poke-through patch reported
        self.recomp_max = 1           # recomposite: max level difference allowed
        self.step_deg = 5.0           # sweep step for degree channels
        self.steps_other = 12         # sweep steps across the range for other units
        self.min_hysteresis_deg = 2.0  # a z-switch or variant with less hysteresis fails switch/hysteresis_small
        self.dither_deg = 1.0         # idle sway and tremor at the joints (ART §5.13): no switch may toggle under it
        self.px_per_mm = 1.0
        for k, v in kw.items():
            if not hasattr(self, k):
                raise KeyError(k)
            setattr(self, k, v)

    def px(self, name):
        return getattr(self, name) * self.px_per_mm

    @property
    def joint_rmax(self):
        return self.px('joint_rmax_mm')

    @property
    def joint_rmin(self):
        return self.px('joint_rmin_mm')

    @property
    def min_hole_px(self):
        return max(1, int(round(self.px('min_hole_mm'))))

    @property
    def min_overlap_px(self):
        return max(1, int(round(self.px('min_overlap_mm'))))

    @property
    def poke_edge_px(self):
        return max(0, int(round(self.px('poke_edge_mm'))))

    @property
    def poke_min_px(self):
        return max(1, int(round(self.px('poke_min_mm'))))

    def report(self):
        out = {k: v for k, v in vars(self).items()}
        out['px'] = {m: round(self.px(m), 2) for m in self.MM}
        return out


class Context:
    def __init__(self, rig, limits, extra_drives=None, settings=None, governor='auto', hooks='auto'):
        """governor: 'auto' (R0's limits.js through node when found, else the lite stand-in), 'lite', or a limits.js path."""
        self.rig = rig
        self.limits = limits
        self.dmap = drive_map(limits, rig, extra_drives)
        self.s = settings or Settings()
        self.s.px_per_mm = rig.px_per_mm
        part = {}
        for cid in limits.channels:
            part[cid] = limits.art(cid, rig.part)
        for cid, v in rig.part.items():
            part.setdefault(cid, float(v))
        self.part = part
        rig._part_full = part
        self.notes = []
        stage = rig.doc.get('stage', 'test')
        conf = drive_conflicts(limits, rig)
        if conf:
            # one summary finding: the declared drives are used, every disagreement listed
            self.notes.append(fail('drive', 'disagree', f'{len(conf)} channels where the declared drives and the names disagree: '
                                   + '; '.join(f'{c}: {w}' for c, w in conf[:6]) + (' ...' if len(conf) > 6 else ''),
                                   channels=[c for c, _ in conf], details=[{'channel': c, 'what': w} for c, w in conf]))
        cdis = []
        for cid, ch in limits.channels.items():
            rng = ch.raw.get('carry2dRange')
            if isinstance(rng, (list, tuple)) and len(rng) == 2:
                lo, hi = ch.carry_sides()
                if (lo is not None and abs(lo - float(rng[0])) > 1e-6) or (hi is not None and abs(hi - float(rng[1])) > 1e-6):
                    cdis.append({'channel': cid, 'carry2dRange': list(rng), 'text': [lo, hi]})
        if cdis:
            self.notes.append(fail('drive', 'carry_disagree', f'{len(cdis)} channels whose carry2dRange disagrees with the side '
                                   'its carry2d words state: ' + ', '.join(d['channel'] for d in cdis),
                                   channels=[d['channel'] for d in cdis], details=cdis))
        miss = missing_drives(limits, rig)
        if miss:
            mk = fail if stage == 'final' else info
            self.notes.append(mk('drive', 'missing', f'{len(miss)} body channels (draw R/F) have no declared drive, and the names give '
                                 'no drive or no explicit sign for them: ' + ', '.join(f'{c} ({w})' for c, w in miss),
                                 channels=[c for c, _ in miss], details=[{'channel': c, 'what': w} for c, w in miss]))
        js = None
        self.reach = None  # the governor with R0's check hooks: reachability only
        self.fallback = False
        if governor not in ('lite', None):
            js = governor if governor != 'auto' else find_limits_js(getattr(limits, 'path', None))
            self.fallback = governor == 'auto' and js is None
        if js:
            start = {k: v for k, v in rig.part.items() if k in limits.channels}
            self.gov = R0Governor(limits, js, start, hooks='none')
            if hooks not in (None, 'none'):
                self.reach = R0Governor(limits, js, start, hooks=hooks)
                if not self.reach.hooks:
                    self.reach = None
            self.gov_name = 'R0 ' + js
            self.gov_info = {'kind': 'R0', 'limits_js': self.gov.js, 'limits_js_md5': self.gov.js_md5,
                             'limits_json': getattr(limits, 'path', None),
                             'hooks': self.reach.hooks if self.reach else [], 'hooks_module': self.reach.hooks_path if self.reach else None}
            moved = {k: (part[k], v) for k, v in self.gov.start.items() if k in part and abs(part[k] - v) > 1e-6}
            if moved:
                self.notes.append(fail('governor', 'art_not_legal', f'the governor moves P_art on {len(moved)} channels: '
                                       + ', '.join(f'{k} {a:g} -> {b:g}' for k, (a, b) in sorted(moved.items())[:8]),
                                       moved=moved))
        else:
            self.gov = Governor(limits, two_d=True)
            self.gov_name = 'lite'
            self.gov_info = {'kind': 'lite', 'fallback': self.fallback}
        self._joints = None
        self._cache = {}  # piece id -> (bone transforms key, warp): pieces that did not move are not re-warped

    def render(self, pose, stack=None, switches=None, **kw):
        kw.setdefault('cache', self._cache)
        return render(self.rig, self.dmap, pose, stack, switches, part=self.part, **kw)

    def sweep_range(self, cid):
        lo, hi = self.gov.range_of(cid)
        ch = self.limits.channels[cid]
        car = ch.carry()
        if car and any(d['mode'] in ('fore', 'depth') for d in self.dmap.get(cid, [])):
            lo, hi = max(lo, car[0]), min(hi, car[1])
        for d in self.dmap.get(cid, []):
            if d.get('carry'):
                lo, hi = max(lo, d['carry'][0]), min(hi, d['carry'][1])
        return lo, hi


def fail(check, kind, msg, **kw):
    d = {'check': check, 'kind': kind, 'msg': msg}
    d.update(kw)
    return d


def info(check, kind, msg, **kw):
    d = fail(check, kind, msg, **kw)
    d['level'] = 'info'
    return d


def _mask_of(F, k):
    return F.alpha_full(k) >= OPAQUE


def _disc(W, H, c, r):
    yy, xx = np.ogrid[:H, :W]
    return (xx + 0.5 - c[0]) ** 2 + (yy + 0.5 - c[1]) ** 2 <= r * r


# ---------------------------------------------------------------- joints: gaps and tears

def joint_sides(rig):
    """child bone -> (parent-side piece ids, child-side piece ids), body kinds only."""
    by_bone = {}
    for p in rig.pieces:
        if p.kind in BODY_KINDS:
            by_bone.setdefault(p.bone, []).append(p.id)
    out = {}
    for bid, b in rig.bones.items():
        if b.parent and bid in by_bone and b.parent in by_bone:
            out[bid] = (by_bone[b.parent], by_bone[bid])
    return out


def _disc_in(box, c, r, A=None):
    """Pixels of box within r of c; with A (2x2, the bone's posed linear map) the disc is carried by the bone
    (rotated, and foreshortened along the bone when it turns toward the viewer)."""
    X0, Y0, X1, Y1 = box
    yy, xx = np.ogrid[Y0:Y1, X0:X1]
    dx = xx + 0.5 - c[0]
    dy = yy + 0.5 - c[1]
    if A is None:
        return dx * dx + dy * dy <= r * r
    Ai = np.linalg.inv(A)
    u = Ai[0, 0] * dx + Ai[0, 1] * dy
    v = Ai[1, 0] * dx + Ai[1, 1] * dy
    return u * u + v * v <= r * r


def _union(F, ks, box):
    U = np.zeros((box[3] - box[1], box[2] - box[0]), bool)
    for k in ks:
        U |= F.mask_in(k, box)
    return U


def _around(F, c, r):
    return (int(max(np.floor(c[0] - r), 0)), int(max(np.floor(c[1] - r), 0)),
            int(min(np.ceil(c[0] + r) + 1, F.W)), int(min(np.ceil(c[1] + r) + 1, F.H)))


def measure_joints(ctx, F_rest):
    """Per joint: the largest disc round the pivot that one side covers alone at rest (the paint past the joint)."""
    rig = ctx.rig
    s = ctx.s
    out = {}
    notes = []
    for jid, (pa, ch) in joint_sides(rig).items():
        c = rig.bones[jid].pivot
        box = _around(F_rest, c, s.joint_rmax + 2)
        best = 0.0
        carrier = jid
        for side in (pa, ch):
            ks = [k for k in (F_rest.index(i) for i in side) if k >= 0]
            if not ks:
                continue
            U = _union(F_rest, ks, box)
            r = 0.0
            rr = 1.0
            while rr <= s.joint_rmax:
                D = _disc_in(box, c, rr)
                if D.sum() == 0 or (U & D).sum() / D.sum() < s.joint_cover:
                    break
                r = rr
                rr += 1.0
            if r > best:
                best = r
                carrier = rig.bones[jid].parent if side is pa else jid
        if best < s.joint_rmin:
            # spec §4.1.3: every piece is painted past its joint. Fail, then still sweep the joint with the disc the two
            # sides cover together at rest, so the gap that opens when it bends is reported with its pose.
            ks = [k for k in (F_rest.index(i) for i in pa + ch) if k >= 0]
            U = _union(F_rest, ks, box)
            r = 0.0
            rr = 1.0
            while rr <= s.joint_rmax:
                D = _disc_in(box, c, rr)
                if D.sum() == 0 or (U & D).sum() / D.sum() < s.joint_cover:
                    break
                r = rr
                rr += 1.0
            notes.append(fail('joint', 'no_overlap', f'joint {jid}: neither side is painted past the pivot (largest disc one side '
                              f'covers alone: {best:.0f} px)', joint=jid, pose={'library': 'P_art'}))
            if r < s.joint_rmin:
                continue
            best, carrier = r, rig.bones[jid].parent
        out[jid] = {'r': best, 'parent': pa, 'child': ch, 'carrier': carrier}
    return out, notes


def check_joints(ctx, F, joints):
    s = ctx.s
    found = []
    for jid, J in joints.items():
        kp = [k for k in (F.index(i) for i in J['parent']) if k >= 0]
        kc = [k for k in (F.index(i) for i in J['child']) if k >= 0]
        if not kp or not kc:
            continue
        c = F.posed.pivot[jid]
        r = max(J['r'] - 1.0, 1.0)  # one px in from the rest radius: antialiased edges re-sample when rotated
        # gap: the joint disc must stay covered
        A = F.posed.M[J.get('carrier', jid)][:, :2]  # the disc rides the side whose paint covers it
        box = _around(F, c, r * max(1.0, float(np.abs(A).sum(axis=1).max())) + 1)
        U = _union(F, kp + kc, box)
        D = _disc_in(box, c, r, A)
        n = D.sum()
        if n:
            cov = (U & D).sum() / n
            if cov < s.joint_cover:
                miss = D & ~U
                yx = np.argwhere(miss)
                found.append(fail('joint', 'gap', f'joint {jid}: {int(miss.sum())} px of the joint disc (r {r:.0f}) uncovered',
                                  joint=jid, px=int(miss.sum()), at=[float(yx[:, 1].mean() + box[0]), float(yx[:, 0].mean() + box[1])]))
        # separated: the two sides' pieces must stay one connected shape
        bb = F.box_of(kp + kc, 1)
        Ub = _union(F, kp + kc, bb)
        lab, nlab = ndimage.label(Ub, structure=EIGHT)
        if nlab > 1:
            sizes = ndimage.sum(np.ones_like(lab), lab, range(1, nlab + 1))
            big = [int(x) for x in sizes if x >= s.min_hole_px]
            if len(big) > 1:
                found.append(fail('joint', 'separated', f'joint {jid}: its pieces fall into {len(big)} separate parts',
                                  joint=jid, parts=big))
        # tear: no hole inside the two sides near the joint
        box3 = _around(F, c, max(3 * r, 8))
        sub = _union(F, kp + kc, box3)
        holes = ndimage.binary_fill_holes(sub) & ~sub
        if holes.any():
            hl, nh = ndimage.label(holes)
            for i in range(1, nh + 1):
                m = hl == i
                if m.sum() >= s.min_hole_px:
                    yx = np.argwhere(m)
                    found.append(fail('joint', 'tear', f'joint {jid}: a {int(m.sum())} px hole near the joint',
                                      joint=jid, px=int(m.sum()),
                                      at=[float(yx[:, 1].mean() + box3[0]), float(yx[:, 0].mean() + box3[1])]))
    return found


def body_components(F, min_px=4):
    ks = [k for k, L in enumerate(F.layers) if L[0].kind in BODY_KINDS]
    if not ks:
        return 0
    box = F.box_of(ks, 1)
    U = _union(F, ks, box)
    lab, n = ndimage.label(U, structure=EIGHT)
    if n == 0:
        return 0
    sizes = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))
    return int((sizes >= min_px).sum())


def check_components(F, n_rest):
    n = body_components(F)
    if n > n_rest:
        return [fail('joint', 'detached', f'the body falls into {n} parts (rest: {n_rest})', parts=n, rest=n_rest)]
    return []


# ---------------------------------------------------------------- draw order against depth

def check_zorder(ctx, F):
    """Where two pieces overlap visibly and one is clearly nearer (depth), the nearer must be on top."""
    s = ctx.s
    found = []
    L = F.layers
    boxes = []
    for k, (p, z, d, x0, y0, buf) in enumerate(L):
        boxes.append((x0, y0, x0 + buf.shape[1], y0 + buf.shape[0]))
    for a in range(len(L)):
        pa = L[a][0]
        if pa.kind == 'map':
            continue
        for b in range(a + 1, len(L)):  # b is drawn over a (sorted by z)
            pb = L[b][0]
            if pb.kind == 'map':
                continue
            ax0, ay0, ax1, ay1 = boxes[a]
            bx0, by0, bx1, by1 = boxes[b]
            ix0, iy0, ix1, iy1 = max(ax0, bx0), max(ay0, by0), min(ax1, bx1), min(ay1, by1)
            if ix1 <= ix0 or iy1 <= iy0:
                continue
            A = L[a][5][iy0 - ay0:iy1 - ay0, ix0 - ax0:ix1 - ax0, 3] >= OPAQUE
            B = L[b][5][iy0 - by0:iy1 - by0, ix0 - bx0:ix1 - bx0, 3] >= OPAQUE
            vis = (F.label[iy0:iy1, ix0:ix1] == b)
            bad = A & B & vis
            n = int(bad.sum())
            if n >= s.min_overlap_px:
                yx = np.argwhere(bad)
                q = (float(yx[:, 1].mean() + ix0), float(yx[:, 0].mean() + iy0))
                da = F.posed.depth_at(pa.bone, q) + pa.depth
                db = F.posed.depth_at(pb.bone, q) + pb.depth
                if da - db <= s.depth_tol_mm:
                    continue  # a is not clearly nearer than b where they meet: no rule broken
                found.append(fail('zorder', 'wrong_order',
                                  f'{pb.id} (depth {db:.0f} mm, z {L[b][1]}) is drawn over {pa.id} (depth {da:.0f} mm, z {L[a][1]}), '
                                  f'which is nearer, over {n} px',
                                  over=pb.id, under=pa.id, px=n, depth_over=round(db, 1), depth_under=round(da, 1),
                                  at=[float(yx[:, 1].mean() + ix0), float(yx[:, 0].mean() + iy0)]))
    return found


# ---------------------------------------------------------------- switches without rendering

def check_switch_rules(ctx):
    """Every z-switch and angle variant: hysteresis present and at least min_hysteresis_deg, the channel known, the
    firing angle reachable inside the swept range, and no toggling under the idle dither (± dither_deg about each
    firing point, 20 cycles, ART §5.13: idle sway and tremor at the joints)."""
    rig, lim, s = ctx.rig, ctx.limits, ctx.s
    found = []
    rules = []
    for p in rig.pieces:
        for d in p.zswitch:
            if d.get('channel') is None or 'at' not in d:
                continue  # a `when`-only switch follows its condition at once: no angle, no hysteresis
            rules.append(('zswitch', f'{p.id}:{d["channel"]}', d))
    for v in rig.variants:
        if v.get('pose'):
            continue
        rules.append(('variant', v['id'], v))
    for kind, name, d in rules:
        ch = d['channel']
        h = float(d.get('hysteresis') or 0)
        if h <= 0:
            found.append(fail('switch', 'no_hysteresis', f'{kind} {name}: no hysteresis, it will flicker', rule=name))
            continue
        if ch not in lim.channels:
            found.append(fail('switch', 'unknown_channel', f'{kind} {name}: channel {ch} is not in the limits table', rule=name))
            continue
        if lim.channels[ch].unit == 'deg' and h < s.min_hysteresis_deg:
            found.append(fail('switch', 'hysteresis_small', f'{kind} {name}: hysteresis {h:g}° is under {s.min_hysteresis_deg:g}°',
                              rule=name, hysteresis=h))
        lo, hi = ctx.sweep_range(ch)
        at = d['at']
        if isinstance(at, (list, tuple)):
            a0, a1 = at
            if a1 - a0 <= 2 * h:
                found.append(fail('switch', 'unreachable', f'{kind} {name}: band {at} is not wider than 2 x hysteresis {h}', rule=name))
            elif a1 - h < lo or a0 + h > hi:
                found.append(fail('switch', 'unreachable', f'{kind} {name}: band {at} lies outside the swept range [{lo}, {hi}]', rule=name))
            points = [a0 - h, a0 + h, a1 - h, a1 + h]
        else:
            at = float(at)
            below = d.get('dir') == 'below'
            need = at - h if below else at + h
            if (below and need < lo) or (not below and need > hi):
                found.append(fail('switch', 'unreachable',
                                  f'{kind} {name}: fires at {need:g}, outside the range [{lo:g}, {hi:g}]: the switch is never reached',
                                  rule=name))
            points = [at - h, at + h]
        # dither about each firing point, coming from either side: at most the one toggle that crossing it gives
        dz = s.dither_deg if lim.channels[ch].unit == 'deg' else 0.0
        if dz <= 0:
            continue
        worst = 0
        for f in points:
            for start in (f - 3 * dz, f + 3 * dz):
                sw = ZSwitch(None, d, start) if kind == 'zswitch' else VariantSwitch(d, start)
                sw.update(start)
                toggles = 0
                for i in range(40):  # 20 cycles
                    v = f + (dz if i % 2 == 0 else -dz)
                    before = sw.on
                    sw.update(v)
                    toggles += before != sw.on
                worst = max(worst, toggles)
        if worst > 1:
            found.append(fail('switch', 'flicker', f'{kind} {name}: toggles {worst} times under a ±{dz:g}° dither about its '
                              f'firing point (hysteresis {h:g}°)', rule=name, toggles=worst))
    return found


# ---------------------------------------------------------------- hidden parts at rest

def check_hidden_rest(ctx, stack=None):
    rig = ctx.rig
    found = []
    hidden = [p for p in rig.pieces if p.kind == 'hidden' or (p.rest_visible is False and p.kind not in ('variant', 'map'))]
    if not hidden:
        return [info('hidden', 'none', 'no hidden parts in this view')]
    for p in hidden:
        tex = rig.piece_texture(p)
        if float(tex[..., 3].max()) <= 0:
            found.append(fail('hidden', 'missing', f'hidden part {p.id} has no paint (all transparent on its page)', piece=p.id))
    F = ctx.render(dict(ctx.part), stack)
    # hidden paint clipped by a stencil counts after clipping (the mouth interior behind closed lips: 0 px); a clipped
    # piece whose stencil is not defined (face.stencils, or the splines it names) is a failure, never "closed"
    for name, (m, defined) in (getattr(F, 'stencils', None) or {}).items():
        if not defined:
            users = [p.id for p in rig.pieces if p.clip and p.clip.get('stencil') == name]
            found.append(fail('hidden', 'stencil_undefined', f'stencil {name!r} is not defined in face.stencils (or its splines '
                              f'are missing), but {", ".join(users)} clip to it', stencil=name, pieces=users))
    for p in hidden:
        k = F.index(p.id)
        if k < 0:
            continue
        # this one hidden piece's own contribution: the composite with it against the composite without it
        G = Frame(F.W, F.H)
        G.layers = [L for L in F.layers if L[0].id != p.id]
        _compose(G, rig.bg)
        diff = np.abs(F.rgb.astype(int) - G.rgb.astype(int)).max(axis=2)
        n = int((diff > 0).sum())
        if n:
            yx = np.argwhere(diff > 0)
            found.append(fail('hidden', 'visible_at_rest', f'hidden part {p.id} shows in {n} px of the rest composite',
                              piece=p.id, px=n, max_level=int(diff.max()),
                              at=[float(yx[:, 1].mean()), float(yx[:, 0].mean())]))
    # variant pieces must not draw at rest unless their switch is on there
    sw = SwitchState(rig, ctx.part)
    hide, shown = sw.hidden_by_variants(rig)
    for p in rig.pieces:
        if p.kind == 'variant' and p.id in shown and p.rest_visible is False:
            found.append(fail('hidden', 'variant_on_at_rest', f'variant piece {p.id} is switched on at P_art but marked restVisible false',
                              piece=p.id))
    return found


# ---------------------------------------------------------------- recomposite and art match

def paste_composite(ctx, stack=None):
    """Straight paste of every drawn piece's rect at its frameRect (texScale 2 averaged), 8-bit blend."""
    rig = ctx.rig
    sw = SwitchState(rig, ctx.part)
    hide, shown = sw.hidden_by_variants(rig)
    pieces = select_pieces(rig, stack, hide, shown)
    W, H = rig.frame
    stencils = {}
    if any(p.clip for p in pieces):
        stencils = getattr(ctx.render(dict(ctx.part), stack), 'stencils', {}) or {}
    order = sorted(range(len(pieces)), key=lambda k: (sw.z_of(pieces[k]), k))
    rgb = np.zeros((H, W, 3)) + np.asarray(rig.bg, float)
    for k in order:
        p = pieces[k]
        t = rig.piece_texture(p).astype(np.float64)
        s = p.tex_scale
        if s != 1:
            hh, ww = t.shape[0] // s, t.shape[1] // s
            t = t[:hh * s, :ww * s].reshape(hh, s, ww, s, 4).mean(axis=(1, 3))
        fx, fy, fw, fh = p.frame_rect
        x0, y0 = max(fx, 0), max(fy, 0)
        x1, y1 = min(fx + fw, W), min(fy + fh, H)
        if x1 <= x0 or y1 <= y0:
            continue
        tt = t[y0 - fy:y1 - fy, x0 - fx:x1 - fx]
        a = tt[..., 3:4]
        if p.clip and p.clip.get('stencil'):
            m, defined = stencils.get(p.clip['stencil'], (np.zeros((H, W), bool), False))
            if defined and p.clip.get('invert'):
                m = ~m
            a = a * m[y0:y1, x0:x1, None]
        src = np.round(tt[..., :3] * 255)
        sub = rgb[y0:y1, x0:x1]
        rgb[y0:y1, x0:x1] = np.clip(np.round(src * a + sub * (1 - a)), 0, 255)
    return rgb.astype(np.uint8)


def diffstat(a, b):
    d = np.abs(a.astype(int) - b.astype(int)).max(axis=2)
    return int(d.max()), int((d == 1).sum()), int((d >= 2).sum())


def check_recomposite(ctx, stack=None, reference=None, name='recomposite'):
    """At P_art: skinned render == straight paste (within 1 level, 0 px off by 2+); and == reference if given."""
    found = []
    F = ctx.render(dict(ctx.part), stack)
    P = paste_composite(ctx, stack)
    mx, n1, n2 = diffstat(F.rgb, P)
    if mx > ctx.s.recomp_max or n2:
        yx = np.argwhere(np.abs(F.rgb.astype(int) - P.astype(int)).max(axis=2) >= 2)
        found.append(fail(name, 'rest_mismatch', f'skinned rest render differs from the straight paste: max {mx}, {n2} px off by 2+',
                          max=mx, off1=n1, off2=n2, at=[float(yx[:, 1].mean()), float(yx[:, 0].mean())] if len(yx) else None))
    if reference is not None:
        if reference.shape[:2] != F.rgb.shape[:2]:
            found.append(fail(name, 'reference_size', f'reference is {reference.shape[1]}x{reference.shape[0]}, frame is {F.W}x{F.H}'))
        else:
            mx, n1, n2 = diffstat(F.rgb, reference)
            if mx > ctx.s.recomp_max or n2:
                found.append(fail(name, 'art_mismatch', f'rest composite differs from the reference: max {mx}, {n1} px off by 1, {n2} px off by 2+',
                                  max=mx, off1=n1, off2=n2))
    return found, F


def check_pivots(ctx, tol=1.0):
    P = forward(ctx.rig, ctx.dmap, dict(ctx.part), ctx.part)
    found = []
    for bid, b in ctx.rig.bones.items():
        d = float(np.hypot(*(P.pivot[bid] - b.pivot)))
        if d > tol:
            found.append(fail('pivots', 'off', f'bone {bid}: pivot projects {d:.2f} px from the rig file at P_art', bone=bid, px=d))
    return found


# ---------------------------------------------------------------- outfit poke-through

class PokeModel:
    """For one wardrobe stack: which skin each garment covers at rest, in each body piece's texture space."""

    def __init__(self, ctx, stack, F_rest=None):
        self.ctx = ctx
        self.stack = stack
        rig = ctx.rig
        F = F_rest or ctx.render(dict(ctx.part), stack)
        self.F_rest = F
        W, H = rig.frame
        e = ctx.s.poke_edge_px
        self.cover = {}     # body piece id -> HxWx1 float mask in its texture space
        self.under = {}     # garment piece id -> set of body piece ids it lies over at rest
        self.owner = {}     # body piece id -> garment ids covering it
        garments = [k for k, L in enumerate(F.layers) if L[0].kind == 'outfit']
        if not garments:
            return
        for kb, Lb in enumerate(F.layers):
            pb = Lb[0]
            if pb.kind == 'outfit' or pb.kind == 'hidden' or pb.kind == 'map':
                continue
            mb = F.alpha_full(kb) >= OPAQUE
            cov = np.zeros((H, W), bool)
            for kg in garments:
                if kg <= kb:
                    continue  # drawn under this body piece at rest: it does not cover it
                mg = F.alpha_full(kg) >= 0.99
                both = mb & mg
                if both.sum() >= ctx.s.min_overlap_px:
                    cov |= both
                    gid = F.layers[kg][0].id
                    self.under.setdefault(gid, set()).add(pb.id)
                    self.owner.setdefault(pb.id, set()).add(F.layers[kg][0].garment)
            if e > 0 and cov.any():
                # only skin the garment covers firmly: drop the garment's antialiased edge
                gm = np.zeros((H, W), bool)
                for kg in garments:
                    if kg > kb:
                        gm |= F.alpha_full(kg) >= 0.99
                cov &= ndimage.binary_erosion(gm, structure=EIGHT, iterations=e, border_value=1)
            if not cov.any():
                continue
            fx, fy, fw, fh = pb.frame_rect
            s = pb.tex_scale
            t = np.zeros((fh, fw), np.float32)
            x0, y0, x1, y1 = max(fx, 0), max(fy, 0), min(fx + fw, W), min(fy + fh, H)
            t[y0 - fy:y1 - fy, x0 - fx:x1 - fx] = cov[y0:y1, x0:x1]
            if s != 1:
                t = np.repeat(np.repeat(t, s, axis=0), s, axis=1)
            self.cover[pb.id] = t[..., None]

    def extras(self):
        return self.cover

    def check(self, F):
        """F must be rendered with extras=self.extras()."""
        ctx = self.ctx
        found = []
        if not self.cover and not self.under:
            return found
        for kb, Lb in enumerate(F.layers):
            pb = Lb[0]
            if pb.id not in self.cover:
                continue
            covered = F.extra_full(kb, 4) >= 0.5
            shows = covered & (F.label == kb)
            if shows.sum() >= ctx.s.poke_min_px:
                lab, n = ndimage.label(shows, structure=EIGHT)
                sizes = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))
                big = int(np.argmax(sizes)) + 1
                yx = np.argwhere(lab == big)
                if sizes.max() >= ctx.s.poke_min_px:
                    found.append(fail('poke', 'skin_through',
                                      f'{pb.id} shows through {"/".join(sorted(self.owner.get(pb.id, [])))}: {int(shows.sum())} px',
                                      piece=pb.id, garments=sorted(self.owner.get(pb.id, [])), px=int(shows.sum()),
                                      at=[float(yx[:, 1].mean()), float(yx[:, 0].mean())]))
        # sink: a body piece the garment lay over at rest is now drawn over the garment, and visible there
        for kg, Lg in enumerate(F.layers):
            pg = Lg[0]
            if pg.kind != 'outfit' or pg.id not in self.under:
                continue
            mg = F.alpha_full(kg) >= OPAQUE
            for bid in self.under[pg.id]:
                kb = F.index(bid)
                if kb < 0 or kb < kg:
                    continue
                bad = mg & (F.label == kb)
                n = int(bad.sum())
                if n >= ctx.s.poke_min_px:
                    yx = np.argwhere(bad)
                    q = (float(yx[:, 1].mean()), float(yx[:, 0].mean()))
                    pb = F.layers[kb][0]
                    if (F.posed.depth_at(pb.bone, q) + pb.depth) - (F.posed.depth_at(pg.bone, q) + pg.depth) > ctx.s.depth_tol_mm:
                        continue  # the body part has come in front of this garment (a knee lift over the waist): fine
                    found.append(fail('poke', 'garment_sinks',
                                      f'{pg.id} sinks under {bid} ({n} px): the skin it covered at rest is drawn over it',
                                      piece=pg.id, body=bid, px=n, at=[float(yx[:, 1].mean()), float(yx[:, 0].mean())]))
        return found


def check_garment_bones(ctx):
    """Every garment piece rides the bones of the skin under it (spec §4.7)."""
    rig = ctx.rig
    found = []
    body_bones = {}
    for p in rig.pieces:
        if p.kind != 'outfit':
            body_bones.setdefault(p.bone, set()).update(p.skin_bones)
    for p in rig.pieces:
        if p.kind != 'outfit':
            continue
        if p.bone not in rig.bones:
            found.append(fail('outfit', 'bone', f'{p.id}: rides unknown bone {p.bone}', piece=p.id))
        for b in p.skin_bones:
            if b not in rig.bones:
                found.append(fail('outfit', 'bone', f'{p.id}: skinned to unknown bone {b}', piece=p.id))
    return found
