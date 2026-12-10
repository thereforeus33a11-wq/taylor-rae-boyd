import fs from 'node:fs';
import { rng } from '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/aging_build/tests/unit/aging/lib/rng.mjs';
import { genSeq, runSeq } from '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/aging_build/tests/unit/aging/lib/sim.mjs';
const curves = JSON.parse(fs.readFileSync('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/aging_build/js/aging/curves.json', 'utf8'));
const r = rng(Number(process.argv[2] || 1));
const n = Number(process.argv[3] || 300);
let bad = 0; const whys = {}; let held = 0;
for (let i = 0; i < n; i++) {
  const seq = genSeq(r);
  const res = runSeq(seq, { curves, curvesSha: 'x' });
  for (const t of res.trace) if (t[4].includes('date_held')) held++;
  if (res.violations.length) { bad++; for (const v of res.violations) whys[v.why] = (whys[v.why] || 0) + 1; if (bad < 3) console.log(i, JSON.stringify(res.violations.slice(0, 2))); }
}
console.log('bad', bad, whys, 'held', held);
