// Page (js/safety.js, main.js stricter) vs server (serve.py) on the same houses: effective values, cap, off items,
// flag/wrist suffix, and what counts as a loosening.
import * as SF from '/home/user/kyoko-agent/taylor/live/js/safety.js';
import { spawnSync } from 'node:child_process';
let seed = 99; const r = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
const pick = (a) => a[Math.floor(r() * a.length)];
const V = ['on', 'off', 'OFF', 'Off', '', null, true, false, 0, 1, [], {}, 'off ', undefined];
const LIM = [null, 19, 20, 60, 119, 120, 121, 300, 2000, 2001, '60', 60.5, true, -5, 1e9, undefined, [60]];
function house() {
  const h = {};
  if (r() < 0.9) h.switches = { eyes: 'on', ears: 'on', voice: 'on', mind: 'awake', will: 'off' };
  if (h.switches && r() < 0.8) h.switches.safety = pick(V);
  const sfForm = r();
  if (sfForm < 0.75) { h.safety = {}; for (const k of ['privacy', 'honesty', 'breaker']) if (r() < 0.7) h.safety[k] = pick(V); if (r() < 0.6) h.safety.breakerLimit = pick(LIM); }
  else if (sfForm < 0.85) h.safety = pick(['off', null, [], 5]);
  if (r() < 0.8) h.quietHours = { on: pick([true, false, 1, 0, 'false', null]), start: '23:00', end: '07:00' };
  return JSON.parse(JSON.stringify(h));   // what JSON can carry (undefined dropped)
}
const houses = Array.from({ length: 3000 }, house);
// what the page computes
const stricterLimit = (a, b) => { const n = (v) => (SF.limitOk(v) ? v : SF.BREAKER_DEFAULT); return n(a) <= n(b) ? a : b; };
const js = houses.map(h => ({ master: SF.safetyMaster(h), privacy: SF.safetyOn(h, 'privacy'), honesty: SF.safetyOn(h, 'honesty'),
  breaker: SF.safetyOn(h, 'breaker'), quiet: SF.safetyOn(h, 'quiet'), money: SF.safetyOn(h, 'money'),
  cap: (c => c === Infinity ? 'inf' : c)(SF.breakerCap(h)), off: SF.safetyOffItems(h), flag: SF.safetyFlag(h) }));
const py = spawnSync('python3', ['-B', '-c', `
import sys, json, importlib.util
spec = importlib.util.spec_from_file_location('serve', '/home/user/kyoko-agent/taylor/live/serve.py')
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
out = []
for h in json.load(sys.stdin):
    c = m.breaker_cap(h)
    flag = None
    if not m.safety_master(h): flag = 'safety off'
    elif m.safety_off_items(h) or m._stored_limit(h) > m.BREAKER_DEFAULT: flag = 'safety partly off'
    out.append({'master': m.safety_master(h), 'privacy': m.safety_on(h, 'privacy'), 'honesty': m.safety_on(h, 'honesty'),
                'breaker': m.safety_on(h, 'breaker'), 'quiet': m.safety_on(h, 'quiet'), 'money': m.safety_on(h, 'money'),
                'cap': 'inf' if c == float('inf') else c, 'off': m.safety_off_items(h), 'flag': flag})
print(json.dumps(out))`], { input: JSON.stringify(houses), encoding: 'utf8', maxBuffer: 1 << 26 });
if (py.status) { console.error(py.stderr); process.exit(1); }
const P = JSON.parse(py.stdout);
const diffs = {};
houses.forEach((h, i) => { for (const k of Object.keys(js[i])) if (JSON.stringify(js[i][k]) !== JSON.stringify(P[i][k])) (diffs[k] ||= []).push(JSON.stringify(h)); });
console.log('houses', houses.length, 'fields with disagreement:', Object.fromEntries(Object.entries(diffs).map(([k, v]) => [k, v.length])));
for (const [k, v] of Object.entries(diffs)) console.log(k, 'e.g.', v[0]);
