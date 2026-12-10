"""Align original 7570699c's head to r1's frame by the two iris centres (similarity), for overlay/measurement."""
import sys, os, json
import numpy as np, cv2
from PIL import Image
from scipy import ndimage as ndi
OG = '/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/7570699c-image.png'
R1 = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/front_face/clothed_v15face.png'
og = np.asarray(Image.open(OG).convert('RGB')).astype(float)
r, g, b = og[..., 0], og[..., 1], og[..., 2]
cyan = (g > 180) & (b > 160) & (r < 120)
cyan[:, :600] = False; cyan[:, 1000:] = False; cyan[:200] = False; cyan[420:] = False
lab, n = ndi.label(cyan)
sizes = ndi.sum(cyan, lab, range(1, n + 1))
idx = np.argsort(sizes)[::-1][:2] + 1
cs = sorted([ndi.center_of_mass(cyan, lab, i)[::-1] for i in idx])
print('og iris centres (x,y):', cs, 'sizes', sorted(sizes)[::-1][:2])
src = np.array(cs)
dst = np.array([[745.64, 272.94], [853.58, 273.64]])
# similarity from 2 points
v1 = src[1] - src[0]; v2 = dst[1] - dst[0]
s = np.linalg.norm(v2) / np.linalg.norm(v1)
ang = np.arctan2(v2[1], v2[0]) - np.arctan2(v1[1], v1[0])
c, si = s * np.cos(ang), s * np.sin(ang)
A = np.array([[c, -si, 0], [si, c, 0]])
A[:, 2] = dst[0] - A[:, :2] @ src[0]
print('scale', s, 'rot deg', np.degrees(ang))
json.dump({'A': A.tolist(), 'src': src.tolist(), 'dst': dst.tolist()}, open('work_og_align.json', 'w'))
H, W = 2528, 1696
warped = cv2.warpAffine(og.astype(np.float32), A, (W, H), flags=cv2.INTER_CUBIC, borderValue=(128, 128, 128))
Image.fromarray(np.clip(warped, 0, 255).astype(np.uint8)).save('og7570_in_r1.png')
r1 = np.asarray(Image.open(R1).convert('RGB')).astype(float)
box = (600, 40, 1040, 480)
x0, y0, x1, y1 = box
a = warped[y0:y1, x0:x1]; bb = r1[y0:y1, x0:x1]
blend = 0.5 * a + 0.5 * bb
# grid
def grid(im):
    im = im.copy()
    for x in range(x0 - x0 % 25 + 25, x1, 25):
        im[:, x - x0] = im[:, x - x0] * 0.5 + np.array([0, 160, 255]) * 0.5 if x % 50 else im[:, x - x0] * 0.3 + np.array([0, 0, 255]) * 0.7
    for y in range(y0 - y0 % 25 + 25, y1, 25):
        im[y - y0] = im[y - y0] * 0.5 + np.array([255, 0, 200]) * 0.5 if y % 50 else im[y - y0] * 0.3 + np.array([255, 0, 0]) * 0.7
    return im
row = np.concatenate([grid(a), np.full((y1 - y0, 6, 3), 255.), grid(bb), np.full((y1 - y0, 6, 3), 255.), grid(blend)], 1)
Image.fromarray(np.clip(row, 0, 255).astype(np.uint8)).save('look/og_vs_r1_aligned.png')
