#!/usr/bin/env python3
"""Outfit poke-through test (W0b item 2): every garment layer over the body across the sweep poses.

For each garment (every state), worn alone and all together, the skin each garment covers at rest must
stay covered at every sweep pose and library pose (no skin through), and no skin it lay over may come to
be drawn over it unless that skin is now clearly in front (no garment sinking into skin). Rip windows and
other holes are holes in the garment's paint, so skin showing through them at rest is never counted.

    python3 poke.py --rig rig2.json --limits limits.json [--drives drives.json] [--poses poses.json] [--reduced]
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ck_cli import base_parser, context_from, finish  # noqa: E402
from ck_sweep import run_sweep, run_poses  # noqa: E402
from ck_checks import PokeModel, check_garment_bones  # noqa: E402
from sweep import switch_channels  # noqa: E402


def garment_stacks(rig):
    """Each garment state alone, then every garment together in each one's default state, then each other state."""
    out = []
    gs = rig.garments
    for gid, g in gs.items():
        for st in (g.get('states') or [None]):
            out.append({gid: st})
    if len(gs) > 1:
        full = {gid: (g.get('states') or [None])[0] for gid, g in gs.items()}
        out.append(dict(full))
        for gid, g in gs.items():
            for st in (g.get('states') or [None])[1:]:
                f2 = dict(full)
                f2[gid] = st
                out.append(f2)
    return out


def poke_only(ctx, stack, channels, reduced, poses):
    """The sweep with only the poke checks reported."""
    f, stats = run_sweep(ctx, stack, channels, reduced, True)
    if poses:
        f += run_poses(ctx, poses, stack, True)
    return [x for x in f if x['check'] == 'poke'], stats


def main(argv=None):
    ap = base_parser(__doc__.split('\n')[1])
    ap.add_argument('--poses', help='pose library JSON {"poses":[{"id","values":{channel: value}}]}')
    ap.add_argument('--reduced', action='store_true', help='art, ends and midpoints of each channel only')
    ap.add_argument('--stack', help='one stack, JSON garment -> state (default: every garment state, alone and together)')
    a = ap.parse_args(argv)
    ctx = context_from(a)
    poses = json.load(open(a.poses))['poses'] if a.poses else []
    stacks = [json.loads(a.stack)] if a.stack else garment_stacks(ctx.rig)
    chans = sorted((set(ctx.dmap) | switch_channels(ctx)) & set(ctx.limits.channels))
    findings = check_garment_bones(ctx)
    frames = 0
    for st in stacks:
        f, stats = poke_only(ctx, st, chans, a.reduced, poses)
        name = ','.join(f'{k}:{v}' for k, v in st.items())
        for x in f:
            x['stack'] = name
        findings += f
        frames += stats['frames']
    return finish(a, 'poke', findings, {'stacks': len(stacks), 'frames': frames, 'poses': len(poses)})


if __name__ == '__main__':
    sys.exit(main())
