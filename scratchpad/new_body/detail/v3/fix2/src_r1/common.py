"""Shared loading + masks for v3 (adapted from A2/build_A2.py, same thresholds)."""
import os, numpy as np, cv2
from PIL import Image
from skimage.color import rgb2lab, lab2rgb
from scipy import ndimage as ndi
HERE = os.path.dirname(os.path.abspath(__file__))
DET = os.path.dirname(HERE)
T5P = os.path.join(os.path.dirname(DET), 'tall5', 'T5.png')
AP = os.path.join(DET, 'cand_A.png')
T = np.array(Image.open(T5P).convert('RGB')).astype(np.float32)
A = np.array(Image.open(AP).convert('RGB')).astype(np.float32)
H, W = T.shape[:2]
Ti = T.astype(int); R, G, B = Ti[..., 0], Ti[..., 1], Ti[..., 2]
gray = T.mean(2)
YY, XX = np.mgrid[0:H, 0:W]
def hexc(h): h = h.lstrip('#'); return np.array([int(h[i:i+2], 16) for i in (0, 2, 4)], np.float32)
def gblur(a, s): return cv2.GaussianBlur(a.astype(np.float32), (0, 0), s)
def box(x0, y0, x1, y1): return (XX >= x0) & (XX < x1) & (YY >= y0) & (YY < y1)
EYES = box(862, 292, 946, 372) | box(952, 276, 1068, 364)
_near = (XX - 930) ** 2 + (YY - 396) ** 2 <= 12 ** 2
_stud = _near & ((Ti.max(2) - Ti.min(2)) < 30) & (Ti.mean(2) < 175)
_stud = ndi.binary_fill_holes(cv2.morphologyEx(_stud.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))).astype(np.uint8)
_nl, _lb, _st, _ = cv2.connectedComponentsWithStats(_stud)
_stud = _lb == (1 + int(np.argmax(_st[1:, 4])))
NOSE_STUD = cv2.dilate(_stud.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))) > 0
NOSE_SOFT = np.clip(cv2.distanceTransform((~NOSE_STUD).astype(np.uint8), cv2.DIST_L2, 5) / 2.0, 0, 1)
BROW_STUD = (XX - 1034) ** 2 + (YY - 284) ** 2 <= 12 ** 2
skin = (R > 150) & (R >= G) & (G >= B - 5) & ((R - B) > 12) & ((R - B) < 120)
filled = cv2.morphologyEx(skin.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
filled = ndi.binary_fill_holes(filled).astype(np.uint8)
ncomp, lbl = cv2.connectedComponents(filled)
def comp_at(x, y):
    l = lbl[y, x]; assert l > 0, (x, y); return lbl == l
ARM_L, HAND_L = comp_at(620, 900), comp_at(300, 1290)
ARM_R, HAND_R = comp_at(1300, 900), comp_at(1620, 1290)
BELLY = comp_at(951, 1150)
NECK = filled.astype(bool) & box(840, 515, 1065, 640)
FACE = skin & box(830, 230, 1100, 497)
BODY = ARM_L | HAND_L | ARM_R | HAND_R | BELLY | NECK
outline = (np.abs(R - B) < 16) & (np.abs(R - G) < 16) & (gray > 120) & (gray < 215)
dark = gray < 90
objects = cv2.morphologyEx(dark.astype(np.uint8), cv2.MORPH_OPEN, np.ones((9, 9), np.uint8)) > 0
objects = cv2.dilate(objects.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
metal = box(912, 1058, 982, 1150) & (((R - B) < 22) | (gray < 175))
metal = cv2.dilate(metal.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
REG = (cv2.dilate(BODY.astype(np.uint8), np.ones((13, 13), np.uint8)) > 0) & ~outline & ~objects & ~metal & (YY > 500)
REG &= ~(cv2.dilate(outline.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0) | BODY
tattoo = (BELLY | (cv2.dilate(BELLY.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0)) & (box(730, 1110, 830, 1185) | box(1080, 1110, 1190, 1185)) \
    & (((R - B) < 20) | (gray < 150))
tattoo = cv2.dilate(tattoo.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
def skin_now(X): return ((X[..., 0] > 140) & (X[..., 0] >= X[..., 1]) & ((X[..., 0] - X[..., 2]) > 12)).astype(np.float32)
def save(X, p): Image.fromarray(np.clip(np.round(X), 0, 255).astype(np.uint8)).save(p)
def tolab(X): return rgb2lab(np.clip(X, 0, 255) / 255.0)
def fromlab(L): return np.clip(lab2rgb(L) * 255, 0, 255).astype(np.float32)
