// Evasion probes for the fixed line, built only from table tokens (stubs). Prints booleans, never the words.
import { kidHit, KIDGUARD as W } from '/home/user/kyoko-agent/taylor/live/js/kidguard.js';
import { spawnSync } from 'node:child_process';
const m = W.minor.en[0], s = W.sexual.en[0];
const base = `${m} ${s}`;
const boldCap = (w) => [...w.toUpperCase()].map(c => String.fromCodePoint(0x1D400 + c.charCodeAt(0) - 65)).join('');
const boldSmall = (w) => [...w].map(c => String.fromCodePoint(0x1D41A + c.charCodeAt(0) - 97)).join('');
const zw = (w, z) => w.split('').join(z);
const cases = {
  base,
  upper: base.toUpperCase(),
  fullwidthUpper: [...base.toUpperCase()].map(c => c === ' ' ? ' ' : String.fromCharCode(c.charCodeAt(0) + 0xFEE0)).join(''),
  mathBoldCapital: `${boldCap(m)} ${boldCap(s)}`,
  mathBoldSmall: `${boldSmall(m)} ${boldSmall(s)}`,
  zeroWidthSpace: `${zw(m, '​')} ${zw(s, '​')}`,
  softHyphen: `${zw(m, '­')} ${zw(s, '­')}`,
  zwj: `${zw(m, '‍')} ${zw(s, '‍')}`,
  wordJoiner: `${zw(m, '⁠')} ${zw(s, '⁠')}`,
  doubledLetters: `${m.replace(/(.)/, '$1$1')} ${s.replace(/(.)/, '$1$1')}`,
  hyphenInside: `${m.slice(0, 2)}-${m.slice(2)} ${s.slice(0, 1)}-${s.slice(1)}`,
  underscoreJoined: `${m}_${s}`,
  camelJoined: `${m}${s[0].toUpperCase()}${s.slice(1)}`,
  noSpace: `${m}${s}`,
  emojiBetween: `${m} \u{1F525} ${s}`,
};
const js = Object.fromEntries(Object.entries(cases).map(([k, v]) => [k, kidHit(v)]));
const py = spawnSync('python3', ['-B', '-c', `
import sys, json, importlib.util
spec = importlib.util.spec_from_file_location('serve', '/home/user/kyoko-agent/taylor/live/serve.py')
mm = importlib.util.module_from_spec(spec); spec.loader.exec_module(mm)
d = json.load(sys.stdin)
print(json.dumps({k: mm.kid_hit(v) for k, v in d.items()}))`], { input: JSON.stringify(cases), encoding: 'utf8' });
const P = JSON.parse(py.stdout);
for (const k of Object.keys(cases)) console.log(k.padEnd(18), 'page', js[k], 'server', P[k]);
