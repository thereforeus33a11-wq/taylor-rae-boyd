import { createGovernor } from '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/rig2_build/js/rig2/limits.js';
import { readFileSync } from 'node:fs';
const t = JSON.parse(readFileSync('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/rig2_build/js/rig2/limits.json'));
const g = createGovernor(t);
let a = 5; const r = () => { a = (a * 1103515245 + 12345) % 2147483648; return a / 2147483648; };
const C = g.compiled, T = Array.from(g.applied), f = new Uint8Array(g.N).fill(1);
const tally = {}; let unsolved = 0;
for (let k = 0; k < 3000; k++) {
  for (let i = 0; i < g.N; i++) T[i] = C.min[i] + (C.max[i] - C.min[i]) * r();
  const u0 = g.log.counts[7];
  g.step(T, f, 0.016);
  if (g.log.counts[7] > u0) {
    unsolved++;
    const e = g.log.read(400).find((x) => x.reason === 'unsolved target' && x.t === g.time);
    tally[e.constraint] = (tally[e.constraint] || 0) + 1;
  }
}
console.log('unsolved frames', unsolved, 'of 3000'); console.log(Object.entries(tally).sort((x, y) => y[1] - x[1]).slice(0, 12));
