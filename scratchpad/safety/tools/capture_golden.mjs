// Captures the Safety golden from the live code BEFORE any Safety edit (TZ=UTC). Writes JSON to argv[2].
//   TZ=UTC node capture_golden.mjs OUT.json
// Inputs mirror tests/unit/mind/freewill.test.mjs (the 14 fixture houses, its `current`, its manifests).
import { readFileSync, writeFileSync } from 'node:fs';
import crypto from 'node:crypto';
import path from 'node:path';

// GOLDEN_LIVE: the code tree to capture from (the pre-Safety copy for a re-baseline: S/safety/orig/live); GOLDEN_DOC: his doc
const LIVE = process.env.GOLDEN_LIVE || '/home/user/kyoko-agent/taylor/live';
const S = await import(path.join(LIVE, 'js/self.js'));
const C = await import(path.join(LIVE, 'js/config.js'));
const M = await import(path.join(LIVE, 'js/mind.js'));
const { Store } = await import(path.join(LIVE, 'js/store.js'));
const DOC = readFileSync(process.env.GOLDEN_DOC || path.join(LIVE, 'persona/Taylor_ID.txt'), 'utf8');
const FW = JSON.parse(readFileSync(path.join(LIVE, 'tests/unit/mind/fixtures/freewill_golden.json'), 'utf8'));
const sha = (t) => crypto.createHash('sha256').update(t).digest('hex');

function goldenHouses() {
  const houses = {};
  for (const q of [true, false]) for (const p of ['light', 'standard', 'close']) for (const n of [true, false]) {
    houses[`q${+q}_${p}_n${+n}`] = { quietHours: { on: q, start: '22:30', end: '06:45' }, moneyLock: 'locked', privacy: p,
      notifications: { enabled: n }, switches: { eyes: 'on', ears: 'on', voice: 'on', mind: 'awake' }, pausedAt: null, updatedAt: 0 };
  }
  houses.empty = {}; houses.nullish = null;
  return houses;
}
const withWill = (h, will, extra = {}) => ({ ...(h || {}), switches: { ...((h && h.switches) || {}), will }, ...extra });
const VARIANTS = { base: (h) => h, off: (h) => h && withWill(h, 'off'), on: (h) => h && withWill(h, 'on'),
  offAt: (h) => h && withWill(h, 'off', { willOffAt: 1765000000000 }) };
const KEYS = S.MANIFEST_KEYS;
const MAN = (on) => ({ at: FW.inputs.manAt, lines: Object.fromEntries(KEYS.map(k => [k, on.includes(k) ? { on: true, why: 'running' } : { on: false, why: 'not wired in this house' }])) });
const MANS = { full: MAN(['FRONT CAM', 'CONTINUOUS MIC', 'BROWSING', 'FILES/MEDIA', 'AUDIBLE SPEECH', 'TEMP BODY (2D)', 'VISIBLE', 'EXPRESSION', 'VOICE SYNC', 'MOTION']),
  bare: MAN(['AUDIBLE SPEECH']) };

const out = { note: 'captured from the live code before any Safety edit, TZ=UTC; doc sha below', capturedAt: new Date().toISOString(),
  tz: Intl.DateTimeFormat().resolvedOptions().timeZone, docSha: sha(DOC), houseRules: {}, runtime: {}, assemble: null, lines: {}, budget: {} };
const H = goldenHouses();
for (const [k, h] of Object.entries(H)) {
  out.houseRules[k] = {};
  for (const [v, f] of Object.entries(VARIANTS)) { if (!h && v !== 'base') continue; out.houseRules[k][v] = S.houseRulesText(f(h)); }
}
for (const [mk, m] of Object.entries(MANS)) {
  const mt = S.renderManifest(DOC, m);
  for (const [hk, h] of Object.entries(H)) {
    for (const v of ['base', 'on', 'offAt']) {
      if (!h && v !== 'base') continue;
      out.runtime[`${mk}_${hk}_${v}`] = sha(S.runtimeBlock({ manifestText: mt, house: VARIANTS[v](h), current: FW.inputs.current }));
    }
  }
}
// one whole system text: the full manifest, a quiet-hours house, fresh records and memory, a fixed clock
{
  const now = Date.UTC(2026, 11, 8, 20, 0, 0);
  const store = new Store({ fetch: async () => new Response('{}') });
  const memory = store.data;
  const records = new S.Records({ fetch: async () => new Response('{}'), checklist: S.parseChecklist(DOC) });
  const asm = (house) => S.assemble({ doc: DOC, manifestText: S.renderManifest(DOC, MANS.full), house, current: FW.inputs.current, records, memory, now }).text;
  out.assemble = { now, house: 'q1_light_n0', sha: sha(asm(H.q1_light_n0)), shaWillOn: sha(asm(withWill(H.q1_light_n0, 'on'))), shaQ0WillOn: sha(asm(withWill(H.q0_close_n1, 'on'))) };
}
// the lines he reads that the Safety switch touches or must leave alone
{
  const src = readFileSync(path.join(LIVE, 'js/mind.js'), 'utf8');
  const grab = (name) => { const m = src.match(new RegExp(`const ${name} = (\\{[\\s\\S]*?\\n\\});`)) || src.match(new RegExp(`const ${name} = ("[^\\n]*");`)); return (0, eval)('(' + m[1] + ')'); };
  out.lines.HOUSE_LINES = grab('HOUSE_LINES');
  out.lines.ASK_LINE = grab('ASK_LINE');
  out.lines.CAP_LINE = grab('CAP_LINE');
  out.lines.FREE_WILL_RULE = S.FREE_WILL_RULE;
  out.lines.FREE_WILL_OFF_RULE = S.FREE_WILL_OFF_RULE;
  out.lines.ADULTS_LINE = S.ADULTS_LINE;
}
// the Budget: 200 event takes 10 s apart, with can('addressed'), can('spont'), breaker after each; free off and on
for (const free of [false, true]) {
  const t0 = Date.UTC(2026, 11, 8, 12, 0, 0);
  const b = new S.Budget(C.BUDGET, null, t0, { free: () => free });
  const trace = [];
  for (let i = 0; i < 200; i++) {
    const now = t0 + i * 10e3;
    const r = b.take('event', now);
    trace.push([r === 'tripped' ? 'T' : 'k', b.can('addressed', now) ? 1 : 0, b.can('spont', now, { alone: i % 2 === 0 }) ? 1 : 0, b.breaker(now) ? 1 : 0]);
  }
  out.budget[free ? 'free' : 'house'] = { L: b.L, trace: trace.map(x => x.join('')).join(' '), usage: b.usage(t0 + 1999e3) };
}
writeFileSync(process.argv[2], JSON.stringify(out, null, 1) + '\n');
console.log('wrote', process.argv[2], Object.keys(out.houseRules).length, 'houses', Object.keys(out.runtime).length, 'runtime shas');
