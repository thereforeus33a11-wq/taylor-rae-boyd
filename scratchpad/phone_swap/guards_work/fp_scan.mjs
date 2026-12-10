import fs from 'node:fs';
import { pastClaims } from '/home/user/kyoko-agent/taylor/live/js/guards.js';
const L = '/home/user/kyoko-agent/taylor/live/';
const texts = [];
const tr = JSON.parse(fs.readFileSync(L + 'tests/unit/mind/fixtures/traces.json', 'utf8'));
const walk = (o, where) => { if (typeof o === 'string') texts.push([where, o]); else if (o && typeof o === 'object') for (const [k, v] of Object.entries(o)) walk(v, where + '.' + k); };
walk(tr, 'traces');
const doc = fs.readFileSync(L + 'persona/Taylor_ID.txt', 'utf8');
for (const line of doc.split('\n')) if (/^(Speech|Thinking|Say|Think)\b|^".*"$|^`/.test(line.trim())) texts.push(['doc', line]);
// every string literal in self.js that looks like prefill/thought
const self = fs.readFileSync(L + 'js/self.js', 'utf8');
for (const m of self.matchAll(/'([^'\n]{12,})'/g)) texts.push(['self.js', m[1]]);
for (const f of fs.readdirSync(L + 'tests/unit/mind').filter(f => f.endsWith('.mjs'))) {
  const s = fs.readFileSync(L + 'tests/unit/mind/' + f, 'utf8');
  for (const m of s.matchAll(/<think>([^<]{8,})<\/think>|<say>([^<]{8,})<\/say>/g)) texts.push([f, m[1] || m[2]]);
}
for (const f of fs.readdirSync(L + 'tests/e2e').filter(f => f.endsWith('.mjs'))) {
  const s = fs.readFileSync(L + 'tests/e2e/' + f, 'utf8');
  for (const m of s.matchAll(/<think>([^<]{8,})<\/think>|<say>([^<]{8,})<\/say>/g)) texts.push(['e2e/' + f, m[1] || m[2]]);
}
let n = 0;
for (const [w, t] of texts) {
  const c = pastClaims(t, { now: Date.parse('2026-12-08T15:00:00Z'), since: Date.parse('2026-12-08T15:00:00Z') });
  if (c.length) { n++; console.log(w, '|', JSON.stringify(t.slice(0, 200)), '=>', c.map(x => `${x.kind}/${x.mark}/${x.backed}`).join(', ')); }
}
console.log('scanned', texts.length, 'flagged', n);
