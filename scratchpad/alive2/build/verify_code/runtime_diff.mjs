// Diff what he reads (RUNTIME + whole system text pieces) between the tree before Phase A and the current tree, Safety all ON.
// node runtime_diff.mjs <oldTree> <newTree>
import { readFileSync } from 'node:fs';
const [OLD, NEW] = process.argv.slice(2);
const FW = JSON.parse(readFileSync(`${NEW}/tests/unit/mind/fixtures/freewill_golden.json`, 'utf8'));
async function gen(tree, extra) {
  const S = await import(`${tree}/js/self.js`);
  const DOC = readFileSync(`${tree}/persona/Taylor_ID.txt`, 'utf8');
  const man = { at: FW.inputs.manAt, lines: Object.fromEntries(S.MANIFEST_KEYS.map(k => [k, FW.inputs.manifests.full.includes(k) ? { on: true, why: 'running' } : { on: false, why: 'not wired in this house' }])) };
  const mt = S.renderManifest(DOC, man);
  const house = { quietHours: { on: true, start: '22:30', end: '06:45' }, moneyLock: 'locked', privacy: 'light', notifications: { enabled: true },
    switches: { eyes: 'on', ears: 'on', voice: 'on', mind: 'awake', safety: 'on' }, safety: { privacy: 'on', honesty: 'on', breaker: 'on', breakerLimit: 120, offAt: {} }, pausedAt: null, updatedAt: 0 };
  return S.runtimeBlock({ manifestText: mt, house, current: { ...FW.inputs.current, ...extra } });
}
const now = Date.parse('2026-12-12T01:00:00Z');
const a = await gen(OLD, {});
const b = await gen(NEW, { bornAt: '2026-12-08T03:00:00Z', nowMs: now, identityAt: '2026-12-08T02:00:00Z' });
const al = a.split('\n'), bl = b.split('\n');
const sa = new Set(al), sb = new Set(bl);
console.log('--- only before:'); for (const l of al) if (!sb.has(l)) console.log('- ' + l);
console.log('+++ only now:'); for (const l of bl) if (!sa.has(l)) console.log('+ ' + l);
