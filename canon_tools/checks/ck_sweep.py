"""Joint sweeps: drive each channel through its range (through the governor) and run the per-frame checks."""
import math

import numpy as np

from ck_pose import SwitchState
from ck_checks import (measure_joints, check_joints, check_components, body_components, check_zorder,
                       PokeModel, fail, info)


def sweep_values(ctx, cid, reduced=False):
    """art -> hi -> lo -> art. Reduced: art, hi, lo and the midpoints, each way."""
    lo, hi = ctx.sweep_range(cid)
    a = min(max(ctx.part.get(cid, ctx.limits.art(cid)), lo), hi)
    ch = ctx.limits.channels[cid]
    if reduced:
        pts = [a, (a + hi) / 2, hi, (hi + lo) / 2, lo, (lo + a) / 2, a]
        out = []
        for p in pts:
            if not out or abs(out[-1] - p) > 1e-9:
                out.append(p)
        return out
    if ch.unit == 'deg':
        step = ctx.s.step_deg
    else:
        step = max((hi - lo) / ctx.s.steps_other, 1e-6)

    def seg(x0, x1):
        n = max(int(math.ceil(abs(x1 - x0) / step)), 1)
        return [x0 + (x1 - x0) * i / n for i in range(1, n + 1)]
    vals = [a] + seg(a, hi) + seg(hi, lo) + seg(lo, a)
    out = []
    for p in vals:
        if not out or abs(out[-1] - p) > 1e-9:
            out.append(p)
    return out


def _segments(vals):
    """Indices where the sweep turns, so each monotone stretch can be checked for repeated toggles."""
    seg = [0] * len(vals)
    s = 0
    d0 = 0
    for i in range(1, len(vals)):
        d = np.sign(vals[i] - vals[i - 1])
        if d0 and d and d != d0:
            s += 1
        if d:
            d0 = d
        seg[i] = s
    return seg


def run_sweep(ctx, stack=None, channels=None, reduced=False, do_poke=True, log=None):
    """Returns (findings, stats). Every failure carries the pose it was found at."""
    rig = ctx.rig
    findings = []
    ctx._cache.clear()  # warps cached for another stack or poke model must not be reused
    F0 = ctx.render(dict(ctx.part), stack)
    joints, notes = measure_joints(ctx, F0)
    findings += notes
    n_rest = body_components(F0)
    poke = PokeModel(ctx, stack, None) if (do_poke and stack) else None
    extras = poke.extras() if poke and poke.cover else None
    chans = [c for c in (channels or sorted(ctx.dmap.keys())) if c in ctx.limits.channels]
    frames = 0
    # every channel's path through the governor in one go
    all_vals = {cid: sweep_values(ctx, cid, reduced) for cid in chans}
    paths = []
    for cid in chans:
        paths.append([dict(ctx.part, **{cid: v}) for v in all_vals[cid]])
    governed = dict(zip(chans, ctx.gov.apply_paths(paths)))
    stopped = set()
    for cid in chans:
        vals = all_vals[cid]
        segs = _segments(vals)
        sw = SwitchState(rig, ctx.part)
        prev_state = sw.snapshot()
        toggles = {}
        # a band variant turns on and off once each way across its band; a threshold switch flips once
        allowed = {s.id: (2 if s.band else 1) for s in sw.var}
        for i, v in enumerate(vals):
            pose, gnotes = governed[cid][i]
            for n in gnotes:
                if n['why'] == 'check' and (cid, tuple(n['checks'])) not in stopped:
                    # the governor's check hooks stop the joint short of its range: reported once per channel and hook,
                    # as its own kind (the sweep goes on from the pose the governor allows)
                    stopped.add((cid, tuple(n['checks'])))
                    findings.append(info('governor', 'check_stop',
                                         f'{cid} stops at {n["to"]:.1f} (asked {n["from"]:.1f}): {", ".join(n["checks"])}',
                                         channel=cid, checks=n['checks'], pose=_pose_note(ctx, cid, v, pose)))
            sw.update(pose)
            snap = sw.snapshot()
            for grp in ('z', 'variants'):
                for k, on in snap[grp].items():
                    if prev_state[grp].get(k) != on:
                        key = (k, segs[i])
                        toggles[key] = toggles.get(key, 0) + 1
                        if toggles[key] == allowed.get(k, 1) + 1:
                            findings.append(fail('switch', 'flicker', f'{k} toggled twice in one direction of the {cid} sweep',
                                                 rule=k, pose=_pose_note(ctx, cid, v, pose)))
            prev_state = snap
            # two variants that replace the same piece must not be on together
            on_rep = {}
            for s in sw.var:
                if s.on:
                    for r in s.replaces:
                        on_rep.setdefault(r, []).append(s.id)
            for r, ids in on_rep.items():
                if len(ids) > 1:
                    findings.append(fail('switch', 'double_variant', f'variants {ids} both replace {r} at once',
                                         piece=r, pose=_pose_note(ctx, cid, v, pose)))
            F = ctx.render(pose, stack, sw, extras=extras)
            frames += 1
            pn = _pose_note(ctx, cid, v, pose, gnotes)
            out = check_joints(ctx, F, joints) + check_components(F, n_rest) + check_zorder(ctx, F)
            if poke:
                out += poke.check(F)
            for f in out:
                f['pose'] = pn
            findings += out
            if log:
                log(cid, v, len(out))
    stats = {'frames': frames, 'channels': len(chans), 'joints_tested': len(joints)}
    return findings, stats


def _pose_note(ctx, cid, req, pose, gnotes=None):
    d = {'channel': cid, 'requested': round(req, 3), 'applied': round(pose[cid], 3)}
    moved = {k: round(v, 3) for k, v in pose.items() if k != cid and abs(v - ctx.part.get(k, v)) > 1e-6}
    if moved:
        d['also'] = moved
    if gnotes:
        d['governor'] = [{k: (round(x, 3) if isinstance(x, float) else x) for k, x in n.items()} for n in gnotes]
    return d


def run_poses(ctx, poses, stack=None, do_poke=True):
    """Static library poses (each reached from P_art in a straight line, so switches see the path)."""
    rig = ctx.rig
    findings = []
    ctx._cache.clear()  # warps cached for another stack or poke model must not be reused
    F0 = ctx.render(dict(ctx.part), stack)
    joints, _ = measure_joints(ctx, F0)
    n_rest = body_components(F0)
    poke = PokeModel(ctx, stack, None) if (do_poke and stack) else None
    extras = poke.extras() if poke and poke.cover else None
    paths = []
    for ps in poses:
        target = dict(ctx.part)
        target.update(ps.get('values', {}))
        paths.append([{k: ctx.part.get(k, target[k]) + (target[k] - ctx.part.get(k, target[k])) * t for k in target}
                      for t in np.linspace(0, 1, 9)[1:]])
    governed = ctx.gov.apply_paths(paths)
    for ps, gp in zip(poses, governed):
        sw = SwitchState(rig, ctx.part)
        for p_mid, _ in gp:
            sw.update(p_mid)
        pose, gnotes = gp[-1]
        for n in gnotes:
            if n['why'] == 'check':
                # a library pose must be reachable: a check hook refusing it is a failure of the pose (or the rig)
                findings.append(fail('governor', 'check_stop',
                                     f'pose {ps.get("id")}: {n["channel"]} stops at {n["to"]:.1f} (asked {n["from"]:.1f}): '
                                     f'{", ".join(n["checks"])}', channel=n['channel'], checks=n['checks'],
                                     pose={'library': ps.get('id'), 'values': ps.get('values', {})}))
        F = ctx.render(pose, stack, sw, extras=extras)
        out = check_joints(ctx, F, joints) + check_components(F, n_rest) + check_zorder(ctx, F)
        if poke:
            out += poke.check(F)
        for f in out:
            f['pose'] = {'library': ps.get('id'), 'values': ps.get('values', {}),
                         'governor': gnotes or None}
        findings += out
    return findings
