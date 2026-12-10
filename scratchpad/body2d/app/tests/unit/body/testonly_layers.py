#!/usr/bin/env python3
"""TEST-ONLY stand-in layers for exercising the layered-body engine (js/rig.js compose path, js/appearance.js).

Cut from body.jpg with plain colour-and-box masks: a background part, one skin part, tee, jeans, each boot, each glove
and the choker (the choker with a soft one-pixel rim unmixed over a flat skin colour, so the alpha path is used). Under
parts are flat fills, there only to test what shows when something comes off. None of this is his art: the real parts
come from the layer build. The output folder name carries "testonly".

    python3 tests/unit/body/testonly_layers.py --rig rig/rig.json --body rig/body.jpg --out DIR_testonly
    (tests/unit/body/layers.browser.mjs runs this into LIVE2/layers_testonly when that is missing or stale)

DIR gets: parts/*.png, spec.json, rig.json (+ layers/atlas*.png), rig_face.json (+ layers/face/p_vamp_R.png, a green
test dot placed by the face anchors), ref_dressed.png and ref_choker_off.png (the composite each look should give,
computed with the GPU's arithmetic: premultiply in float, blend, round to 8 bits after every part).
"""
import argparse
import json
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'tools'))
import atlas  # noqa: E402  (tools/atlas.py, the packer the real layers go through)

BG = (201, 201, 203)
SKIN = (205, 150, 140)        # flat stand-in skin under the choker rim and in the under parts
PALM = (202, 134, 127)


def box(H, W, x0, y0, x1, y1):
    m = np.zeros((H, W), bool)
    m[y0:y1, x0:x1] = True
    return m


def gpu_composite(parts_in_order, frame, bg=BG):
    """dst = round((rgb * a) + dst * (1 - a)) per part, as the compose pass does on an RGBA8 target."""
    w, h = frame
    dst = np.empty((h, w, 3), np.float64)
    dst[:] = np.array(bg, np.float64) / 255.0
    dst = np.floor(dst * 255.0 + 0.5) / 255.0
    for arr in parts_in_order:
        a = arr[..., 3:4].astype(np.float64) / 255.0
        src = arr[..., :3].astype(np.float64) / 255.0 * a
        out = src + dst * (1.0 - a)
        dst = np.floor(out * 255.0 + 0.5) / 255.0
    return np.clip(np.floor(dst * 255.0 + 0.5), 0, 255).astype(np.uint8)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--rig', required=True)
    ap.add_argument('--body', required=True)
    ap.add_argument('--out', required=True)
    o = ap.parse_args(argv)
    if 'testonly' not in os.path.basename(os.path.normpath(o.out)):
        raise SystemExit('the output folder name must say testonly')
    rig = json.load(open(o.rig))
    img = np.asarray(Image.open(o.body).convert('RGB')).astype(np.int16)
    H, W = img.shape[:2]
    R, G, B = img[..., 0], img[..., 1], img[..., 2]
    val = img.max(-1)
    bgm = np.abs(img - np.array(BG)).max(-1) <= 4
    dark = (val < 120) & (np.abs(R - G) < 16) & ~bgm
    owner = np.full((H, W), '', object)
    masks = {}
    order_claim = [
        ('choker', (val < 95) & box(H, W, 798, 500, 902, 541)),
        ('gloves_R', dark & box(H, W, 278, 1078, 434, 1231)),
        ('gloves_L', dark & box(H, W, 1239, 1080, 1398, 1229)),
        ('boots_R', (val < 130) & ~bgm & box(H, W, 470, 1990, 832, 2460)),
        ('boots_L', (val < 130) & ~bgm & box(H, W, 832, 1990, 1195, 2460)),
        ('tee', dark & box(H, W, 577, 560, 1115, 901)),
        ('jeans', dark & box(H, W, 560, 1009, 1100, 1990)),
        ('bg', bgm),
    ]
    taken = np.zeros((H, W), bool)
    for n, m in order_claim:
        m = m & ~taken
        masks[n] = m
        taken |= m
    masks['skin_body'] = ~taken
    u8 = img.astype(np.uint8)

    def solid(m, rgb=None):
        a = np.zeros((H, W, 4), np.uint8)
        a[m, :3] = u8[m] if rgb is None else np.array(rgb, np.uint8)
        a[m, 3] = 255
        return a

    parts = {n: solid(masks[n]) for n in masks}
    # the choker's rim: soft, unmixed over flat skin (the skin part carries that skin colour under the rim)
    ch = masks['choker']
    nb = np.zeros_like(ch)
    nb[1:, :] |= ~ch[:-1, :]
    nb[:-1, :] |= ~ch[1:, :]
    nb[:, 1:] |= ~ch[:, :-1]
    nb[:, :-1] |= ~ch[:, 1:]
    rim = ch & nb
    a8 = 153
    a = a8 / 255.0
    cd = np.array(SKIN, np.float64)
    soft = 0
    for y, x in zip(*np.nonzero(rim)):
        p = img[y, x].astype(np.float64)
        F = np.floor((p - (1 - a) * cd) / a + 0.5)
        if (F < 0).any() or (F > 255).any():
            continue
        back = np.floor(F * a + cd * (1 - a) + 0.5)
        if np.abs(back - p).max() > 1:
            continue
        parts['choker'][y, x] = [F[0], F[1], F[2], a8]
        parts['skin_body'][y, x] = [SKIN[0], SKIN[1], SKIN[2], 255]
        soft += 1
    # test under parts: flat fills
    grow = ch.copy()
    grow[1:, :] |= ch[:-1, :]
    grow[:-1, :] |= ch[1:, :]
    grow[:, 1:] |= ch[:, :-1]
    grow[:, :-1] |= ch[:, 1:]
    parts['skin_neck_under'] = solid(grow, SKIN)
    parts['skin_hands_under_R'] = solid(masks['gloves_R'], PALM)
    parts['skin_hands_under_L'] = solid(masks['gloves_L'], PALM)
    pdir = os.path.join(o.out, 'parts')
    os.makedirs(pdir, exist_ok=True)
    for n, arr in parts.items():
        atlas.save_png(arr, os.path.join(pdir, n + '.png'))
    order = ['bg', 'skin_body', 'skin_neck_under', 'skin_hands_under_R', 'skin_hands_under_L', 'skin_torso_under',
             'skin_lower_full', 'underwear', 'jeans', 'jeans_fly_open', 'tee', 'boots_R', 'boots_L', 'gloves_R', 'gloves_L', 'choker']
    z = {n: i for i, n in enumerate(order)}
    spec = {
        '_note': 'TEST-ONLY stand-in layers (tests/unit/body/testonly_layers.py): plain masks of body.jpg, flat under fills. Not his art.',
        'bg': list(BG),
        'order': order,
        'parts': {n: {'z': z[n]} for n in order},
        'items': {
            'choker_plain': {'zone': 'neck', 'parts': ['choker'], 'reveals': ['neck_under']},
            'tee_erase': {'zone': 'torso', 'parts': ['tee'], 'reveals': ['torso_under']},
            'jeans_ripped': {'zone': 'legs', 'parts': ['jeans'], 'reveals': ['lower_full'],
                             'opts': {'fly': {'shut': [], 'open': ['jeans_fly_open']}}},
            'boots_combat': {'zone': 'feet', 'sides': {'R': ['boots_R'], 'L': ['boots_L']}, 'reveals': ['feet_R', 'feet_L']},
            'gloves_fingerless': {'zone': 'hands', 'sides': {'R': ['gloves_R'], 'L': ['gloves_L']}, 'reveals': ['hands_R', 'hands_L']},
        },
        'under': {
            'neck_under': {'parts': ['skin_neck_under'], 'status': 'passed', 'gate': None},
            'hands_R': {'parts': ['skin_hands_under_R'], 'status': 'passed', 'gate': None},
            'hands_L': {'parts': ['skin_hands_under_L'], 'status': 'built', 'gate': None},
            'feet_R': {'parts': [], 'status': 'slot', 'gate': None},
            'feet_L': {'parts': [], 'status': 'slot', 'gate': None},
            'torso_under': {'parts': ['skin_torso_under'], 'status': 'slot', 'gate': None},
            'lower_full': {'parts': ['skin_lower_full', 'underwear'], 'status': 'slot', 'gate': None},
        },
    }
    for n in ('skin_torso_under', 'skin_lower_full', 'underwear', 'jeans_fly_open'):
        spec['parts'][n]['slot'] = True
    spec['parts']['skin_lower_full']['needs'] = ['underwear']
    with open(os.path.join(o.out, 'spec.json'), 'w') as f:
        json.dump(spec, f, indent=1)
    layers, stats = atlas.build(pdir, spec, rig, o.body, o.out)
    rig2 = dict(rig)
    rig2['layers'] = layers
    with open(os.path.join(o.out, 'rig.json'), 'w') as f:
        json.dump(rig2, f, indent=1)
    bad = atlas.check(os.path.join(o.out, 'rig.json'), pdir)
    if bad:
        raise SystemExit('round trip failed: %s' % bad)
    # the face variant: one green test dot as the right lip stud, at the measured anchors (PLAN section 8 table)
    dot = np.zeros((9, 9, 4), np.uint8)
    dot[1:8, 1:8] = [0, 255, 0, 128]
    dot[2:7, 2:7] = [0, 255, 0, 255]
    atlas.save_png(dot, os.path.join(o.out, 'layers', 'face', 'p_vamp_R.png'))
    plates = {'neutral': [823.2, 471.8], 'smile': [822.4, 472.0], 'grin': [818.9, 477.4], 'laugh': [818.4, 478.6],
              'angry': [821.9, 472.4], 'annoyed': [822.7, 470.9], 'sad': [823.0, 471.6], 'shy': [821.5, 469.6],
              'smug': [824.4, 470.0], 'surprised': [823.7, 476.9], 'think': [821.8, 470.6], 'worried': [823.0, 470.6],
              'pout': [822.1, 472.4]}
    mouths = {'talk': [822.4, 474.2], 'A': [822.2, 480.6], 'E': [821.2, 473.6], 'F': [821.4, 472.9], 'O': [822.9, 482.4],
              'U': [823.2, 472.8]}
    rig3 = json.loads(json.dumps(rig2))
    rig3['layers']['face'] = {'p_vamp_R': {'sprite': 'layers/face/p_vamp_R.png', 'pivot': [4.5, 4.5], 'plates': plates, 'mouths': mouths,
                                           'md5': atlas.md5_file(os.path.join(o.out, 'layers', 'face', 'p_vamp_R.png'))}}
    rig3['layers']['items']['p_vamp_R'] = {'zone': 'face', 'face': True, 'reveals': ['vamp_R_skin']}
    rig3['layers']['under']['vamp_R_skin'] = {'parts': [], 'status': 'passed', 'gate': None}
    with open(os.path.join(o.out, 'rig_face.json'), 'w') as f:
        json.dump(rig3, f, indent=1)
    # the reference composites
    frame = [W, H]
    dressed = [n for n in order if n in parts and n not in ('skin_neck_under', 'skin_hands_under_R', 'skin_hands_under_L')]
    atlas.save_png(np.dstack([gpu_composite([parts[n] for n in dressed], frame), np.full((H, W), 255, np.uint8)]),
                   os.path.join(o.out, 'ref_dressed.png'))
    off = [n for n in order if n in parts and n not in ('choker', 'skin_hands_under_R', 'skin_hands_under_L')]
    atlas.save_png(np.dstack([gpu_composite([parts[n] for n in off], frame), np.full((H, W), 255, np.uint8)]),
                   os.path.join(o.out, 'ref_choker_off.png'))
    ref = gpu_composite([parts[n] for n in dressed], frame).astype(np.int16)
    d = np.abs(ref - img).max(-1)
    print(json.dumps({'out': o.out, **stats, 'softRim': soft, 'dressedVsBody': {'max': int(d.max()), 'off2': int((d >= 2).sum())},
                      'dressed': dressed}))
    return 0


if __name__ == '__main__':
    sys.exit(main())
