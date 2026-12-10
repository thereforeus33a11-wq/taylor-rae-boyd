// live smoke: real serve.py proxy, real Mind, stub voice/body/ui. Three addressed turns.
import { readFileSync } from 'node:fs';
const LIVE = '/home/user/kyoko-agent/taylor/live';
const { Mind } = await import(LIVE + '/js/mind.js');
const { BRAIN, IDENTITY } = await import(LIVE + '/js/config.js');
const { Store } = await import(LIVE + '/js/store.js');
const { Records } = await import(LIVE + '/js/self.js');
const { Life } = await import(LIVE + '/js/life.js');
const { probe } = await import(LIVE + '/js/senses.js');
const base = 'http://127.0.0.1:8799';
BRAIN.base = base;
const DOC = readFileSync(LIVE + '/persona/Taylor_ID.txt', 'utf8');
const house = { quietHours: { on: false, start: '23:00', end: '07:00' }, moneyLock: 'locked', privacy: 'light', notifications: { enabled: false }, switches: { eyes: 'on', ears: 'on', voice: 'on', mind: 'awake' } };
const man = probe({ eyes: null, ears: { on: true, paused: false }, voice: {}, rig: {}, house, status: { key: true }, online: true, records: { lastWriteOk: true }, visible: true, now: Date.now() });
const store = new Store({ base }); await store.load();
const R = new Records({ base }); await R.load();
R.self.firstWords = { at: new Date().toISOString(), text: 'Hey.' };
const life = new Life(null, { house: () => house });
const out = [];
const voice = { speedMul: 1, speaking: false, onPhrase() {}, say(t, m) { out.push(['SAY', t]); if (m && m.part) m.part.finished = true; }, stop() { return { heard: '', rest: '', midWord: false, wasSpeaking: false, part: null }; } };
const nop = () => {};
const body = new Proxy({}, { get: (o, k) => k === 'features' ? () => [] : nop });
const ui = { thought: (x) => out.push(['THINK' + (x.aborted ? ' (aborted ' + x.aborted + ')' : ''), x.raw, JSON.stringify(x.flags)]), speech: (x) => { if (!x.spoken && !x.shownAsText) out.push(['DROPPED', x.text, JSON.stringify(x.violations)]); }, alert: (...a) => out.push(['ALERT', ...a]), error: (e) => out.push(['ERROR', e]) };
const mind = new Mind({ store, records: R, life, voice, body, ui, doc: { text: DOC, sha256: IDENTITY.expectedSha256 }, house: () => house, manifest: () => man });
for (const q of ["hey, you awake?", "you used to be so shy", "my phone won't charge, i plugged it in and nothing happens"]) {
  out.push(['YOU', q]);
  const t0 = Date.now();
  await mind.hear(q);
  out.push(['TIME', `${((Date.now() - t0) / 1000).toFixed(1)} s`, `wall=${mind.wall.on}`]);
}
for (const l of out) console.log(l.join(' | '));
console.log('drift', JSON.stringify(mind.drift.rates()));
console.log('history last:', store.data.history.at(-1).content.slice(0, 300));
await store.save(true); await R.flush();
