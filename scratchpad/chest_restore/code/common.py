"""Shared helpers for the chest restore. Frames:
- S frame: 51489 / T0 frame, 1664x2496 (the owner's body image; T0 was built in it).
- T frame: T5 / final_E2_MB frame, 1936x2903. Below the neck base, T5 = S scaled by K about (CX, YB), shifted DX in x.
"""
import numpy as np, cv2, json
from PIL import Image
from scipy import ndimage as ndi

S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/'
CR = S + 'chest_restore/'
ORIG = S + 'new_body/user_front_clothed_51489.png'
E2MB = S + 'new_body/detail/mouth/final_E2_MB.png'
T5P = S + 'new_body/tall5/T5.png'
T0P = S + 'new_body/test/T0.png'
H32 = S + 'new_body/head_sweep/h32.png'
P = json.load(open(S + 'new_body/tall5/work/build_params.json'))
K = P['k']; CX = P['CX']; YB = P['YB']; DX = P['DX']
WT, HT = P['canvas']


def s2t(x, y):
    """S-frame point -> T-frame point (valid below the neck base)."""
    return DX + CX + K * (np.asarray(x, float) - CX), YB + K * (np.asarray(y, float) - YB)


def t2s(x, y):
    return CX + (np.asarray(x, float) - DX - CX) / K, YB + (np.asarray(y, float) - YB) / K


def to_T(a, interp=cv2.INTER_CUBIC):
    """Resample an S-frame image (H,W[,C]) into the T frame with T5's below-neck transform (applied everywhere)."""
    Yo, Xo = np.mgrid[0:HT, 0:WT].astype(np.float32)
    mx, my = t2s(Xo, Yo)
    out = cv2.remap(np.asarray(a, np.float32), mx.astype(np.float32), my.astype(np.float32), interp,
                    borderMode=cv2.BORDER_REPLICATE)
    return out


def load(p):
    return np.asarray(Image.open(p).convert('RGB')).astype(np.float32)


def save(a, p):
    Image.fromarray(np.clip(np.round(a), 0, 255).astype(np.uint8)).save(p)


def fig_mask_T(a):
    """T-frame figure mask by the T5 method: dark border-connected = background."""
    g = a.mean(2)
    dark = g < 45
    lab, _ = ndi.label(dark)
    border = set(np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]])) - {0}
    bg = np.isin(lab, list(border))
    return ndi.binary_fill_holes(~bg)
