# pd_common.py: shared paths, piece table and safety guard for the locked piercing recipe (Taylor Rae Boyd).
# Coordinates are canon pixels (1664 x 2496, x right, y down). Image-left = HIS RIGHT.
import os, hashlib
import numpy as np
from PIL import Image

VH = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help'
SCR = os.path.dirname(VH)
PD = VH + '/piercing_detail'
TOOLS = PD + '/tools'
SRC_MODEL = PD + '/src_model'          # the kept model re-renders of the canon crops (inputs to the silver pieces)
CANON = VH + '/him/him_front_Apose.png'
CANON_MD5 = '9fa1cbe291c218a381587a751c89ff5b'
RIG = SCR + '/rig_him/rig'

# never write into these (other jobs own them)
PROTECTED = [CANON, VH, SCR + '/fly_closed', SCR + '/body2d', SCR + '/bulge_match', SCR + '/mouth', SCR + '/mouth2', SCR + '/chest_swell', '/home/user/kyoko-agent', SCR + '/rig_him']  # v3 copy: only v3/ and /dev/shm are writable

def safe_out(path):
    ap = os.path.abspath(path)
    for p in PROTECTED:
        p = os.path.abspath(p)
        if ap == p or ap.startswith(p.rstrip('/') + '/'):
            raise SystemExit('REFUSED: %s is inside a protected path (%s)' % (ap, p))
    os.makedirs(os.path.dirname(ap), exist_ok=True)
    return ap

def md5(path): return hashlib.md5(open(path, 'rb').read()).hexdigest()
def load(p): return np.asarray(Image.open(p).convert('RGB')).astype(np.float32)
def load_rgba(p): return np.asarray(Image.open(p).convert('RGBA')).astype(np.float32)
def save(a, p):
    a = np.clip(np.round(a), 0, 255).astype(np.uint8)
    Image.fromarray(a).save(safe_out(p), optimize=True)
def luma(a): return a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114

# The 10 pieces on the canon front (centres measured on the canon; "box" = where the final pass may change pixels).
PIECES = {
    1:  dict(name='Septum ring', kind='silver', c=(838.4, 430.1), box=(816, 417, 861, 452)),
    2:  dict(name='Brow barbell', kind='black', balls=[(920.7, 312.6), (920.7, 326.2)], d=7.0, box=(910, 302, 933, 336)),
    3:  dict(name='Vampire bite, his R (image-left)', kind='black', balls=[(823.7, 472.3)], d=7.2, box=(814, 463, 834, 483)),
    4:  dict(name='Vampire bite, his L (image-right)', kind='black', balls=[(857.2, 469.4)], d=7.2, box=(848, 460, 868, 480)),
    5:  dict(name='Upper helix ball', kind='black+post', c=(1001.4, 360.4), box=(988, 349, 1011, 372)),
    6:  dict(name='Mid-helix hoop', kind='chrome', c=(996, 387), box=(982, 373, 1010, 401)),
    7:  dict(name='Lobe hoop, his L (image-right)', kind='chrome', c=(960, 429), box=(947, 410, 974, 447)),
    8:  dict(name='Rim hoop, his R (image-left)', kind='chrome', c=(693, 412), box=(680, 399, 706, 426)),
    9:  dict(name='Lobe hoop, his R (image-left)', kind='chrome', c=(732, 449), box=(718, 429, 751, 465)),
    10: dict(name='Navel barbell + skull', kind='silver', c=(837, 984), box=(795, 958, 884, 1014)),
}
