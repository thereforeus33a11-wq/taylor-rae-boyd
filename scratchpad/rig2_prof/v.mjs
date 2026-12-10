import { createGovernor } from '../rig2_build/js/rig2/limits.js';
import { readFileSync } from 'node:fs';
const t = JSON.parse(readFileSync(new URL('../rig2_build/js/rig2/limits.json', import.meta.url)));
const g = createGovernor(t);
const C = g.compiled;
const yl = g.index('eyeYaw_L'), yr = g.index('eyeYaw_R');
for (const c of g.constraints) if ([...c.deps].includes(yl) || [...c.deps].includes(yr) || c.yIdx && ([...c.yIdx].includes(yl)||[...c.yIdx].includes(yr))) console.log(c.id, c.method, c.kind);
console.log('range L', g.range(yl), 'R', g.range(yr));
let a = 5; const r = () => { a = (a * 1103515245 + 12345) % 2147483648; return a / 2147483648; };
const T = Array.from(g.applied), f = new Uint8Array(g.N).fill(1);
for (let k = 0; k < 3; k++) {
  for (let i = 0; i < g.N; i++) T[i] = C.min[i] + (C.max[i] - C.min[i]) * r();
  g.step(T, f, 0.016);
  console.log('target yaw', T[yl].toFixed(2), T[yr].toFixed(2));
  for (const e of g.log.read(400)) if (e.t === g.time && (e.id === 'eyeYaw_L' || e.id === 'eyeYaw_R')) console.log(' ', e.reason, e.constraint, e.from, e.to);
}
