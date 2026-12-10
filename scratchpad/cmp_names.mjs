import { readFileSync } from 'node:fs';
const [a, b] = process.argv.slice(2).map((p) => JSON.parse(readFileSync(p, 'utf8')));
const names = (t) => ({
  top: Object.keys(t), channels: t.channels.map((c) => c.id), derived: t.derived.map((d) => d.id), constraints: t.constraints.map((c) => c.id),
  checks: t.checks.map((c) => c.id), levels: t.levels.map((l) => l.channel + ':' + l.bones.join('/')), clothes: Object.keys(t.clothes), meta: Object.keys(t.meta),
  chanKeys: [...new Set(t.channels.flatMap((c) => Object.keys(c)))],
});
const A = names(a), B = names(b);
for (const k of Object.keys(A)) {
  const miss = A[k].filter((x) => !B[k].includes(x)), extra = B[k].filter((x) => !A[k].includes(x));
  console.log(k, A[k].length, B[k].length, 'missing in 2nd:', miss.join(' '), '| extra in 2nd:', extra.join(' '));
}
