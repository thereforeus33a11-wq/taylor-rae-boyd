import { readFileSync, writeFileSync } from 'node:fs';
const [a, b] = await Promise.all([import(process.argv[2]), import(process.argv[3])]);
const xs = JSON.parse(readFileSync(process.argv[4], 'utf8'));
let diff = 0, hits = 0, kinds = {};
const res = [];
for (const x of xs) { const p = a.kidCheck(x), q = b.kidCheck(x); if (p.hit !== q.hit || p.kind !== q.kind) diff++; if (q.hit) hits++; kinds[q.kind] = (kinds[q.kind] || 0) + 1; res.push(q.hit ? q.kind : '-'); }
writeFileSync(process.argv[5], JSON.stringify(res));
console.log('js samples', xs.length, 'old/new disagreements', diff, 'hits', hits, JSON.stringify(kinds));
