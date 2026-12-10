// Repro: the ledger price check accepts prices no search/page gave (substring of a year; the query text itself).
const LIVE = '/home/user/kyoko-agent/taylor/live';
const S = await import(LIVE + '/js/self.js');
const { IDENTITY } = await import(LIVE + '/js/config.js');
const { Life } = await import(LIVE + '/js/life.js');
const { Mind } = await import(LIVE + '/js/mind.js');
const { Store } = await import(LIVE + '/js/store.js');
const { readFileSync } = await import('node:fs');
const DOC = readFileSync(LIVE + '/persona/Taylor_ID.txt', 'utf8');
function mindOn() {
  const f = async () => new Response('{}', { status: 200, headers: { 'content-type': 'application/json' } });
  const store = new Store({ fetch: f });
  const R = new S.Records({ fetch: f, checklist: S.parseChecklist(DOC) });
  const h = { quietHours: { on: false, start: '23:00', end: '07:00' }, moneyLock: 'locked', privacy: 'light', notifications: { enabled: false }, switches: { eyes: 'on', ears: 'on', voice: 'on', mind: 'awake' } };
  const life = new Life(null, { house: () => h });
  const body = {}; for (const m of ['feel', 'look', 'setThinking', 'setListening', 'setAsleep', 'setTired', 'phrase', 'setWall', 'beat', 'setState']) body[m] = () => {};
  body.features = () => []; body.mirror = () => null;
  const ui = {}; for (const m of ['caption', 'heard', 'toast', 'error', 'thought', 'action', 'speech', 'alert', 'refresh']) ui[m] = () => {};
  const voice = { speedMul: 1, speaking: false, say() { return Promise.resolve(); }, stop() { return { heard: '', rest: '' }; } };
  const on = ['BROWSING', 'FILES/MEDIA', 'AUDIBLE SPEECH'];
  const manifest = { at: Date.now(), lines: Object.fromEntries(S.MANIFEST_KEYS.map(k => [k, { on: on.includes(k), why: 'x' }])) };
  const mind = new Mind({ store, records: R, life, voice, body, ui, doc: { text: DOC, sha256: IDENTITY.expectedSha256 }, house: () => h, manifest: () => manifest, fetch: f, rand: () => 0.5 });
  return { mind, R };
}
const now = Date.now();
let t = mindOn();
// 1) a find whose only number near "$26" is the year 2026
t.mind._found('[Your search for "silver eagle price" came back:\n- 2026 silver eagles sell for $38.10 (example.org)]', now);
t.mind._do('ledger: open: silver eagle | $26 | cheap');
console.log('year-substring price accepted:', t.R.self.ledger.length === 1);
// 2) the price only appears in his own query; the result had nothing
t = mindOn();
t.mind._found('[Your search for "1909-S VDB under $1,100" came back:\nnothing useful came up]', now);
t.mind._do('ledger: open: 1909-S VDB | $1,100 | under the last three');
console.log('query-laundered price accepted:', t.R.self.ledger.length === 1);
process.exit(0);
