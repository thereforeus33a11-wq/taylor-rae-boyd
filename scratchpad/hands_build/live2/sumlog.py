"""Sum a tests/run.sh log: node --test TAP totals (top-level summaries), unittest totals, and every failure by name."""
import re, sys
txt = open(sys.argv[1], errors='replace').read()
tot = dict(tests=0, pass_=0, fail=0, skipped=0, cancelled=0)
for m in re.finditer(r'^# tests (\d+)\n# suites \d+\n# pass (\d+)\n# fail (\d+)\n# cancelled (\d+)\n# skipped (\d+)', txt, re.M):
    t, p, f, c, s = map(int, m.groups())
    tot['tests'] += t; tot['pass_'] += p; tot['fail'] += f; tot['cancelled'] += c; tot['skipped'] += s
py = dict(ran=0, failed=0, errors=0, skipped=0)
for m in re.finditer(r'^Ran (\d+) tests? in [\d.]+s\n\n(OK|FAILED)(.*)$', txt, re.M):
    py['ran'] += int(m.group(1))
    extra = m.group(3)
    for k, key in (('failures', 'failed'), ('errors', 'errors'), ('skipped', 'skipped')):
        mm = re.search(k + r'=(\d+)', extra)
        if mm: py[key] += int(mm.group(1))
print('node:', tot)
print('python:', py)
print('total tests:', tot['tests'] + py['ran'], 'fail:', tot['fail'] + tot['cancelled'] + py['failed'] + py['errors'])
for m in re.finditer(r'^not ok \d+ - (.*)$', txt, re.M):
    # find the file location after it
    loc = re.search(r"location: '([^']+)'", txt[m.end():m.end() + 2000])
    print('NOT OK:', m.group(1)[:150], '|', loc.group(1).split('/app/')[-1] if loc else '')
for m in re.finditer(r'^(FAIL|ERROR): (\S+) \((\S+)\)', txt, re.M):
    print('PY', m.group(1), m.group(3), m.group(2))
print('sections:', len(re.findall(r'^== ', txt, re.M)), 'all green' if '== all green ==' in txt else '')
