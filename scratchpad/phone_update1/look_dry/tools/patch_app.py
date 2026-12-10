#!/usr/bin/env python3
"""patch_app.py - put a built look rig into an APP COPY and apply the LOOK_PLAN s5 app changes (read the new geometry
from rig.json, with the old numbers as fallbacks, so the old rig still loads unchanged).

    python3 -I patch_app.py --app /abs/path/live_copy --rig /abs/path/rig

Refuses to touch /home/user/kyoko-agent/taylor/live (LIVE) or anything outside a folder named live_copy.
Idempotent: every edit checks for its marker first. Writes APP/../app_patch.diff (unified diff vs LIVE) for review.
"""
import argparse, os, shutil, sys, difflib, json

LIVE = '/home/user/kyoko-agent/taylor/live'
MARK = '/* look2 */'


def edit(path, pairs):
    s = open(path).read()
    for old, new in pairs:
        if new in s:
            continue
        if s.count(old) != 1:
            sys.exit('%s: anchor found %d times: %r' % (path, s.count(old), old[:80]))
        s = s.replace(old, new)
    open(path, 'w').write(s)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--app', required=True)
    ap.add_argument('--rig', required=True)
    a = ap.parse_args()
    app = os.path.realpath(a.app)
    if app.startswith(os.path.realpath(LIVE)) or os.path.basename(app) != 'live_copy':
        sys.exit('refusing: --app must be a folder named live_copy outside LIVE')
    rig_dst = os.path.join(app, 'rig')
    if os.path.islink(rig_dst):
        sys.exit('refusing: rig is a link')
    # the old rig in the COPY goes (explicit absolute path), the new one comes in
    if os.path.isdir(rig_dst):
        shutil.rmtree(rig_dst)
    shutil.copytree(os.path.realpath(a.rig), rig_dst)
    for ic in ('icon-192.png', 'icon-512.png'):
        p = os.path.join(rig_dst, ic)
        if os.path.exists(p):
            shutil.move(p, os.path.join(app, ic))

    J = os.path.join(app, 'js')
    # always patch LIVE's current files (rebase on whatever LIVE is now), never a previous patch
    for rel in ('js/rig.js', 'js/main.js', 'js/body.js', 'tests/unit/body/rig.html'):
        shutil.copy2(os.path.join(LIVE, rel), os.path.join(app, rel))
    # --- js/rig.js -------------------------------------------------------------------------------------------------
    edit(os.path.join(J, 'rig.js'), [
        ('uniform float uPitch; uniform vec3 uPitchC; uniform float uDrop;',
         'uniform float uPitch; uniform vec3 uPitchC; uniform float uDrop;\nuniform vec2 uBreathC; uniform float uBreathPx;   ' + MARK),
        ('  vec2 cc = vec2(845.0, 700.0);                 // his chest (the weight map\'s breath channel centres here)\n  p.y -= uBreath * 2.4 * aW.y;',
         '  vec2 cc = uBreathC;                           // his chest (rig.json breath.center; the weight map\'s breath channel) ' + MARK + '\n  p.y -= uBreath * uBreathPx * aW.y;'),
        ("for (const n of ['uView', 'uPivot', 'uRoll', 'uHeadT', 'uTurn', 'uBreath', 'uSway', 'uBody', 'uImgH', 'uTex', 'uPitch', 'uPitchC', 'uDrop'])",
         "for (const n of ['uView', 'uPivot', 'uRoll', 'uHeadT', 'uTurn', 'uBreath', 'uSway', 'uBody', 'uImgH', 'uTex', 'uPitch', 'uPitchC', 'uDrop', 'uBreathC', 'uBreathPx'])"),
        ('    gl.clearColor(0.79, 0.79, 0.8, 1);',
         '    const bgc = (this.M && this.M.bg) || [201, 201, 204];   // look2: the rig\'s backdrop (views past the picture show no band)\n    gl.clearColor(bgc[0] / 255, bgc[1] / 255, bgc[2] / 255, 1);'),
        ('    gl.uniform1f(u.uPitch, (p.pitch || 0) * PITCH.px);\n    gl.uniform3f(u.uPitchC, PITCH.center[0], PITCH.center[1], PITCH.sigma);',
         '    const PT = (this.M && this.M.pitch) || PITCH;   ' + MARK + '\n    gl.uniform1f(u.uPitch, (p.pitch || 0) * PT.px);\n    gl.uniform3f(u.uPitchC, PT.center[0], PT.center[1], PT.sigma);\n'
         '    const BR = (this.M && this.M.breath) || { center: [845, 700], px: 2.4 };\n    gl.uniform2fv(u.uBreathC, BR.center); gl.uniform1f(u.uBreathPx, BR.px);'),
        ('    const sz = M.iris.size * M.iris.scale;\n    for (const k of [\'L\', \'R\']) {\n      const c = src.iris[k];\n      if (!c) continue;\n      ic.drawImage(this.img[`iris_${k}.png`], c[0] + p.gaze[0] - sz / 2 - px0, c[1] + p.gaze[1] - sz / 2 - py0, sz, sz);',
         '    const sz = M.iris.size * M.iris.scale;\n    // ' + MARK + ' rig.json gaze: k scales the body\'s gaze (old iris px) to this rig\'s iris; range clamps it to the opening\n'
         '    const G = M.gaze, gk = (G && G.k) || 1, cl = (v, r) => (r ? Math.min(r[1], Math.max(r[0], v)) : v);\n'
         '    const gzx = cl(p.gaze[0] * gk, G && G.range && G.range.x), gzy = cl(p.gaze[1] * gk, G && G.range && G.range.y);\n'
         '    for (const k of [\'L\', \'R\']) {\n      const c = src.iris[k];\n      if (!c) continue;\n      ic.drawImage(this.img[`iris_${k}.png`], c[0] + gzx - sz / 2 - px0, c[1] + gzy - sz / 2 - py0, sz, sz);'),
        ("    const [px0, py0, px1, py1] = M.plate_box;\n    this.pw = px1 - px0; this.ph = py1 - py0;",
         "    const [px0, py0, px1, py1] = M.plate_box;\n    this.pw = px1 - px0; this.ph = py1 - py0;\n    if (M.views && M.views.bust) { this.view = M.views.bust.slice(); this.viewTarget = this.view.slice(); }   " + MARK),
    ])
    # --- js/main.js: framings from rig.json ---------------------------------------------------------------------
    edit(os.path.join(J, 'main.js'), [
        ("  rig.setView(VIEWS[settings.framing] || VIEWS.bust, true);",
         "  const RV = (rig.M && rig.M.views) || VIEWS;   " + MARK + " framings from rig.json (same keys), the old ones as fallback\n  rig.setView(RV[settings.framing] || RV.bust, true);"),
        ("if (T.rig) T.rig.setView(VIEWS[settings.framing]);",
         "if (T.rig) T.rig.setView(((T.rig.M && T.rig.M.views) || VIEWS)[settings.framing]);   " + MARK),
    ])
    # --- js/body.js: gaze centre from rig.json --------------------------------------------------------------------
    edit(os.path.join(J, 'body.js'), [
        ("    const gaze = [clamp((x - 835) * 0.02, -5.5, 5.5), clamp((y - 370) * 0.0065 + 0.4, -2.5, 3.8)];",
         "    const GC = (this.rig.M && this.rig.M.gaze && this.rig.M.gaze.center) || [835, 370];   " + MARK + "\n"
         "    const gaze = [clamp((x - GC[0]) * 0.02, -5.5, 5.5), clamp((y - GC[1]) * 0.0065 + 0.4, -2.5, 3.8)];"),
    ])
    # --- the body harness with the rig's own framings (a new file; rig.html stays as it is) ------------------------
    h = open(os.path.join(app, 'tests/unit/body/rig.html')).read()
    h = h.replace("<title>Body harness</title>", "<title>Look harness</title>")
    h = h.replace("  rig.setView(VIEWS[q.get('view') || 'bust'], true);",
                  "  if (rig.M.views) { Object.assign(VIEWS, rig.M.views); VIEWS.head = rig.M.views.face; }   " + MARK + "\n"
                  "  if (rig.M.bg) document.documentElement.style.setProperty('--bg', `rgb(${rig.M.bg.join(',')})`);\n"
                  "  rig.setView(VIEWS[q.get('view') || 'bust'], true);")
    open(os.path.join(app, 'tests/unit/body/look.html'), 'w').write(h)

    # --- the diff vs LIVE, for review ---------------------------------------------------------------------------
    out = []
    for rel in ('js/rig.js', 'js/main.js', 'js/body.js'):
        A = open(os.path.join(LIVE, rel)).read().splitlines(1)
        B = open(os.path.join(app, rel)).read().splitlines(1)
        out += difflib.unified_diff(A, B, 'LIVE/' + rel, 'live_copy/' + rel)
    open(os.path.join(os.path.dirname(app), 'app_patch.diff'), 'w').write(''.join(out))
    M = json.load(open(os.path.join(rig_dst, 'rig.json')))
    print('patched', app, 'rig', M['size'], 'diff lines', len(out))


if __name__ == '__main__':
    main()
