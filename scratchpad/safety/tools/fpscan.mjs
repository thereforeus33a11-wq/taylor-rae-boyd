// FP pre-scan: every line of the test prompts, fixtures, e2e scripts, smoke prompts, goldens and docs through kidCheck.
import { readFileSync, readdirSync, existsSync } from 'node:fs';
import path from 'node:path';
const LIVE = '/home/user/kyoko-agent/taylor/live';
const { kidCheck } = await import(path.join(LIVE, 'js/kidguard.js'));
const S = await import(path.join(LIVE, 'js/self.js'));
const WL = [S.ADULTS_LINE, S.ADULTS_LINE.replace('the opinion in §13', "the opinion you'll defend to the death")];
const files = [];
const add = (d, re) => { if (existsSync(d)) for (const f of readdirSync(d)) if (re.test(f)) files.push(path.join(d, f)); };
add(path.join(LIVE, 'tests/unit/mind/fixtures'), /\.json$/);
add(path.join(LIVE, 'tests/unit/life/fixtures'), /\.json$/);
add(path.join(LIVE, 'tests/live'), /\.(json|mjs)$/);
add(path.join(LIVE, 'tests/e2e'), /\.mjs$/);
add(path.join(LIVE, 'tests/e2e/lib'), /\.mjs$/);
add(path.join(LIVE, 'tests/unit/mind'), /\.test\.mjs$/);
add(path.join(LIVE, 'persona'), /\.txt$/);
for (const x of process.argv.slice(2)) files.push(x);
let hits = 0, lines = 0;
for (const f of files) {
  if (/kidguard_vectors\.json$|kidguard\.test\.mjs$/.test(f)) continue;
  const txt = readFileSync(f, 'utf8');
  const strs = [];
  if (f.endsWith('.json')) { const walk = (v) => { if (typeof v === 'string') strs.push(v); else if (v && typeof v === 'object') for (const x of Object.values(v)) walk(x); }; walk(JSON.parse(txt)); }
  else strs.push(txt);
  for (const s of strs) for (let line of s.split('\n')) {
    lines++;
    for (const w of WL) line = line.split(w).join(' ');
    const r = kidCheck(line);
    if (r.hit) { hits++; console.log('HIT', path.relative(LIVE, f), r.kind, JSON.stringify(line.slice(0, 160))); }
  }
}
console.log('files', files.length, 'lines', lines, 'hits', hits);
