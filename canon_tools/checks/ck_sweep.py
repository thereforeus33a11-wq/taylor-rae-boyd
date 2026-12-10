"""Joint sweeps: drive each channel through its range (through the governor) and run the per-frame checks.

Two governors: the paint sweeps (joints, draw order, poke) run on R0's governor without check hooks, because they
test the drawing, not balance; a second pass with the hooks (when attached) reports where they would stop a joint
(`governor/check_stop`, a note: reachability only). A channel whose applied range falls short of its 2D range fails
`sweep/unreached`, unless a coupled sweep (its partner at the relieving value, from the constraint's own terms)
reaches it.
"""
import math

import numpy as np

from ck_pose import SwitchState
from ck_checks import (measure_joints, check_joints, check_components, body_components, check_zorder,
                       PokeModel, fail, info)


def firing_points(ctx, cid):
    """The values where a z-switch or angle variant on this channel changes state: at ± h, band edges ± h."""
    out = []
    for p in ctx.rig.pieces:
        for d in p.zswitch:
            if d.get('channel') == cid and 'at' in d and 'hysteresis' in d:
                out += [float(d['at']) + float(d['hysteresis']), float(d['at']) - float(d['hysteresis'])]
    for v in ctx.rig.variants:
        if v.get('channel') != cid or v.get('pose'):
            continue
        h = float(v['hysteresis'])
        ats = v['at'] if isinstance(v['at'], (list, tuple)) else [v['at']]
        for a in ats:
            out += [float(a) + h, float(a) - h]
    return sorted(set(out))


def sweep_values(ctx, cid, reduced=False):
    """art -> hi -> lo -> art (reduced: art, hi, lo and the midpoints), plus every switch's firing point ± 0.5 in
    both directions of travel, so no step size can skip a switch window."""
    lo, hi = ctx.sweep_range(cid)
    a = min(max(ctx.part.get(cid, ctx.limits.art(cid)), lo), hi)
    ch = ctx.limits.channels[cid]
    step = ctx.s.step_deg if ch.unit == 'deg' else max((hi - lo) / ctx.s.steps_other, 1e-6)
    extra = []
    for f in firing_points(ctx, cid):
        extra += [f - 0.5, f + 0.5]
    extra = [x for x in extra if lo <= x <= hi]

    def seg(x0, x1):
        if reduced:
            pts = [(x0 + x1) / 2, x1]
        else:
            n = max(int(math.ceil(abs(x1 - x0) / step)), 1)
            pts = [x0 + (x1 - x0) * i / n for i in range(1, n + 1)]
        inside = [x for x in extra if min(x0, x1) < x < max(x0, x1)]
        return sorted(pts + inside, reverse=x1 < x0)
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


def relieving(ctx, cid, value):
    """Partner values that make room for `cid` at `value` under the combined limits that yield it (R0 constraints
    over linear derived quantities, their terms channels or hinges of channels): {partner: value}, or {}."""
    doc = ctx.limits.doc or {}
    derived = {d['id']: d for d in doc.get('derived', [])}
    out = {}
    for con in doc.get('constraints', []):
        if not any(y.get('ch') == cid for y in con.get('yield', [])):
            continue
        dv = derived.get(con.get('of'))
        if not dv or dv.get('op') != 'linear':
            continue
        terms = dv.get('terms', {})

        def term_val(t, vals):
            if t in ctx.limits.channels:
                return vals.get(t, ctx.part.get(t, 0.0))
            d = derived.get(t)
            if d and d.get('op') == 'hinge':
                return float(d.get('k', 1)) * max(0.0, vals.get(d['of'], ctx.part.get(d['of'], 0.0)) - float(d.get('at', 0)))
            return None
        vals = dict(ctx.part)
        vals[cid] = value
        tv = {t: term_val(t, vals) for t in terms}
        if any(v is None for v in tv.values()):
            continue
        room = float(dv.get('c', 0)) + sum(float(terms[t]) * tv[t] for t in terms)
        need = 0.0
        if 'lo' in con and room < float(con['lo']):
            need = float(con['lo']) - room
        elif 'hi' in con and room > float(con['hi']):
            need = float(con['hi']) - room
        if not need:
            continue
        for t, coef in terms.items():
            if t == cid:
                continue
            if t in ctx.limits.channels:
                ch, rate, base = t, float(coef), ctx.part.get(t, 0.0)
            else:
                d = derived[t]
                ch, rate = d['of'], float(coef) * float(d.get('k', 1))
                base = max(ctx.part.get(ch, 0.0), float(d.get('at', 0)))
            if not rate or ch not in ctx.limits.channels:
                continue
            target = base + need / rate
            target += 0.5 * (1 if target >= base else -1)  # a little past the boundary, so rounding never stops it short
            lo, hi = ctx.gov.range_of(ch)
            out[ch] = min(max(target, lo), hi)
            break
    return out


def _governed(ctx, jobs):
    """Each job's path through the paint governor (no hooks), and through the hook governor when attached."""
    paths = [[dict(ctx.part, **job['fixed'], **{job['channel']: v}) for v in job['values']] for job in jobs]
    paint = ctx.gov.apply_paths(paths)
    reach = ctx.reach.apply_paths(paths) if getattr(ctx, 'reach', None) else [None] * len(jobs)
    return paint, reach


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
    final = rig.doc.get('stage') == 'final'
    jobs = [{'channel': cid, 'fixed': {}, 'values': sweep_values(ctx, cid, reduced), 'label': cid} for cid in chans]
    paint, reach = _governed(ctx, jobs)
    # channels that fall short of their 2D range: sweep again with the partner at its relieving value
    coupled = []
    short = {}
    for k, job in enumerate(jobs):
        cid = job['channel']
        lo, hi = ctx.sweep_range(cid)
        ch = ctx.limits.channels[cid]
        tol = ctx.s.step_deg if ch.unit == 'deg' else (hi - lo) / ctx.s.steps_other
        got = [p[cid] for p, _ in paint[k]]
        miss = []
        if max(got) < hi - tol:
            miss.append(('hi', hi, max(got)))
        if min(got) > lo + tol:
            miss.append(('lo', lo, min(got)))
        if not miss:
            continue
        short[cid] = miss
        for side, want, _ in miss:
            fixed = relieving(ctx, cid, want)
            if fixed:
                coupled.append({'channel': cid, 'fixed': fixed, 'values': job['values'], 'side': side,
                                'label': f'{cid} with ' + ', '.join(f'{p}={v:g}' for p, v in fixed.items())})
    if coupled:
        p2, r2 = _governed(ctx, coupled)
        paint += p2
        reach += r2
        jobs += coupled
    for cid, miss in short.items():
        for side, want, got in miss:
            cj = [j for j in coupled if j['channel'] == cid and j['side'] == side]
            ok = False
            for j in cj:
                k = jobs.index(j)
                vals = [p[cid] for p, _ in paint[k]]
                tol = ctx.s.step_deg
                ok = ok or (max(vals) >= want - tol if side == 'hi' else min(vals) <= want + tol)
            if ok:
                findings.append(info('sweep', 'coupled', f'{cid} reaches {want:g} only with ' + cj[0]['label'].split(' with ')[1],
                                     channel=cid))
            else:
                findings.append(fail('sweep', 'unreached', f'{cid} reaches only {got:.1f} of its 2D range end {want:g}'
                                     + (f' (also with {cj[0]["label"].split(" with ")[1]})' if cj else ' and no limit names a partner that relieves it'),
                                     channel=cid, side=side, want=want, got=round(got, 3)))
    frames = 0
    stopped = set()
    unsettled = set()
    for k, job in enumerate(jobs):
        cid = job['channel']
        vals = job['values']
        segs = _segments(vals)
        sw = SwitchState(rig, ctx.part)
        prev_state = sw.snapshot()
        toggles = {}
        # a band variant turns on and off once each way across its band; a threshold switch flips once
        allowed = {s.id: (2 if s.band else 1) for s in sw.var}
        for i, v in enumerate(vals):
            pose, gnotes = paint[k][i]
            if reach[k] is not None:
                for n in reach[k][i][1]:
                    if n['why'] == 'check' and (cid, tuple(n['checks'])) not in stopped:
                        # where R0's check hooks would stop the joint: reachability only, its own kind, a note
                        stopped.add((cid, tuple(n['checks'])))
                        findings.append(info('governor', 'check_stop',
                                             f'{cid} would stop at {n["to"]:.1f} (asked {n["from"]:.1f}): {", ".join(n["checks"])}',
                                             channel=cid, checks=n['checks'], pose=_pose_note(ctx, cid, v, pose)))
            if any(n['why'] == 'notSettled' for n in gnotes) and job['label'] not in unsettled:
                unsettled.add(job['label'])
                findings.append((fail if final else info)('governor', 'not_settled', f'{job["label"]}: the governor did not settle '
                                                          f'at {v:g} in 200 s of steps', channel=cid,
                                                          pose=_pose_note(ctx, cid, v, pose)))
            sw.update(pose)
            snap = sw.snapshot()
            for grp in ('z', 'variants'):
                for key0, on in snap[grp].items():
                    if prev_state[grp].get(key0) != on:
                        key = (key0, segs[i])
                        toggles[key] = toggles.get(key, 0) + 1
                        if toggles[key] == allowed.get(key0, 1) + 1:
                            findings.append(fail('switch', 'flicker', f'{key0} toggled twice in one direction of the {job["label"]} sweep',
                                                 rule=key0, pose=_pose_note(ctx, cid, v, pose)))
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
            if job['fixed']:
                pn['coupled'] = job['fixed']
            out = check_joints(ctx, F, joints) + check_components(F, n_rest) + check_zorder(ctx, F)
            if poke:
                out += poke.check(F)
            for f in out:
                f['pose'] = pn
            findings += out
            if log:
                log(cid, v, len(out))
    stats = {'frames': frames, 'channels': len(chans), 'coupled': len(coupled), 'joints_tested': len(joints)}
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
    """Library poses, each reached from P_art in a straight line (so switches see the path), on the paint governor
    (no hooks). Every library pose must be legal: ANY clamp of one of its values fails `governor/library_clamp`.
    A pose may turn pose variants on: {"id", "values": {...}, "variants": [ids]}."""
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
        sw.force_variants(ps.get('variants', []))
        pose, gnotes = gp[-1]
        pid = {'library': ps.get('id'), 'values': ps.get('values', {})}
        for ch, want in ps.get('values', {}).items():
            if ch in pose and abs(pose[ch] - float(want)) > 1e-6:
                why = [n for n in gnotes if n.get('channel') == ch]
                findings.append(fail('governor', 'library_clamp', f'pose {ps.get("id")}: {ch} asked {float(want):g}, the governor '
                                     f'gives {pose[ch]:.2f}' + (f' ({why[0]["why"]})' if why else ''), channel=ch,
                                     pose=dict(pid, governor=gnotes or None)))
        F = ctx.render(pose, stack, sw, extras=extras)
        out = check_joints(ctx, F, joints) + check_components(F, n_rest) + check_zorder(ctx, F)
        if poke:
            out += poke.check(F)
        for f in out:
            f['pose'] = dict(pid, governor=gnotes or None, variants=ps.get('variants') or None)
        findings += out
    return findings
