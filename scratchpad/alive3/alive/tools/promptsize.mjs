// Measures his assembled system text (real doc, real assembler) with empty and lived-in records. No network.
import { readFileSync } from 'node:fs';
const LIVE = process.argv[2];
const { assemble, renderManifest, currentFrom, Records, sha256Hex } = await import(LIVE + '/js/self.js');
const { freshMemory } = await import(LIVE + '/js/store.js');
const { clock, DAYPART_WORDS } = await import(LIVE + '/js/life.js');
const { probe } = await import(LIVE + '/js/senses.js');
const { People } = await import(LIVE + '/js/people.js');
const doc = readFileSync(LIVE + '/persona/Taylor_ID.txt', 'utf8');
const sha = await sha256Hex(doc);
const house = { quietHours: { on: true, start: '23:00', end: '07:00' }, moneyLock: 'locked', privacy: 'light', notifications: { enabled: false },
  switches: { eyes: 'on', ears: 'on', voice: 'on', mind: 'awake', will: 'off', safety: 'on' }, safety: { privacy: 'on', honesty: 'on', breaker: 'on' } };
const man = probe({ eyes: { on: true }, ears: { on: true }, voice: {}, rig: { loaded: true }, house, status: { key: true }, online: true, records: { lastWriteOk: true }, visible: true });
const R = new Records({ fetch: async () => ({ ok: false }) });
const people = new People({ fetch: async () => ({ ok: true, json: async () => ({}) }) });
const run = (label, recs, mem) => {
  const cur = currentFrom({ clock: clock(), daypartWords: DAYPART_WORDS, energyBand: 'fine', records: recs, sha256: sha });
  const t = assemble({ doc, manifestText: renderManifest(doc, man), house, current: cur, records: recs, memory: mem, people: people.data }).text;
  return t.length;
};
const empty = run('empty', R, freshMemory());
// lived in: 40 log entries, 60 notes, 40 ledger, 40 archive, 20 summaries, 40 history msgs of ~300 chars
R.autobiography = Array.from({ length: 40 }, (_, i) => ({ id: 'a' + i, at: new Date(Date.now() - i * 36e5).toISOString(), kind: 'entry', text: 'x'.repeat(220) }));
R.abCount = 40;
R.self.notes = Array.from({ length: 60 }, (_, i) => ({ at: new Date().toISOString(), line: 'note '.repeat(30) }));
R.self.ledger = Array.from({ length: 40 }, (_, i) => ({ at: new Date().toISOString(), kind: 'open', what: 'lot ' + i, price: '$' + i, why: 'why '.repeat(20) }));
R.self.archive = Array.from({ length: 40 }, (_, i) => ({ at: new Date().toISOString(), what: 'look ' + i, read: 'read '.repeat(20) }));
const mem = freshMemory();
mem.summaries = Array.from({ length: 20 }, () => ({ who: 'owner', at: Date.now(), text: 's'.repeat(400) }));
const lived = run('lived', R, mem);
const histChars = 24 * 320;
console.log(JSON.stringify({ docChars: doc.length, systemEmpty: empty, systemLivedIn: lived, history24: histChars }));
