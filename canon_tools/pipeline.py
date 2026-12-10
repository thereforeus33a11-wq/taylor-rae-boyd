#!/usr/bin/env python3
"""pipeline.py: the cut-to-rig chain, base picture to rig2.json.

    cut_stack(base, labels, names, bg, paint)     CUT + hidden paint: soft-edged layers, gate, bookkeeping
    make_piece(...)                               crop, mesh (denser at joints), bone weights, overlaps
    synth_rig(out_dir)                            the whole chain on synth.py's made-up figure (the test cut)

    python3 pipeline.py synth OUT_DIR             writes a synthetic schema-true rig2.json + pages (tests, R5 dev)
"""
import hashlib
import json
import os
import sys

import numpy as np

import cut
import mesh
import rig2_write
import skeleton
import synth


def md5_bytes(b):
    return hashlib.md5(b).hexdigest()


def cut_stack(base, labels, names, bg, paint=None, **split_args):
    """Cut the visible stack, then add each piece's hidden paint where the pieces above cover it at rest.
    paint: {name: Crop or RGBA uint8 full frame} (PAINT's whole piece, painted past its joints) or None.
    Everything stays a cut.Crop (memory O(the parts' boxes), not O(parts x frame)). split_args go to
    cut.split_labels (halo_dist, ink_drop, max_band_frac). Returns (layers {name: Crop}, report) where report has the
    split stats (halo_dist included), the gate before and after the hidden paint, and per piece hidden_px / leak_px."""
    layers, st = cut.split_labels(base, labels, names, bg, crop=True, **split_args)
    rep = dict(split=st, gate_cut=cut.gate([layers[n] for n in names], bg, base), hidden={})
    if paint:
        cutl = [layers[n] for n in names]
        for i, n in enumerate(names):
            if n in paint:
                layers[n], hs = cut.merge_hidden_crop(layers[n], paint[n], cutl[i + 1:])
                rep['hidden'][n] = hs
    rep['gate'] = cut.gate([layers[n] for n in names], bg, base)
    return layers, rep


def make_piece(pid, full_rgba, bone, z, kind, pivots, parents, frame, base_ref, tex_scale=1, cell=16, joint_cell=4,
               joint_radius=24, blend_radius=10, depth=0.0, overlap_lateral=None, **extra):
    """One rig2 piece from a full-frame RGBA layer (at tex_scale x the frame). Mesh is skinned (quadtree), denser
    within joint_radius of the joint pivots of its bone; weights blend to the parent and children across those
    joints; overlaps record how far it is painted past each joint (cut.joint_overlap). full_rgba may be a cut.Crop
    (at tex_scale 1)."""
    if isinstance(full_rgba, cut.Crop):
        if tex_scale != 1:
            raise ValueError('Crop pieces are 1x')
        crop = full_rgba
        fa = crop.rgba[..., 3]
        org = (crop.x0, crop.y0)
        fr = cut.crop_box(fa, cell, frame, origin=org)
        x, y, w, h = fr
        rgba = crop.region(x, y, x + w, y + h)
    else:
        a = full_rgba[..., 3]
        fa = a if tex_scale == 1 else a.reshape(a.shape[0] // tex_scale, tex_scale, a.shape[1] // tex_scale, tex_scale).max(axis=(1, 3))
        org = (0, 0)
        fr = cut.crop_box(fa, cell, frame)
        x, y, w, h = fr
        rgba = full_rgba[y * tex_scale:(y + h) * tex_scale, x * tex_scale:(x + w) * tex_scale].copy()
    rgba[rgba[..., 3] == 0] = 0
    js = mesh.joints_for(bone, pivots, parents)
    m = mesh.skinned(mesh.alpha_cover(rgba[..., 3], tex_scale), [(p[0] - x, p[1] - y) for _, p, _ in js],
                     cell=cell, joint_cell=joint_cell, joint_radius=joint_radius)
    skin = mesh.bone_weights(m['v'] + np.array([x, y], float), bone, js, radius=blend_radius, parents=parents)
    overlaps = []
    for other, piv, d in js:
        if kind in ('skin', 'outfit') and parents.get(bone) == other:   # painted past its pivot toward the parent
            past = cut.joint_overlap(fa, (piv[0] - org[0], piv[1] - org[1]), d, lateral=overlap_lateral)
            overlaps.append(dict(joint=bone, pastPx=round(past, 2)))
    p = dict(id=pid, view='front', kind=kind, bone=bone, z=int(z), depth=float(depth), rgba=rgba, frameRect=fr,
             texScale=tex_scale, mesh=m, skin=skin, base=dict(base_ref))
    if overlaps:
        p['overlaps'] = overlaps
    if kind in ('hidden', 'map', 'variant'):
        p['restVisible'] = False
    p.update(extra)
    return p


def custom_piece(pid, full_rgba, bone, z, kind, frame, base_ref, mesh_kind, tex_scale=2, cell=8, cols=5, rows=4,
                 depth=0.0, **extra):
    """A piece with a strip (2 x cols) or lattice (cols x rows) mesh over its crop, all on one bone (face pieces)."""
    a = full_rgba[..., 3]
    fa = a if tex_scale == 1 else a.reshape(a.shape[0] // tex_scale, tex_scale, a.shape[1] // tex_scale, tex_scale).max(axis=(1, 3))
    fr = cut.crop_box(fa, cell, frame)
    x, y, w, h = fr
    rgba = full_rgba[y * tex_scale:(y + h) * tex_scale, x * tex_scale:(x + w) * tex_scale].copy()
    rgba[rgba[..., 3] == 0] = 0
    if mesh_kind == 'strip':
        xs = np.linspace(0, w, cols)
        m = mesh.strip([(q, 0.0) for q in xs], [(q, float(h)) for q in xs])
    else:
        m = mesh.lattice(w, h, cols, rows)
    skin = mesh.bone_weights(m['v'] + np.array([x, y], float), bone, [])
    p = dict(id=pid, view='front', kind=kind, bone=bone, z=int(z), depth=float(depth), rgba=rgba, frameRect=fr,
             texScale=tex_scale, mesh=m, skin=skin, base=dict(base_ref))
    if kind in ('hidden', 'map', 'variant'):
        p['restVisible'] = False
    p.update(extra)
    return p


def _ellipse2x(cx, cy, rx, ry, rgba):
    H2, W2 = synth.H * 2, synth.W * 2
    yy, xx = np.mgrid[0:H2, 0:W2]
    out = np.zeros((H2, W2, 4), np.uint8)
    out[((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1] = rgba
    return out


def synth_rig(out_dir, stage='test', limits='find'):
    """Run the whole chain on the made-up figure. Returns (rig, report). limits: parsed limits.json, None, or
    'find' (validate_rig2.find_limits())."""
    import validate_rig2
    if limits == 'find':
        limits = validate_rig2.load_limits(validate_rig2.find_limits())
    base, lab, names, parts = synth.figure()
    frame = (synth.W, synth.H)
    paint = {n: synth.to_u8(parts[n]) for n in names}
    layers, rep = cut_stack(base, lab, names, synth.BG, paint, max_band_frac=synth.BAND_FRAC)
    base_md5 = md5_bytes(base.tobytes())
    bases = {'synthBase': dict(file='bases/synth_base.png', md5=base_md5)}
    ref = dict(name='synthBase', md5=base_md5)
    parents = dict(skeleton.BODY)
    pivots = dict(synth.PIVOTS)
    bones = rig2_write.skeleton_bones(pivots, rest={b: {'roll': 0.0} for b in skeleton.BODY})
    # secondary chain and a breath deformer, to exercise those kinds
    bones.append(dict(id='head.hoop_R', parent='head', kind='secondary', pivot=[134.0, 70.0], rest={}, restLean=0.0,
                      length=6.0, secondary=dict(lengthMm=17.0, hz=3.8, zeta=0.2)))
    bones.append(dict(id='breathBelly', parent='lumbar', kind='deformer', pivot=[160.0, 195.0], rest={}, restLean=0.0, length=0.0,
                      drive='clamp(trunkFlex / 70, 0, 1)', axis=[0.0, -1.0], scale=[1.0, 1.04]))
    bone_of = {p[0]: p[1] for p in synth.PARTS}
    pieces = []
    for i, n in enumerate(names):
        extra = {}
        if n == 'forearm_R':
            extra['zSwitch'] = [dict(channel='elbowFlex_R', at=90.0, hysteresis=4.0, z=305, why='forearm crosses the chest')]
        pieces.append(make_piece('skin.' + n, layers[n], bone_of[n], 100 + 10 * i, 'skin', pivots, parents, frame, ref, **extra))
    # a garment unmixed over the known base, riding the chest
    dressed, _, gmask = synth.garment(base)
    top, ust = cut.unmix_over_known(dressed, base, gmask)
    rep['garment'] = dict(ust, gate=cut.gate([top], base, dressed))
    dmd5 = md5_bytes(dressed.tobytes())
    bases['synthDressed'] = dict(file='bases/synth_dressed.png', md5=dmd5)
    pieces.append(make_piece('top.band', top, 'chest', 400, 'outfit', pivots, parents, frame,
                             dict(name='synthDressed', md5=dmd5), garment='top', state='on'))
    # hidden face paint at 2x (a made-up mouth interior), a fold map and a hand variant
    H2, W2 = synth.H * 2, synth.W * 2
    yy, xx = np.mgrid[0:H2, 0:W2]
    mouth = np.zeros((H2, W2, 4), np.uint8)
    mm = ((xx - 320) / 18.0) ** 2 + ((yy - 170) / 8.0) ** 2 <= 1
    mouth[mm] = (90, 30, 40, 255)
    pieces.append(make_piece('mouthInside', mouth, 'head', 900, 'hidden', pivots, parents, frame, ref, tex_scale=2,
                             cell=8, joint_cell=2, joint_radius=0, clip=dict(stencil='mouth'),
                             zSwitch=[dict(z=905, when='jawGap > 5 and not (AU22_L > 0.4 or AU18_L > 0.4)',
                                           why='made-up condition switch')]))
    fold = np.zeros((synth.H, synth.W, 4), np.uint8)
    fm = ((xx[::2, ::2] - 94) / 8.0) ** 2 + ((yy[::2, ::2] - 188) / 4.0) ** 2 <= 1
    fold[fm] = (120, 80, 70, 160)
    pieces.append(make_piece('elbowFold_R', fold, 'forearm_R', 910, 'map', pivots, parents, frame, ref))
    fist = paint['hand_R'].copy()
    pieces.append(make_piece('fist_R', fist, 'hand_R', 920, 'variant', pivots, parents, frame, ref, variant='variant.fist_R'))
    # face pieces bound to the face block: a lid strip on its spline, a brow strip with a pinned stud, a forehead
    # lattice and a map riding it (all made-up shapes at 2x)
    pieces.append(custom_piece('lid.upper_R', _ellipse2x(296, 112, 14, 4, (60, 40, 50, 255)), 'head', 930, 'hidden', frame,
                               ref, 'strip', spline='lidUpper_R'))
    pieces.append(custom_piece('brow_L', _ellipse2x(344, 98, 16, 3, (70, 45, 40, 255)), 'head', 940, 'face', frame, ref,
                               'strip'))
    pieces.append(custom_piece('browStud_L', _ellipse2x(352, 92, 3, 3, (200, 200, 210, 255)), 'head', 950, 'metal', frame,
                               ref, 'lattice', cols=2, rows=2, pin=dict(piece='brow_L', u=0.8)))
    pieces.append(custom_piece('forehead', _ellipse2x(320, 80, 40, 12, (226, 184, 164, 255)), 'head', 960, 'face', frame,
                               ref, 'lattice', cols=4, rows=4))
    pieces.append(custom_piece('foreheadLines', _ellipse2x(320, 78, 30, 4, (190, 140, 120, 120)), 'head', 970, 'map',
                               frame, ref, 'lattice', cols=3, rows=2, rides='forehead'))
    # a second view with one piece and a view switch to it
    tq = np.zeros((synth.H, synth.W, 4), np.uint8)
    tq[30:95, 135:185] = paint['head'][30:95, 135:185]
    tq_piece = make_piece('skin.head_tq_l', tq, 'head', 100, 'skin', pivots, parents, frame, ref)
    tq_piece['view'] = 'tq_l'
    pieces.append(tq_piece)
    spec = dict(
        stage=stage, note='synthetic test cut from canon_tools/synth.py (made-up ellipse figure)',
        scales=dict(bodyPxPerMm=1.5, facePxPerMm=3.0, D=40.0),
        views=dict(front=dict(frame=list(frame), base='synthBase', bg=list(synth.BG),
                              rowMap=dict(crown=26.0, chin=98.0, sole=462.0), pArt={'neckRoll': 5.0}),
                   tq_l=dict(frame=list(frame), base='synthBase', bg=list(synth.BG), pArt={'neckYaw': 37.0})),
        viewSwitches=[dict(id='vs.headTurn_L', view='tq_l', channel='neckYaw', at=25.0, hysteresis=3.0, fadeMs=80)],
        bases=bases, bones=bones,
        garments=[dict(id='top', outfit='canon', layer=5, pages=[], states=['on'])],
        variants=[dict(id='variant.fist_R', channel='fingerMCP_index_R', at=60.0, hysteresis=8.0, fadeMs=80, pieces=['fist_R'],
                       replaces=['skin.hand_R'])],
        maps=[dict(id='map.elbowFold_R', piece='elbowFold_R', drive='clamp(elbowFlex_R / 145, 0, 1)'),
              dict(id='map.foreheadLines', piece='foreheadLines', drive='AU1_L * 0.5 + AU1_R * 0.5')],
        face=dict(landmarks=dict(noseTip=[160.0, 70.0],                            # one point
                                 mouthCorners=[[150.0, 85.0], [170.0, 85.0]],     # a short set
                                 brow=dict(L=[[164.0, 49.0], [172.0, 47.0], [180.0, 49.0]],
                                           R=[[140.0, 49.0], [148.0, 47.0], [156.0, 49.0]]),   # sided, 3 points
                                 nasolabialFold=dict(L=[[168.0, 74.0], [172.0, 80.0], [173.0, 86.0], [171.0, 91.0]],
                                                     R=[[152.0, 74.0], [148.0, 80.0], [147.0, 86.0], [149.0, 91.0]]),
                                 earLobe=dict(R=[131.0, 72.0])),                  # sided, one side only
 tmj=dict(R=[140.0, 66.0], L=[180.0, 66.0]),
                  depthMap='mouthInside',
                  lidSplines=dict(R=dict(upper=[[141.0, 56.0], [148.0, 53.0], [155.0, 56.0]], lower=[[141.0, 56.0], [148.0, 59.0], [155.0, 56.0]]),
                                  L=dict(upper=[[165.0, 56.0], [172.0, 53.0], [179.0, 56.0]], lower=[[165.0, 56.0], [172.0, 59.0], [179.0, 56.0]])),
                  lipColumns=dict(upperInner=[[152.0, 85.0], [160.0, 84.0], [168.0, 85.0]], lowerInner=[[152.0, 85.0], [160.0, 87.0], [168.0, 85.0]]),
                  stencils=dict(eye_R=dict(upper='lidUpper_R', lower='lidLower_R'), eye_L=dict(upper='lidUpper_L', lower='lidLower_L'),
                                mouth=dict(upper='lipUpperInner', lower='lipLowerInner')),
                  labiomentalFold=[[150.0, 90.0], [170.0, 90.0]],
                  outerIrisVerticals=dict(R=146.0, L=174.0),
                  eyes=dict(R=dict(centre=[148.0, 56.0], iris=[148.0, 56.0], irisDiameterPx=8.0, kNew=0.4),
                            L=dict(centre=[172.0, 56.0], iris=[172.0, 56.0], irisDiameterPx=8.0, kNew=0.4))))
    rig, st = rig2_write.write(spec, pieces, out_dir, limits=limits)
    rep['atlas'] = {k: v for k, v in st.items() if k not in ('findings',)}
    # rest composite rebuilt from the written pages and the rig's own placement, against the base
    rep['rest_from_pages'] = rest_gate(rig, out_dir, base)
    return rig, rep


def rest_composite(rig, out_dir, view='front'):
    """Compose the rest-visible texScale-1 pieces of a view from the page files, in z order, at their frameRects.
    (The rest mesh is the identity placement, so this is what the renderer draws at P_art.)"""
    from PIL import Image
    vw = rig['views'][view]
    W, H = vw['frame']
    pages = {p['id']: np.asarray(Image.open(os.path.join(out_dir, p['file'])).convert('RGBA')) for p in rig['pages']
             if p['load'] == 'always'}
    layers = []
    for p in sorted(rig['pieces'], key=lambda q: q['z']):
        if p['view'] != view or p.get('restVisible') is False or p['texScale'] != 1 or p['page'] not in pages:
            continue
        x, y, w, h = p['rect']
        fx, fy, _, _ = p['frameRect']
        L = np.zeros((H, W, 4), np.uint8)
        L[fy:fy + h, fx:fx + w] = pages[p['page']][y:y + h, x:x + w]
        layers.append(L)
    return layers, tuple(vw['bg'])


def rest_gate(rig, out_dir, base, view='front'):
    layers, bg = rest_composite(rig, out_dir, view)
    return cut.gate(layers, bg, base)


def main(argv=None):
    argv = argv if argv is not None else sys.argv[1:]
    if len(argv) == 2 and argv[0] == 'synth':
        rig, rep = synth_rig(argv[1])
        print(json.dumps(dict(pieces=len(rig['pieces']), pages=len(rig['pages']), gate=rep['gate']['ok'],
                              rest_from_pages=rep['rest_from_pages']['ok'], hidden=rep['hidden']), default=str))
        return 0
    print(__doc__)
    return 2


if __name__ == '__main__':
    sys.exit(main())
