"""W2 part 2, step 2 (runs on Pod B in /root/art/venv): fit the open base mesh to his numbers.

Inputs (on the pod, under /root/art/proxy/in): target_mask.png and gate_mask.png (1-bit masks measured here in
code from the picked art: his clothed outline minus fabric), anchors.json (A1 rows and pivots), the open base mesh
(MakeHuman CC0 base.obj) and the MPFB game-engine rig + weights (CC0). No art image is used or present on the pod.

Method:
  1. base mesh -> image px units (x right, y up internally, z toward the viewer); helper and joint cubes get the
     weights of their nearest body vertex;
  2. vertical piecewise remap of the rest mesh to his rows (crown, chin, shoulder joint, crotch, knee, ankle, sole);
     arm vertices follow their shoulder rigidly so the arms are not sheared; head scaled isotropically;
  3. bone lengths fitted in the rest pose to the A1 pivots (clavicle, upper arm, forearm, hand, thigh, shin, foot);
  4. forward kinematics: each bone rotated (about its head) so its tail lands on the A1 pivot in the front view;
     forearm pronation set so the back of the hand faces the viewer (thumb medial, spec 70-90 deg);
  5. width fit in the posed front view: per-row run matching for torso + legs (x maps smoothed over rows), per-axis
     run matching for the arms; depth scaled with width (limbs 1:1, torso 0.6), tagged E;
  6. the fitted posed mesh is taken back to the rest pose by inverse skinning, then re-posed for every pose.
Outputs: /root/art/proxy/fit/{rest.npz, pose_front.npz, pose_hiphand.npz, fit_report.json, *.ply}
"""
import json, time, sys, os
import numpy as np, cv2
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d, minimum_filter1d, maximum_filter1d
import scipy.sparse as sp
SMOOTH_ITERS = 300
ENV, ENV_SIG = 2, 2.5      # rows: half-window of the inward envelope and its smoothing (leg / torso width maps)

T0 = time.time()
R = '/root/art/proxy'
D = '/root/art/mpfb2/src/mpfb/data'
OUT = f'{R}/fit'
os.makedirs(OUT, exist_ok=True)
A = json.load(open(f'{R}/in/anchors.json'))
TGT = cv2.imread(f'{R}/in/target_mask.png', 0) > 127
GATE = cv2.imread(f'{R}/in/gate_mask.png', 0) > 127
H, W = TGT.shape
CX = 950.5
P_M = 1448.1            # px per metre (A1: 1.4481 px/mm)
ROWS = A['rows']; PIV = A['pivots']
SOLE = float(json.load(open(f'{R}/in/target.json'))['barefoot_sole_row'])
LOG = []
_c = TGT[:, int(CX) - 1:int(CX) + 2].all(1)
CROTCH = float(next(y for y in range(1400, 1700) if not _c[y]))   # top of the leg gap in the target (centre column)


def log(*a):
    s = ' '.join(str(x) for x in a)
    LOG.append(s); print(s, flush=True)


# ---------------------------------------------------------------- 1. load
V = []; F = []; FG = []; cur = None
for line in open(f'{R}/base.obj'):
    if line.startswith('v '):
        V.append([float(t) for t in line.split()[1:4]])
    elif line.startswith('g '):
        cur = line.split()[1]
    elif line.startswith('f '):
        F.append([int(t.split('/')[0]) - 1 for t in line.split()[1:]]); FG.append(cur)
V = np.array(V, np.float64)
groups = {}
for f, g in zip(F, FG):
    groups.setdefault(g, set()).update(f)
body_faces = [f for f, g in zip(F, FG) if g == 'body']
tris = []
for f in body_faces:
    for i in range(1, len(f) - 1):
        tris.append([f[0], f[i], f[i + 1]])
TRI = np.array(tris, np.int64)
body_idx = np.array(sorted(groups['body']))
is_body = np.zeros(len(V), bool); is_body[body_idx] = True
log('verts', len(V), 'body verts', len(body_idx), 'tris', len(TRI))

rig = json.load(open(f'{D}/rigs/standard/rig.game_engine.json'))
wj = json.load(open(f'{D}/rigs/standard/weights.game_engine.json'))['weights']
BONES = [b for b in rig]
BI = {b: i for i, b in enumerate(BONES)}
NB = len(BONES)
Wt = np.zeros((len(V), NB), np.float64)
for b, lst in wj.items():
    if b in BI:
        for vi, w in lst:
            Wt[int(vi), BI[b]] += w
s = Wt.sum(1)
ok = s > 1e-6
Wt[ok] /= s[ok, None]
# helper / joint verts: weights of the nearest weighted body vertex
wb = body_idx[ok[body_idx]]
tree = cKDTree(V[wb])
miss = np.flatnonzero(~ok)
_, nn = tree.query(V[miss])
Wt[miss] = Wt[wb[nn]]
# two levels of midpoint subdivision of the body (shape unchanged; finer silhouette steps); weights averaged
for _lvl in range(2):
    _e = np.sort(np.concatenate([TRI[:, [0, 1]], TRI[:, [1, 2]], TRI[:, [2, 0]]]), 1)
    _ue, _inv = np.unique(_e, axis=0, return_inverse=True)
    _mid = len(V) + np.arange(len(_ue))
    V = np.concatenate([V, 0.5 * (V[_ue[:, 0]] + V[_ue[:, 1]])])
    Wt = np.concatenate([Wt, 0.5 * (Wt[_ue[:, 0]] + Wt[_ue[:, 1]])])
    _inv = _inv.reshape(3, -1)
    m01, m12, m20 = _mid[_inv[0]], _mid[_inv[1]], _mid[_inv[2]]
    a_, b_, c_ = TRI[:, 0], TRI[:, 1], TRI[:, 2]
    TRI = np.concatenate([np.stack([a_, m01, m20], 1), np.stack([m01, b_, m12], 1), np.stack([m20, m12, c_], 1),
                          np.stack([m01, m12, m20], 1)])
    body_idx = np.concatenate([body_idx, _mid])
    is_body = np.zeros(len(V), bool); is_body[body_idx] = True
log('subdivided: verts', len(V), 'tris', len(TRI))
PARENT = {b: rig[b]['parent'] or None for b in BONES}
ORDER = []
def _add(b):
    if b in ORDER:
        return
    if PARENT[b]:
        _add(PARENT[b])
    ORDER.append(b)
for b in BONES:
    _add(b)
CHILDREN = {b: [c for c in BONES if PARENT[c] == b] for b in BONES}


def subtree(b):
    out = [b]
    for c in CHILDREN[b]:
        out += subtree(c)
    return out


def wsum(names):
    return Wt[:, [BI[n] for n in names]].sum(1)


def jpos(Vx, spec):
    st = spec['strategy']
    if st == 'CUBE':
        idx = sorted(groups[spec['cube_name']])
        return Vx[idx].mean(0)
    if st == 'MEAN':
        return Vx[spec['vertex_indices']].mean(0)
    if st == 'VERTEX':
        return Vx[spec['vertex_index']]
    raise ValueError(st)


def skeleton(Vx):
    return {b: (jpos(Vx, rig[b]['head']), jpos(Vx, rig[b]['tail'])) for b in BONES}


# ---------------------------------------------------------------- 2. to px, vertical remap
# OBJ: y up, z toward the viewer, +x = his left = image right.  Internal: X = image x, Y = up (= -image y), Z = toward viewer
yb = V[body_idx, 1]
k0 = (SOLE - ROWS['crown_skull_top']['y']) / (yb.max() - yb.min())
P = np.empty_like(V)
P[:, 0] = CX + k0 * V[:, 0]
P[:, 1] = -ROWS['crown_skull_top']['y'] - k0 * (yb.max() - V[:, 1])
P[:, 2] = k0 * V[:, 2]
iy = lambda Y: -Y           # internal up-y -> image row


def landmarks(Px):
    sk = skeleton(Px)
    wh = Wt[:, BI['head']]
    pb = Px[body_idx]
    crown = -pb[:, 1].max()
    hb = body_idx[(wh[body_idx] > 0.8) & (np.abs(Px[body_idx, 0] - CX) < 8) & (Px[body_idx, 2] > sk['head'][0][2])]
    chin = -Px[hb, 1].min()
    sh = -(sk['upperarm_r'][0][1] + sk['upperarm_l'][0][1]) / 2
    cz = body_idx[np.abs(Px[body_idx, 0] - CX) < 3]
    tl = wsum(['pelvis', 'spine_01', 'thigh_l', 'thigh_r'])
    cz = cz[tl[cz] > 0.5]
    crotch = -Px[cz, 1].min()
    knee = -(sk['calf_r'][0][1] + sk['calf_l'][0][1]) / 2
    ankle = -(sk['foot_r'][0][1] + sk['foot_l'][0][1]) / 2
    sole = -pb[:, 1].min()
    return dict(crown=crown, chin=chin, shoulder=sh, crotch=crotch, knee=knee, ankle=ankle, sole=sole)


lm0 = landmarks(P)
log('base landmarks (rows, uniform scale)', {k: round(v, 1) for k, v in lm0.items()})
tg_rows = dict(crown=ROWS['crown_skull_top']['y'], chin=ROWS['chin']['y'],
               shoulder=(PIV['upperArm_R']['y'] + PIV['upperArm_L']['y']) / 2, crotch=CROTCH,
               knee=ROWS['knee']['y'], ankle=ROWS['ankle']['y'], sole=SOLE)
keys = ['crown', 'chin', 'shoulder', 'crotch', 'knee', 'ankle', 'sole']
src = np.array([lm0[k] for k in keys]); dst = np.array([tg_rows[k] for k in keys])
assert np.all(np.diff(src) > 0), src


def remap_row(r):
    r = np.asarray(r, float)
    out = np.interp(r, src, dst)
    lo = r < src[0]; hi = r > src[-1]
    out[lo] = dst[0] + (r[lo] - src[0]) * (dst[1] - dst[0]) / (src[1] - src[0])
    out[hi] = dst[-1] + (r[hi] - src[-1]) * (dst[-1] - dst[-2]) / (src[-1] - src[-2])
    return out


arm_names = [b for b in BONES if any(b.startswith(p) for p in ('upperarm', 'lowerarm', 'hand', 'thumb', 'index', 'middle', 'ring', 'pinky'))]
a_w = wsum(arm_names)
sk0 = skeleton(P)
newrow = remap_row(iy(P[:, 1]))
d_all = -newrow - P[:, 1]
for side in ('l', 'r'):
    shY = sk0[f'upperarm_{side}'][0][1]
    d_sh = -remap_row([iy(shY)])[0] - shY
    sel = (P[:, 0] - CX) * (1 if side == 'l' else -1) > 0
    d_all[sel] = (1 - a_w[sel]) * d_all[sel] + a_w[sel] * d_sh
P[:, 1] += d_all
# head: isotropic (x and z scaled like its rows) about the head joint
fh = (dst[1] - dst[0]) / (src[1] - src[0])
hw = Wt[:, BI['head']]
hj = skeleton(P)['head'][0]
P[:, 0] += hw * (fh - 1) * (P[:, 0] - hj[0])
P[:, 2] += hw * (fh - 1) * (P[:, 2] - hj[2])
log('head factor', round(fh, 4), 'k0 px/dm', round(k0, 3))
lm1 = landmarks(P)
log('after remap', {k: round(v, 1) for k, v in lm1.items()})


# ---------------------------------------------------------------- 3. bone lengths (rest)
def stretch(Px, bone, lam, tip_only=False):
    """Lengthen `bone` by lam along its axis; descendants follow; weight-blended."""
    sk = skeleton(Px)
    h, t = sk[bone]
    ax = t - h; L = np.linalg.norm(ax); u = ax / L
    tt = np.clip(((Px - h) @ u) / L, 0, 1)
    w = wsum(subtree(bone))
    return Px + (w * (lam - 1) * L * tt)[:, None] * u[None, :]


def scale_about(Px, bone, lam):
    """Isotropic scale of the subtree of `bone` about its head (hand + fingers)."""
    h = skeleton(Px)[bone][0]
    w = wsum(subtree(bone))
    return Px + (w * (lam - 1))[:, None] * (Px - h)


def piv2(name):
    return np.array([PIV[name]['x'], -PIV[name]['y']])


TARGET2D = {
    'clavicle_r': piv2('upperArm_R'), 'clavicle_l': piv2('upperArm_L'),
    'upperarm_r': piv2('forearm_R'), 'upperarm_l': piv2('forearm_L'),
    'lowerarm_r': piv2('hand_R'), 'lowerarm_l': piv2('hand_L'),
    'thigh_r': piv2('shin_R'), 'thigh_l': piv2('shin_L'),
    'calf_r': piv2('foot_R'), 'calf_l': piv2('foot_L'),
}
CHAINS = [['clavicle_r', 'upperarm_r', 'lowerarm_r'], ['clavicle_l', 'upperarm_l', 'lowerarm_l'],
          ['thigh_r', 'calf_r'], ['thigh_l', 'calf_l']]


DEPTH_DEG = {'clavicle_r': None, 'clavicle_l': None, 'upperarm_r': 0.0, 'upperarm_l': 0.0,
             'lowerarm_r': 15.0, 'lowerarm_l': 15.0, 'thigh_r': None, 'thigh_l': None, 'calf_r': None, 'calf_l': None}
# None = keep the rest bone's own angle to the image plane; a number = degrees toward the viewer (E: not seen in art)


def bone_depth_angle(Px, b):
    if DEPTH_DEG[b] is not None:
        return np.radians(DEPTH_DEG[b])
    h, t = skeleton(Px)[b]
    v = t - h
    return np.arctan2(v[2], np.linalg.norm(v[:2]))


def fit_lengths(Px):
    """Rest-pose bone lengths so that each bone, posed at its depth angle, projects from its (target) head onto
    its A1 pivot: L3 = d2 / cos(depth angle)."""
    for chain in CHAINS:
        for i, b in enumerate(chain):
            h, t = skeleton(Px)[b]
            h2 = h[:2] if i == 0 else TARGET2D[chain[i - 1]]
            d2 = np.linalg.norm(TARGET2D[b] - h2)
            L3 = d2 / np.cos(bone_depth_angle(Px, b))
            Px = stretch(Px, b, L3 / np.linalg.norm(t - h))
    return Px


REST_PRE = P.copy()
P = fit_lengths(P)
for side in 'rl':
    sk = skeleton(P); an = sk[f'foot_{side}'][0]
    wf = wsum(subtree(f'foot_{side}'))
    fv = np.flatnonzero((wf > 0.5) & is_body)
    low = -P[fv, 1].max() if False else -(P[fv, 1].min())
    lam = (SOLE - (-an[1])) / (low - (-an[1]))
    P[:, 1] = P[:, 1] + wf * (lam - 1) * (P[:, 1] - an[1])
    log(f'foot {side}: sole row {low:.1f} -> x{lam:.3f} about the ankle')
# hands: wrist to the longest fingertip = A1's (fingers 'tips' farthest from the wrist pivot)
for side, S in (('r', 'R'), ('l', 'L')):
    wr = piv2(f'hand_{S}')
    tips = np.array(A['fingers'][S]['tips'], float); tips[:, 1] *= -1
    want = np.linalg.norm(tips - wr, axis=1).max()
    sk = skeleton(P)
    tip = sk[f'middle_03_{side}'][1]
    have = np.linalg.norm(tip - sk[f'hand_{side}'][0])
    P = scale_about(P, f'hand_{side}', want / have)
    log(f'hand {side}: wrist-to-tip want {want:.1f} have {have:.1f} -> x{want / have:.3f}')

REST0 = P.copy()   # fitted rest (lengths, rows), before widths
DANG = {b: bone_depth_angle(REST_PRE, b) for b in DEPTH_DEG}


# ---------------------------------------------------------------- 4. posing (LBS with world rotations about heads)
def rotmat(axis, ang):
    axis = np.asarray(axis, float); axis = axis / (np.linalg.norm(axis) + 1e-12)
    K = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
    return np.eye(3) + np.sin(ang) * K + (1 - np.cos(ang)) * K @ K


def rot_between(a, b):
    a = a / np.linalg.norm(a); b = b / np.linalg.norm(b)
    v = np.cross(a, b); c = a @ b
    if np.linalg.norm(v) < 1e-9:
        return np.eye(3)
    return rotmat(v, np.arctan2(np.linalg.norm(v), c))


def pose_mats(rest_sk, local):
    """local: bone -> 3x3 rotation applied about the bone's head, in world axes, after the parent's transform.
    Returns bone -> (Rw, tw): posed = Rw @ rest + tw."""
    G = {}
    for b in ORDER:
        h = rest_sk[b][0]
        Rl = local.get(b, np.eye(3))
        if PARENT[b]:
            Rp, tp = G[PARENT[b]]
        else:
            Rp, tp = np.eye(3), np.zeros(3)
        hp = Rp @ h + tp           # head after the parent's motion
        Rw = Rl @ Rp
        tw = hp - Rw @ h
        G[b] = (Rw, tw)
    return G


def skin(Px, G):
    out = np.zeros_like(Px)
    for b, (Rw, tw) in G.items():
        w = Wt[:, BI[b]]
        nz = w > 0
        if nz.any():
            out[nz] += w[nz, None] * (Px[nz] @ Rw.T + tw)
    return out


def skin_mats(G):
    M = np.zeros((len(Wt), 3, 4))
    for b, (Rw, tw) in G.items():
        w = Wt[:, BI[b]]
        M += w[:, None, None] * np.concatenate([Rw, tw[:, None]], 1)[None]
    return M


def unskin(Pp, G):
    M = skin_mats(G)
    Rm = M[:, :, :3]; t = M[:, :, 3]
    return np.einsum('nij,nj->ni', np.linalg.inv(Rm), Pp - t)


def posed_joints(rest_sk, G):
    return {b: (G[b][0] @ rest_sk[b][0] + G[b][1], G[b][0] @ rest_sk[b][1] + G[b][1]) for b in BONES}


def solve_front(Px, pron_deg=80.0, extra=None):
    """Rotations so that every chain joint lands on its A1 pivot (front view), keeping each bone's depth offset."""
    rs = skeleton(Px)
    local = {}
    for chain in CHAINS:
        for b in chain:
            G = pose_mats(rs, local)
            h, t = posed_joints(rs, G)[b]
            cur = t - h
            tgt2 = TARGET2D[b] - h[:2]
            L = np.linalg.norm(cur)
            ang = DANG[b]
            want = np.array([tgt2[0], tgt2[1], 0.0]); want[:2] *= L * np.cos(ang) / np.linalg.norm(tgt2)
            want[2] = L * np.sin(ang)
            local[b] = rot_between(cur, want) @ local.get(b, np.eye(3))
    # feet keep their rest orientation (soles level) whatever the leg angles
    for side in 'rl':
        G = pose_mats(rs, local)
        local[f'foot_{side}'] = G[f'calf_{side}'][0].T
    # hands continue the forearm line (the art's hands hang on with the fingers down and out)
    for side in ('r', 'l'):
        G = pose_mats(rs, local)
        pj = posed_joints(rs, G)
        fa = pj[f'lowerarm_{side}'][1] - pj[f'lowerarm_{side}'][0]
        hd = pj[f'hand_{side}'][1] - pj[f'hand_{side}'][0]
        local[f'hand_{side}'] = rot_between(hd, fa) @ local.get(f'hand_{side}', np.eye(3))
        # pronation: twist forearm (half) and hand (half) about the forearm axis so the thumb points medial-forward
        G = pose_mats(rs, local); pj = posed_joints(rs, G)
        ax = pj[f'lowerarm_{side}'][1] - pj[f'lowerarm_{side}'][0]; ax /= np.linalg.norm(ax)
        th = pj[f'thumb_01_{side}'][1] - pj[f'hand_{side}'][0]
        th = th - (th @ ax) * ax; th /= np.linalg.norm(th)
        medial = np.array([1.0 if side == 'r' else -1.0, 0, 0]); medial -= (medial @ ax) * ax; medial /= np.linalg.norm(medial)
        fwd = np.array([0, 0, 1.0]); fwd -= (fwd @ ax) * ax; fwd /= np.linalg.norm(fwd)
        phi = np.radians(pron_deg)
        want = np.cos(phi) * fwd + np.sin(phi) * medial
        ang = np.arctan2(np.cross(th, want) @ ax, th @ want)
        local[f'lowerarm_{side}'] = rotmat(ax, ang * 0.5) @ local[f'lowerarm_{side}']
        # the hand gets the other half (its head is the wrist, on the axis)
        local[f'hand_{side}'] = rotmat(ax, ang * 0.5) @ local[f'hand_{side}']
    if extra:
        for b, Rm in extra.items():
            local[b] = Rm @ local.get(b, np.eye(3))
    return local


# ---------------------------------------------------------------- raster helpers
def raster(Pp, tri_sel=None, scale=1):
    m = np.zeros((H * scale, W * scale), np.uint8)
    xy = np.stack([Pp[:, 0], -Pp[:, 1]], 1) * 4 * scale
    xy = np.round(xy).astype(np.int32)
    T = TRI if tri_sel is None else TRI[tri_sel]
    for t in T:
        cv2.fillConvexPoly(m, xy[t], 1, lineType=cv2.LINE_8, shift=2)
    return m.astype(bool)


dom = np.argmax(Wt, 1)
def tri_group(names):
    ids = [BI[n] for n in names]
    v = np.isin(dom, ids)
    return v[TRI].sum(1) >= 2


TL_NAMES = ['pelvis', 'spine_01', 'spine_02', 'spine_03', 'clavicle_l', 'clavicle_r', 'neck_01', 'thigh_l', 'thigh_r',
            'calf_l', 'calf_r', 'foot_l', 'foot_r', 'ball_l', 'ball_r', 'Root']
ARM = {s: [f'upperarm_{s}', f'lowerarm_{s}'] for s in ('r', 'l')}
HAND = {s: [b for b in arm_names if b.endswith('_' + s) and not b.startswith(('upperarm', 'lowerarm'))] for s in ('r', 'l')}
tri_TL = tri_group(TL_NAMES)
tri_arm = {s: tri_group(ARM[s]) for s in 'rl'}
tri_hand = {s: tri_group(HAND[s]) for s in 'rl'}
tri_head = tri_group(['head'])
tri_leg = {s: tri_group([f'thigh_{s}', f'calf_{s}', f'foot_{s}', f'ball_{s}']) for s in 'rl'}
w_TL = wsum(TL_NAMES); w_arm = {s: wsum(ARM[s]) for s in 'rl'}
legR = wsum(['thigh_r', 'calf_r', 'foot_r', 'ball_r']); legL = wsum(['thigh_l', 'calf_l', 'foot_l', 'ball_l'])


def runs_of(row):
    r = np.flatnonzero(np.diff(np.r_[0, row.astype(np.int8), 0]))
    return [(a, b - 1) for a, b in zip(r[::2], r[1::2]) if b - a >= 2]


# ---------------------------------------------------------------- 5. width fit (posed front)
def width_fit(Pp, iters=4):
    """Pp: posed front vertices. Returns the width-fitted posed vertices."""
    Pp = Pp.copy()
    report = []
    for it in range(iters):
        mTL = raster(Pp, tri_TL); mA = {s: raster(Pp, tri_arm[s]) for s in 'rl'}
        mLeg = {s: raster(Pp, tri_leg[s]) for s in 'rl'}
        mH = {s: raster(Pp, tri_hand[s]) for s in 'rl'}
        armany = mA['r'] | mA['l'] | mH['r'] | mH['l']
        y0, y1 = 420, int(min(H - 1, SOLE))
        nrow = H
        # per row: maps for the torso run (sides scaled about CX) and per leg run (affine)
        sR = np.full(nrow, np.nan); sL = np.full(nrow, np.nan)          # torso side scales about CX
        legE = {s: np.full((nrow, 4), np.nan) for s in 'rl'}            # proxy a, b and target A, B per row
        for y in range(y0, y1):
            pr = runs_of(mTL[y]); tr = runs_of(TGT[y] & ~(armany[y] & ~mTL[y]))
            if not pr or not tr:
                continue
            ext = lambda rr: (rr[0][0], rr[-1][1])
            # torso rows (above the crotch): one proxy run containing CX
            pc = [r for r in pr if r[0] <= CX <= r[1]]
            tc = [r for r in tr if r[0] <= CX <= r[1]]
            if y < CROTCH - 2 and pc and tc:
                a, b = pc[0]; A_, B_ = tc[0]
                # merged with the arms in the target (or the proxy arm sits in the scan) -> unconstrained side
                okR = not armany[y, max(A_ - 2, 0):a].any() and a - A_ > -60
                okL = not armany[y, b:min(B_ + 3, W)].any() and B_ - b > -60
                if okR and CX - a > 20:
                    sR[y] = (CX - A_ - 0.5) / (CX - a)
                if okL and b - CX > 20:
                    sL[y] = (B_ - 0.5 - CX) / (b - CX)
                if y < 494:                                   # under the jaw: only ever narrower (hair is not body)
                    sR[y] = min(sR[y], 1.0) if not np.isnan(sR[y]) else np.nan
                    sL[y] = min(sL[y], 1.0) if not np.isnan(sL[y]) else np.nan
            elif y >= CROTCH - 2:
                # legs: pick the proxy runs that hold each leg's centre
                for side in 'rl':
                    prs = runs_of(mLeg[side][y])
                    if not prs:
                        continue
                    p = max(prs, key=lambda r: r[1] - r[0])
                    # matching target run: largest overlap
                    best = None; bo = 0
                    for t in tr:
                        o = min(p[1], t[1]) - max(p[0], t[0])
                        if o > bo:
                            best, bo = t, o
                    if best is None:
                        continue
                    A_, B_ = best
                    # one target run across both legs (thighs touching): split it at the centre line
                    if A_ < CX < B_:
                        A_, B_ = (A_, CX) if side == 'r' else (CX, B_)
                    a, b = p
                    if b - a < 10:
                        continue
                    legE[side][y] = (a, b, A_, B_)
        # fill and smooth over rows
        def fill(v, sig=2, clip_max=True):
            idx = np.flatnonzero(~np.isnan(v))
            if len(idx) == 0:
                return np.ones_like(v)
            raw = np.interp(np.arange(len(v)), idx, v[idx])     # constant beyond the ends, linear between
            # inward envelope over +-ENV rows, then smoothed: fabric wrinkle notches no longer print as bands
            out = gaussian_filter1d(minimum_filter1d(raw, 2 * ENV + 1, mode='nearest'), ENV_SIG)
            # never wider than the row's own target (smoothing must not push the body out of the outline)
            if clip_max:
                out[idx] = np.minimum(out[idx], v[idx])
            return out
        GAPTOP = int(ROWS['arm_torso_gap_top']['y'])
        for arr in (sR, sL):
            below_ok = np.flatnonzero(~np.isnan(arr[GAPTOP:GAPTOP + 60]))
            if len(below_ok):
                arr[560:GAPTOP] = arr[GAPTOP + below_ok[0]]
        sRf = fill(sR); sLf = fill(sL)
        lm = {}
        for s in 'rl':
            E = legE[s]
            ok = ~np.isnan(E[:, 0])
            TA = E[:, 2].copy(); TB = E[:, 3].copy()
            idx = np.flatnonzero(ok)
            if len(idx) == 0:
                lm[s] = (np.ones(nrow), np.zeros(nrow)); continue
            TAs = gaussian_filter1d(maximum_filter1d(np.interp(np.arange(nrow), idx, TA[idx]), 2 * ENV + 1, mode='nearest'), ENV_SIG)
            TBs = gaussian_filter1d(minimum_filter1d(np.interp(np.arange(nrow), idx, TB[idx]), 2 * ENV + 1, mode='nearest'), ENV_SIG)
            TAs[idx] = np.maximum(TAs[idx], TA[idx]) + 0.5; TBs[idx] = np.minimum(TBs[idx], TB[idx]) - 0.5
            pa = np.interp(np.arange(nrow), idx, E[idx, 0]); pb = np.interp(np.arange(nrow), idx, E[idx, 1])
            sc = (TBs - TAs) / np.maximum(pb - pa, 1.0)
            lm[s] = (sc, TAs - sc * pa)
        # apply to TL-weighted verts by their image row
        ry = np.clip(np.round(-Pp[:, 1]).astype(int), 0, H - 1)
        X = Pp[:, 0]
        below = ry >= CROTCH - 2
        newX = X.copy()
        # torso: scale about CX per side
        sc = np.where(X < CX, sRf[ry], sLf[ry])
        nt = CX + (X - CX) * sc
        # legs: affine per leg (side by weights; pelvis verts below the crotch go with the nearer leg)
        lr = np.where(legR + legL > 0.3, legR >= legL, X < CX)
        nl = np.where(lr, lm['r'][0][ry] * X + lm['r'][1][ry], lm['l'][0][ry] * X + lm['l'][1][ry])
        newX = np.where(below, nl, nt)
        # blend across the crotch row so the torso and legs meet without a step
        tb = np.clip((ry - (CROTCH - 40)) / 40.0, 0, 1)
        newX = np.where((ry > CROTCH - 40) & (ry < CROTCH - 2), (1 - tb) * nt + tb * nl, newX)
        hd = Wt[:, BI['head']]
        ramp = np.clip((ry - 400) / 20.0, 0, 1)
        wt = np.clip((np.clip(w_TL, 0, 1) + hd) * ramp, 0, 1)
        dx = (newX - X) * wt
        # depth with width: torso 0.6, legs 1.0, about each row's depth centre (per leg below the crotch)
        sx = np.where(below, np.where(lr, lm['r'][0][ry], lm['l'][0][ry]), sc)
        kap = np.where(below, 1.0, 0.6)
        zc = np.zeros(len(Pp))
        tlv = np.flatnonzero(wt > 0.5)
        for side_mask in (below & lr, below & ~lr, ~below):
            sel = tlv[side_mask[tlv]]
            if len(sel) == 0:
                continue
            bins = ry[sel] // 20
            for bb in np.unique(bins):
                ss = sel[bins == bb]
                zc_v = 0.5 * (Pp[ss, 2].min() + Pp[ss, 2].max())
                zc[ss] = zc_v
        allz = np.flatnonzero(wt > 0)
        # verts with small TL weight: use the depth centre of their row band from the torso
        dz = (1 + kap * (sx - 1) - 1) * (Pp[:, 2] - zc) * wt
        dz[wt <= 0.5] = 0
        Pp[:, 0] += dx; Pp[:, 2] += dz
        # ---- arms: per-axis run matching in the arm's own frame
        for s in 'rl':
            for b in ARM[s]:
                pass
        arm_rep = arm_fit(Pp)
        Pp = arm_rep['P']
        Pp, top_rep = top_fit(Pp)
        valid = (~np.isnan(sR)).sum() + (~np.isnan(sL)).sum()
        report.append(dict(it=it, torso_rows_constrained=int(valid),
                           sR_range=[float(np.nanmin(sR)), float(np.nanmax(sR))] if valid else None,
                           arm=arm_rep['stats'], top=top_rep))
        log('width iter', it, report[-1])
    return Pp, report


JOINTS = None  # set before width_fit: posed joints
_outside = (~TGT).astype(np.uint8)
_dist_o, _lab_o = cv2.distanceTransformWithLabels(_outside, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
_zy, _zx = np.nonzero(_outside == 0)
_lab_xy = np.zeros((_lab_o.max() + 1, 2)); _lab_xy[_lab_o[_zy, _zx]] = np.stack([_zx, _zy], 1)


def snap_inside(Pp):
    """Any body vertex (hands excepted) that projects outside the target is moved, in the image plane only, to the
    nearest target pixel and 0.7 px further in. Depth is unchanged."""
    hand_w = wsum(HAND['r'] + HAND['l'])
    x = Pp[:, 0]; y = -Pp[:, 1]
    xi = np.clip(np.round(x).astype(int), 0, W - 1); yi = np.clip(np.round(y).astype(int), 0, H - 1)
    out = (~TGT[yi, xi]) & is_body & (hand_w < 0.5)
    idx = np.flatnonzero(out)
    q = _lab_xy[_lab_o[yi[idx], xi[idx]]]
    v = q - np.stack([x[idx], y[idx]], 1)
    nv = v / (np.linalg.norm(v, axis=1, keepdims=True) + 1e-9)
    q = q + 1.2 * nv
    Pp = Pp.copy()
    Pp[idx, 0] = q[:, 0]; Pp[idx, 1] = -q[:, 1]
    return Pp, int(len(idx))
SH_NAMES = ['clavicle_l', 'clavicle_r', 'upperarm_l', 'upperarm_r', 'spine_03', 'neck_01', 'spine_02']


def top_fit(Pp):
    """Shoulder line: per image column outside the neck, move the proxy's top edge onto the target's top edge
    (rows 520-700). Vertices within 110 px under the proxy top edge move, fading with depth under it."""
    sil = raster(Pp, tri_TL | tri_arm['r'] | tri_arm['l'])
    dy = np.full(W, np.nan); ptop = np.full(W, np.nan)
    for x in range(W):
        if abs(x - CX) < 118:
            continue
        pc = np.flatnonzero(sil[520:760, x]); tc = np.flatnonzero(TGT[520:760, x])
        if len(pc) and len(tc) and pc[0] < 200 and tc[0] < 200:
            ptop[x] = 520 + pc[0]; dy[x] = (520 + pc[0]) - (520 + tc[0])
    ok = ~np.isnan(dy)
    if ok.sum() < 10:
        return Pp, None
    dys = np.where(ok, dy, 0.0); wts = ok.astype(float)
    dys = gaussian_filter1d(dys, 6) / np.maximum(gaussian_filter1d(wts, 6), 1e-6)
    pts = gaussian_filter1d(np.where(ok, ptop, 0.0), 6) / np.maximum(gaussian_filter1d(wts, 6), 1e-6)
    dys[gaussian_filter1d(wts, 6) < 0.3] = 0
    xi = np.clip(np.round(Pp[:, 0]).astype(int), 0, W - 1)
    r = -Pp[:, 1]
    f = np.clip(1 - (r - pts[xi]) / 110.0, 0, 1) * (r > pts[xi] - 30)
    w = np.clip(wsum(SH_NAMES), 0, 1)
    Pp[:, 1] += dys[xi] * f * w
    return Pp, dict(cols=int(ok.sum()), dy_min=float(np.nanmin(dy)), dy_max=float(np.nanmax(dy)))


def arm_fit(Pp):
    stats = {}
    mTL = raster(Pp, tri_TL)
    for s in 'rl':
        mA = raster(Pp, tri_arm[s]); mHs = raster(Pp, tri_hand[s])
        other = mTL | raster(Pp, tri_arm['l' if s == 'r' else 'r'])
        for b in ARM[s]:
            h, t = JOINTS[b]
            a2 = (t - h)[:2]; L = np.linalg.norm(a2); u = a2 / L
            n = np.array([-u[1], u[0]])                      # image-plane normal (internal y-up)
            ts = np.linspace(0.0, 1.0, 61)
            sc_p = np.full((len(ts), 2), np.nan)
            for i, tt in enumerate(ts):
                c = h[:2] + tt * a2
                for j, sg in enumerate((1, -1)):
                    dP = dT = None; hit_other = False
                    for d in range(0, 260):
                        q = c + sg * d * n; x, y = int(round(q[0])), int(round(-q[1]))
                        if not (0 <= x < W and 0 <= y < H):
                            break
                        if dP is None and not mA[y, x]:
                            dP = d
                        if dT is None and not TGT[y, x]:
                            dT = d
                        if other[y, x] and not mA[y, x]:
                            hit_other = True
                        if dP is not None and dT is not None:
                            break
                    if dP and dT and not hit_other and dP > 6 and abs(dT - dP) < 0.6 * dP + 15:
                        sc_p[i, j] = dT / dP
            # unconstrained side -> the other side; none -> 1
            for j in (0, 1):
                bad = np.isnan(sc_p[:, j])
                sc_p[bad, j] = sc_p[bad, 1 - j]
            for j in (0, 1):
                bad = np.isnan(sc_p[:, j])
                if bad.all():
                    sc_p[:, j] = 1
                else:
                    idx = np.flatnonzero(~bad)
                    raw = np.interp(np.arange(len(ts)), idx, sc_p[idx, j])
                    sm = gaussian_filter1d(raw, 1.0)
                    sc_p[:, j] = np.minimum(sm, raw)          # smoothing never pushes past the row's target
            # apply: vertex param along the 3D axis, lateral split by the sign of its image-plane offset
            a3 = t - h; L3 = np.linalg.norm(a3); u3 = a3 / L3
            n3 = np.array([n[0], n[1], 0.0]); n3 -= (n3 @ u3) * u3; n3 /= np.linalg.norm(n3)
            z3 = np.cross(u3, n3)
            wv = Wt[:, BI[b]]
            sel = np.flatnonzero(wv > 0)
            o = Pp[sel] - h
            tt = np.clip((o @ u3) / L3, 0, 1)
            lat = o @ n3; dep = o @ z3
            si = np.interp(tt, ts, sc_p[:, 0]); so = np.interp(tt, ts, sc_p[:, 1])
            fac = np.where(lat >= 0, si, so)
            dl = (fac - 1) * lat; dd = (0.5 * (si + so) - 1) * dep
            Pp[sel] += wv[sel, None] * (dl[:, None] * n3[None] + dd[:, None] * z3[None])
            stats[b] = [round(float(np.nanmin(sc_p)), 3), round(float(np.nanmax(sc_p)), 3)]
    return dict(P=Pp, stats=stats)


# ---------------------------------------------------------------- run: pose front, fit widths, back to rest
for rnd in range(2):
    rs0 = skeleton(REST0)
    loc0 = solve_front(REST0)
    G0 = pose_mats(rs0, loc0)
    PF = skin(REST0, G0)
    J_ = posed_joints(rs0, G0)
    for side in 'rl':
        wf = wsum(subtree(f'foot_{side}'))
        fv = np.flatnonzero((wf > 0.5) & is_body)
        low = -PF[fv, 1].min(); an = -J_[f'foot_{side}'][0][1]
        lam = (SOLE - an) / (low - an)
        anr = rs0[f'foot_{side}'][0]
        REST0[:, 1] = REST0[:, 1] + wf * (lam - 1) * (REST0[:, 1] - anr[1])
        log(f'foot pass {rnd} {side}: posed sole {low:.2f} -> x{lam:.4f}')
rs0 = skeleton(REST0)
loc0 = solve_front(REST0)
G0 = pose_mats(rs0, loc0)
PF = skin(REST0, G0)
JOINTS = posed_joints(rs0, G0)
pj_err = {}
for chain in CHAINS:
    for b in chain:
        pj_err[b] = float(np.linalg.norm(JOINTS[b][1][:2] - TARGET2D[b]))
log('joint landing error px (before widths)', {k: round(v, 2) for k, v in pj_err.items()})
PF2, wrep = width_fit(PF, iters=4)
nsnap = 0
for k in range(3):
    PF2, n_ = snap_inside(PF2); nsnap += n_
log('snapped vertices', nsnap)


# ---------------------------------------------------------------- 5b. chest and surface smoothing (posed front)
# The open base mesh is the neutral one (the male macro targets are not on the pod), so its chest carries a slight
# breast shape. Canon is a flat chest with soft pecs. Depth only (the front outline is unchanged): between rows
# CH_A and CH_B the chest front is capped, with a smooth minimum, at a breast-free cross-section (a superellipse of
# power CH_N through the sternum depth and the torso half-width at that row) plus a soft pec bow (PEC_PX at the pec
# line, fading up, down and to the sides). Only what stands out past that is cut, except in the central chest panel,
# where the surface is set onto that model (this also fills the old under-breast crease).
# Then a strong low-pass (Taubin, many passes) on the torso, arms and legs removes the row banding that the per-row width
# maps and the snapping leave (fabric wrinkles of the clothed outline); the outline itself is kept by putting the
# silhouette vertices (surface edge-on to the viewer) back where the width fit put them, and the snap runs again.
PEC_PX, PEC_Y, PEC_SY = 8.0, float(ROWS['pec_line']['y']) + 5.0, 55.0
CH_A, CH_B, CH_N = 700.0, 935.0, 4.0
_sm = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))


def vn(Pp):
    a_, b_, c_ = Pp[TRI[:, 0]], Pp[TRI[:, 1]], Pp[TRI[:, 2]]
    fn = np.cross(b_ - a_, c_ - a_)
    N = np.zeros_like(Pp)
    for k in range(3):
        np.add.at(N, TRI[:, k], fn)
    return N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-12)


def flatten_chest(Pp):
    x = Pp[:, 0]; y = -Pp[:, 1]; z = Pp[:, 2]
    tor = is_body & (w_TL > 0.5)
    rows = np.arange(CH_A - 20, CH_B + 21, 3.0)
    zf = np.full(len(rows), np.nan); zb = np.full(len(rows), np.nan); hw = np.full(len(rows), np.nan)
    for i, yy in enumerate(rows):
        m = tor & (np.abs(y - yy) < 3)
        c = tor & (np.abs(y - yy) < 8) & (np.abs(x - CX) < 25)     # wide enough to always hold front and back verts
        if c.any():
            zf[i] = z[c].max(); zb[i] = z[c].min()
        if m.any():
            hw[i] = 0.5 * (x[m].max() - x[m].min())
    f = lambda v: gaussian_filter1d(np.interp(rows, rows[~np.isnan(v)], v[~np.isnan(v)]), 2)
    zf, zb, hw = f(zf), f(zb), f(hw)
    log('chest rows (row, front, back, half-width)', [(int(rows[i]), round(float(zf[i])), round(float(zb[i])), round(float(hw[i]))) for i in range(0, len(rows), 8)])
    zst = np.interp(y, rows, zf); zc = np.interp(y, rows, 0.5 * (zf + zb)); a_ = np.interp(y, rows, hw)
    u = np.clip(np.abs(x - CX) / a_, 0, 1)
    ax = np.abs(x - CX)
    xprof = _sm((ax - 15) / 30) * (1 - _sm((ax - 125) / 40))
    # breast-free cross-section: a superellipse through the sternum depth and the torso half-width, plus the pec bow
    zcap = zc + (zst - zc) * (1 - u ** CH_N) ** (1.0 / CH_N) + PEC_PX * np.exp(-((y - PEC_Y) / PEC_SY) ** 2) * xprof
    s_ = 3.0
    znew = -s_ * np.logaddexp(-z / s_, -zcap / s_)          # smooth minimum: only cuts what stands out
    # in the central chest panel the surface is set onto the model (also fills the old under-breast crease)
    wf = (1 - _sm((u - 0.55) / 0.2)) * _sm((y - (CH_A + 30)) / 30) * (1 - _sm((y - (CH_B - 60)) / 40))
    znew = (1 - wf) * znew + wf * zcap
    w = (tor & (z > zc) & (y > CH_A) & (y < CH_B)) * _sm((y - CH_A) / 25) * (1 - _sm((y - (CH_B - 25)) / 25))
    dz = w * (znew - z)
    big = np.argsort(dz)[:3]
    log('chest cap: largest cuts at (x, row, dz, z, zcap, zc, zst, u)', [(round(float(x[i])), round(float(y[i])), round(float(dz[i]), 1), round(float(z[i])), round(float(zcap[i])), round(float(zc[i])), round(float(zst[i])), round(float(u[i]), 2)) for i in big],
        'cut p99', round(float(-np.percentile(dz[w > 0], 1)), 1))
    Pp = Pp.copy(); Pp[:, 2] += dz
    log('chest cap: verts moved', int((dz < -0.5).sum()), 'max cut px', round(float(-dz.min()), 1))
    return Pp, dict(moved=int((dz < -0.5).sum()), max_cut_px=float(-dz.min()), pec_px=PEC_PX, pec_row=PEC_Y,
                    rows=[CH_A, CH_B], superellipse_n=CH_N), 1.0


def taubin(Pp, mask_w, iters=10, lam=0.6, mu=-0.62):
    n = len(Pp)
    e = np.concatenate([TRI[:, [0, 1]], TRI[:, [1, 2]], TRI[:, [2, 0]]])
    e = np.concatenate([e, e[:, ::-1]])
    A = sp.csr_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(n, n)); A.sum_duplicates(); A.data[:] = 1.0
    deg = np.asarray(A.sum(1)).ravel()
    Lm = (sp.diags(1.0 / np.maximum(deg, 1)) @ A).tocsr()
    Pp = Pp.copy(); w = mask_w[:, None]
    for _ in range(iters):
        Pp += lam * w * (Lm @ Pp - Pp)
        Pp += mu * w * (Lm @ Pp - Pp)
    return Pp


PF2, chest_rep, NSGN = flatten_chest(PF2)
_ry = -PF2[:, 1]
_hw = wsum(HAND['r'] + HAND['l'])
smooth_w = (is_body & (_hw < 0.3) & (Wt[:, BI['head']] < 0.05)).astype(float) * np.clip(w_TL + w_arm['r'] + w_arm['l'], 0, 1) \
    * _sm((_ry - 560) / 30) * (1 - _sm((_ry - (SOLE - 90)) / 40))
PFs = taubin(PF2, smooth_w, iters=SMOOTH_ITERS)
_nz = np.abs(vn(PFs)[:, 2])
keep_b = _sm((0.45 - _nz) / 0.3)          # 1 = edge-on to the viewer (silhouette), 0 = facing the viewer
PF2 = np.concatenate([PFs[:, :2] + keep_b[:, None] * (PF2[:, :2] - PFs[:, :2]), PFs[:, 2:]], 1)
log('surface low-pass: passes', SMOOTH_ITERS, 'mean |move| px', round(float(np.abs(PFs - PF2).mean()), 3))
nsnap2 = 0
for k in range(3):
    PF2, n_ = snap_inside(PF2); nsnap2 += n_
log('after smoothing: snapped vertices', nsnap2)
REST = REST0.copy()
REST[is_body] = unskin(PF2, G0)[is_body]
# keep helper/joint cubes exactly where the skeleton put them
np.savez_compressed(f'{OUT}/rest.npz', V=REST.astype(np.float32), TRI=TRI.astype(np.int32), W=Wt.astype(np.float16), body=is_body, bones=np.array(BONES))
json.dump(dict(log=LOG, width=wrep, landmarks_base=lm0, landmarks_remap=lm1, rows_src=src.tolist(),
               rows_dst=dst.tolist(), k0=k0, head_factor=fh, joint_err=pj_err, chest=chest_rep, snapped=[nsnap, nsnap2], env_rows=[ENV, ENV_SIG], seconds=time.time() - T0),
          open(f'{OUT}/fit_stage1.json', 'w'), indent=1, default=float)
log('stage 1 done', round(time.time() - T0, 1), 's')


# ================================================================ stage 2: checks, hand-on-hip pose, export
def vnormals(Px):
    a, b, c = Px[TRI[:, 0]], Px[TRI[:, 1]], Px[TRI[:, 2]]
    fn = np.cross(b - a, c - a)
    n = np.zeros_like(Px)
    for k in range(3):
        np.add.at(n, TRI[:, k], fn)
    return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-9)


rsF = skeleton(REST)
GF = pose_mats(rsF, loc0)
PFF = skin(REST, GF)
JF = posed_joints(rsF, GF)


def front_checks(Pp, J):
    sil = raster(Pp)
    hands = raster(Pp, tri_hand['r'] | tri_hand['l'])
    out_t = sil & ~TGT
    dist_out = cv2.distanceTransform((~TGT).astype(np.uint8), cv2.DIST_L2, 5)
    nh = sil & ~hands
    p1_share = float((out_t & ~hands).sum() / max(nh.sum(), 1))
    p1_max = float(dist_out[out_t & ~hands].max()) if (out_t & ~hands).any() else 0.0
    g = GATE
    inter = (sil & g).sum(); uni = ((sil & g) | (TGT & g)).sum()
    iou = float(inter / max(uni, 1))
    # boundary agreement on the gated zone: target boundary px within 3 px of the proxy boundary
    k3 = np.ones((3, 3), np.uint8)
    tb = TGT & ~(cv2.erode(TGT.astype(np.uint8), k3) > 0)
    pb = sil & ~(cv2.erode(sil.astype(np.uint8), k3) > 0)
    dpb = cv2.distanceTransform((~pb).astype(np.uint8), cv2.DIST_L2, 5)
    gz = cv2.erode(g.astype(np.uint8), k3) > 0
    gz = cv2.dilate(g.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    tbg = tb & gz
    within3 = float((dpb[tbg] <= 3).mean()) if tbg.any() else 0
    miss = tbg & (dpb > 3)
    my, mx = np.nonzero(miss)
    bands = {}
    for yy, xx in zip(my, mx):
        key = f"{(yy // 100) * 100}:{'R' if xx < CX else 'L'}"
        bands[key] = bands.get(key, 0) + 1
    miss_bands = sorted(bands.items(), key=lambda kv: -kv[1])[:12]
    # rows
    ys = np.flatnonzero(sil.any(1))
    crown = float(-Pp[is_body, 1].max())
    sole = float(-Pp[is_body, 1].min())
    rows = dict(crown=crown, sole=sole)
    hb = body_idx[(Wt[body_idx, BI['head']] > 0.8) & (np.abs(Pp[body_idx, 0] - CX) < 8) & (Pp[body_idx, 2] > J['head'][0][2])]
    rows['chin'] = float(-Pp[hb, 1].min())
    cz = body_idx[(np.abs(Pp[body_idx, 0] - CX) < 3) & (wsum(['pelvis', 'spine_01', 'thigh_l', 'thigh_r'])[body_idx] > 0.5)]
    rows['crotch'] = float(-Pp[cz, 1].min())
    # leg gap top in the silhouette (first row from below where the centre column is background)
    col = sil[:, int(CX) - 1:int(CX) + 2].any(1)
    gap = [y for y in range(int(rows['crotch']) - 40, int(sole)) if not col[y]]
    rows['leg_gap_top'] = float(gap[0]) if gap else None
    # shoulder tops: silhouette top at A1's shoulder-top x
    for S, x in (('R', ROWS['shoulder_tops']['R']['x']), ('L', ROWS['shoulder_tops']['L']['x'])):
        c = np.flatnonzero(sil[:, x]); rows[f'shoulder_top_{S}'] = float(c[c > 520][0]) if (c > 520).any() else None
    # neck base: the row where the centre run (neck into trapezius) first reaches 240 px wide going down from the
    # choker; same rule on the proxy and on the target (A1's row 536 is set on the clothed art: inner 218 -> 261 px
    # across rows 534-538)
    def _nb(m):
        for yy in range(520, 640):
            rr = runs_of(m[yy]); c = [r for r in rr if r[0] <= CX <= r[1]]
            if c and c[0][1] - c[0][0] >= 240:
                return float(yy)
        return None
    rows['neck_base_w240'] = _nb(sil); rows['neck_base_w240_target'] = _nb(TGT)
    pj = {}
    names = dict(upperArm_R=('upperarm_r', 0), upperArm_L=('upperarm_l', 0), forearm_R=('lowerarm_r', 0),
                 forearm_L=('lowerarm_l', 0), hand_R=('hand_r', 0), hand_L=('hand_l', 0), thigh_R=('thigh_r', 0),
                 thigh_L=('thigh_l', 0), shin_R=('calf_r', 0), shin_L=('calf_l', 0), foot_R=('foot_r', 0), foot_L=('foot_l', 0))
    for k, (b, e) in names.items():
        p = J[b][e]
        pj[k] = dict(proxy=[round(float(p[0]), 2), round(float(-p[1]), 2)], a1=[PIV[k]['x'], PIV[k]['y']],
                     err=round(float(np.hypot(p[0] - PIV[k]['x'], -p[1] - PIV[k]['y'])), 2), conf=PIV[k]['conf'],
                     depth_px=round(float(p[2]), 1))
    hl = {}
    for side, S in (('r', 'R'), ('l', 'L')):
        wr = J[f'hand_{side}'][0]
        hv = np.flatnonzero(wsum(HAND[side]) > 0.5)
        dd = np.hypot(Pp[hv, 0] - wr[0], Pp[hv, 1] - wr[1]).max()
        tips = np.array(A['fingers'][S]['tips'], float)
        want = np.hypot(tips[:, 0] - PIV[f'hand_{S}']['x'], tips[:, 1] - PIV[f'hand_{S}']['y']).max()
        hl[S] = dict(proxy=round(float(dd), 1), a1=round(float(want), 1), ratio=round(float(dd / want), 3))
    o = (out_t & ~hands).astype(np.uint8)
    n, lb, st, cen = cv2.connectedComponentsWithStats(o, 8)
    clusters = sorted([dict(area=int(st[i, 4]), x=int(cen[i][0]), y=int(cen[i][1]),
                            max_out=round(float(dist_out[lb == i].max()), 1)) for i in range(1, n)],
                      key=lambda c: -c['max_out'])[:12]
    return dict(P1_outside_share=p1_share, P1_max_out_px=p1_max, P1_clusters=clusters, P2_iou_gate=iou, P2_boundary_within3=within3, P2_miss_bands=miss_bands, crotch_target=CROTCH,
                rows=rows, pivots=pj, hand_len=hl), sil


chkF, silF = front_checks(PFF, JF)
log('front checks', json.dumps(chkF)[:1500])


# ---------------------------------------------------------------- hand-on-hip (his left hand)
def solve_hiphand(Px, rs):
    """His left hand on his left hip: the palm lies on the side of the hip just under the waist, fingers pointing
    forward and down along the skin, thumb behind; elbow out to the side and a little back."""
    local = {k: v.copy() for k, v in loc0.items()}
    for b in ('upperarm_l', 'lowerarm_l', 'hand_l'):
        local[b] = np.eye(3)
    Pp = skin(Px, pose_mats(rs, local))
    nrm = vnormals(Pp)
    tv = body_idx[(w_TL[body_idx] > 0.8)]
    rows_ = -Pp[tv, 1]
    band = tv[(rows_ > 1150) & (rows_ < 1170) & (Pp[tv, 0] > CX)]
    c_i = band[np.argmax(Pp[band, 0])]
    contact = Pp[c_i].copy(); ns = nrm[c_i].copy(); ns /= np.linalg.norm(ns)
    tdir = np.array([-0.10, -0.75, 0.65]); tdir -= (tdir @ ns) * ns; tdir /= np.linalg.norm(tdir)
    thumb_w = np.cross(ns, tdir); thumb_w = thumb_w if thumb_w[2] < 0 else -thumb_w
    J0 = posed_joints(rs, pose_mats(rs, local))
    S = J0['upperarm_l'][0]
    L1 = np.linalg.norm(rs['upperarm_l'][1] - rs['upperarm_l'][0])
    L2 = np.linalg.norm(rs['lowerarm_l'][1] - rs['lowerarm_l'][0])
    Lh = np.linalg.norm(rs['middle_03_l'][1] - rs['hand_l'][0])
    off = 10.0
    tr = cKDTree(Pp[tv])
    for itn in range(12):
        palm = contact + ns * off
        Wr = palm - tdir * 0.33 * Lh
        d = np.linalg.norm(Wr - S); n = (Wr - S) / d
        a = (L1 ** 2 - L2 ** 2 + d ** 2) / (2 * d); r = np.sqrt(max(L1 ** 2 - a ** 2, 1.0))
        c = S + a * n
        pref = np.array([1.0, 0.0, -0.35]); e = pref - (pref @ n) * n; e /= np.linalg.norm(e)
        El = c + r * e
        loc = {k: v.copy() for k, v in local.items()}
        for b, tgt in (('upperarm_l', El), ('lowerarm_l', Wr)):
            G = pose_mats(rs, loc); h, t = posed_joints(rs, G)[b]
            loc[b] = rot_between(t - h, tgt - h)
        for rep in range(2):
            loc['hand_l'] = np.eye(3)
            G = pose_mats(rs, loc); pj = posed_joints(rs, G)
            loc['hand_l'] = rot_between(pj['middle_01_l'][0] - pj['hand_l'][0], tdir)
            G = pose_mats(rs, loc); pj = posed_joints(rs, G)
            ax = pj['middle_01_l'][0] - pj['hand_l'][0]; ax /= np.linalg.norm(ax)
            th = pj['thumb_01_l'][1] - pj['hand_l'][0]; th -= (th @ ax) * ax; th /= np.linalg.norm(th)
            bk = thumb_w - (thumb_w @ ax) * ax; bk /= np.linalg.norm(bk)
            ang = np.arctan2(np.cross(th, bk) @ ax, th @ bk)
            if rep == 0:     # half the twist to the forearm, about its own axis (wrist stays put)
                fax = pj['lowerarm_l'][1] - pj['lowerarm_l'][0]; fax /= np.linalg.norm(fax)
                loc['lowerarm_l'] = rotmat(fax, 0.5 * ang) @ loc['lowerarm_l']
            else:
                loc['hand_l'] = rotmat(ax, ang) @ loc['hand_l']
        # light finger curl toward the skin (12 deg per joint)
        G = pose_mats(rs, loc); pj = posed_joints(rs, G)
        cax = np.cross(ax, -ns)
        for f in ('index', 'middle', 'ring', 'pinky'):
            for j in ('01', '02', '03'):
                b = f'{f}_{j}_l'
                G = pose_mats(rs, loc); h_, t_ = posed_joints(rs, G)[b]
                Rt = rotmat(cax, np.radians(20))
                if ((Rt @ (t_ - h_)) - (t_ - h_)) @ (-ns) < 0:
                    Rt = rotmat(cax, -np.radians(20))
                loc[b] = Rt @ loc.get(b, np.eye(3))
        G = pose_mats(rs, loc); Pq = skin(Px, G)
        hv = np.flatnonzero((wsum(HAND['l']) > 0.5) & is_body)
        dd, ii = tr.query(Pq[hv])
        sd = ((Pq[hv] - Pp[tv[ii]]) * nrm[tv[ii]]).sum(1)
        pen = float(-sd.min())
        log(f'hiphand iter {itn}: palm {np.round(palm, 1).tolist()} wrist {np.round(Wr, 1).tolist()} elbow {np.round(El, 1).tolist()} min skin gap {-pen:.1f}px')
        if -3.0 <= pen <= 0.5:
            break
        off += 0.8 * (pen + 1.5)
    return loc, dict(contact=contact.tolist(), normal=ns.tolist(), palm=palm.tolist(), wrist=Wr.tolist(),
                     elbow=El.tolist(), min_skin_gap_px=-pen, finger_dir=tdir.tolist())


locH, hipinfo = solve_hiphand(REST, rsF)
GH = pose_mats(rsF, locH)
PH = skin(REST, GH)
JH = posed_joints(rsF, GH)


# ---------------------------------------------------------------- export
def to_blender(Pp):
    """px (x right, y up, z toward viewer) -> metres, Blender axes (x right, z up, -y toward the viewer);
    pixel centres line up with the render's pixel grid."""
    X = (Pp[:, 0] + 0.5 - W / 2) / P_M
    Zb = (Pp[:, 1] - 0.5 + H / 2) / P_M
    Yb = -Pp[:, 2] / P_M
    return np.stack([X, Yb, Zb], 1)


def write_ply(path, Vb):
    used = np.unique(TRI)
    remap = -np.ones(len(Vb), np.int64); remap[used] = np.arange(len(used))
    T = remap[TRI]
    with open(path, 'w') as f:
        f.write(f'ply\nformat ascii 1.0\nelement vertex {len(used)}\nproperty float x\nproperty float y\nproperty float z\n'
                f'element face {len(T)}\nproperty list uchar int vertex_indices\nend_header\n')
        for v in Vb[used]:
            f.write(f'{v[0]:.6f} {v[1]:.6f} {v[2]:.6f}\n')
        for t in T:
            f.write(f'3 {t[0]} {t[1]} {t[2]}\n')


axis_z = float(JF['pelvis'][0][2])
for name, Pp, J in (('front', PFF, JF), ('hiphand', PH, JH)):
    write_ply(f'{OUT}/proxy_{name}.ply', to_blender(Pp))
    np.savez_compressed(f'{OUT}/pose_{name}.npz', P=Pp, TRI=TRI)
    json.dump({b: [np.round(J[b][0], 2).tolist(), np.round(J[b][1], 2).tolist()] for b in BONES},
              open(f'{OUT}/joints_{name}.json', 'w'))
np.savez_compressed(f'{OUT}/rest.npz', V=REST.astype(np.float32), TRI=TRI.astype(np.int32), W=Wt.astype(np.float16), body=is_body, bones=np.array(BONES))
chkH, silH = front_checks(PH, JH)
cv2.imwrite(f'{OUT}/sil_front_check.png', (silF * 255).astype(np.uint8))
# overlay (third size): target grey, proxy outline red, proxy outside target yellow
ov = np.zeros((H, W, 3), np.uint8); ov[TGT] = (90, 90, 90); ov[GATE] = (130, 130, 130)
pb = silF & ~(cv2.erode(silF.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0)
ov[pb] = (0, 0, 255); ov[silF & ~TGT] = (0, 255, 255)
cv2.imwrite(f'{OUT}/overlay_front_third.png', cv2.resize(ov, (W // 3, H // 3), interpolation=cv2.INTER_AREA))
ovh = np.zeros((H, W, 3), np.uint8); ovh[silH] = (150, 150, 150); ovh[silH & ~TGT] = (0, 200, 255)
cv2.imwrite(f'{OUT}/overlay_hiphand_third.png', cv2.resize(ovh, (W // 3, H // 3), interpolation=cv2.INTER_AREA))
json.dump(dict(front=chkF, hiphand=chkH, hiphand_solve=hipinfo, axis_z_px=axis_z, depth_deg=DEPTH_DEG,
               width=wrep, log=LOG, seconds=time.time() - T0), open(f'{OUT}/fit_report.json', 'w'), indent=1, default=float)
log('stage 2 done', round(time.time() - T0, 1), 's')
