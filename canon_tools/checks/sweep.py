#!/usr/bin/env python3
"""Joint sweep (W0b item 1): every channel through its full 2D range (limits table, carry, governor).

Renders the rig with its pieces at each step and checks: gaps and tears at every joint, the body coming
apart, draw order against depth (wrong z-order, missed z-switches), z-switch and variant hysteresis
(flicker, unreachable switches, two variants on at once), and hidden parts showing at rest.
Every failure carries the pose it was found at.

    python3 sweep.py --rig rig2.json --limits limits.json [--drives drives.json] [--channels a,b] [--reduced]
                     [--stack '{"pants":"fastened"}'] [--out report.json]
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ck_cli import base_parser, context_from, finish  # noqa: E402
from ck_checks import check_switch_rules, check_hidden_rest, info  # noqa: E402
from ck_sweep import run_sweep  # noqa: E402


def switch_channels(ctx):
    out = set()
    for p in ctx.rig.pieces:
        for d in p.zswitch:
            out.add(d['channel'])
    for v in ctx.rig.variants:
        if not v.get('pose'):
            out.add(v['channel'])
    return out


def sweep_all(ctx, stack=None, channels=None, reduced=False, do_poke=True):
    findings = list(ctx.notes) + check_switch_rules(ctx) + check_hidden_rest(ctx, stack)
    if channels is None:
        channels = sorted((set(ctx.dmap) | switch_channels(ctx)) & set(ctx.limits.channels))
    else:
        moving = set(ctx.dmap) | switch_channels(ctx)
        for c in channels:
            if c not in moving:
                findings.append(info('sweep', 'not_driven', f'channel {c} moves no bone and drives no switch in this rig', channel=c))
        channels = [c for c in channels if c in moving and c in ctx.limits.channels]
    f, stats = run_sweep(ctx, stack, channels, reduced, do_poke)
    return findings + f, stats


def main(argv=None):
    ap = base_parser(__doc__.split('\n')[1])
    ap.add_argument('--channels', help='comma-separated channel ids (default: every driven or switching channel)')
    ap.add_argument('--reduced', action='store_true', help='art, ends and midpoints only')
    ap.add_argument('--stack', help='JSON garment -> state to wear during the sweep (default: nude)')
    a = ap.parse_args(argv)
    ctx = context_from(a)
    stack = json.loads(a.stack) if a.stack else None
    chans = a.channels.split(',') if a.channels else None
    findings, stats = sweep_all(ctx, stack, chans, a.reduced)
    return finish(a, 'sweep', findings, stats)


if __name__ == '__main__':
    sys.exit(main())
