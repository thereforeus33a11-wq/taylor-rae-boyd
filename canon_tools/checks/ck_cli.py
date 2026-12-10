"""Shared command-line plumbing: load inputs, write the report, print the summary, set the exit code."""
import argparse
import json
import os
import sys
import time

from ck_rig import load_rig, load_limits, load_drive_map
from ck_checks import Context, Settings


def base_parser(desc):
    ap = argparse.ArgumentParser(description=desc)
    ap.add_argument('--rig', required=True, help='rig2.json')
    ap.add_argument('--limits', required=True, help='limits.json (spec §3.2 rows, plus constraints)')
    ap.add_argument('--drives', help='drive map JSON (channel -> bone moves); see NOTES_W0b.md')
    ap.add_argument('--view', default='front')
    ap.add_argument('--settings', help='JSON of Settings overrides (depth_tol_mm, step_deg, ...)')
    ap.add_argument('--governor', default='auto', help="'auto' (R0's limits.js via node if found), 'lite', or a limits.js path")
    ap.add_argument('--hooks', default='auto', help="governor check hooks: 'auto' (R0's stand-in until R2), 'none', or a .mjs path")
    ap.add_argument('--out', help='write the full JSON report here')
    ap.add_argument('--quiet', action='store_true')
    return ap


def context_from(a):
    rig = load_rig(a.rig, a.view)
    lim = load_limits(a.limits)
    dm = load_drive_map(a.drives)
    st = Settings(**(json.load(open(a.settings)) if a.settings else {}))
    ctx = Context(rig, lim, dm, st, a.governor, a.hooks)
    a._gov_name = ctx.gov_name
    return ctx


def finish(a, name, findings, stats=None, extra=None):
    fails = [f for f in findings if f.get('level') != 'info']
    infos = [f for f in findings if f.get('level') == 'info']
    rep = {'tool': name, 'rig': os.path.abspath(a.rig), 'view': a.view, 'ok': not fails, 'failures': fails, 'info': infos,
           'stats': stats or {}, 'governor': getattr(a, '_gov_name', None), 'time': time.strftime('%Y-%m-%d %H:%M:%S')}
    if extra:
        rep.update(extra)
    if a.out:
        with open(a.out, 'w') as f:
            json.dump(rep, f, indent=1, default=float)
    if not a.quiet:
        summarize(name, fails, infos, stats)
    return 0 if not fails else 1


def summarize(name, fails, infos, stats):
    by = {}
    for f in fails:
        k = f"{f['check']}/{f['kind']}"
        by.setdefault(k, []).append(f)
    print(f'{name}: {"PASS" if not fails else "FAIL"}  ({len(fails)} failures, {len(infos)} notes)  {json.dumps(stats or {})}')
    for k, lst in sorted(by.items()):
        print(f'  {k}: {len(lst)}')
        for f in lst[:3]:
            pose = f.get('pose')
            ps = ''
            if pose:
                if 'channel' in pose:
                    ps = f"  @ {pose['channel']}={pose['applied']}"
                elif 'library' in pose:
                    ps = f"  @ pose {pose['library']}"
            st = f" [{f['stack']}]" if f.get('stack') else ''
            print(f'    - {f["msg"]}{ps}{st}')
        if len(lst) > 3:
            print(f'    ... {len(lst) - 3} more in the report')
    for f in infos[:5]:
        print(f'  note: {f["msg"]}')
