// re-capture safety_golden.json's code-dependent parts (runtime shas, assemble shas, Budget, ASK_LINE, CAP_LINE) from
// the alive3 Part V tree, TZ=UTC, the same inputs as tests/unit/mind/safety.test.mjs (Safety missing = the all-on form)
import { readFileSync, writeFileSync } from 'node:fs';
import crypto from 'node:crypto';
const L = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/alive3/live/';
const S = await import(L + 'js/self.js');
const M = await import(L + 'js/mind.js');
const { BUDGET } = await import(L + 'js/config.js');
const { Store } = await import(L + 'js/store.js');
const SF = await import(L + 'js/safety.js');
if (Intl.DateTimeFormat().resolvedOptions().timeZone !== 'UTC') throw new Error('run at TZ=UTC');
const P = L + 'tests/unit/mind/fixtures/safety_golden.json';
const G = JSON.parse(readFileSync(P, 'utf8'));
const FW = JSON.parse(readFileSync(L + 'tests/unit/mind/fixtures/freewill_golden.json', 'utf8'));
const DOC = readFileSync(L + 'persona/Taylor_ID.txt', 'utf8');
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
const VARIANTS = { base: (h) => h, on: (h) => h && withWill(h, 'on'), offAt: (h) => h && withWill(h, 'off', { willOffAt: 1765000000000 }) };
const MAN = (on) => ({ at: FW.inputs.manAt, lines: Object.fromEntries(S.MANIFEST_KEYS.map(k => [k, on.includes(k) ? { on: true, why: 'running' } : { on: false, why: 'not wired in this house' }])) });
const MANS = { full: MAN(['FRONT CAM', 'CONTINUOUS MIC', 'BROWSING', 'FILES/MEDIA', 'AUDIBLE SPEECH', 'TEMP BODY (2D)', 'VISIBLE', 'EXPRESSION', 'VOICE SYNC', 'MOTION']),
  bare: MAN(['AUDIBLE SPEECH']) };
const H = goldenHouses();
const runtime = {};
for (const [mk, m] of Object.entries(MANS)) {
  const mt = S.renderManifest(DOC, m);
  for (const [hk, h] of Object.entries(H)) for (const v of ['base', 'on', 'offAt']) {
    if (!h && v !== 'base') continue;
    runtime[`${mk}_${hk}_${v}`] = sha(S.runtimeBlock({ manifestText: mt, house: VARIANTS[v](h), current: FW.inputs.current }));
  }
}
if (Object.keys(runtime).sort().join() !== Object.keys(G.runtime).sort().join()) throw new Error('runtime keys differ');
const now = G.assemble.now;
const store = new Store({ fetch: async () => new Response('{}') });
const records = new S.Records({ fetch: async () => new Response('{}'), checklist: S.parseChecklist(DOC) });
const asm = (house) => S.assemble({ doc: DOC, manifestText: S.renderManifest(DOC, MANS.full), house, current: FW.inputs.current, records, memory: store.data, now }).text;
const assemble = { ...G.assemble, sha: sha(asm(H.q1_light_n0)), shaWillOn: sha(asm(withWill(H.q1_light_n0, 'on'))), shaQ0WillOn: sha(asm(withWill(H.q0_close_n1, 'on'))) };
const budget = {};
for (const free of [false, true]) {
  const t0 = Date.UTC(2026, 11, 8, 12, 0, 0);
  const b = new S.Budget(BUDGET, null, t0, { free: () => free, cap: () => null });
  const trace = [];
  for (let i = 0; i < 200; i++) {
    const t = t0 + i * 10e3;
    const r = b.take('event', t);
    trace.push([r === 'tripped' ? 'T' : 'k', b.can('addressed', t) ? 1 : 0, b.can('spont', t, { alone: i % 2 === 0 }) ? 1 : 0, b.breaker(t) ? 1 : 0]);
  }
  const g = G.budget[free ? 'free' : 'house'];
  const nb = { L: { ...b.L }, trace: trace.map(x => x.join('')).join(' '), usage: b.usage(t0 + 1999e3) };
  if (nb.trace !== g.trace) throw new Error('the 200-take trace moved: ' + (free ? 'free' : 'house'));
  budget[free ? 'free' : 'house'] = nb;
}
const SRC = readFileSync(L + 'js/mind.js', 'utf8');
const CAP_LINE = eval('(' + SRC.match(/const CAP_LINE = ("[^\n]*");/)[1] + ')');
const old = { runtime: G.runtime, assemble: G.assemble, budget: G.budget, ASK: G.lines.ASK_LINE, CAP: G.lines.CAP_LINE };
G.runtime = runtime; G.assemble = assemble; G.budget = budget;
G.lines.ASK_LINE = { ...M.ASK_LINE }; G.lines.CAP_LINE = CAP_LINE;
G.capturedAt = new Date().toISOString();
G.note += ' alive3 Part V (his voice): the runtime shas, the three assemble shas, the Budget limits and usage (the closed-text, glance and hands caps, the text count) and the ASK_LINE/CAP_LINE facts were re-captured from the Part V tree (TZ=UTC, same inputs, Safety missing = all on); the 200-take trace did not move. The three ways of writing all on still have to give the same text.';
writeFileSync(P, JSON.stringify(G, null, 2) + '\n');
const moved = Object.keys(runtime).filter(k => runtime[k] !== old.runtime[k]).length;
console.log('runtime moved', moved, 'of', Object.keys(runtime).length, '| assemble', assemble.sha.slice(0, 8), assemble.shaWillOn.slice(0, 8), assemble.shaQ0WillOn.slice(0, 8));
console.log('budget L keys', Object.keys(budget.house.L).join(','), '| usage', JSON.stringify(budget.house.usage));
console.log('ASK', JSON.stringify(G.lines.ASK_LINE), '| CAP', CAP_LINE);
