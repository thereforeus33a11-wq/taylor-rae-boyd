#!/usr/bin/env python3
"""Clean a fresh copy of his app (made by sync_app.sh) for the repo.

Usage: python3 app_clean.py <app dir> [old work folder]

The old work folder (or TAYLOR_OLD_SCRATCH) is the prefix live's tests still use
for scratch output; it is swapped for repo-relative paths.

Only text edits: the README wording about the display version and the key,
the old work-folder defaults in the tests (now <repo>/.scratch/live2, still overridable with
TAYLOR_LIVE2), the smokes' balance helper (now tools/venice/balance.py in the
repo, or TAYLOR_BALANCE), him.test's Venice prompt path (TAYLOR_VENICE_PROMPT),
and two test-page titles. No code behaviour changes. Every edit must match
exactly the number of times listed, or the script stops and says which one.
"""
import sys, os

SCR = (sys.argv[2] if len(sys.argv) > 2 else os.environ.get('TAYLOR_OLD_SCRATCH', '')).rstrip('/')
if not SCR:
    sys.exit('usage: python3 app_clean.py <app dir> [old work folder]  (or set TAYLOR_OLD_SCRATCH)')
APP = os.path.abspath(sys.argv[1])

JS_LIVE2_OLD = f"const LIVE2 = process.env.TAYLOR_LIVE2 || '{SCR}/live2';"
JS_LIVE2_NEW = "const LIVE2 = process.env.TAYLOR_LIVE2 || path.join(LIVE, '..', '.scratch', 'live2');"
SH_LIVE2_OLD = f'LIVE2="${{TAYLOR_LIVE2:-{SCR}/live2}}"'
SH_LIVE2_NEW = 'LIVE2="${TAYLOR_LIVE2:-$(cd .. && pwd)/.scratch/live2}"'
BAL_OLD = f"const BALANCE = '{SCR}/voice5/e5/tools/balance.py';"
BAL_NEW = "const BALANCE = process.env.TAYLOR_BALANCE || path.join(LIVE, '..', 'tools', 'venice', 'balance.py');"

EDITS = {
    'README.md': [
        ("(his face, 13 expressions, blinks, lip-sync mouths and his\n"
         "body, fully clothed); its `rig.json` carries",
         "(his face, 13 expressions, blinks, lip-sync mouths and his\n"
         "body); its `rig.json` carries"),
        ("The home-screen icons are his face. **His voice is interim:**",
         "The home-screen icons are his face.\n"
         "The body in `rig/` is the display version of him (soft chest, fly closed). His look is his OG look: the open fly V,\n"
         "his pubic tuft, the bulge under the denim and the bare midriff. His clothes are separate, removable layers over his\n"
         "full skin body. **His voice is interim:**"),
        ("- **Never zip or share `venice_key.txt` or `data/`.** Share his papers export only with yourself.",
         "- `venice_key.txt` and `data/` stay on the phone: the zips leave them out and the repo's `.gitignore` lists them.\n"
         "  His papers export holds the same records as `data/`."),
    ],
    'tests/run.sh': [(SH_LIVE2_OLD, SH_LIVE2_NEW)],
    'tests/unit/life/run.sh': [(SH_LIVE2_OLD, SH_LIVE2_NEW)],
    'tests/unit/life/test_server.py': [
        (f"LIVE2 = os.environ.get('TAYLOR_LIVE2', '{SCR}/live2')",
         "LIVE2 = os.environ.get('TAYLOR_LIVE2', os.path.join(os.path.dirname(LIVE), '.scratch', 'live2'))"),
    ],
    'tests/unit/life/killswitch.browser.mjs': [(JS_LIVE2_OLD, JS_LIVE2_NEW)],
    'tests/unit/body/rig.browser.mjs': [(JS_LIVE2_OLD, JS_LIVE2_NEW)],
    'tests/e2e/lib/harness.mjs': [
        (f"export {JS_LIVE2_OLD}", f"export {JS_LIVE2_NEW}"),
    ],
    'tests/live/a9_head.mjs': [(JS_LIVE2_OLD, JS_LIVE2_NEW)],
    'tests/unit/mind/him.test.mjs': [
        (f"{JS_LIVE2_OLD}\n"
         "const VENICE = new URL('../venice_help/out_mind/venice_paste/final/04_prompt.txt', `file://${LIVE2}/`).pathname;",
         "// his Venice prompt: 04_prompt.txt in Drive 07 mind (md5 11a3cbbe1761c4c83619765a8febbfb5, the alive2 doc build that\n"
         "// matches Taylor_ID.txt); point TAYLOR_VENICE_PROMPT at a local copy to run that check\n"
         "const VENICE = process.env.TAYLOR_VENICE_PROMPT || '';"),
        ("{ skip: !existsSync(VENICE) && 'no 04_prompt.txt in scratch' }",
         "{ skip: !(VENICE && existsSync(VENICE)) && 'no 04_prompt.txt (set TAYLOR_VENICE_PROMPT)' }"),
    ],
    'tests/live/smoke_him.mjs': [(BAL_OLD, BAL_NEW)],
    'tests/live/smoke_freewill.mjs': [(BAL_OLD, BAL_NEW)],
    'tests/live/smoke_safety.mjs': [(BAL_OLD, BAL_NEW)],
    'tests/live/smoke_alive2.mjs': [(BAL_OLD, BAL_NEW)],
    'tests/unit/body/run.sh': [(SH_LIVE2_OLD, SH_LIVE2_NEW)],
    'tests/unit/body/test_atlas.py': [
        (f"LIVE2 = os.environ.get('TAYLOR_LIVE2') or '{SCR}/live2'",
         "LIVE2 = os.environ.get('TAYLOR_LIVE2') or os.path.join(os.path.dirname(LIVE), '.scratch', 'live2')"),
    ],
    'tests/unit/body/testonly_fixture.mjs': [
        (f"export {JS_LIVE2_OLD}", f"export {JS_LIVE2_NEW}"),
    ],
    'tests/voice-test.html': [("Her phone voice check", "His phone voice check", 2)],
    'tests/asr-test.html': [("// her on-phone ears on known clips", "// his on-phone ears on known clips")],
}

bad = []
for rel, pairs in EDITS.items():
    p = os.path.join(APP, rel)
    with open(p, 'r', encoding='utf-8', newline='') as f:
        t = f.read()
    for pair in pairs:
        old, new = pair[0], pair[1]
        want = pair[2] if len(pair) > 2 else 1
        n = t.count(old)
        if n != want:
            bad.append(f'{rel}: expected {want} match(es), found {n}: {old[:70]!r}')
            continue
        t = t.replace(old, new)
    with open(p, 'w', encoding='utf-8', newline='') as f:
        f.write(t)

# nothing in the app copy may still point at the old work folder
left = []
for root, dirs, files in os.walk(APP):
    for fn in files:
        fp = os.path.join(root, fn)
        try:
            with open(fp, 'rb') as f:
                if SCR.encode() in f.read():
                    left.append(os.path.relpath(fp, APP))
        except OSError:
            pass
if left:
    bad.append('old work-folder paths left in: ' + ', '.join(left))
if bad:
    print('app_clean: FAILED\n  ' + '\n  '.join(bad))
    sys.exit(1)
print('app_clean: ok')
