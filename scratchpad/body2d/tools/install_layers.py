#!/usr/bin/env python3
"""install_layers.py: his real layer set into an app tree's rig/ (atlases, face pieces, the stud-free face plates and
rig.json "layers").

Inputs:
  --layers DIR      the dressed split (layers.json + full-frame RGBA part files + face/ sprites)
  --under DIR       the underlayer builds: final/merge.json + final/layers/ (dressed parts the builds changed),
                    face/ (stud-free plates and visemes with the septum refill, the face septum sprite; face/closed/
                    the blink plates that reached the brow bar, without it), and one GATE.md per build
                    ("## Result: passed" lets that build's underlayer in)
  --plates-fix DIR  the stud-free plates, face sprites and anchors (anchors.json)
  --app DIR         the app tree; DIR/rig/rig.json gets "layers", DIR/rig/layers/ gets the files
  --work DIR        full-frame parts, spec.json and gate.json go here

Steps: the dressed parts (each changed layer from the merge replaces its original; a changed layer that was solved over
an underlayer which is not installed is checked both ways and the version that keeps the dressed gate is used); the
dressed gate (the body parts and every item's parts that have pixels, an installed underlayer part that is also an
item's part included, in z order over the background, float and 8-bit-per-step arithmetic, against the
decoded body.jpg: max 1 level, 0 px off by 2 or more; fails closed); underlayers whose GATE.md says passed are added
with status "passed", the rest stay slots with no pixels; atlases through tools/atlas.py; the face pieces (sprites,
anchors per plate and per viseme) and "faceBase", the stud-free plates and visemes js/rig.js draws them over; "floor",
where his boots, socks and bare feet end (the lowest row with 8+ opaque pixels), so his feet stay on one floor line.

usage: python3 install_layers.py --layers B2/layers --under B2/under --plates-fix B2/plates_fix --app B2/app --work B2/install
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import sys

import numpy as np
from PIL import Image

FACE_IDS = ('p_septum', 'p_brow', 'p_vamp_R', 'p_vamp_L')
# underlayer key -> the GATE.md that decides it (relative to --under); one build can hold several keys
GATES = {
    'neck_under': 'neck_under/GATE.md',
    'hands_under_R': 'hands_R/GATE.md', 'hands_under_L': 'hands_L/GATE.md',
    'tips_R': 'nails/R/GATE.md', 'tips_L': 'nails/L/GATE.md',
    'navel_under': 'navel/GATE.md',
    'socks_R': 'feet_R/GATE.md', 'feet_R': 'feet_R/GATE.md',
    'socks_L': 'feet_L/GATE.md', 'feet_L': 'feet_L/GATE.md',
    'ear_under_helix_L': 'ears/p_helix_L/GATE.md', 'ear_under_midhoop_L': 'ears/p_midhoop_L/GATE.md',
    'ear_under_lobe_L': 'ears/p_lobe_L/GATE.md', 'ear_under_rim_R': 'ears/p_rim_R/GATE.md',
    'ear_under_lobe_R': 'ears/p_lobe_R/GATE.md',
    'skin_under_septum': 'face/p_septum/GATE.md', 'skin_under_brow': 'face/p_brow/GATE.md',
    'skin_under_vamp_R': 'face/p_vamp_R/GATE.md', 'skin_under_vamp_L': 'face/p_vamp_L/GATE.md',
}
# underlayer part -> its file in --under (the builds' outputs)
UNDER_FILES = {
    'skin_neck_under': 'neck_under/skin_neck_under.png',
    'skin_hands_under_R': 'hands_R/t2/skin_hands_under_R.png', 'skin_hands_under_L': 'hands_L/t2/skin_hands_under_L.png',
    'skin_tips_R': 'nails/R/skin_tips_R.png', 'skin_tips_L': 'nails/L/skin_tips_L.png',
    'skin_navel_under': 'navel/skin_navel_under.png',
    'skin_feet_R': 'feet_R/skin_feet_R.png', 'skin_feet_L': 'feet_L/skin_feet_L.png',
    'socks_R': 'feet_R/socks_R.png', 'socks_L': 'feet_L/socks_L.png',
    'jeans_ankles_R': 'feet_R/jeans_ankles_R.png', 'jeans_ankles_L': 'feet_L/jeans_ankles_L.png',
    'skin_ear_under_helix_L': 'ears/p_helix_L/skin_ear_under_helix_L.png',
    'skin_ear_under_midhoop_L': 'ears/p_midhoop_L/skin_ear_under_midhoop_L.png',
    'skin_ear_under_lobe_L': 'ears/p_lobe_L/skin_ear_under_lobe_L.png',
    'skin_ear_under_rim_R': 'ears/p_rim_R/skin_ear_under_rim_R.png',
    'skin_ear_under_lobe_R': 'ears/p_lobe_R/skin_ear_under_lobe_R.png',
}
# a changed dressed layer that was solved over an underlayer part (its soft edge unmixed against that part)
SOLVED_OVER = {'boots_R': ['jeans_ankles_R'], 'boots_L': ['jeans_ankles_L']}
# the parts always drawn (no item of his takes them away)
BODY = ['hair_back', 'skin_head', 'skin_neck', 'skin_upper', 'skin_mid', 'skin_rips', 'hair_front', 'hair_strand']
# the parts his feet stand on, his boots first (rig.json "floor": where each ends, and the floor line his boots stand on;
# js/appearance.js drawState draws him lower by the difference when the lowest of them drawn ends higher)
FLOOR = ['boots_R', 'boots_L', 'socks_R', 'socks_L', 'skin_feet_R', 'skin_feet_L']


def bottom_row(arr, min_px=8):
    """the lowest row with at least min_px pixels of alpha 128+ (single rim pixels below it don't count)"""
    rows = np.nonzero((arr[..., 3] > 127).sum(1) >= min_px)[0]
    return int(rows.max()) if len(rows) else None


def md5_file(p):
    return hashlib.md5(open(p, 'rb').read()).hexdigest()


def rgba(p):
    return np.asarray(Image.open(p).convert('RGBA'), dtype=np.uint8)


def gate_passed(path):
    """True only when the GATE.md result line says passed (and not 'not passed')."""
    if not os.path.exists(path):
        return False
    m = re.search(r'^## Result:\s*(.+)$', open(path, encoding='utf-8').read(), re.M)
    return bool(m) and m.group(1).strip().lower().startswith('passed')


def composite(parts, bg, src):
    """(float stats, 8-bit-per-step stats) of the parts (in order) over bg against src."""
    H, W = src.shape[:2]
    f = np.zeros((H, W, 3)) + np.asarray(bg, np.float64)
    g = np.zeros((H, W, 3)) + np.round(np.asarray(bg, np.float64))
    for a in parts:
        im = a.astype(np.float64)
        al = im[..., 3:4] / 255.0
        f = f * (1 - al) + im[..., :3] * al
        g = np.round(im[..., :3] * al + g * (1 - al))
    out = {}
    for k, c in (('float', np.round(f)), ('gpu', g)):
        d = np.abs(c - src.astype(np.float64)).max(-1)
        out[k] = {'max': int(d.max()), 'px1': int((d == 1).sum()), 'px2plus': int((d >= 2).sum())}
    return out, np.clip(g, 0, 255).astype(np.uint8)


def ok(st):
    return all(v['max'] <= 1 and v['px2plus'] == 0 for v in st.values())


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--layers', required=True)
    ap.add_argument('--under', required=True)
    ap.add_argument('--plates-fix', required=True)
    ap.add_argument('--app', required=True)
    ap.add_argument('--work', required=True)
    o = ap.parse_args(argv)
    sys.path.insert(0, os.path.join(o.app, 'tools'))
    import atlas  # noqa: E402  (the packer js/rig.js reads the output of)

    rig_dir = os.path.join(o.app, 'rig')
    rig_path = os.path.join(rig_dir, 'rig.json')
    rig = json.load(open(rig_path))
    body = os.path.join(rig_dir, rig.get('body') or 'body.jpg')
    LJ = json.load(open(os.path.join(o.layers, 'layers.json')))
    if md5_file(body) != LJ['base']['md5']:
        raise SystemExit('body.jpg is not the picture the layers were cut from')
    src = np.asarray(Image.open(body).convert('RGB'))
    H, W = src.shape[:2]
    P = {p['name']: p for p in LJ['parts']}
    merge = json.load(open(os.path.join(o.under, 'final', 'merge.json')))
    report = {'changed': {}, 'under': {}, 'face': {}}

    # --- underlayer gates -------------------------------------------------------------------------------------------
    passed = {k: gate_passed(os.path.join(o.under, g)) for k, g in GATES.items()}
    report['gates'] = {k: ('passed' if v else 'not passed') for k, v in passed.items()}
    under_parts_in = set()
    for k, u in LJ['under'].items():
        if passed.get(k):
            for n in u['parts']:
                if n in UNDER_FILES:
                    under_parts_in.add(n)

    # --- the dressed parts ---------------------------------------------------------------------------------------------
    def place(spr, anchor, pivot):
        ox, oy = int(round(anchor[0] - pivot[0])), int(round(anchor[1] - pivot[1]))
        out = np.zeros((H, W, 4), np.uint8)
        out[oy:oy + spr.shape[0], ox:ox + spr.shape[1]] = spr
        return out

    full = {}
    for n, p in P.items():
        if p.get('slot'):
            continue
        if p.get('face'):
            full[n] = place(rgba(os.path.join(o.layers, p['face']['sprite'])), p['face']['neutral_anchor'], p['face']['pivot'])
        else:
            full[n] = rgba(os.path.join(o.layers, p['file']))
    alt = {}
    for n, c in merge['changed'].items():
        if n in FACE_IDS:
            f = os.path.join(o.under, 'final', 'layers', 'face', n + '.png')
            if md5_file(f) != c['md5']:
                raise SystemExit('%s: md5 differs from merge.json' % f)
            arr = place(rgba(f), P[n]['face']['neutral_anchor'], P[n]['face']['pivot'])
        else:
            f = os.path.join(o.under, 'final', 'layers', P[n]['file'])
            if md5_file(f) != c['md5']:
                raise SystemExit('%s: md5 differs from merge.json' % f)
            arr = rgba(f)
        alt[n] = arr
    dressed = [n for n in LJ['order'] if n in full]
    pick = {}
    for n, arr in alt.items():
        if all(m in under_parts_in for m in SOLVED_OVER.get(n, [])):
            pick[n] = 'changed'
            continue
        # solved over an underlayer part that is not installed: keep the version that keeps the dressed gate
        cand = dict(full)
        cand[n] = arr
        st, _ = composite([cand[m] for m in dressed], LJ['bg'], src)
        pick[n] = 'changed' if ok(st) else 'original'
        report['changed'][n + '_check'] = st
    for n, how in pick.items():
        if how == 'changed':
            full[n] = alt[n]
        report['changed'][n] = {'used': how, 'md5_changed': merge['changed'][n]['md5'], 'md5_original': merge['changed'][n]['was']}
    for n in under_parts_in:
        full[n] = rgba(os.path.join(o.under, UNDER_FILES[n]))
        report['under'][n] = md5_file(os.path.join(o.under, UNDER_FILES[n]))
    # dressed = what the app draws for his usual: the body parts and every part of an item (an underlayer part that is
    # also an item's own part, such as socks_R under the boots or jeans_ankles_R of the jeans, is drawn with that item)
    item_parts = set()
    for it in LJ['items'].values():
        item_parts.update(it.get('parts', []))
        for side in (it.get('sides') or {}).values():
            item_parts.update(side)
    dressed = [n for n in LJ['order'] if n in full and (n in BODY or n in item_parts)]
    st, gpu = composite([full[m] for m in dressed], LJ['bg'], src)
    report['dressed_gate'] = {'parts': dressed, **st, 'pass': ok(st)}
    if not ok(st):
        json.dump(report, open(os.path.join(o.work, 'gate.json'), 'w'), indent=1)
        raise SystemExit('dressed gate failed: %s' % json.dumps(st))

    # --- files for the packer ---------------------------------------------------------------------------------------------
    pdir = os.path.join(o.work, 'parts')
    os.makedirs(pdir, exist_ok=True)
    for n, arr in full.items():
        atlas.save_png(arr, os.path.join(pdir, n + '.png'))
    atlas.save_png(np.dstack([gpu, np.full((H, W), 255, np.uint8)]), os.path.join(o.work, 'ref_dressed.png'))

    # --- the face pieces: sprites on the face canvas, anchors per plate and per viseme ----------------------------------
    anc = json.load(open(os.path.join(o.plates_fix, 'anchors.json')))
    face_dir = os.path.join(rig_dir, 'layers', 'face')
    os.makedirs(face_dir, exist_ok=True)
    face = {}
    for fid in FACE_IDS:
        sp = anc['sprites'][fid]
        srcf = os.path.join(o.under, 'face', 'sprites', fid + '.png')
        if not os.path.exists(srcf):
            srcf = os.path.join(o.plates_fix, sp['sprite'])
        rel = 'layers/face/%s.png' % fid
        shutil.copyfile(srcf, os.path.join(rig_dir, rel))
        e = {'sprite': rel, 'pivot': sp['pivot'], 'plates': {k: v[fid] for k, v in anc['plates'].items() if fid in v}}
        mo = {k: v[fid] for k, v in anc['mouths'].items() if fid in v}
        if fid in anc['blend']['pieces_following_visemes'] and mo:
            e['mouths'] = mo
        e['md5'] = md5_file(os.path.join(rig_dir, rel))
        face[fid] = e
        report['face'][fid] = {'from': os.path.relpath(srcf, os.path.dirname(o.under)), 'md5': e['md5']}
    # the stud-free plates and visemes the face pieces are drawn over (js/rig.js swaps them in only when every face
    # file loaded and matched; otherwise plates/ and mouths/ with the studs drawn in stay)
    face_base = {}
    for kind, names in (('plates', list(anc['plates'])), ('mouths', list(anc['mouths']))):
        os.makedirs(os.path.join(face_dir, kind), exist_ok=True)
        for k in names:
            srcf = os.path.join(o.under, 'face', kind, k + '.png')
            if not os.path.exists(srcf):
                srcf = os.path.join(o.plates_fix, kind, k + '.png')
            rel = 'layers/face/%s/%s.png' % (kind, k)
            shutil.copyfile(srcf, os.path.join(rig_dir, rel))
            face_base['%s/%s.png' % (kind, k)] = {'file': rel, 'md5': md5_file(os.path.join(rig_dir, rel))}
    # blink plates that reached a face piece, without it (tools/closed_studfree.py): plates/closed_<expr>.png
    cdir = os.path.join(o.under, 'face', 'closed')
    for f in sorted(os.listdir(cdir)) if os.path.isdir(cdir) else []:
        m = re.fullmatch(r'closed_(\w+)\.png', f)
        if not m or m.group(1) not in (rig.get('closed') or {}):
            continue
        rel = 'layers/face/plates/%s' % f
        shutil.copyfile(os.path.join(cdir, f), os.path.join(rig_dir, rel))
        face_base['plates/%s' % f] = {'file': rel, 'md5': md5_file(os.path.join(rig_dir, rel))}

    # --- spec ----------------------------------------------------------------------------------------------------------------
    parts = {}
    for n in LJ['order']:
        p = P[n]
        e = {'z': p['z']}
        if n not in full:
            e['slot'] = True
        parts[n] = e
    parts['skin_lower_full']['needs'] = ['underwear']
    items = json.loads(json.dumps(LJ['items']))
    for it in items.values():
        it.pop('worn_day0', None)
    under = {}
    for k, u in LJ['under'].items():
        e = {'parts': list(u['parts'])}
        if k.startswith('skin_under_'):
            # the refilled skin under a face piece is in the stud-free plates and in skin_head
            e['status'] = 'passed' if passed.get(k) else 'built'
        else:
            e['status'] = 'passed' if passed.get(k) and all(n in full for n in u['parts'] if n in UNDER_FILES) else 'slot'
        e['gate'] = None
        if u.get('rule'):
            e['rule'] = u['rule']
        under[k] = e
    spec = {'bg': LJ['bg'], 'order': LJ['order'], 'parts': parts, 'items': items, 'under': under, 'body': BODY,
            'face': face, 'faceBase': face_base}
    fl = {n: bottom_row(full[n]) for n in FLOOR if n in full}
    fl = {n: v for n, v in fl.items() if v is not None}
    if any(n in fl for n in ('boots_R', 'boots_L')):
        spec['floor'] = {'y': max(fl[n] for n in ('boots_R', 'boots_L') if n in fl), 'parts': fl}
        report['floor'] = spec['floor']
    os.makedirs(o.work, exist_ok=True)
    with open(os.path.join(o.work, 'spec.json'), 'w') as f:
        json.dump(spec, f, indent=1)

    # --- pack -----------------------------------------------------------------------------------------------------------------
    for old in os.listdir(os.path.join(rig_dir, 'layers')):
        if re.fullmatch(r'atlas\d+\.png', old):
            os.remove(os.path.join(rig_dir, 'layers', old))
    layers, stats = atlas.build(pdir, spec, rig, body, rig_dir)
    layers['faceBase'] = face_base
    rig['layers'] = layers
    with open(rig_path, 'w') as f:
        json.dump(rig, f, indent=1)
        f.write('\n')
    bad = atlas.check(rig_path, pdir)
    if bad:
        raise SystemExit('round trip failed: %s' % bad)
    report['atlas'] = {**stats, 'files': layers['atlases'],
                       'bytes': sum(os.path.getsize(os.path.join(rig_dir, a['file'])) for a in layers['atlases'])}
    report['removable'] = sorted(k for k, v in under.items() if v['status'] == 'passed')
    with open(os.path.join(o.work, 'gate.json'), 'w') as f:
        json.dump(report, f, indent=1)
    print(json.dumps({'dressed_gate': {k: report['dressed_gate'][k] for k in ('float', 'gpu', 'pass')},
                      'changed': {k: v['used'] for k, v in report['changed'].items() if 'used' in v},
                      'passed_unders': report['removable'], 'floor': report.get('floor'), 'atlas': {k: report['atlas'][k] for k in ('tiles', 'unique', 'atlases', 'bytes')}}))
    print('round trip: every part back byte for byte')
    return 0


if __name__ == '__main__':
    sys.exit(main())
