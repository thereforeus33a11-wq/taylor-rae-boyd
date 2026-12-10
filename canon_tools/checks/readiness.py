#!/usr/bin/env python3
"""Rig-readiness runner (W0b item 4): the six checks of ARTICULATION_SPEC §4.10 in one command.

  0. the file itself: canon_tools/validate_rig2.py (structure, cross-references, page and piece md5s)
  1. art match at P_art: the skinned rest render equals the straight paste of the pieces (max 1 level,
     0 px off by 2+), the nude rest composite equals the view's base picture when that file is present,
     and every pivot projects within 1 px
  2. every hidden part present and fully transparent in the rest composite (nude and dressed)
  3. every joint bends to its 2D carry with no gap or tear (the joint sweep, nude)
  4. every outfit rides the same bones as the skin, with no poke-through across the sweep and the pose library
  5. the §2.2 landmarks written into rig2.json (required names from --landmarks, default landmarks_required.json)
  6. the atlas within the phone budget (pages loaded together, RGBA and ETC2)

The rig file is not handed to R5 until all six pass (CANON_PLAN §5.4).

    python3 readiness.py --rig rig2.json --limits limits.json [--drives drives.json] [--poses poses.json]
                         [--reduced] [--budget-rgba-mb 64] [--budget-etc2-mb 16] [--out report.json]
"""
import json
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(1, os.path.dirname(HERE))  # canon_tools: validate_rig2, atlas2 (W0a)

from ck_cli import base_parser, context_from, finish  # noqa: E402
from ck_checks import (check_recomposite, check_pivots, check_hidden_rest, check_garment_bones, diffstat,  # noqa: E402
                       fail, info)
from ck_sweep import run_sweep, run_poses  # noqa: E402
from sweep import sweep_all, switch_channels  # noqa: E402
from poke import garment_stacks  # noqa: E402


def _strict(final):
    """At stage final nothing fails open: what would be a note at stage test is a failure there."""
    return fail if final else info


def item0_file(a, final, limits=None):
    try:
        import validate_rig2
    except ImportError as e:
        return [_strict(final)('file', 'no_validator', f'canon_tools/validate_rig2.py not importable ({e}); file rules not checked')]
    with open(a.rig) as f:
        doc = json.load(f)
    try:
        res = validate_rig2.validate(doc, root=os.path.dirname(os.path.abspath(a.rig)), limits=limits)
    except TypeError:  # an older validator without limits
        res = validate_rig2.validate(doc, root=os.path.dirname(os.path.abspath(a.rig)))
    findings = res['findings'] if isinstance(res, dict) else res
    return [fail('file', f['code'], f'{f["path"]}: {f["msg"]}') for f in findings]


def item1_art(ctx, final):
    found, F = check_recomposite(ctx, None, None, name='art')
    base = ctx.rig.base_image()
    if base is None:
        found.append(_strict(final)('art', 'no_base', f'base picture {ctx.rig.base_name!r} not found in the rig folder; '
                                    'art match against it not checked'))
    elif base.shape[:2] != F.rgb.shape[:2]:
        found.append(fail('art', 'base_size', f'base is {base.shape[1]}x{base.shape[0]}, the view frame is {F.W}x{F.H}'))
    else:
        mx, n1, n2 = diffstat(F.rgb, base)
        if mx > ctx.s.recomp_max or n2:
            found.append(fail('art', 'base_mismatch', f'nude rest composite vs base: max {mx}, {n1} px off by 1, {n2} px off by 2+',
                              max=mx, off1=n1, off2=n2))
    found += check_pivots(ctx)
    return found


def item2_hidden(ctx):
    found = check_hidden_rest(ctx, None)
    full = {gid: (g.get('states') or [None])[0] for gid, g in ctx.rig.garments.items()}
    if full:
        for f in check_hidden_rest(ctx, full):
            if f.get('level') != 'info' and f['kind'] != 'missing':
                f['stack'] = 'all garments'
                found.append(f)
    return found


def item3_sweep(ctx, reduced):
    f, stats = sweep_all(ctx, None, None, reduced, do_poke=False)
    return [x for x in f if x['check'] != 'hidden'], stats


def item4_outfits(ctx, poses, reduced):
    """Every outfit on the same bones, and every finding of the dressed sweeps and library poses (draw order, joints,
    switches, hidden parts, poke-through), not only poke."""
    found = check_garment_bones(ctx)
    chans = sorted((set(ctx.dmap) | switch_channels(ctx)) & set(ctx.limits.channels))
    outfits = {}
    for gid, g in ctx.rig.garments.items():
        outfits.setdefault(g.get('outfit', 'canon'), {})[gid] = g
    frames = 0
    stacks = []
    for name, gs in outfits.items():
        full = {gid: (g.get('states') or [None])[0] for gid, g in gs.items()}
        stacks.append((name, full))
        for gid, g in gs.items():
            for st in (g.get('states') or [None])[1:]:
                s2 = dict(full)
                s2[gid] = st
                stacks.append((f'{name} {gid}:{st}', s2))
    for name, st in stacks:
        f, stats = run_sweep(ctx, st, chans, reduced, True)
        f = [x for x in f if x.get('level') != 'info']
        if poses:
            f += [x for x in run_poses(ctx, poses, st, True) if x.get('level') != 'info']
        for x in f:
            x['stack'] = name
        found += f
        frames += stats['frames']
    if not outfits:
        found.append(info('outfit', 'none', 'no garments in this rig'))
    return found, {'outfit_stacks': len(stacks), 'outfit_frames': frames}


def _points(v):
    """Every [x, y] in a landmark value: a point, a list of points, or an object of points (nested)."""
    if isinstance(v, dict):
        for x in v.values():
            yield from _points(x)
    elif isinstance(v, (list, tuple)) and len(v) == 2 and all(isinstance(t, (int, float)) for t in v):
        yield v
    elif isinstance(v, (list, tuple)) and v and all(isinstance(t, (list, tuple, dict)) for t in v):
        for x in v:
            yield from _points(x)
    else:
        yield v


def item5_landmarks(ctx, required):
    """required: landmarks_required.json (entries {name, C, block?}; plain names also accepted)."""
    face = ctx.rig.doc.get('face') or {}
    stage = ctx.rig.doc.get('stage', 'test')
    found = []
    W, H = ctx.rig.frame

    def bad_xy(p):
        return (not isinstance(p, (list, tuple)) or len(p) != 2 or not all(isinstance(v, (int, float)) and math.isfinite(v) for v in p)
                or not (0 <= p[0] <= W and 0 <= p[1] <= H))

    def bad_value(v):
        pts = list(_points(v))
        return not pts or any(bad_xy(p) for p in pts)

    def report(kind, msg, **kw):
        (found.append(fail('landmarks', kind, msg, **kw)) if stage == 'final' else
         found.append(info('landmarks', kind, msg + ' (stage test: allowed)', **kw)))
    for k in required.get('blocks', []):
        if k not in face:
            report('missing_block', f'face.{k} is not written', block=k)
    lms = face.get('landmarks') or {}
    names = []
    for e in required.get('landmarks', []):
        name, block = (e, None) if isinstance(e, str) else (e['name'], e.get('block'))
        names.append(name)
        v = lms.get(name)
        if v is None and block and block in face:
            continue  # its own SCHEMA block is written
        if v is None:
            report('missing', f'landmark {name!r} is not written', landmark=name)
        elif bad_value(v):
            found.append(fail('landmarks', 'bad_value', f'landmark {name!r} = {v}: not points inside the frame', landmark=name))
    for name, v in lms.items():
        if name not in names and bad_value(v):
            found.append(fail('landmarks', 'bad_value', f'landmark {name!r} = {v}: not points inside the frame', landmark=name))
    for side in ('R', 'L'):
        if side in (face.get('tmj') or {}) and bad_xy(face['tmj'][side]):
            found.append(fail('landmarks', 'bad_value', f'tmj.{side} is not a point inside the frame', landmark='tmj.' + side))
        v = (face.get('outerIrisVerticals') or {}).get(side)
        if v is not None and not (isinstance(v, (int, float)) and math.isfinite(v) and 0 <= v <= W):
            found.append(fail('landmarks', 'bad_value', f'outerIrisVerticals.{side} = {v} is outside the frame',
                              landmark='outerIrisVerticals.' + side))
    return found


def item6_atlas(ctx, a, final):
    try:
        import atlas2
    except ImportError as e:
        return [_strict(final)('atlas', 'no_atlas2', f'canon_tools/atlas2.py not importable ({e})')], {}
    pages = ctx.rig.doc.get('pages', [])
    found = []
    stats = {}
    outfits = {}
    for gid, g in ctx.rig.garments.items():
        outfits.setdefault(g.get('outfit', 'canon'), []).append(gid)
    sets = [('every garment', None)] + [(f'outfit {k}', v) for k, v in outfits.items()]
    for name, worn in sets:
        caps = {}  # atlas2.budget's own caps unless given
        if a.budget_rgba_mb is not None:
            caps['max_rgba_mb'] = a.budget_rgba_mb
        if a.budget_etc2_mb is not None:
            caps['max_etc2_mb'] = a.budget_etc2_mb
        b = atlas2.budget(pages, worn, ctx.rig.view, **caps)
        stats[name] = b
        if not b['ok']:
            found.append(fail('atlas', 'over_budget', f'{name}: {b["pages"]} pages loaded together, {b["rgba_mb"]} MB RGBA / '
                              f'{b["etc2_mb"]} MB ETC2 (caps: {caps or "atlas2 defaults"})', **b))
    return found, stats


def main(argv=None):
    ap = base_parser(__doc__.split('\n')[1])
    ap.add_argument('--poses', help='pose library JSON {"poses":[{"id","values":{channel: value}}]}')
    ap.add_argument('--landmarks', default=os.path.join(HERE, 'landmarks_required.json'))
    ap.add_argument('--reduced', action='store_true', help='reduced sweeps (art, ends, midpoints)')
    ap.add_argument('--budget-rgba-mb', type=float, default=None, help="default: atlas2.budget's cap")
    ap.add_argument('--budget-etc2-mb', type=float, default=None, help="default: atlas2.budget's cap")
    ap.add_argument('--skip-file', action='store_true', help='skip item 0 (validate_rig2)')
    a = ap.parse_args(argv)
    t0 = time.time()
    ctx = context_from(a)
    poses = json.load(open(a.poses))['poses'] if a.poses else []
    required = json.load(open(a.landmarks)) if a.landmarks and os.path.exists(a.landmarks) else {}
    final = ctx.rig.doc.get('stage') == 'final'
    gi = getattr(ctx, 'gov_info', {})
    mode = {'stage': ctx.rig.doc.get('stage', 'test'), 'reduced': bool(a.reduced), 'skip_file': bool(a.skip_file),
            'step_deg': ctx.s.step_deg, 'governor': gi.get('kind', 'lite'), 'limits_js': gi.get('limits_js'),
            'limits_js_md5': gi.get('limits_js_md5'), 'limits_json': gi.get('limits_json') or getattr(ctx.limits, 'path', None),
            'hooks': gi.get('hooks') or 'none', 'hooks_module': gi.get('hooks_module'),
            'settings': ctx.s.report()}
    items = {}
    stats = {}
    # how this run was made: at stage final, a weaker run is itself a failure
    weak = []
    if a.reduced:
        weak.append(_strict(final)('mode', 'reduced', '--reduced sweeps (art, ends, midpoints only)'))
    if a.skip_file:
        weak.append(_strict(final)('mode', 'skip_file', '--skip-file: the file rules (item 0) not checked'))
    if getattr(ctx, 'fallback', False):
        weak.append(_strict(final)('mode', 'governor_lite', "governor 'auto' fell back to the lite stand-in (node or R0's "
                                   'limits.js missing)'))
    items['mode'] = weak
    items['0 file'] = [] if a.skip_file else item0_file(a, final, ctx.limits.doc)
    items['1 art match'] = item1_art(ctx, final)
    items['2 hidden parts'] = item2_hidden(ctx)
    items['3 joint sweep'], stats['sweep'] = item3_sweep(ctx, a.reduced)
    items['4 outfits'], stats['outfits'] = item4_outfits(ctx, poses, a.reduced)
    items['5 landmarks'] = item5_landmarks(ctx, required)
    items['6 atlas budget'], stats['atlas'] = item6_atlas(ctx, a, final)
    findings = []
    summary = {}
    for k, f in items.items():
        for x in f:
            x['item'] = k
        findings += f
        summary[k] = 'PASS' if not [x for x in f if x.get('level') != 'info'] else 'FAIL'
    stats['seconds'] = round(time.time() - t0, 1)
    if not a.quiet:
        print(f"mode: stage {mode['stage']}, {'reduced' if mode['reduced'] else 'full'} sweeps, step {mode['step_deg']}°, "
              f"governor {mode['governor']} {mode['limits_js'] or ''} (md5 {mode['limits_js_md5']}), hooks {mode['hooks']}")
        for k, v in summary.items():
            print(f'{v}  {k}')
    return finish(a, 'readiness', findings, stats, {'items': summary, 'mode': mode})


if __name__ == '__main__':
    sys.exit(main())
