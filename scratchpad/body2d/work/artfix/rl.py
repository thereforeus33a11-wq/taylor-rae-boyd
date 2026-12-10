"""rl.py: read parts from an app's rig (atlases + rig.json layers) and compose them."""
import json, hashlib
import numpy as np
from PIL import Image

class Rig:
    def __init__(self, app):
        self.app = app
        self.r = json.load(open(app + '/rig/rig.json'))
        self.L = self.r['layers']
        self.atl = [np.asarray(Image.open(app + '/rig/' + a['file']).convert('RGBA'), dtype=np.uint8) for a in self.L['atlases']]
        self.W, self.H = self.L['frame']; self.T = self.L['tile']
        self._c = {}
    def part(self, n):
        if n in self._c: return self._c[n]
        e = self.L['parts'][n]; out = np.zeros((self.H, self.W, 4), np.uint8); T = self.T
        for a, ax, ay, fx, fy in e.get('tiles') or []:
            tw, th = min(T, self.W - fx), min(T, self.H - fy)
            out[fy:fy+th, fx:fx+tw] = self.atl[a][ay:ay+th, ax:ax+tw]
        self._c[n] = out
        return out
    def drawn(self):
        return [n for n, e in sorted(self.L['parts'].items(), key=lambda kv: kv[1]['z']) if e.get('tiles')]
    def compose(self, names, box=None, extra=None):
        x0, y0, x1, y1 = box or (0, 0, self.W, self.H)
        c = np.ones((y1 - y0, x1 - x0, 3)) * np.array(self.L['bg'], float)
        items = [(self.L['parts'][n]['z'], n, None) for n in names]
        for k, (z, arr) in (extra or {}).items():
            items = [t for t in items if t[1] != k] + [(z, k, arr)]
        for z, n, arr in sorted(items):
            p = (arr if arr is not None else self.part(n))[y0:y1, x0:x1].astype(float)
            a = p[..., 3:4] / 255
            c = c * (1 - a) + p[..., :3] * a
        return c

def up(a, s):
    a = np.clip(np.round(a), 0, 255).astype(np.uint8)
    return Image.fromarray(a).resize((a.shape[1] * s, a.shape[0] * s), Image.NEAREST)
