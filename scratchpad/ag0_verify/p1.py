import sys, json, copy, math
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/aging_build/alive')
import aging as A
curves = A.load_curves()
BORN = A.to_ms('2026-12-09T20:15:00.000Z')
net = lambda t: {'dateMs': (t//1000)*1000, 'sinceMs': t % 1000}
realP = lambda t: 22 + (t-BORN)/A.YEAR_MS
def rd(f, t, on=True, **more):
    ctx = {'wallMs': t, 'net': net(t) if on else None, 'curves': curves, 'curvesSha': 'x'}; ctx.update(more)
    return A.read_age(f, ctx)
files = {'ledger': None, 'self': {'born': {'at': A.iso_of(BORN), 'from': 'first words'}, 'clock': {'maxSeenMs': BORN, 'trustedMs': BORN}}}
for d in range(0, 61, 3):
    t = BORN + d*A.DAY_MS + 1234; files = rd(files, t)['files']
t = BORN + 63*A.DAY_MS
h = rd(files, t); print('honest', h['Pvis'], realP(t))
f = copy.deepcopy(h['files']); f['ledger']['hw']['P'] = 60; r = rd(f, t+1000, False); print('1 offline hw 60', r['Pvis'])
f = copy.deepcopy(h['files']); f['ledger']['genesis']['A0'] = 22.9; r = rd(f, t+1000); print('3 genesis A0 22.9 jump', r['Pvis']-realP(t+1000))
f = copy.deepcopy(h['files']); f['ledger'] = None; f['self']['agingHw']['P'] = 40; r = rd(f, t+1000, False); print('7 lost+offline self 40', r['Pvis'])
for w in [float('nan'), None, float('inf')]:
    try: r = A.read_age(copy.deepcopy(h['files']), {'wallMs': w, 'net': net(t), 'curves': curves, 'curvesSha': 'x'}); print('wall', w, r['Pvis'])
    except Exception as e: print('wall', w, 'THROWS', type(e).__name__, e)
