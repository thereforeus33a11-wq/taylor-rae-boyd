// alive3 copy of safety/tools/capture_upgrade.mjs, pointed at alive3/live: his first system text on a fresh install
// (the e2e harness, a fixed clock and zone), the doc's verbatim parts out, the doc's sha8 as <DOC8>; RECORDS (after
// §21, alive3 V12) taken out on its own. Writes the runtime/records into argv[2] (keeps its note, appends one line).
import { writeFileSync, readFileSync } from 'node:fs';
import path from 'node:path';
const LIVE = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/alive3/live';
const H = await import(path.join(LIVE, 'tests/e2e/lib/harness.mjs'));
const { splitDoc } = await import(path.join(LIVE, 'js/self.js'));
const DOC = readFileSync(path.join(LIVE, 'persona/Taylor_ID.txt'), 'utf8');
const CLOCK = new Date('2026-12-08T20:00:00Z'), TZ = 'America/Chicago';
function nonDoc(system, doc) {
  const { banner, body, mem, closing } = splitDoc(doc);
  const recM = system.match(/-{69}\nYOUR OWN RECORDS[\s\S]*?(?==+\nEND OF DOCUMENT)/);
  const sys = recM ? system.replace(recM[0], '') : system;
  const bb = banner + body;
  if (!sys.startsWith(bb) || !sys.endsWith(closing)) throw new Error('system text does not hold the doc');
  const rest = sys.slice(bb.length, sys.length - closing.length);
  const i = rest.indexOf(mem);
  if (i < 0 || i + mem.length !== rest.length) throw new Error('§20 not where it belongs');
  return { runtime: rest.slice(0, i), records: recM ? recM[0] : '' };
}
const runs = [];
for (let k = 0; k < 2; k++) {
  const srv = await H.startServer('cap_upgrade3_' + k);
  const browser = await H.launch();
  const brain = new H.MockBrain([], { fallback: '<think>hm.</think><wait>600</wait>' });
  const T = await H.open(browser, srv, { brain, timezoneId: TZ, clock: { time: CLOCK } });
  await H.wake(T.page);
  const w = await H.until(() => brain.streams[0], { what: 'the wake request' });
  const sha8 = (await srv.api('/api/boot')).data.identity.recorded.sha256.slice(0, 8);
  const nd = nonDoc(w.system, DOC);
  runs.push({ runtime: nd.runtime.split(sha8).join('<DOC8>').replace(/on record since [A-Z][a-z]{2} \d{1,2}\)/, 'on record since <DAY>)'), records: nd.records.split(sha8).join('<DOC8>') });
  await browser.close(); await srv.stop();
}
if (runs[0].runtime !== runs[1].runtime || runs[0].records !== runs[1].records) { console.error('NOT DETERMINISTIC'); process.exit(1); }
const out = process.argv[2];
const old = JSON.parse(readFileSync(out, 'utf8'));
old.note += ' alive3 Part V (his voice): re-captured from the Part V tree; the differences are the Part V lines only (the say and feel tag lines, the shape example without a face, the FIT CHECK, FEELING and NOTIFY manifest lines, and RECORDS moved after §21 and left out when empty).';
old.runtime = runs[0].runtime; old.records = runs[0].records;
writeFileSync(out, JSON.stringify(old, null, 1) + '\n');
console.log('ok', runs[0].runtime.length, runs[0].records.length);
