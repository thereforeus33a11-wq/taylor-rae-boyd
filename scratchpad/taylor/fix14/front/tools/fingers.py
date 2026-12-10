import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

SHIFT = np.array((24, 34, 30), np.float32)
BOXES = [(376, 1192, 492, 1292), (352, 1108, 408, 1165), (1158, 1178, 1342, 1292), (1250, 1128, 1342, 1188)]


def palmar_fingers(C, boxes=BOXES, shift=SHIFT):
    """palm-forward hands: the palm side of the fingers (and thumb) hardly tans -> lift the tan fingers toward the
    palm colour, keeping their shading and the outlines (weight by skin fraction and tan-ness)."""
    out = C.copy()
    H, W = C.shape[:2]
    R, G, B = C[..., 0], C[..., 1], C[..., 2]
    g = L(C)
    gr = G / np.maximum(R, 1)
    tanness = np.clip((0.755 - gr) / 0.05, 0, 1)
    skinfrac = np.clip((g - 55) / (137 - 55), 0, 1)
    skin = (R > 110) & (R - B > 35) & (B < G + 5) & (gr > 0.52)
    box = np.zeros((H, W), bool)
    for x0, y0, x1, y1 in boxes: box[y0:y1, x0:x1] = True
    w = tanness * skinfrac * skin * box
    w = cv2.GaussianBlur(w.astype(np.float32), (0, 0), 0.6) * (skin & box)
    out = out + w[..., None] * shift
    return np.clip(out, 0, 255)
