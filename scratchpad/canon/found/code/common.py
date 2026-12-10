"""W1 foundations: shared paths, the input guard, loaders and small helpers.

Every input goes through `load_rgb`, which refuses any path on the excluded list (CANON_PLAN §1.2).
Writes go only under S/canon (`out_path` refuses anything else) and a disk check runs before writes.
"""
import os, re, json, hashlib, shutil
import numpy as np
import cv2
from PIL import Image

S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
CANON = os.path.join(S, 'canon')
FOUND = os.path.join(CANON, 'found')
FINAL = os.path.join(S, 'new_body/detail/mouth/final_E2_MB.png')
T5 = os.path.join(S, 'new_body/tall5/T5.png')
T8_E2 = os.path.join(S, 'new_body/detail/v4/T8_E2.png')
T5_MEASURE = os.path.join(S, 'new_body/tall5/measure.json')
T5_PARAMS = os.path.join(S, 'new_body/tall5/work/build_params.json')

W, H = 1936, 2903

# ---- input guard (CANON_PLAN §1.2, brief) ----
_EXCL_DIRS = ['new_body_refs', 'detail_refs', 'owner_expr_refs', 'refs_excluded', 'refs_drive', 'nipref',
              'taylor/nip', 'cb07da2d', '/root/.claude/uploads', 'venice_help/turnaround/final']
_EXCL_NAMES = re.compile(r'(^|/)(adult_cues|adult_femme|fly_half|fire2|nude_)[^/]*')
ALLOWED_INPUTS = {FINAL, T5, T8_E2,
                  os.path.join(S, 'new_body/user_front_clothed_51489.png')}
ALLOWED_PREFIXES = [os.path.join(S, 'new_body/detail/mouth/final_'), os.path.join(S, 'canon/'),
                    os.path.join(S, 'clean/')]


def guard(path):
    p = os.path.abspath(path)
    for d in _EXCL_DIRS:
        if d in p:
            raise PermissionError('excluded input: ' + p)
    if _EXCL_NAMES.search(p):
        raise PermissionError('excluded input: ' + p)
    if p.lower().endswith(('.png', '.jpg', '.jpeg', '.webp')):
        if not (p in ALLOWED_INPUTS or any(p.startswith(a) for a in ALLOWED_PREFIXES)):
            raise PermissionError('not an allowed art input: ' + p)
    return p


def load_rgb(path):
    return np.array(Image.open(guard(path)).convert('RGB'))


def md5(path):
    h = hashlib.md5()
    with open(guard(path), 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


# ---- outputs ----
def free_gb(p=CANON):
    return shutil.disk_usage(p).free / 1e9


def out_path(*parts):
    p = os.path.abspath(os.path.join(*parts))
    if not p.startswith(CANON + '/'):
        raise PermissionError('writes only under canon/: ' + p)
    if free_gb() < 1.2:
        raise RuntimeError('disk below 1.2 GB free: stop and report')
    os.makedirs(os.path.dirname(p), exist_ok=True)
    return p


def save_json(obj, *parts):
    p = out_path(*parts)
    with open(p, 'w') as f:
        json.dump(obj, f, indent=1, default=_np)
    return p


def _np(o):
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return round(float(o), 3)
    if isinstance(o, np.ndarray):
        return o.tolist()
    raise TypeError(type(o))


def save_png(arr, *parts):
    p = out_path(*parts)
    Image.fromarray(arr).save(p, optimize=True)
    return p


# ---- colour ----
def to_lab(rgb):
    """uint8 or float 0-255 RGB -> CIE Lab (D65) via OpenCV float path."""
    x = np.asarray(rgb, np.float32) / 255.0
    return cv2.cvtColor(np.ascontiguousarray(x.reshape(-1, 1, 3)), cv2.COLOR_RGB2LAB).reshape(x.shape)


def hexc(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32)


def de2000(lab1, lab2):
    """CIEDE2000 for arrays (...,3)."""
    L1, a1, b1 = np.moveaxis(np.asarray(lab1, np.float64), -1, 0)
    L2, a2, b2 = np.moveaxis(np.asarray(lab2, np.float64), -1, 0)
    C1 = np.hypot(a1, b1); C2 = np.hypot(a2, b2); Cb = (C1 + C2) / 2
    G = 0.5 * (1 - np.sqrt(Cb ** 7 / (Cb ** 7 + 25 ** 7)))
    a1p, a2p = (1 + G) * a1, (1 + G) * a2
    C1p, C2p = np.hypot(a1p, b1), np.hypot(a2p, b2)
    h1p = np.degrees(np.arctan2(b1, a1p)) % 360; h2p = np.degrees(np.arctan2(b2, a2p)) % 360
    dLp = L2 - L1; dCp = C2p - C1p
    dh = h2p - h1p; dh = np.where(dh > 180, dh - 360, np.where(dh < -180, dh + 360, dh))
    dh = np.where(C1p * C2p == 0, 0, dh)
    dHp = 2 * np.sqrt(C1p * C2p) * np.sin(np.radians(dh / 2))
    Lbp = (L1 + L2) / 2; Cbp = (C1p + C2p) / 2
    hs = h1p + h2p
    hbp = np.where(np.abs(h1p - h2p) > 180, np.where(hs < 360, (hs + 360) / 2, (hs - 360) / 2), hs / 2)
    hbp = np.where(C1p * C2p == 0, hs, hbp)
    T = 1 - 0.17 * np.cos(np.radians(hbp - 30)) + 0.24 * np.cos(np.radians(2 * hbp)) + \
        0.32 * np.cos(np.radians(3 * hbp + 6)) - 0.20 * np.cos(np.radians(4 * hbp - 63))
    dth = 30 * np.exp(-((hbp - 275) / 25) ** 2)
    Rc = 2 * np.sqrt(Cbp ** 7 / (Cbp ** 7 + 25 ** 7))
    Sl = 1 + 0.015 * (Lbp - 50) ** 2 / np.sqrt(20 + (Lbp - 50) ** 2)
    Sc = 1 + 0.045 * Cbp; Sh = 1 + 0.015 * Cbp * T
    Rt = -np.sin(np.radians(2 * dth)) * Rc
    return np.sqrt((dLp / Sl) ** 2 + (dCp / Sc) ** 2 + (dHp / Sh) ** 2 + Rt * (dCp / Sc) * (dHp / Sh))


def gblur(a, s):
    return cv2.GaussianBlur(np.asarray(a, np.float32), (0, 0), s)
