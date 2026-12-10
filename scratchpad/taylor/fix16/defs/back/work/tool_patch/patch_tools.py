#!/usr/bin/env python3
"""Additive, backward-compatible patches to the shared defs tools (fix round 1, back view).
1. defline.py: shade items may give "map": "coverage.png" (8- or 16-bit grayscale, base size)
   instead of a polygon/curve. Existing items render exactly as before.
2. gate.py: check G also accepts extra measured v14 reference inks listed in
   tools/ink_refs_extra.json (per view / view_kind). No file or no entry = unchanged.
Backups of the originals go to this folder. Atomic replace."""
import hashlib, os, shutil, sys
TOOLS = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/defs/tools'
HERE = os.path.dirname(os.path.abspath(__file__))

def patch(name, md5, reps):
    p = os.path.join(TOOLS, name)
    src = open(p).read()
    h = hashlib.md5(src.encode()).hexdigest()
    if h != md5:
        print(name, 'md5 changed (', h, ') - someone edited it; aborting this file'); return False
    shutil.copyfile(p, os.path.join(HERE, name + '.orig'))
    for old, new in reps:
        assert src.count(old) == 1, (name, old[:60])
        src = src.replace(old, new)
    tmp = p + '.tmp_back'
    open(tmp, 'w').write(src)
    os.chmod(tmp, os.stat(p).st_mode)
    os.replace(tmp, p)
    print('patched', name); return True

patch('defline.py', '9f5398f1beecb33bc396b9e8b6732763', [
("""     "points": [...], "curve": ..., "width": 40   a soft wide stroke,
""",
"""     "points": [...], "curve": ..., "width": 40   a soft wide stroke, or
     "map": "coverage.png"   a grayscale coverage map the size of the base
                          (8-bit 0-255 or 16-bit 0-65535 = coverage 0..1), for a
                          computed smooth field; feather defaults to 0 for maps,
"""),
("""def clip_mask(spec, fm, shape, cache):""",
"""def load_cov_map(path, shape):
    \"\"\"Coverage map for a shade item ("map"): 8-bit or 16-bit grayscale PNG -> float 0..1.\"\"\"
    im = Image.open(path)
    a = np.array(im)
    if a.ndim == 3:
        a = a[..., 0]
    scale = 65535.0 if (im.mode.startswith('I') or a.dtype == np.uint16 or a.max() > 255) else 255.0
    a = np.clip(a.astype(np.float32) / scale, 0, 1)
    if a.shape != tuple(shape[:2]):
        raise ValueError(f'map {path} is {a.shape}, image is {shape[:2]}')
    return a


def clip_mask(spec, fm, shape, cache):"""),
("""            if 'polygon' in it:
                cov = dl.polygon_coverage(it['polygon'], (H, W), ss=ss, filt=filt)""",
"""            if 'map' in it:
                cov = load_cov_map(it['map'], (H, W))
            elif 'polygon' in it:
                cov = dl.polygon_coverage(it['polygon'], (H, W), ss=ss, filt=filt)"""),
("""            cov = dl.feather(cov, float(it.get('feather', 10.0)))""",
"""            cov = dl.feather(cov, float(it.get('feather', 0.0 if 'map' in it else 10.0)))"""),
])

patch('gate.py', 'c9aab4c8d3436ce7d3ecce575e8b75d5', [
("""                           dE76 <= 8 of a measured v14 ink: this view's dark ink
                           or the brown crease ink of the front hip V.""",
"""                           dE76 <= 8 of a measured v14 ink: this view's dark ink
                           or the brown crease ink of the front hip V, plus any
                           measured v14 inks listed for this view in
                           tools/ink_refs_extra.json (e.g. the back's family-B
                           secondary-line brown)."""),
("""def regions(change, pad=12, merge=10, tile=220, H=None, W=None):""",
"""def extra_inks(view, kind):
    \"\"\"Extra measured v14 reference inks for check G from tools/ink_refs_extra.json:
    {"<view>": {label: [r, g, b]}, "<view>_<kind>": {...}}. Keys starting with '_' are notes.\"\"\"
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ink_refs_extra.json')
    if not os.path.exists(p):
        return {}
    with open(p) as f:
        d = json.load(f)
    out = {}
    for key in (str(view), f'{view}_{kind}'):
        for k, v in (d.get(key) or {}).items():
            if not str(k).startswith('_'):
                out[k] = v
    return out


def regions(change, pad=12, merge=10, tile=220, H=None, W=None):"""),
("""            refs['v14 crease ink (front hip V)'] = style['reference']['ink_crease_rgb']
""",
"""            refs['v14 crease ink (front hip V)'] = style['reference']['ink_crease_rgb']
        refs.update(extra_inks(view, kind))
"""),
])
