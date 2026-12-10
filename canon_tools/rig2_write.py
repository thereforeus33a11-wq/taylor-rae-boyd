"""rig2_write.py: assemble and write rig2.json plus its atlas pages (SCHEMA.md), then validate it.

    rig, stats = write(spec, pieces, out_dir)

spec: dict(stage, scales, views, bases, bones, garments?, variants?, maps?, face?, note?)
    bones: from skeleton_bones() (the 53 body bones with pivots) plus any secondary/deformer bones.
pieces: [dict(id, view, kind, bone, z, depth, rgba, frameRect, texScale, mesh, skin, base,
              garment?, state?, zSwitch?, restVisible?, overlaps?, variant?, rest?)]
    rgba: the piece's pixels over frameRect at texScale ((h*ts, w*ts, 4) uint8, straight alpha)
    mesh: a local mesh from mesh.py (piece-local frame px); skin: from mesh.bone_weights
Writes out_dir/rig2.json and out_dir/pages/*.png; raises ValueError listing the findings if the result does not
validate (pass check=False to write anyway)."""
import json
import os

import numpy as np

import atlas2
import mesh as meshmod
import skeleton
import validate_rig2

PIECE_KEYS = ('id', 'view', 'kind', 'bone', 'garment', 'state', 'variant', 'z', 'zSwitch', 'depth', 'rest',
              'restVisible', 'page', 'rect', 'frameRect', 'texScale', 'mesh', 'skin', 'overlaps', 'clip', 'pin', 'spline',
              'rides', 'base', 'md5')


def skeleton_bones(pivots, rest=None, rest_lean=None):
    """The 53 body bones with pivots (frame px). A bone without a measured pivot takes its parent's (length 0).
    rest: {bone: {dof: deg}}; rest_lean: {bone: deg}. Lengths are the distance to the first child's pivot."""
    rest = rest or {}
    rest_lean = rest_lean or {}
    bones = skeleton.body_bones()
    piv = {}
    for b, p in bones:
        piv[b] = tuple(float(x) for x in (pivots[b] if b in pivots else piv[p]))
    out = []
    for b, p in bones:
        kids = [c for c, q in bones if q == b]
        length = float(np.hypot(piv[kids[0]][0] - piv[b][0], piv[kids[0]][1] - piv[b][1])) if kids else 0.0
        out.append(dict(id=b, parent=p, kind='body', pivot=list(piv[b]), rest=dict(rest.get(b, {})),
                        restLean=float(rest_lean.get(b, 0.0)), length=round(length, 3)))
    return out


def write(spec, pieces, out_dir, check=True, also_js=False, limits=None):
    os.makedirs(out_dir, exist_ok=True)
    packed = atlas2.pack([dict(id=p['id'], rgba=p['rgba'], kind=p['kind'], texScale=p['texScale'],
                               garment=p.get('garment'), view=p.get('view', 'front')) for p in pieces], out_dir)
    arrays = {e['id']: e['array'] for e in packed['pages']}
    pages = []
    for e in packed['pages']:
        pages.append({k: e[k] for k in ('id', 'kind', 'view', 'garment', 'file', 'size', 'md5', 'rgbaMd5', 'tiles', 'load') if k in e})
    garments = [dict(g) for g in spec.get('garments', [])]
    for g in garments:
        g['pages'] = sorted(e['id'] for e in pages if isinstance(e['load'], dict) and e['load'].get('worn') == g['id'])
    rp = []
    for p in pieces:
        page_id, rect = packed['placed'][p['id']]
        q = {k: p[k] for k in PIECE_KEYS if k in p and k not in ('mesh', 'page', 'rect', 'md5')}
        q['view'] = p.get('view', 'front')
        q['page'] = page_id
        q['rect'] = [int(x) for x in rect]
        q['frameRect'] = [int(x) for x in p['frameRect']]
        q['mesh'] = meshmod.place(p['mesh'], p['frameRect'], rect, p['texScale'])
        q['md5'] = atlas2.piece_md5(arrays[page_id], rect)
        rp.append({k: q[k] for k in PIECE_KEYS if k in q})
    rig = dict(format='rig2', version=1, stage=spec.get('stage', 'test'), tile=atlas2.TILE, pageSize=atlas2.PAGE,
               skeleton=dict(name='rig2-body-53', sides=dict(R='his right (image left in the front view)',
                                                             L='his left (image right in the front view)')),
               scales=spec['scales'], views=spec['views'], bases=spec['bases'], bones=spec['bones'], pages=pages,
               garments=garments, pieces=rp, variants=spec.get('variants', []), maps=spec.get('maps', []))
    if 'face' in spec:
        rig['face'] = spec['face']
    if 'viewSwitches' in spec:
        rig['viewSwitches'] = spec['viewSwitches']
    if 'note' in spec:
        rig['note'] = spec['note']
    path = os.path.join(out_dir, 'rig2.json')
    with open(path, 'w') as f:
        json.dump(rig, f, separators=(',', ':'))
        f.write('\n')
    findings = validate_rig2.validate(rig, root=out_dir, limits=limits)
    if also_js:
        import subprocess
        r = subprocess.run(['node', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'validate_rig2.mjs'), path],
                           capture_output=True, text=True)
        findings += [dict(f, code='JS:' + f['code']) for f in json.loads(r.stdout)['findings']]
    if check and findings:
        raise ValueError('rig2.json does not validate: %s' % json.dumps(findings[:20]))
    return rig, dict(packed['stats'], findings=findings, path=path)
