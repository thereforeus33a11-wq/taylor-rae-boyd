// Independent ON byte-identity check: the pre-Safety tree (orig/live) vs live, same new doc, randomized houses.
import { readFileSync } from 'node:fs';
import crypto from 'node:crypto';
const ORIG = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/safety/orig/live';
const LIVE = '/home/user/kyoko-agent/taylor/live';
const O = await import(ORIG + '/js/self.js'), N = await import(LIVE + '/js/self.js');
const OS = await import(ORIG + '/js/store.js'), NS = await import(LIVE + '/js/store.js');
const DOC = readFileSync(LIVE + '/persona/Taylor_ID.txt', 'utf8');
const sha = (t) => crypto.createHash('sha256').update(String(t)).digest('hex');
let seed = 12345; const r = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
const pick = (a) => a[Math.floor(r() * a.length)];
const KEYS = N.MANIFEST_KEYS;
const man = () => ({ at: 1765000000000, lines: Object.fromEntries(KEYS.map(k => [k, r() < 0.6 ? { on: true, why: 'running' } : { on: false, why: 'not wired in this house' }])) });
const SAFE_ON_FORMS = [
  () => ({}),
  () => ({ safety: { privacy: 'on', honesty: 'on', breaker: 'on', breakerLimit: null }, sw: 'on' }),
  () => ({ safety: { privacy: 'nah', honesty: 'OFF', breaker: false, breakerLimit: '9' } }),
  () => ({ safety: 'off' }),
  () => ({ safety: null, sw: 'OFF' }),
  () => ({ safety: { breakerLimit: 60 } }),
  () => ({ safety: { breakerLimit: 2000 }, sw: 'on' }),
  () => ({ safety: [], sw: true }),
  () => ({ safety: { offAt: { master: 5 } } }),
];
function house() {
  const f = pick(SAFE_ON_FORMS)();
  const h = { quietHours: pick([{ on: true, start: pick(['22:30', '23:00', '1:05', 'bad']), end: pick(['06:45', '07:00', '23:00']) }, { on: false, start: '23:00', end: '07:00' }, { on: 1 }, undefined]),
    moneyLock: 'locked', privacy: pick(['light', 'standard', 'close', 'weird', undefined]), notifications: pick([{ enabled: true }, { enabled: false }, undefined]),
    switches: { eyes: pick(['on', 'off']), ears: 'on', voice: pick(['on', 'off']), mind: pick(['awake', 'paused']), will: pick(['on', 'off', undefined, 'ON']) },
    pausedAt: null, updatedAt: 0 };
  if (r() < 0.3) h.willOffAt = pick([1765000000000, -1, 'x']);
  if ('safety' in f) h.safety = f.safety;
  if ('sw' in f) h.switches.safety = f.sw;
  return h;
}
const current = JSON.parse(readFileSync(LIVE + '/tests/unit/mind/fixtures/freewill_golden.json', 'utf8')).inputs.current;
let n = 0, bad = [];
for (let i = 0; i < 1500; i++) {
  const h = house(), m = man();
  const a = O.houseRulesText(h), b = N.houseRulesText(h);
  if (a !== b) bad.push(['houseRules', i, JSON.stringify(h)]);
  const ma = O.renderManifest(DOC, m), mb = N.renderManifest(DOC, m);
  if (ma !== mb) bad.push(['manifest', i]);
  const ra = O.runtimeBlock({ manifestText: ma, house: h, current }), rb = N.runtimeBlock({ manifestText: mb, house: h, current });
  if (ra !== rb) bad.push(['runtime', i, JSON.stringify(h)]);
  n++;
}
// whole system text, a few houses, fresh records
for (let i = 0; i < 40; i++) {
  const h = house(), m = man(), now = 1765220000000 + i * 3.7e6;
  const so = new OS.Store({ fetch: async () => new Response('{}') }), sn = new NS.Store({ fetch: async () => new Response('{}') });
  const ro = new O.Records({ fetch: async () => new Response('{}'), checklist: O.parseChecklist(DOC) });
  const rn = new N.Records({ fetch: async () => new Response('{}'), checklist: N.parseChecklist(DOC) });
  const A = O.assemble({ doc: DOC, manifestText: O.renderManifest(DOC, m), house: h, current, records: ro, memory: so.data, now }).text;
  const B = N.assemble({ doc: DOC, manifestText: N.renderManifest(DOC, m), house: h, current, records: rn, memory: sn.data, now }).text;
  if (A !== B) bad.push(['assemble', i, JSON.stringify(h)]);
}
// checkSpeech with honesty defaulted vs pre-Safety, over every say-like line in traces and the doc samples
const tr = JSON.parse(readFileSync(LIVE + '/tests/unit/mind/fixtures/traces.json', 'utf8'));
const lines = [];
JSON.stringify(tr).replace(/"([^"\\]{3,300})"/g, (_, s) => { lines.push(s); return ''; });
for (const l of DOC.split('\n')) if (l.trim()) lines.push(l.trim().slice(0, 300));
let cs = 0;
for (const l of lines) for (const opts of [{}, { facePresent: true }, { ask: 'money' }, { ask: 'hands' }, { wall: true }]) {
  const a = O.checkSpeech(l, opts), b = N.checkSpeech(l, opts);
  if (JSON.stringify(a) !== JSON.stringify(b)) bad.push(['checkSpeech', l.slice(0, 60)]);
  cs++;
}
console.log('houses', n, 'assembles 40', 'checkSpeech', cs, 'mismatches', bad.length);
for (const b of bad.slice(0, 10)) console.log(b);
// sanity: the new file has the same exported Budget behaviour with cap null
const bo = new O.Budget({ allCallsPerHour: 120, spontPerHour: 6, spontPerDay: 40, eventPerHour: 20, searchPerHour: 10, followupsUnanswered: 2, retriesPerTurn: 1, condensePerHour: 2, retryPerHour: 10 }, null, 0);
console.log('orig Budget L keys', Object.keys(bo.L).length);
