import { readFileSync } from 'node:fs';
const T = JSON.parse(readFileSync(process.argv[3], 'utf8'));
const { createGovernor, FLAG } = await import(process.argv[2]);
const g = createGovernor(T, { bodyLife: true, start: 'rest', debug: true });
const f = new Uint8Array(g.N).fill(FLAG.MINOR);
for (let i = 0; i < 10; i++) g.step(Array.from(g.applied), f, 0.1);
const v = Float64Array.from(g.applied); v[g.index('tumesce')] = 1; v[g.index('nipple_L')] = 1;
g.reset(v); g.step(Array.from(g.applied), f, 0.1);
console.log(process.argv[2].split('/').pop(), g.value('tumesce'), g.value('nipple_L'));
