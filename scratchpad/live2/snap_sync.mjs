import { readFileSync } from 'node:fs';
const LIVE = '/home/user/kyoko-agent/taylor/live';
const { Mind } = await import(LIVE + '/js/mind.js');
const { IDENTITY } = await import(LIVE + '/js/config.js');
const { Store } = await import(LIVE + '/js/store.js');
const { Records, parseChecklist } = await import(LIVE + '/js/self.js');
const { Life } = await import(LIVE + '/js/life.js');
const DOC = readFileSync(LIVE + '/persona/Taylor_ID.txt', 'utf8');
const f = async () => new Promise(() => {});
const house = { quietHours: { on: false, start: '23:00', end: '07:00' }, moneyLock: 'locked', privacy: 'light', notifications: { enabled: false }, switches: { eyes: 'on', ears: 'on', voice: 'on', mind: 'awake' } };
const store = new Store({ fetch: f }); const R = new Records({ fetch: f, checklist: parseChecklist(DOC) });
const nop = () => {};
const body = new Proxy({}, { get: (o, k) => k === 'features' ? () => [] : nop });
const ui = new Proxy({}, { get: () => nop });
const voice = { speedMul: 1, speaking: false, say: () => Promise.resolve(), stop: () => ({}), onPhrase: nop };
const mind = new Mind({ store, records: R, life: new Life(null, { house: () => house }), voice, body, ui, doc: { text: DOC, sha256: IDENTITY.expectedSha256 }, house: () => house, manifest: () => null, fetch: f });
for (let i = 0; i < 3; i++) { mind._lastSnapTurn = 0; mind.busy = false; const t0 = performance.now(); mind.notice({ kind: 'touch.snap', data: { how: 'swipe' } }); console.log('sync ms', (performance.now() - t0).toFixed(2)); mind.interrupt(); }
process.exit(0);
