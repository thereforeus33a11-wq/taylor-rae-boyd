// one-off capture of the RIGHT NOW golden from the stage copy (identical to HB/base/app): not shipped
process.env.TZ = 'UTC';
import { writeFileSync, readFileSync } from 'node:fs';
const root = process.argv[2];
const R = await import(root + '/tests/unit/hands/lib/rightnow.mjs');
const self = await import(root + '/js/self.js');
const A = await import(root + '/js/appearance.js');
const T = R.texts(self, A);
const g = JSON.parse(readFileSync(root + '/tests/unit/hands/fixtures/rightnow_golden.json', 'utf8'));
g.docSha = R.sha(R.DOC);
g.capturedAt = '2026-12-09';
g.runtime = Object.fromEntries(Object.entries(T).map(([k, v]) => [k, R.sha(v)]));
writeFileSync(root + '/tests/unit/hands/fixtures/rightnow_golden.json', JSON.stringify(g, null, 1) + '\n');
writeFileSync(process.argv[3], JSON.stringify(T, null, 1));
console.log(g.runtime, new Set(Object.values(g.runtime)).size, 'distinct');
