// recapture_check.mjs APP OLD_DOC NEW_DOC  (run with TZ=UTC)
// Recomputes, with the app's code and the goldens' own capture inputs, the Safety golden (docSha, houseRules, every
// runtime sha in all three "all on" forms, the three assemble shas), the Free-will golden runtime shas and the RIGHT NOW
// golden, once with OLD_DOC and once with NEW_DOC. Pass: with OLD_DOC everything equals the fixtures; with NEW_DOC only
// safety.docSha, safety.assemble.{sha,shaWillOn,shaQ0WillOn} and rightnow.docSha differ; the fixed-line strings sit
// byte for byte the same number of times in the before and after assemblies. Prints JSON.
import { readFileSync } from 'node:fs';
import crypto from 'node:crypto';
const [APP, OLD, NEW] = process.argv.slice(2);
if (Intl.DateTimeFormat().resolvedOptions().timeZone !== 'UTC') throw new Error('run at TZ=UTC');
const u = (p) => 'file://' + APP + '/' + p;
const S = await import(u('js/self.js'));
const M = await import(u('js/mind.js'));
const A = await import(u('js/appearance.js'));
const { Store } = await import(u('js/store.js'));
const J = (p) => JSON.parse(readFileSync(APP + '/' + p, 'utf8'));
const SG = J('tests/unit/mind/fixtures/safety_golden.json'), FW = J('tests/unit/mind/fixtures/freewill_golden.json'), RG = J('tests/unit/hands/fixtures/rightnow_golden.json');
const sha = (t) => crypto.createHash('sha256').update(t).digest('hex');
const clone = (v) => JSON.parse(JSON.stringify(v));

// the Safety test's houses, variants, forms and manifests (tests/unit/mind/safety.test.mjs, verbatim)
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
const FORMS = {
  missing: (h) => h,
  explicit: (h) => h && { ...h, switches: { ...(h.switches || {}), safety: 'on' },
    safety: { privacy: 'on', honesty: 'on', breaker: 'on', breakerLimit: 120, offAt: {} } },
  junk: (h) => h && { ...h, switches: { ...(h.switches || {}), safety: 'maybe' }, safety: { privacy: 'nah', breakerLimit: '9', honesty: 0, breaker: null } },
};
const MAN = (at, on) => ({ at, lines: Object.fromEntries(S.MANIFEST_KEYS.map(k => [k, on.includes(k) ? { on: true, why: 'running' } : { on: false, why: 'not wired in this house' }])) });
const FULL = ['FRONT CAM', 'CONTINUOUS MIC', 'BROWSING', 'FILES/MEDIA', 'AUDIBLE SPEECH', 'TEMP BODY (2D)', 'VISIBLE', 'EXPRESSION', 'VOICE SYNC', 'MOTION'];

function capture(DOC) {
  const out = { safety: { docSha: sha(DOC), houseRules: {}, runtime: {}, assemble: {} }, freewill: { runtime: {} }, rightnow: { docSha: sha(DOC), runtime: {} }, asmTexts: [] };
  const H = goldenHouses();
  for (const [k, h] of Object.entries(H)) {
    out.safety.houseRules[k] = {};
    for (const [v, f] of Object.entries(VARIANTS)) {
      if (!h && v !== 'base') continue;
      const s = new Set(Object.values(FORMS).map(form => S.houseRulesText(form(f(h)))));
      out.safety.houseRules[k][v] = s.size === 1 ? [...s][0] : 'FORMS DISAGREE';
    }
  }
  const MANS = { full: MAN(FW.inputs.manAt, FULL), bare: MAN(FW.inputs.manAt, ['AUDIBLE SPEECH']) };
  for (const [mk, m] of Object.entries(MANS)) {
    const mt = S.renderManifest(DOC, m);
    for (const [hk, h] of Object.entries(H)) for (const v of ['base', 'on', 'offAt']) {
      if (!h && v !== 'base') continue;
      const shas = new Set(Object.values(FORMS).map(form => sha(S.runtimeBlock({ manifestText: mt, house: form(VARIANTS[v](h)), current: FW.inputs.current }))));
      out.safety.runtime[`${mk}_${hk}_${v}`] = shas.size === 1 ? [...shas][0] : 'FORMS DISAGREE';
    }
    // the Free-will golden (freewill.test.mjs: "off is byte for byte the block from before (two fixes aside)")
    const C = FW.inputs.current;
    for (const hk of ['q1_light_n0', 'q0_close_n1', 'empty']) {
      const off = S.runtimeBlock({ manifestText: mt, house: H[hk], current: C });
      const before = off.replace('- rest: MINUTES (5 to 60) ... quiet a while\n', '- rest: MINUTES ... quiet a while\n').replace('on their clock (Central time).', `on their clock (${C.tz}).`);
      out.freewill.runtime[`${mk}_${hk}`] = sha(before);
    }
  }
  const now = SG.assemble.now;
  const store = new Store({ fetch: async () => new Response('{}') });
  const records = new S.Records({ fetch: async () => new Response('{}'), checklist: S.parseChecklist(DOC) });
  const asm = (house) => S.assemble({ doc: DOC, manifestText: S.renderManifest(DOC, MANS.full), house, current: FW.inputs.current, records, memory: store.data, now }).text;
  const keys = { sha: () => H.q1_light_n0, shaWillOn: () => withWill(H.q1_light_n0, 'on'), shaQ0WillOn: () => withWill(H.q0_close_n1, 'on') };
  for (const [k, hf] of Object.entries(keys)) {
    const s = new Set(Object.values(FORMS).map(form => { const t = asm(form(hf())); out.asmTexts.push(t); return sha(t); }));
    out.safety.assemble[k] = s.size === 1 ? [...s][0] : 'FORMS DISAGREE';
  }
  // the RIGHT NOW golden (tests/unit/hands/lib/rightnow.mjs texts(), verbatim but with this DOC)
  const I = RG.inputs, on = new Set(I.manifest.on);
  const manifest = { at: I.manifest.at, lines: Object.fromEntries(S.MANIFEST_KEYS.map(k => [k, on.has(k) ? { on: true, why: 'running' } : { on: false, why: 'not wired in this house' }])) };
  const manifestText = S.renderManifest(DOC, manifest);
  let state = A.initial();
  for (const ch of I.look.changes) state = A.withChange(state, ch);
  const looks = { none: null, set: { state, art: I.look.art, hold: false } };
  const bare = clone(I.house), handsOff = clone(I.house);
  handsOff.switches = { ...handsOff.switches, ...I.handsSwitches }; handsOff.hands = clone(I.handsBlock);
  const safetyOn = clone(handsOff); safetyOn.safety = { ...safetyOn.safety, ...I.newSafety };
  for (const [hk, house] of Object.entries({ bare, handsOff, safetyOn })) for (const host of ['page', 'runner']) for (const [lk, look] of Object.entries(looks))
    out.rightnow.runtime[`${hk}_${host}_${lk}`] = sha(S.runtimeBlock({ manifestText, house: clone(house), current: clone(I.current), host, look }));
  return out;
}
function diff(a, b, path = '') {
  const d = [];
  if (a && b && typeof a === 'object' && typeof b === 'object') { for (const k of new Set([...Object.keys(a), ...Object.keys(b)])) d.push(...diff(a[k], b[k], path ? path + '.' + k : k)); }
  else if (a !== b) d.push(path);
  return d;
}
const old = capture(readFileSync(OLD, 'utf8')), neu = capture(readFileSync(NEW, 'utf8'));
const fixtures = { safety: { docSha: SG.docSha, houseRules: SG.houseRules, runtime: SG.runtime, assemble: { sha: SG.assemble.sha, shaWillOn: SG.assemble.shaWillOn, shaQ0WillOn: SG.assemble.shaQ0WillOn } },
  freewill: { runtime: Object.fromEntries(Object.entries(FW.runtime).map(([k, v]) => [k, v.sha256])) }, rightnow: { docSha: RG.docSha, runtime: RG.runtime } };
const strip = (o) => ({ safety: o.safety, freewill: o.freewill, rightnow: o.rightnow });
const fixedLines = { ADULTS_LINE: S.ADULTS_LINE, ADULTS_TURN_LINE: M.ADULTS_TURN_LINE, KID_LINE: M.KID_LINE, MINOR_LINE: M.MINOR_LINE };
const count = (texts, s) => texts.reduce((n, t) => n + t.split(s).length - 1, 0);
const lines = Object.fromEntries(Object.entries(fixedLines).map(([k, s]) => [k, { before: count(old.asmTexts, s), after: count(neu.asmTexts, s) }]));
const res = {
  oldVsFixtures: diff(strip(old), fixtures),
  newVsFixtures: diff(strip(neu), fixtures),
  newValues: { 'safety.docSha': neu.safety.docSha, 'safety.assemble.sha': neu.safety.assemble.sha, 'safety.assemble.shaWillOn': neu.safety.assemble.shaWillOn,
    'safety.assemble.shaQ0WillOn': neu.safety.assemble.shaQ0WillOn, 'rightnow.docSha': neu.rightnow.docSha },
  fixedLines: lines,
};
const ALLOWED = ['safety.docSha', 'safety.assemble.sha', 'safety.assemble.shaWillOn', 'safety.assemble.shaQ0WillOn', 'rightnow.docSha'];
res.pass = res.oldVsFixtures.length === 0 && res.newVsFixtures.every(p => ALLOWED.includes(p)) && Object.values(lines).every(x => x.before === x.after);
console.log(JSON.stringify(res, null, 1));
