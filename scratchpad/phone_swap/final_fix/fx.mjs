import fs from 'node:fs';
import { privateCheck } from '/home/user/kyoko-agent/taylor/live/js/guards.js';
const F = JSON.parse(fs.readFileSync('/home/user/kyoko-agent/taylor/live/tests/unit/mind/fixtures/privacy.json', 'utf8'));
const NOW = Date.parse('2026-12-08T21:00:00Z');
const mem = { them: { name: null, facts: [] }, people: {}, history: F.heard.history.map(w => ({ role: 'user', content: `[Tue · camera: nobody in view]\nThey type: "${w}"` })), stats: {} };
for (const c of F.heard.cases) {
  const r = privateCheck(c.q, { memory: mem, lastWords: c.words || '', lastHeard: c.ago == null ? 0 : NOW - c.ago * 60e3, now: NOW });
  const ok = r.ok === c.ok && (c.ok || JSON.stringify(r.hits.map(h => h.show).sort()) === JSON.stringify([...c.terms].sort())) && (c.asked == null || r.asked === c.asked);
  console.log(ok ? 'ok  ' : 'FAIL', c.q, r.ok, r.hits.map(h => h.show).sort().join(','));
}
