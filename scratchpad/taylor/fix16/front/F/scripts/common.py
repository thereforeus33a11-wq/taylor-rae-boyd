"""Shared paths and helpers for artist B (landmark warp). No image model is used anywhere."""
import os
import json
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
BDIR = os.path.abspath(os.path.join(HERE, '..'))                 # fix16/front/B
FRONT = os.path.abspath(os.path.join(BDIR, '..'))                # fix16/front
ROOT = os.path.abspath(os.path.join(FRONT, '..', '..'))          # taylor
V14C = os.path.join(ROOT, 'fix14', 'front', 'clothed_v14.png')
V14B = os.path.join(ROOT, 'fix14', 'front', 'bare_v14.png')
V15C = os.path.join(ROOT, 'fix15', 'front_face', 'clothed_v15face.png')
V15B = os.path.join(ROOT, 'fix15', 'front_face', 'bare_v15face.png')
MASK = os.path.join(FRONT, 'measure', 'allowed_mask.png')
LM14 = os.path.join(FRONT, 'measure', 'v14_landmarks.json')
TGT = os.path.join(FRONT, 'measure', 'target_landmarks.json')
WORK = os.path.join(BDIR, 'work')
os.makedirs(WORK, exist_ok=True)

# Working crop (x0, y0, x1, y1). Holds the whole allowed mask (x 619-1022, y 0-485).
CROP = (600, 0, 1060, 500)
AXIS = 800.0


def load(path):
    return np.asarray(Image.open(path).convert('RGB')).astype(np.float64)


def save(a, path):
    Image.fromarray(np.clip(np.round(a), 0, 255).astype(np.uint8)).save(path)


def mask():
    return np.asarray(Image.open(MASK).convert('L')) > 127


def luma(a):
    return a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114


def jload(p):
    with open(p) as f:
        return json.load(f)


def jsave(o, p):
    with open(p, 'w') as f:
        json.dump(o, f, indent=1, default=float)
