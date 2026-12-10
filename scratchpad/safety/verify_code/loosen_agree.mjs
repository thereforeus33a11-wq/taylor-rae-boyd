// Lift the page's valOf/patchOf/stricter/towardSafe from main.js and compare with serve.py's confirm rule.
import { readFileSync } from 'node:fs';
import * as SF from '/home/user/kyoko-agent/taylor/live/js/safety.js';
import { spawnSync } from 'node:child_process';
const src = readFileSync('/home/user/kyoko-agent/taylor/live/js/main.js', 'utf8');
const grab = (re) => { const m = src.match(re); if (!m) throw new Error('not found ' + re); return m[0]; };
const code = [grab(/const RESTRICT = \{[\s\S]*?\};/), grab(/function valOf\(h, name\) \{[\s\S]*?\n\}/), grab(/function patchOf\(name, value\) \{[\s\S]*?\n\}/),
  grab(/function stricter\(name, a, b\) \{[\s\S]*?\n\}/), grab(/const towardSafe = [^\n]*/),
  "const swVal = (sw, name) => name === 'will' ? (sw && sw.will === 'on' ? 'on' : 'off') : sw && sw[name];"].join('\n');
const { limitOk, BREAKER_DEFAULT } = SF;
const F = new Function('limitOk', 'BREAKER_DEFAULT', code + '\nreturn { valOf, patchOf, stricter, towardSafe };')(limitOk, BREAKER_DEFAULT);
const bases = [];
for (const m of ['on', 'off']) for (const p of ['on', 'off']) for (const b of ['on', 'off']) for (const l of [null, 30, 120, 300])
  bases.push({ quietHours: { on: true, start: '23:00', end: '07:00' }, moneyLock: 'locked', privacy: 'light', notifications: { enabled: false },
    switches: { eyes: 'on', ears: 'on', voice: 'on', mind: 'awake', will: 'off', safety: m }, safety: { privacy: p, honesty: 'on', breaker: b, breakerLimit: l }, pausedAt: null, updatedAt: 1 });
const cases = [];
for (const h of bases) for (const [name, vals] of [['safety', ['on', 'off']], ['safety.privacy', ['on', 'off']], ['safety.breaker', ['on', 'off']], ['safety.breakerLimit', [null, 20, 30, 60, 120, 300, 2000]]]) for (const v of vals) {
  const from = F.valOf(h, name); if (from === v) continue;
  cases.push({ h, name, v, patch: F.patchOf(name, v), page: F.towardSafe(name, v, from) ? 'local-first' : 'confirm' });
}
const py = spawnSync('python3', ['-B', '-c', `
import sys, json, importlib.util
spec = importlib.util.spec_from_file_location('serve', '/home/user/kyoko-agent/taylor/live/serve.py')
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
out = []
for c in json.load(sys.stdin):
    new = m.apply_house_patch(c['h'], c['patch'])
    out.append('confirm' if m.safety_loosens(c['h'], new) else 'free')
print(json.dumps(out))`], { input: JSON.stringify(cases), encoding: 'utf8' });
if (py.status) { console.error(py.stderr); process.exit(1); }
const P = JSON.parse(py.stdout);
let bad = 0, pageStricter = 0;
cases.forEach((c, i) => {
  if (c.page === 'local-first' && P[i] === 'confirm') { bad++; if (bad < 6) console.log('PAGE APPLIES LOCALLY BUT SERVER REFUSES', c.name, c.v, JSON.stringify(c.h.safety), c.h.switches.safety); }
  if (c.page === 'confirm' && P[i] === 'free') pageStricter++;
});
console.log('cases', cases.length, 'page-local/server-refuses', bad, 'page-confirms/server-free', pageStricter);
