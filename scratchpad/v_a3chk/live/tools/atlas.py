#!/usr/bin/env python3
"""Pack his layer parts into atlases and write rig.json's "layers" section (schema v1, read by js/rig.js).

Input: a folder of full-frame RGBA PNGs (one per part, the size of body.jpg, straight alpha) and a spec JSON with
everything that is not pixels: order, z, items, under (with statuses), face pieces, hideWhen/needs, bg.

Each part is cut on the global 32 px grid, empty tiles are dropped, identical tiles are stored once, and tiles go into
2048 x 2048 atlases in a plain grid (every tile is the same size, so a grid is the tightest shelf). Colour under alpha 0
is set to 0 first, so unpacking gives back each part byte for byte. Atlases are PNG RGBA with no gAMA/iCCP/sRGB chunks.

    python3 atlas.py pack  --parts DIR --spec spec.json --rig rig.json --base body.jpg --out OUTDIR [--rig-out rig.json]
    python3 atlas.py check --rig OUTDIR/rig.json --parts DIR       (round trip: every part back byte for byte)
    python3 atlas.py unpack --rig OUTDIR/rig.json --part NAME --to part.png

OUTDIR gets layers/atlas<i>.png and rig.json (the input rig.json with "layers" replaced). Slot parts (no pixels yet) are
listed in the spec with "slot": true and get no tiles.
"""
import argparse
import hashlib
import json
import os
import sys

import numpy as np
from PIL import Image

TILE = 32
ATLAS = 2048


def md5_file(path):
    h = hashlib.md5()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def load_rgba(path):
    im = Image.open(path)
    if im.mode != 'RGBA':
        im = im.convert('RGBA')
    a = np.asarray(im, dtype=np.uint8).copy()
    a[a[..., 3] == 0] = 0          # colour under alpha 0 never shows; zero it so tiles dedupe and round-trip exactly
    return a


def save_png(arr, path):
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    Image.fromarray(arr, 'RGBA').save(path, format='PNG', compress_level=9)


def cut_tiles(arr, tile=TILE):
    """[(fx, fy, tile_bytes_array)] for every non-empty tile on the global grid, row-major; and the alpha bbox."""
    h, w = arr.shape[:2]
    ys, xs = np.nonzero(arr[..., 3])
    if not len(xs):
        return [], None
    bbox = [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1]
    out = []
    for fy in range(bbox[1] // tile * tile, bbox[3], tile):
        for fx in range(bbox[0] // tile * tile, bbox[2], tile):
            t = np.zeros((tile, tile, 4), np.uint8)
            src = arr[fy:fy + tile, fx:fx + tile]
            t[:src.shape[0], :src.shape[1]] = src
            if t[..., 3].any():
                out.append((fx, fy, t))
    return out, bbox


def pack(parts, tile=TILE, atlas=ATLAS):
    """parts: {name: full-frame RGBA array}. Returns (atlas arrays, {name: {bbox, tiles}}, stats)."""
    per_row = atlas // tile
    per_atlas = per_row * per_row
    slots = {}               # tile bytes -> (atlas, ax, ay)
    order = []               # unique tiles in first-seen order
    entries = {}
    total = 0
    for name, arr in parts.items():
        tiles, bbox = cut_tiles(arr, tile)
        lst = []
        for fx, fy, t in tiles:
            total += 1
            key = t.tobytes()
            if key not in slots:
                k = len(order)
                a, r = divmod(k, per_atlas)
                slots[key] = (a, (r % per_row) * tile, (r // per_row) * tile)
                order.append(t)
            a, ax, ay = slots[key]
            lst.append([a, ax, ay, fx, fy])
        entries[name] = {'bbox': bbox, 'tiles': lst}
    n_atlas = (len(order) + per_atlas - 1) // per_atlas
    atlases = []
    for a in range(n_atlas):
        used = min(per_atlas, len(order) - a * per_atlas)
        rows = (used + per_row - 1) // per_row
        img = np.zeros((rows * tile, atlas, 4), np.uint8)
        for r in range(used):
            t = order[a * per_atlas + r]
            ax, ay = (r % per_row) * tile, (r // per_row) * tile
            img[ay:ay + tile, ax:ax + tile] = t
        atlases.append(img)
    return atlases, entries, {'tiles': total, 'unique': len(order), 'atlases': n_atlas}


def unpack_part(entry, atlases, frame, tile=TILE):
    w, h = frame
    out = np.zeros((h, w, 4), np.uint8)
    for a, ax, ay, fx, fy in entry.get('tiles') or []:
        tw, th = min(tile, w - fx), min(tile, h - fy)
        out[fy:fy + th, fx:fx + tw] = atlases[a][ay:ay + th, ax:ax + tw]
    return out


def build(parts_dir, spec, rig, base, out_dir, tile=TILE, atlas=ATLAS):
    frame = list(rig['size'])
    names = [n for n, p in spec['parts'].items() if not p.get('slot')]
    arrs = {}
    for n in names:
        p = os.path.join(parts_dir, n + '.png')
        a = load_rgba(p)
        if [a.shape[1], a.shape[0]] != frame:
            raise SystemExit('%s: %dx%d, not the body frame %s' % (p, a.shape[1], a.shape[0], frame))
        arrs[n] = a
    atl, entries, stats = pack(arrs, tile, atlas)
    files = []
    for i, img in enumerate(atl):
        rel = 'layers/atlas%d.png' % i
        save_png(img, os.path.join(out_dir, rel))
        files.append({'file': rel, 'size': [img.shape[1], img.shape[0]], 'md5': md5_file(os.path.join(out_dir, rel))})
    parts = {}
    for n, p in spec['parts'].items():
        e = {k: v for k, v in p.items() if k not in ('bbox', 'tiles')}
        if not p.get('slot'):
            e.update(entries[n])
            e['md5'] = hashlib.md5(arrs[n].tobytes()).hexdigest()   # of the raw RGBA frame, for the round trip
        parts[n] = e
    layers = {'v': 1, 'base': {'file': rig.get('body') or 'body.jpg', 'md5': md5_file(base)}, 'frame': frame, 'tile': tile,
              'bg': spec.get('bg', [201, 201, 203]), 'atlases': files,
              'order': spec.get('order') or sorted(parts, key=lambda n: parts[n].get('z', 0)), 'parts': parts,
              'items': spec.get('items', {}), 'under': spec.get('under', {})}
    for k in ('body', 'face', 'usual', 'floor', '_note'):
        if k in spec:
            layers[k] = spec[k]
    return layers, stats


def check(rig_path, parts_dir):
    rig = json.load(open(rig_path))
    L = rig['layers']
    root = os.path.dirname(rig_path)
    atl = []
    for a in L['atlases']:
        p = os.path.join(root, a['file'])
        if md5_file(p) != a['md5']:
            raise SystemExit('%s: md5 differs from rig.json' % p)
        atl.append(np.asarray(Image.open(p).convert('RGBA'), dtype=np.uint8))
    bad = []
    for n, e in L['parts'].items():
        if e.get('slot'):
            continue
        got = unpack_part(e, atl, L['frame'], L.get('tile', TILE))
        want = load_rgba(os.path.join(parts_dir, n + '.png'))
        if not np.array_equal(got, want):
            bad.append(n)
    return bad


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    a = sub.add_parser('pack')
    a.add_argument('--parts', required=True)
    a.add_argument('--spec', required=True)
    a.add_argument('--rig', required=True, help='the rig.json to add "layers" to')
    a.add_argument('--base', required=True, help='body.jpg the parts were cut from (its md5 goes in layers.base)')
    a.add_argument('--out', required=True)
    a.add_argument('--rig-out', default=None)
    a.add_argument('--tile', type=int, default=TILE)
    a.add_argument('--atlas', type=int, default=ATLAS)
    c = sub.add_parser('check')
    c.add_argument('--rig', required=True)
    c.add_argument('--parts', required=True)
    u = sub.add_parser('unpack')
    u.add_argument('--rig', required=True)
    u.add_argument('--part', required=True)
    u.add_argument('--to', required=True)
    o = ap.parse_args(argv)
    if o.cmd == 'pack':
        rig = json.load(open(o.rig))
        spec = json.load(open(o.spec))
        layers, stats = build(o.parts, spec, rig, o.base, o.out, o.tile, o.atlas)
        rig['layers'] = layers
        dst = o.rig_out or os.path.join(o.out, 'rig.json')
        with open(dst, 'w') as f:
            json.dump(rig, f, indent=1)
            f.write('\n')
        print(json.dumps({'rig': dst, **stats, 'atlasBytes': sum(os.path.getsize(os.path.join(o.out, x['file'])) for x in layers['atlases'])}))
        bad = check(dst, o.parts)
        if bad:
            raise SystemExit('round trip failed: %s' % bad)
        print('round trip: every part back byte for byte')
    elif o.cmd == 'check':
        bad = check(o.rig, o.parts)
        print('round trip ok' if not bad else 'round trip failed: %s' % bad)
        return 1 if bad else 0
    elif o.cmd == 'unpack':
        rig = json.load(open(o.rig))
        L = rig['layers']
        root = os.path.dirname(o.rig)
        atl = [np.asarray(Image.open(os.path.join(root, a['file'])).convert('RGBA'), dtype=np.uint8) for a in L['atlases']]
        save_png(unpack_part(L['parts'][o.part], atl, L['frame'], L.get('tile', TILE)), o.to)
    return 0


if __name__ == '__main__':
    sys.exit(main())
