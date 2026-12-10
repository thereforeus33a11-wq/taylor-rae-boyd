"""Small manual patches.  python patch.py src dst cfg.json
cfg = {"ops": [
  {"op": "fill", "box": [x0,y0,x1,y1], "rgb": [r,g,b], "where": "skin_dark"|"all"|"tanish", "ymax": 200},
  {"op": "line", "pts": [[x,y],...], "w": 2.2, "rgb": [r,g,b], "clip": [x0,y0,x1,y1]},
  {"op": "copy", "box": [x0,y0,x1,y1], "src": "file.png", "feather": 1.0, "mask": "diff"|"all"},
  {"op": "poly", "pts": [[x,y],...], "rgb": [r,g,b]}           # 4x antialiased flat fill
]}"""
import json, sys
import cv2, numpy as np
from PIL import Image, ImageDraw

src, dst, cfgp = sys.argv[1:4]
cfg = json.load(open(cfgp))
a = np.asarray(Image.open(src).convert('RGB')).astype(np.float32)
H, W = a.shape[:2]
SS = 4


def cov_draw(fn):
    im = Image.new('L', (W * SS, H * SS), 0)
    fn(ImageDraw.Draw(im))
    return np.asarray(im.resize((W, H), Image.BOX)).astype(np.float32) / 255


def P(p):
    return (p[0] * SS + SS / 2 - 0.5, p[1] * SS + SS / 2 - 0.5)


for op in cfg['ops']:
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    Y = 0.3 * R + 0.59 * G + 0.11 * B
    if op['op'] == 'fill':
        x0, y0, x1, y1 = op['box']
        m = np.zeros((H, W), bool); m[y0:y1, x0:x1] = True
        w = op.get('where', 'all')
        if w == 'skin_dark':
            m &= (R - B > 40) & (Y < op.get('ymax', 200)) & (Y > op.get('ymin', 60))
        elif w == 'tanish':
            m &= (R - B > 40) & (G / np.maximum(R, 1) < op.get('gr', 0.79)) & (Y > op.get('ymin', 60))
        a[m] = np.array(op['rgb'], np.float32)
        print('fill', int(m.sum()))
    elif op['op'] == 'line':
        pts = [P(p) for p in op['pts']]
        c = cov_draw(lambda d: d.line(pts, fill=255, width=int(round(op['w'] * SS)), joint='curve'))
        if op.get('clip'):
            x0, y0, x1, y1 = op['clip']; m = np.zeros((H, W), np.float32); m[y0:y1, x0:x1] = 1; c *= m
        a = a * (1 - c[..., None]) + np.array(op['rgb'], np.float32) * c[..., None]
    elif op['op'] == 'poly':
        pts = [P(p) for p in op['pts']]
        c = cov_draw(lambda d: d.polygon(pts, fill=255))
        a = a * (1 - c[..., None]) + np.array(op['rgb'], np.float32) * c[..., None]
    elif op['op'] == 'copy':
        x0, y0, x1, y1 = op['box']
        s = np.asarray(Image.open(op['src']).convert('RGB')).astype(np.float32)
        m = np.zeros((H, W), np.float32); m[y0:y1, x0:x1] = 1
        if op.get('mask_poly'):
            m = cov_draw(lambda d: d.polygon([P(p) for p in op['mask_poly']], fill=255))
        fe = op.get('feather', 0)
        if fe:
            m = cv2.GaussianBlur(m, (0, 0), fe)
        a = a * (1 - m[..., None]) + s * m[..., None]
Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(dst)
