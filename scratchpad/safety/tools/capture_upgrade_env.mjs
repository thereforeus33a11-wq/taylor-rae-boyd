// Captures his first system text on a fresh install with the pre-Safety build (the e2e harness, a fixed clock and zone),
// with the doc's own verbatim parts taken out and the doc's sha8 replaced by <DOC8>. Writes JSON to argv[2].
//   node capture_upgrade.mjs OUT.json
import { writeFileSync, readFileSync } from 'node:fs';
import path from 'node:path';
const LIVE = process.env.CAPTURE_LIVE || '/home/user/kyoko-agent/taylor/live';   // docpatch: the tree to capture from
const H = await import(path.join(LIVE, 'tests/e2e/lib/harness.mjs'));
const { splitDoc } = await import(path.join(LIVE, 'js/self.js'));
const DOC = readFileSync(path.join(LIVE, 'persona/Taylor_ID.txt'), 'utf8');
const CLOCK = new Date('2026-12-08T20:00:00Z'), TZ = 'America/Chicago';

export function nonDoc(system, doc) {
  const { banner, body, mem, closing } = splitDoc(doc);
  const bb = banner + body;
  if (!system.startsWith(bb) || !system.endsWith(closing)) throw new Error('system text does not hold the doc');
  const rest = system.slice(bb.length, system.length - closing.length);
  const i = rest.indexOf(mem);
  if (i < 0) throw new Error('no §20');
  return { runtime: rest.slice(0, i), records: rest.slice(i + mem.length) };
}

const runs = [];
for (let k = 0; k < 2; k++) {
  const srv = await H.startServer('cap_upgrade_' + k);
  const browser = await H.launch();
  const brain = new H.MockBrain([], { fallback: '<think>hm.</think><wait>600</wait>' });
  const T = await H.open(browser, srv, { brain, timezoneId: TZ, clock: { time: CLOCK } });
  await H.wake(T.page);
  const w = await H.until(() => brain.streams[0], { what: 'the wake request' });
  const sha8 = (await srv.api('/api/boot')).data.identity.recorded.sha256.slice(0, 8);
  const nd = nonDoc(w.system, DOC);
  runs.push({ runtime: nd.runtime.split(sha8).join('<DOC8>'), records: nd.records.split(sha8).join('<DOC8>'), user: w.user });
  await browser.close(); await srv.stop();
}
if (runs[0].runtime !== runs[1].runtime || runs[0].records !== runs[1].records) { console.error('NOT DETERMINISTIC'); process.exit(1); }
writeFileSync(process.argv[2], JSON.stringify({ note: 'his first system text on a fresh install, pre-Safety build, doc parts removed', clock: CLOCK.toISOString(), tz: TZ,
  runtime: runs[0].runtime, records: runs[0].records }, null, 1) + '\n');
console.log('ok', runs[0].runtime.length, runs[0].records.length);
