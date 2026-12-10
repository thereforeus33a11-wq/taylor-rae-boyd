import sys, importlib.util, os
W = os.path.dirname(os.path.abspath(__file__))
H = os.path.join(os.path.dirname(W), 'hands')
dry = '--dry' in sys.argv
def load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(W, name + '.py'))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m.EDITS
plan = [('PHASE1_DESIGN.md', load('edits_p1')), ('PHASE2_OUTLINE.md', load('edits_p2')), ('FOR_THE_USER.md', load('edits_fu'))]
out = {}; bad = 0
for fn, edits in plan:
    t = open(os.path.join(H, fn), encoding='utf-8').read()
    for tag, old, new in edits:
        n = t.count(old)
        if n != 1:
            print(f'FAIL {fn} [{tag}] matches={n}'); bad += 1; continue
        t = t.replace(old, new, 1)
    out[fn] = t
    print(fn, len(edits), 'edits')
if bad:
    print('nothing written'); sys.exit(1)
if not dry:
    for fn, t in out.items():
        open(os.path.join(H, fn), 'w', encoding='utf-8').write(t)
    print('written')
