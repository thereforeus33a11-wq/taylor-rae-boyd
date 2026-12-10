#!/usr/bin/env python3
"""Combination test harness (W0b item 3): wardrobe stacks at rest and across a reduced sweep.

Input: a JSON stack list (format in NOTES_W0b.md §Stacks):

    {"stacks": [
       {"name": "nude", "garments": []},
       {"name": "open", "garments": [{"id": "jeans", "style": "unfastened"}, "belt"], "reference": "open.png"}
     ],
     "sweep": {"reduced": true, "channels": ["shoulderAbd_R", ...]},   (optional)
     "poses": "poses.json"                                              (optional, a pose library)
    }

A garment is its id (default style: the garment's first state) or {"id", "style"}; style is one of the
garment's `states`. For each stack: the stack is checked against the garments' `wornWith` rules; then at
rest the recomposite (skinned render = straight paste, and = `reference` if given), hidden parts at rest,
draw order and joints; then across the reduced sweep (and the library poses) poke-through, gaps and tears,
and draw order.

    python3 combos.py --rig rig2.json --limits limits.json --stacks stacks.json [--drives drives.json]
"""
import json
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ck_cli import base_parser, context_from, finish  # noqa: E402
from ck_checks import (check_recomposite, check_hidden_rest, check_zorder, check_joints, measure_joints,  # noqa: E402
                       fail, info)
from ck_sweep import run_sweep, run_poses  # noqa: E402
from sweep import switch_channels  # noqa: E402


V1_NOTE = 'v1 wardrobe rules only; the v2 combination test is W0c'


def parse_stack(rig, st):
    """-> (dict garment -> state, problems). Problems are input errors, reported as failures of the stack."""
    out = {}
    bad = []
    for g in st.get('garments', []):
        gid, style = (g, None) if isinstance(g, str) else (g.get('id'), g.get('style'))
        if gid not in rig.garments:
            bad.append(f'unknown garment {gid}')
            continue
        states = rig.garments[gid].get('states') or []
        if style is None:
            style = states[0] if states else None
        elif states and style not in states:
            bad.append(f'garment {gid} has no style {style} (has {states})')
            continue
        if gid in out:
            bad.append(f'garment {gid} listed twice')
        out[gid] = style
    for gid in out:
        for need in rig.garments[gid].get('wornWith') or []:
            if need not in out:
                bad.append(f'{gid} cannot be worn without {need}')
    return out, bad


def resolve_ref(ref, base_dir):
    """A reference picture path inside base_dir (the stack list's folder, or --refs), links resolved; else None."""
    if not isinstance(ref, str) or os.path.isabs(ref):
        return None
    root = os.path.realpath(base_dir)
    p = os.path.realpath(os.path.join(root, ref))
    if os.path.commonpath([root, p]) != root or not os.path.isfile(p):
        return None
    return p


def run_stack(ctx, st, sweep_cfg, poses, base_dir):
    name = st.get('name') or ','.join(str(g) for g in st.get('garments', [])) or 'nude'
    stack, bad = parse_stack(ctx.rig, st)
    if bad:
        return [fail('stack', 'invalid', f'stack {name}: {b}', stack=name) for b in bad], {'frames': 0}
    ref = None
    if st.get('reference'):
        p = resolve_ref(st['reference'], base_dir)
        if p is None:
            return [fail('stack', 'invalid', f'stack {name}: reference {st["reference"]!r} is not a file inside {base_dir} '
                         '(absolute paths and paths leaving it are refused)', stack=name)], {'frames': 0}
        ref = np.array(Image.open(p).convert('RGB'))
    found, F0 = check_recomposite(ctx, stack, ref)
    found += [f for f in check_hidden_rest(ctx, stack) if f.get('level') != 'info']
    joints, _ = measure_joints(ctx, F0)
    rest = check_zorder(ctx, F0) + check_joints(ctx, F0, joints)
    for f in rest:
        f['pose'] = {'library': 'P_art'}
    found += rest
    chans = sweep_cfg.get('channels') or sorted((set(ctx.dmap) | switch_channels(ctx)) & set(ctx.limits.channels))
    f, stats = run_sweep(ctx, stack, chans, sweep_cfg.get('reduced', True), True)
    found += f
    if poses:
        found += run_poses(ctx, poses, stack, True)
    for x in found:
        x['stack'] = name
    return found, stats


def main(argv=None):
    ap = base_parser(__doc__.split('\n')[1])
    ap.add_argument('--stacks', required=True, help='stack list JSON')
    ap.add_argument('--full', action='store_true', help='full sweep instead of the reduced one')
    ap.add_argument('--refs', help='folder that `reference` paths resolve in (default: the stack list\'s folder)')
    a = ap.parse_args(argv)
    ctx = context_from(a)
    doc = json.load(open(a.stacks))
    base_dir = os.path.abspath(a.refs) if a.refs else os.path.dirname(os.path.abspath(a.stacks))
    sweep_cfg = dict(doc.get('sweep') or {})
    if a.full:
        sweep_cfg['reduced'] = False
    poses = []
    if doc.get('poses'):
        pp = doc['poses']
        if isinstance(pp, str):
            pp = json.load(open(pp if os.path.isabs(pp) else os.path.join(os.path.dirname(os.path.abspath(a.stacks)), pp)))['poses']
        poses = pp
    findings = []
    frames = 0
    per = {}
    for st in doc['stacks']:
        f, stats = run_stack(ctx, st, sweep_cfg, poses, base_dir)
        findings += f
        frames += stats.get('frames', 0)
        name = st.get('name') or 'stack'
        per[name] = len([x for x in f if x.get('level') != 'info'])
    if not a.quiet:
        print(V1_NOTE)
    return finish(a, 'combos', findings, {'stacks': len(doc['stacks']), 'frames': frames},
                  {'per_stack': per, 'rules': V1_NOTE})


if __name__ == '__main__':
    sys.exit(main())
