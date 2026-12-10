"""Transfer cel shading from the aligned user image onto P skin, per body region with its own warp.
python v5/shadeall.py P.png U_rs.png dst"""
import sys, numpy as np, cv2
from PIL import Image
Pp, Up, dst = sys.argv[1:4]
P = np.asarray(Image.open(Pp).convert('RGB')).astype(np.float32)
U = np.asarray(Image.open(Up).convert('RGB')).astype(np.float32)
H, Wd = P.shape[:2]
def sk(a, loose=False):
    R, G, B = a[..., 0], a[..., 1], a[..., 2]; L = 0.3 * R + 0.59 * G + 0.11 * B; gr = G / np.maximum(R, 1)
    return (R - B > (35 if loose else 45)) & (R > 110) & (L > 80) & (gr < (0.8 if loose else 0.76)) & (gr > 0.5)
sp = sk(P, True)
n, lab = cv2.connectedComponents(cv2.morphologyEx(sp.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)), connectivity=8)
REG = {  # name: (warp, seeds, ymin, fade0, fade1)
    'legs': ('v5/warp_legs.npy', [(675, 1300), (936, 1300)], 1150, 2190, 2290),
    'torso': ('v5/warp_bellysil.npy', [(800, 900)], 560, 2000, 2001),
    'armL': ('v5/warp_armL.npy', [(590, 900)], 560, 2000, 2001),
    'armR': ('v5/warp_armR.npy', [(1100, 900)], 560, 2000, 2001),
    'handL': ('v5/warp_handL.npy', [(380, 1150)], 1060, 2000, 2001),
    'handR': ('v5/warp_handR.npy', [(1272, 1150)], 1060, 2000, 2001),
}
lit = np.array([220, 155, 127], np.float32)
litP = np.array([226, 160, 134], np.float32)
su0 = sk(U)
g = np.ones_like(P)
ys = np.arange(H)[:, None]
for name, (wp, seeds, ymin, f0, f1) in REG.items():
    labs = {lab[y, x] for x, y in seeds} - {0}
    if not labs: print(name, 'no component'); continue
    m = np.isin(lab, list(labs))
    m = cv2.dilate(m.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & sp
    m &= (ys >= ymin)
    W = np.load(wp).astype(np.float32)
    Uw = cv2.warpAffine(U, W, (Wd, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
    su = sk(Uw).astype(np.float32)
    # U skin usable for planes: exclude pale tan-band pixels (G/R > 0.77) from lightening
    gru = Uw[..., 1] / np.maximum(Uw[..., 0], 1)
    f = np.clip(Uw / lit, 0.55, 1.12)
    f = np.where((gru > 0.77)[..., None], np.minimum(f, 1.0), f)
    num = cv2.GaussianBlur(f * su[..., None], (0, 0), 4); den = cv2.GaussianBlur(su, (0, 0), 4)[..., None]
    ff = np.clip(np.where(su[..., None] > 0, f, num / np.maximum(den, 1e-3)), 0.55, 1.12)
    ff = cv2.medianBlur((ff / 1.2 * 255).astype(np.uint8), 13).astype(np.float32) / 255 * 1.2
    # P's own shade factor relative to its lit skin; combine as the darker of the two (no double shading)
    fp = np.clip(P / litP, 0.3, 1.0)
    lfp = 0.3 * fp[..., 0] + 0.59 * fp[..., 1] + 0.11 * fp[..., 2]
    lff = 0.3 * ff[..., 0] + 0.59 * ff[..., 1] + 0.11 * ff[..., 2]
    gd = np.where((lff < lfp)[..., None], ff / np.maximum(fp, 1e-3), 1.0)          # darken only where U is darker
    gl = np.where(((lff > 1.0) & (lfp > 0.97))[..., None], ff, 1.0)                # lighten lit planes only on lit P skin
    gg = np.clip(gd * gl, 0.5, 1.12)
    w = (m * np.clip((f1 - ys) / max(f1 - f0, 1), 0, 1)).astype(np.float32)[..., None]
    g = g * (1 + (gg - 1) * w)
    print(name, 'px', int(m.sum()))
out = P * g
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(dst)
