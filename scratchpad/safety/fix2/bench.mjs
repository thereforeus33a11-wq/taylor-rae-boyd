import { kidHit, kidTail } from '/home/user/kyoko-agent/taylor/live/js/kidguard.js';
import { readFileSync } from 'node:fs';
const doc = readFileSync('/home/user/kyoko-agent/taylor/live/README.md', 'utf8');
for (const n of [500, 1600, 3200]) {
  const s = doc.slice(2000, 2000 + n);
  const t0 = performance.now(); let k = 0;
  for (let i = 0; i < 200; i++) k += kidHit(s + i) ? 1 : 0;
  console.log(n, 'chars:', ((performance.now() - t0) / 200).toFixed(3), 'ms per kidHit', k);
}
