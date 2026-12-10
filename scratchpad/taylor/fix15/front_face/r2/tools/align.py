"""align a generated crop to the reference crop (both mapped to 1536 px square for crop X0..X1,Y0..Y1),
ECC affine on the region outside the hole; returns the aligned gen at 1x crop size (float32)."""
import numpy as np, cv2, sys
from PIL import Image
def align(gen_path, ref_1536, hole_1x, X0=560, Y0=0, X1=1040, Y1=480, mode=cv2.MOTION_AFFINE):
    g = np.asarray(Image.open(gen_path).convert('RGB')).astype(np.float32)
    N = ref_1536.shape[0]
    g = cv2.resize(g, (N, N), interpolation=cv2.INTER_AREA)
    hb = cv2.resize(hole_1x.astype(np.uint8), (N, N), interpolation=cv2.INTER_NEAREST) > 0
    hb = cv2.dilate(hb.astype(np.uint8), np.ones((25, 25), np.uint8)) > 0
    gr = cv2.cvtColor(g.astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)
    rr = cv2.cvtColor(ref_1536.astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)
    sc = 0.5
    gs = cv2.resize(gr, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA)
    rs = cv2.resize(rr, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA)
    ms = (cv2.resize((~hb).astype(np.uint8), None, fx=sc, fy=sc, interpolation=cv2.INTER_NEAREST) * 255)
    Wm = np.eye(2, 3, dtype=np.float32)
    try:
        cc, Wm = cv2.findTransformECC(rs, gs, Wm, mode, (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 300, 1e-6), ms, 5)
    except cv2.error as e:
        cc = -1
    Wf = Wm.copy(); Wf[:, 2] /= sc
    ga = cv2.warpAffine(g, Wf, (N, N), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT)
    g1 = cv2.resize(ga, (X1 - X0, Y1 - Y0), interpolation=cv2.INTER_AREA)
    return g1, cc, Wf
