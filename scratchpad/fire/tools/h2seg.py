"""H2 pixel re-pose: segmentation helpers (figure mask, smooth background plate)."""
import numpy as np, cv2
from scipy import ndimage as ndi
from PIL import Image
SCR = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
H1 = SCR + '/fire/options/H1/front.png'
BASE = SCR + '/fly_closed/final/clothed_front.png'

def load(p):
    return np.array(Image.open(p).convert('RGB'))

def bg_estimate(img, fig):
    """Smooth background via normalised convolution over non-figure pixels."""
    f = img.astype(np.float32); w = (~fig).astype(np.float32)
    s = 30
    num = cv2.GaussianBlur(f * w[..., None], (0, 0), s); den = cv2.GaussianBlur(w, (0, 0), s)[..., None]
    sm = num / np.maximum(den, 1e-3)
    # fill large holes with a coarser pass
    num2 = cv2.GaussianBlur(f * w[..., None], (0, 0), 120); den2 = cv2.GaussianBlur(w, (0, 0), 120)[..., None]
    sm2 = num2 / np.maximum(den2, 1e-3)
    a = np.clip(den / 0.5, 0, 1)
    return sm * a + sm2 * (1 - a)

def figure_mask(img):
    f = img.astype(np.float32)
    # first pass: background ~ grey, low saturation, mid-light
    sat = f.max(-1) - f.min(-1); L = f.mean(-1)
    rough = (sat > 14) | (L < 150) | (L > 222)
    rough = ndi.binary_opening(rough, iterations=1)
    for _ in range(2):
        bg = bg_estimate(img, ndi.binary_dilation(rough, iterations=6))
        d = np.sqrt(((f - bg) ** 2).sum(-1))
        rough = d > 18
        rough = ndi.binary_opening(rough, iterations=1)
    m = ndi.binary_closing(rough, iterations=3)
    m = ndi.binary_fill_holes(m)
    lab, n = ndi.label(m); sizes = ndi.sum(m, lab, range(1, n + 1))
    keep = np.zeros(n + 1, bool); keep[1:] = sizes > 5000
    return keep[lab], bg
