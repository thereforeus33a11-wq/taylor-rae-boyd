"""ulib.py: shared helpers for the underlayer builds (load his layers, composite any set of parts, crops, sheets).

Layers are the full-frame straight-alpha RGBA PNGs listed in LAYERDIR/layers.json (body.jpg frame, 1664 x 2496).
Composite order = z order; face sprites are placed at neutral_anchor - pivot."""
import json, hashlib, os
import numpy as np
from PIL import Image

B2 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LD = os.path.join(B2, 'layers')
JPG = os.path.join(B2, 'app', 'rig', 'body.jpg')


def md5(path):
    return hashlib.md5(open(path, 'rb').read()).hexdigest()


class Layers:
    def __init__(self, ld=LD):
        self.ld = ld
        self.j = json.load(open(os.path.join(ld, 'layers.json')))
        self.bg = np.array(self.j['bg'], np.float64)
        self.parts = {p['name']: p for p in self.j['parts']}
        self.cache = {}
        self.src = np.asarray(Image.open(JPG).convert('RGB'))
        self.H, self.W = self.src.shape[:2]

    def built(self):
        return [p['name'] for p in sorted(self.j['parts'], key=lambda p: p['z']) if not p.get('slot')]

    def rgba(self, name):
        """uint8 full-frame RGBA of a built part (face sprites placed at their neutral anchor)."""
        if name in self.cache:
            return self.cache[name]
        p = self.parts[name]
        if p.get('face'):
            spr = np.asarray(Image.open(os.path.join(self.ld, p['face']['sprite'])).convert('RGBA'))
            ax, ay = p['face']['neutral_anchor']
            px, py = p['face']['pivot']
            ox, oy = int(round(ax - px)), int(round(ay - py))
            out = np.zeros((self.H, self.W, 4), np.uint8)
            out[oy:oy + spr.shape[0], ox:ox + spr.shape[1]] = spr
        else:
            out = np.asarray(Image.open(os.path.join(self.ld, p['file'])).convert('RGBA'))
        self.cache[name] = out
        return out

    def z(self, name):
        return self.parts[name]['z']


def composite(L, names, extra=None, box=None, bg=True):
    """Float RGB composite of the named parts (z order) plus extra {name: (z, rgba uint8 full frame)}.
    box = (x0, y0, x1, y1) limits the work to that crop; returns (rgb float, alpha float) of the crop."""
    extra = extra or {}
    items = [(L.z(n), n, None) for n in names] + [(z, n, a) for n, (z, a) in extra.items()]
    items.sort(key=lambda t: t[0])
    x0, y0, x1, y1 = box or (0, 0, L.W, L.H)
    rgb = np.zeros((y1 - y0, x1 - x0, 3)) + (L.bg if bg else 0)
    al = np.zeros((y1 - y0, x1 - x0))
    for z, n, a in items:
        im = (a if a is not None else L.rgba(n))[y0:y1, x0:x1].astype(np.float64)
        aa = im[..., 3:4] / 255.0
        rgb = rgb * (1 - aa) + im[..., :3] * aa
        al = al * (1 - aa[..., 0]) + aa[..., 0]
    return rgb, al


def gpu_composite(L, names, extra=None, box=None):
    extra = extra or {}
    items = [(L.z(n), n, None) for n in names] + [(z, n, a) for n, (z, a) in extra.items()]
    items.sort(key=lambda t: t[0])
    x0, y0, x1, y1 = box or (0, 0, L.W, L.H)
    rgb = np.zeros((y1 - y0, x1 - x0, 3)) + np.round(L.bg)
    for z, n, a in items:
        im = (a if a is not None else L.rgba(n))[y0:y1, x0:x1].astype(np.float64)
        aa = im[..., 3:4] / 255.0
        rgb = np.round(im[..., :3] * aa + rgb * (1 - aa))
    return rgb


def diffstat(c, src):
    d = np.abs(np.round(c).astype(np.int32) - src.astype(np.int32)).max(2)
    return dict(max=int(d.max()), px1=int((d == 1).sum()), px2plus=int((d >= 2).sum()))


def save_rgba(path, arr):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    a = arr.copy()
    a[a[..., 3] == 0, :3] = 0
    Image.fromarray(a, 'RGBA').save(path, optimize=True)
    return md5(path)


def up(img, s, nearest=True):
    im = Image.fromarray(np.clip(np.round(img), 0, 255).astype(np.uint8))
    return im.resize((im.width * s, im.height * s), Image.NEAREST if nearest else Image.LANCZOS)
