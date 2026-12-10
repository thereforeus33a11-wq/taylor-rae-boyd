import { createGovernor } from '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/rig2_build/js/rig2/limits.js';
import { readFileSync } from 'node:fs';
const t = JSON.parse(readFileSync('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/rig2_build/js/rig2/limits.json'));
const g = createGovernor(t);
let a = 5; const r = () => { a = (a * 1103515245 + 12345) % 2147483648; return a / 2147483648; };
const C = g.compiled, T = Array.from(g.applied), f = new Uint8Array(g.N).fill(1);
const times = []; const why = [];
for (let k = 0; k < 5000; k++) {
  for (let i = 0; i < g.N; i++) T[i] = C.min[i] + (C.max[i] - C.min[i]) * r();
  const c0 = Array.from(g.log.counts);
  const t0 = process.hrtime.bigint(); g.step(T, f, 0.016); const us = Number(process.hrtime.bigint() - t0) / 1000;
  if (k > 200) { times.push(us); why.push([us, g.log.counts.map((x, i) => x - c0[i]).join(' ')]); }
}
why.sort((x, y) => y[0] - x[0]);
console.log(g.log.reasons.join(' | '));
for (const w of why.slice(0, 8)) console.log(w[0].toFixed(0), w[1]);
times.sort((x, y) => x - y); console.log('median', times[times.length >> 1], 'p99', times[Math.floor(times.length * 0.99)]);
