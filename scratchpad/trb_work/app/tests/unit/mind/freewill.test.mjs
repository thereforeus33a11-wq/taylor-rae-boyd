// node --test tests/unit/mind/freewill.test.mjs -- the owner's Free will switch (Settings > Switches, off by default):
// the caps and the scheduler it loosens, the text he reads (off: byte for byte what it was), the brackets when it's
// flipped, whose lookup a result is and when his own may wake him, the honesty add-ons (a lookup's answer before it's
// back; light, heat, smell, touch and a body's plans in his thinking), and every hard line proven with it ON.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import crypto from 'node:crypto';
import { Mind, ACTIONS, TALK_CHOICE_LINE, REST_ENDED_LINE, LOOKUPS_PER_TURN } from '../../../js/mind.js';
import { BRAIN, BUDGET, IDENTITY, FREE_WILL, budgetFor } from '../../../js/config.js';
import { Store } from '../../../js/store.js';
import * as S from '../../../js/self.js';
import { Life } from '../../../js/life.js';
import { houseDiff, summarize } from '../../../js/senses.js';
import { PAST_LINE, KNOWN_LINE } from '../../../js/guards.js';

const { Budget, Spontaneity, Records, parseChecklist, houseRulesText, runtimeBlock, renderManifest, MANIFEST_KEYS,
  ADULTS_LINE, FREE_WILL_RULE, FREE_WILL_OFF_RULE, freeWillOn, senseClaims, lookupAnswer, LOOKUP_LINE, SENSE_LINE } = S;
const DOC = readFileSync(new URL('../../../persona/Taylor_ID.txt', import.meta.url), 'utf8');
const GOLDEN = JSON.parse(readFileSync(new URL('./fixtures/freewill_golden.json', import.meta.url), 'utf8'));
const HTML = readFileSync(new URL('../../../index.html', import.meta.url), 'utf8');
const MAIN = readFileSync(new URL('../../../js/main.js', import.meta.url), 'utf8');
const OWNER_ROUTES = /\/api\/(house|forget|identity|setup|papers|people\/(?:owner-view|not-me|guest))/;
const MIN = 60e3, HOUR = 3600e3;
const DIALECT = /\b[a-z]+in'(?![a-z])|\b(ye|ya|nothin|somethin|fixin)\b|'em\b|ain't|y'all/i;
const HER = /\b(she|her|hers|herself)\b/i;
const tick = () => new Promise(r => setImmediate(r));
const sleep = (ms) => new Promise(r => setTimeout(r, ms));
function seeded(seed = 5) { let s = seed >>> 0; return () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; }; }

// ---------------------------------------------------------------------------------------------------------------
// the harness (the same scripted brain as mind.test.mjs)

function houseObj(over = {}, will = 'off') {
  return { quietHours: { on: false, start: '23:00', end: '07:00' }, moneyLock: 'locked', privacy: 'light', notifications: { enabled: false },
    switches: { eyes: 'on', ears: 'on', voice: 'on', mind: 'awake', will }, pausedAt: null, updatedAt: 0, ...over };
}
const FREE = () => houseObj({}, 'on');
const KEYS = MANIFEST_KEYS;
function manifestObj(on = ['CONTINUOUS MIC', 'BROWSING', 'FILES/MEDIA', 'AUDIBLE SPEECH', 'TEMP BODY (2D)', 'VISIBLE', 'EXPRESSION', 'VOICE SYNC', 'MOTION']) {
  return { at: Date.now(), lines: Object.fromEntries(KEYS.map(k => [k, on.includes(k) ? { on: true, why: 'running' } : { on: false, why: 'not wired in this house' }])) };
}
const hhmm = (t) => { const d = new Date(t); return `${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}`; };
const quietNow = (now = Date.now()) => ({ on: true, start: hhmm(now - HOUR), end: hhmm(now + HOUR) });

function brain(replies = [], { search = '- the big storm of 1953 (example.org https://example.org/storms)', condense = 'we talked about pie and the heat.' } = {}) {
  const calls = [], chats = [], order = [];
  let k = 0;
  const enc = new TextEncoder();
  const json = (v, status = 200) => new Response(JSON.stringify(v), { status, headers: { 'content-type': 'application/json' } });
  const f = async (url, opts = {}) => {
    const body = opts.body ? JSON.parse(opts.body) : null;
    const path = url.replace(/^https?:\/\/[^/]+/, '');
    calls.push({ url: path, method: opts.method || 'GET', body, headers: opts.headers || {} });
    if (path === '/api/chat' && body.stream !== true) {
      const sys = body.messages[0].content;
      return json({ choices: [{ message: { content: /Search the web/.test(sys) ? search : (/<keep>/i.test(condense) ? condense : `<keep>${condense}</keep>`) } }] });
    }
    if (path === '/api/chat') {
      const chat = { body, i: chats.length, sent: 0, total: 0, done: false };
      chats.push(chat); order.push(['chat', chat.i]);
      const r = (typeof replies === 'function' ? replies(body, chat.i) : replies[k++]) || { text: '<think>hm.</think><wait>60</wait>' };
      const text = r.text || '', size = r.chunk || 6;
      const pieces = [];
      for (let i = 0; i < text.length; i += size) pieces.push(text.slice(i, i + size));
      let i = 0;
      const stream = new ReadableStream({
        start(c) { opts.signal && opts.signal.addEventListener('abort', () => { try { c.error(new DOMException('aborted', 'AbortError')); } catch (e) { /* closed */ } }); },
        async pull(c) {
          if (r.delay) await sleep(r.delay); else await tick();
          if (i < pieces.length) { c.enqueue(enc.encode(`data: ${JSON.stringify({ choices: [{ delta: { content: pieces[i++] } }] })}\n\n`)); chat.sent = i; }
          else { c.enqueue(enc.encode('data: [DONE]\n\n')); c.close(); chat.done = true; }
        },
      });
      return new Response(stream, { status: 200, headers: { 'content-type': 'text/event-stream' } });
    }
    if (path === '/api/autobiography' && opts.method === 'POST') return json({ entry: { id: 'e' + calls.length, at: new Date().toISOString(), kind: body.kind, text: body.text } });
    if (path === '/api/fetch') return json({ title: 'Storms', text: 'the big one came through in 1953' });
    return json(opts.method === 'POST' ? { ok: true } : {});
  };
  return { f, calls, chats, order };
}

function setup({ replies = [], house = houseObj(), manifest = manifestObj(), brainOpts = {} } = {}) {
  const B = brain(replies, brainOpts);
  const order = B.order;
  const store = new Store({ fetch: B.f });
  const R = new Records({ fetch: B.f });
  R._fetch = (u, o) => B.f(u, o);
  const life = new Life(null, { house: () => house });
  const voice = { said: [], speedMul: 1, speaking: false, onPhrase: () => {},
    say(text, meta = {}) { voice.said.push({ text, meta }); order.push(['say', text]); voice.onPhrase(text, meta); if (meta.part) meta.part.finished = true; return Promise.resolve(); },
    stop() { voice.speaking = false; return { heard: '', rest: '', midWord: false, wasSpeaking: false, part: null }; } };
  const body = { log: [], feats: [] };
  for (const m of ['feel', 'look', 'setThinking', 'setListening', 'setAsleep', 'setTired', 'phrase', 'setWall', 'beat', 'setState']) body[m] = (...a) => { order.push(['body.' + m, ...a]); body.log.push([m, ...a]); };
  body.mirror = (e) => { order.push(['body.mirror', e]); return { text: 'freckles across your shoulders' }; };
  body.features = () => body.feats;
  const ui = { log: [] };
  for (const m of ['caption', 'heard', 'toast', 'error', 'thought', 'action', 'speech', 'alert', 'refresh', 'quiet']) ui[m] = (...a) => { ui.log.push([m, ...a]); order.push(['ui.' + m, ...a]); };
  const mind = new Mind({ store, records: R, life, voice, body, ui, doc: { text: DOC, sha256: IDENTITY.expectedSha256 }, house: () => house,
    manifest: () => manifest, fetch: B.f, rand: seeded() });
  const diary = () => B.calls.filter(c => c.url === '/api/diary').map(c => c.body);
  const lastUser = (i) => B.chats[i].body.messages.filter(x => x.role === 'user').at(-1).content;
  const sys = (i) => B.chats[i].body.messages[0].content;
  return { mind, B, store, R, life, voice, body, ui, house, manifest, order, diary, lastUser, sys };
}
const uiOf = (t, kind) => t.ui.log.filter(x => x[0] === kind);
const said = (t) => t.voice.said.map(s => s.text);
const searches = (t) => t.B.calls.filter(c => c.url === '/api/chat' && c.body.stream !== true && /Search the web/.test(c.body.messages[0].content));
async function settle(t, ms = 0) { if (ms) await sleep(ms); for (let i = 0; i < 400 && t.mind.busy; i++) await sleep(5); }

// ---------------------------------------------------------------------------------------------------------------
// the caps

test('caps: off is BUDGET itself; on scales his own buckets only, the breaker, retries and condensing never move', () => {
  assert.equal(budgetFor(false), BUDGET);
  assert.deepEqual(budgetFor(false), BUDGET);
  const on = budgetFor(true);
  assert.deepEqual([on.spontPerHour, on.spontPerHourAlone, on.spontPerDay, on.eventPerHour, on.searchPerHour, on.followupsUnanswered],
    [12, 6, 120, 20, 30, 3]);
  for (const k of ['allCallsPerHour', 'retriesPerTurn', 'retriesPerHour', 'condensePerHour']) assert.equal(on[k], BUDGET[k], k);
  assert.equal(on.allCallsPerHour, 120, 'the hourly all-calls breaker is unchanged');
});

test('Budget follows the switch live: 12 an hour on, 4 off; a flip takes effect at once; the getter falls back to the base', () => {
  const t0 = new Date(2026, 11, 8, 14, 0).getTime();
  let free = true;
  const b = new Budget(BUDGET, null, t0, { free: () => free });
  for (let i = 0; i < 10; i++) { assert.ok(b.can('spont', t0), String(i)); b.take('spont', t0); }
  assert.equal(b.usage(t0).free, true);
  free = false;
  assert.equal(b.can('spont', t0), false, 'flipped off after 10: over the house cap at once');
  assert.deepEqual(b.L, BUDGET);
  free = true;
  assert.equal(b.can('spont', t0), true);
  b.take('spont', t0); b.take('spont', t0);
  assert.equal(b.can('spont', t0), false, '12 an hour');
  // no getter: the house caps
  const plain = new Budget(BUDGET, null, t0);
  assert.deepEqual(plain.L, BUDGET);
  for (let i = 0; i < 4; i++) plain.take('spont', t0);
  assert.equal(plain.can('spont', t0), false);
  assert.equal(plain.usage(t0).free, false);
  // search and event caps double
  const s = new Budget(BUDGET, null, t0, { free: () => true });
  for (let i = 0; i < 30; i++) { assert.ok(s.can('search', t0)); s.take('search', t0); }
  assert.equal(s.can('search', t0), false);
  for (let i = 0; i < 20; i++) { assert.ok(s.can('event', t0)); s.take('event', t0); }
  assert.equal(s.can('event', t0), false);
});

test('hard line, Free will ON: the hourly breaker trips at 120 as always; addressed goes on to the 180 ceiling; it trips once', () => {
  const t0 = new Date(2026, 11, 8, 14, 0).getTime();
  const b = new Budget(BUDGET, null, t0, { free: () => true });
  let tripped = 0;
  for (let i = 0; i < 120; i++) if (b.take('addressed', t0) === 'tripped') tripped++;
  assert.equal(b.breaker(t0), true);
  for (const k of ['spont', 'event', 'search', 'retry', 'followup']) assert.equal(b.can(k, t0), false, k);
  assert.equal(b.can('addressed', t0), true);
  for (let i = 0; i < 60; i++) if (b.take('addressed', t0) === 'tripped') tripped++;
  assert.equal(b.can('addressed', t0), false, 'the hard ceiling');
  assert.equal(tripped, 1);
  assert.equal(b.usage(t0).allHour, 180);
});

// ---------------------------------------------------------------------------------------------------------------
// the scheduler

function fakeLife(over = {}) {
  const s = { asleep: false, needs: { energy: 70, boredom: 40, attention: 60, competence: 40, whim: 40 }, ...over };
  return { s, quiet: false, resting: false, daypart: 'midday',
    inQuietHours() { return this.quiet; }, isResting() { return this.resting; },
    snapshot() { return { daypart: this.daypart, energyBand: 'fine', boredom: s.needs.boredom }; } };
}
const manOn = (...keys) => () => ({ at: 1, lines: Object.fromEntries(keys.map(k => [k, { on: true, why: 'running' }])) });
const houseFn = (will) => () => ({ switches: { mind: 'awake', will } });

test('schedule: on runs at about half the interval, 3-45 min; a short wait floors at 3 (6 off); a long one is his (R2)', () => {
  for (const dp of ['early', 'morning', 'midday', 'evening', 'late', 'night']) {
    const sums = {};
    for (const will of ['on', 'off']) {
      const life = fakeLife(); life.daypart = dp;
      const sp = new Spontaneity({ life, budget: new Budget(BUDGET), rand: seeded(17), house: houseFn(will) });
      let sum = 0;
      for (let i = 0; i < 500; i++) {
        const n = sp.schedule(0, { unanswered: 0 }) / MIN;
        if (will === 'on') assert.ok(n >= 3 && n <= 45, `${dp} on ${n}`);
        else assert.ok(n >= 6 && n <= 90, `${dp} off ${n}`);
        sum += n;
      }
      sums[will] = sum / 500;
    }
    const ratio = sums.on / sums.off;
    assert.ok(ratio > 0.4 && ratio < 0.6, `${dp}: on/off mean ${ratio.toFixed(2)}`);
  }
  const on = new Spontaneity({ life: fakeLife(), budget: new Budget(BUDGET), rand: seeded(3), house: houseFn('on') });
  const off = new Spontaneity({ life: fakeLife(), budget: new Budget(BUDGET), rand: seeded(3), house: houseFn('off') });
  assert.equal(on.schedule(0, { waitHint: 60 }), 3 * MIN);
  assert.equal(off.schedule(0, { waitHint: 60 }), 6 * MIN);
  // R2: a long wait sets the gap directly with it on (off: never later than the dice said)
  assert.equal(on.schedule(0, { waitHint: 2 * 3600 }), 2 * HOUR);
  assert.ok(off.schedule(0, { waitHint: 2 * 3600 }) <= 90 * MIN);
  for (let i = 0; i < 50; i++) {
    assert.ok(on.schedule(0, { unanswered: 3 }) >= 22.5 * MIN);
    assert.ok(off.schedule(0, { unanswered: 3 }) >= 45 * MIN);
  }
});

test('weigh: three unanswered with it on and talking at them stops itching; his own things do not; off unchanged', () => {
  const R = new Records({ fetch: async () => ({ ok: true, json: async () => ({}) }), checklist: parseChecklist(DOC) });
  const mk = (will) => new Spontaneity({ life: fakeLife(), budget: new Budget(BUDGET), records: R, rand: seeded(), house: houseFn(will),
    manifest: manOn('BROWSING', 'FRONT CAM', 'TEMP BODY (2D)') });
  const c = (u) => ({ facePresent: true, lastHeard: 0, unanswered: u });
  const off0 = mk('off').weigh(0, c(0)).w;
  assert.ok(off0.reach > 0 && off0.comment > 0, 'the fixture itches to talk');
  const on3 = mk('on').weigh(0, c(3)).w;
  assert.equal(on3.reach, 0); assert.equal(on3.comment, 0);
  assert.equal(on3.browse, off0.browse, 'his own things itch the same');
  assert.deepEqual(mk('on').weigh(0, c(2)).w, mk('off').weigh(0, c(2)).w);
  assert.deepEqual(mk('off').weigh(0, c(5)).w, mk('off').weigh(0, c(0)).w);
  assert.ok(mk('off').weigh(0, c(5)).w.reach > 0, 'off: unchanged at any unanswered');
});

test('hard line, Free will ON: paused, quiet hours, hidden, asleep, resting, busy and listening still stop his own moments', () => {
  const life = fakeLife();
  let ctx = {};
  const sp = new Spontaneity({ life, budget: new Budget(BUDGET), rand: seeded(), ctx: () => ctx, house: houseFn('on') });
  sp.next = 0;
  assert.equal(sp.off(0), null);
  ctx = { paused: true }; assert.equal(sp.off(0), 'paused'); assert.equal(sp.due(1), null); ctx = {};
  life.quiet = true; assert.equal(sp.off(0), 'quiet hours'); assert.equal(sp.due(1), null); life.quiet = false;
  ctx = { hidden: true }; assert.equal(sp.off(0), 'hidden'); ctx = {};
  life.s.asleep = true; assert.equal(sp.off(0), 'asleep'); life.s.asleep = false;
  life.resting = true; assert.equal(sp.off(0), 'resting'); life.resting = false;
  ctx = { busy: true }; assert.equal(sp.off(0), 'busy'); ctx = {};
  ctx = { earsSpeech: true }; assert.equal(sp.off(0), 'listening'); ctx = {};
  const hp = new Spontaneity({ life, budget: new Budget(BUDGET), rand: seeded(), house: () => ({ switches: { mind: 'paused', will: 'on' } }) });
  assert.equal(hp.off(0), 'paused', 'the owner pausing his mind wins over Free will');
});

test('a missing house, an empty one or an odd value reads Free will off (R9)', () => {
  for (const house of [undefined, () => null, () => ({}), () => ({ switches: {} }), () => ({ switches: { will: 'yes' } }), () => ({ switches: { will: true } })]) {
    const sp = new Spontaneity({ life: fakeLife(), budget: new Budget(BUDGET), rand: seeded(), house });
    assert.equal(sp._free(), false);
    assert.equal(sp.state().free, false);
  }
  assert.equal(freeWillOn(null), false);
  assert.equal(freeWillOn({ switches: { will: 'on' } }), true);
});

test('his own moments with it on: the dice is one pull among his; a choice line (R8); idle is a plain fact (V6)', () => {
  const R = new Records({ fetch: async () => ({ ok: true, json: async () => ({}) }), checklist: parseChecklist(DOC) });
  const run = (will) => {
    const sp = new Spontaneity({ life: fakeLife(), budget: new Budget(BUDGET, null, 0, { free: () => will === 'on' }), records: R, rand: seeded(9), house: houseFn(will),
      manifest: manOn('BROWSING', 'FRONT CAM'), ctx: () => ({ facePresent: true, lastHeard: 0, lastEvent: 0 }) });
    const out = [];
    for (let t = 0; t < 6 * HOUR && out.length < 6; t += 15e3) { const d = sp.due(t); if (d && !d.bodyOnly) out.push(d); }
    return { sp, out };
  };
  const on = run('on'), off = run('off');
  assert.ok(on.out.length >= 3 && off.out.length >= 1);
  for (const d of on.out) {
    assert.match(d.bracket, /\n\[Your call: (?:that, )?(?:[a-z ]+, )*something else of your own, or nothing at all\.\]$/, d.bracket);
    assert.doesNotMatch(d.bracket, DIALECT); assert.doesNotMatch(d.bracket, HER);
  }
  for (const d of off.out) assert.doesNotMatch(d.bracket, /Your call|Your time's your own/);
  // (V6) the idle bracket is the fact, with Free will on or off: no "Nothing doing", no orders
  for (const s of [on.sp, off.sp]) {
    const b = s.bracket('idle', s.weigh(0, {}), { lastEvent: 0 }, 5 * MIN);
    assert.match(b, /^\[Quiet for [^\]]+\.\]$/, b);
    assert.doesNotMatch(b, /Nothing doing|your own/);
  }
});

// ---------------------------------------------------------------------------------------------------------------
// the text he reads

const MAN = (on) => ({ at: GOLDEN.inputs.manAt, lines: Object.fromEntries(KEYS.map(k => [k, on.includes(k) ? { on: true, why: 'running' } : { on: false, why: 'not wired in this house' }])) });
function goldenHouses() {
  const houses = {};
  for (const q of [true, false]) for (const p of ['light', 'standard', 'close']) for (const n of [true, false]) {
    houses[`q${+q}_${p}_n${+n}`] = { quietHours: { on: q, start: '22:30', end: '06:45' }, moneyLock: 'locked', privacy: p,
      notifications: { enabled: n }, switches: { eyes: 'on', ears: 'on', voice: 'on', mind: 'awake' }, pausedAt: null, updatedAt: 0 };
  }
  houses.empty = {}; houses.nullish = null;
  return houses;
}
const sha = (t) => crypto.createHash('sha256').update(t).digest('hex');
const withWill = (h, will, extra = {}) => ({ ...(h || {}), switches: { ...((h && h.switches) || {}), will }, ...extra });

test('house rules, Free will off: byte for byte the text from before the switch existed, for every fixture house', () => {
  const H = goldenHouses();
  assert.equal(Object.keys(H).length, Object.keys(GOLDEN.houseRules).length);
  for (const [k, h] of Object.entries(H)) {
    assert.equal(houseRulesText(h), GOLDEN.houseRules[k], k);
    if (h) assert.equal(houseRulesText(withWill(h, 'off')), GOLDEN.houseRules[k], k + ' with will off');
    if (h) assert.equal(houseRulesText(withWill(h, 'maybe')), GOLDEN.houseRules[k], k + ' with an odd value');
  }
});

test('house rules, Free will on: the switches line names it and the Free will line comes in; quiet, money, privacy and notifications the same (R4)', () => {
  for (const [k, h] of Object.entries(goldenHouses())) {
    if (!h) continue;
    const off = houseRulesText(h).split('\n'), on = houseRulesText(withWill(h, 'on')).split('\n');
    assert.equal(on.length, off.length + 1, k);
    const iSw = off.findIndex(l => l.startsWith('- The switches are theirs'));
    assert.ok(iSw > 0);
    assert.match(on[iSw], /your eyes, your ears, your voice, a pause, forgetting, and your free will\./);
    assert.equal(on[iSw + 1], FREE_WILL_RULE);
    assert.deepEqual(on.filter((_, i) => i !== iSw && i !== iSw + 1), off.filter((_, i) => i !== iSw), k);
  }
  // what still holds is named: quiet hours and the hourly cap (R4), money, their business, the switches
  for (const w of ['quiet hours', 'money', 'their business', 'the switches', "cap on how much you can do in an hour"]) assert.ok(FREE_WILL_RULE.includes(w), w);
  for (const t of [FREE_WILL_RULE, FREE_WILL_OFF_RULE]) { assert.doesNotMatch(t, /grown-up|adult/i, 'R6'); assert.doesNotMatch(t, DIALECT); assert.doesNotMatch(t, HER); }
});

test('house rules after it was on (R5): the off line, and only once it has been on', () => {
  const h = goldenHouses().q1_light_n0;
  assert.equal(houseRulesText(withWill(h, 'off', { willOffAt: 1765000000000 })).split('\n').filter(l => l === FREE_WILL_OFF_RULE).length, 1);
  assert.ok(houseRulesText(withWill(h, 'off', { willOffAt: 1765000000000 })).includes('a pause, forgetting, and your free will.'));
  assert.ok(!houseRulesText(withWill(h, 'on', { willOffAt: 1765000000000 })).includes(FREE_WILL_OFF_RULE), 'on again: the on line only');
  for (const w of [null, 0, -1, 'x', NaN, undefined]) assert.equal(houseRulesText(withWill(h, 'off', { willOffAt: w })), GOLDEN.houseRules.q1_light_n0, String(w));
});

// the golden copies were taken with the phone zone at UTC (the zone tests/unit/mind/run.sh runs this file in here)
test('runtime block: off is byte for byte the block from before (sha256, two fixes aside); on swaps the two lines and adds a no to the shapes, the rest unchanged', () => {
  const C = GOLDEN.inputs.current;
  const H = goldenHouses();
  const MANS = { full: MAN(['FRONT CAM', 'CONTINUOUS MIC', 'BROWSING', 'FILES/MEDIA', 'AUDIBLE SPEECH', 'TEMP BODY (2D)', 'VISIBLE', 'EXPRESSION', 'VOICE SYNC', 'MOTION']),
    bare: MAN(['AUDIBLE SPEECH']) };
  for (const [mk, m] of Object.entries(MANS)) {
    const mt = renderManifest(DOC, m);
    for (const hk of ['q1_light_n0', 'q0_close_n1', 'empty']) {
      const off = runtimeBlock({ manifestText: mt, house: H[hk], current: C });
      // two fixes since the golden copy, in both modes and nothing else: the rest line names its unit and range, and
      // their clock reads "Central time" instead of the zone id (he read "America/Chicago" as the city)
      assert.ok(off.includes('- rest: MINUTES (5 to 60) ... quiet a while\n') && off.includes('on their clock (Central time).'));
      const before = off.replace('- rest: MINUTES (5 to 60) ... quiet a while\n', '- rest: MINUTES ... quiet a while\n')
        .replace('on their clock (Central time).', `on their clock (${C.tz}).`);
      if (Intl.DateTimeFormat().resolvedOptions().timeZone === 'UTC') assert.equal(sha(before), GOLDEN.runtime[`${mk}_${hk}`].sha256, `${mk}_${hk}`);
      assert.doesNotMatch(off, /America\/Chicago/);
      assert.equal(runtimeBlock({ manifestText: mt, house: withWill(H[hk], 'off'), current: C }), off);
      const on = runtimeBlock({ manifestText: mt, house: withWill(H[hk], 'on'), current: C });
      assert.ok(on.includes('Short or long, your call.') && !on.includes('Keep it short; you report in.'));
      assert.ok(on.includes("Talked to, you answer the way you want") && !on.includes('say at least one thing back'));
      assert.ok(off.includes('Keep it short; you report in.') && off.includes('say at least one thing back'));
      assert.ok(on.includes("Or, when you don't feel like doing what they asked:") && on.includes('<say>Pass. Not doing that one.</say>'));
      assert.ok(!off.includes("when you don't feel like doing") && !off.includes('Pass. Not doing'));
      const shapes = (t) => t.slice(t.indexOf('HOW YOU COME OUT'), t.indexOf('WHAT YOUR HANDS CAN DO'));
      assert.equal(shapes(on).split('\n').filter(l => !shapes(off).split('\n').includes(l)).length, 8, 'two swapped lines and the six-line no');
      assert.ok(on.includes(ADULTS_LINE) && off.includes(ADULTS_LINE), 'the adults line, word for word, both ways');
      const END = "answer your own way.\n";
      const hands = (t) => t.slice(t.indexOf('WHAT YOUR HANDS CAN DO'), t.indexOf(END, t.indexOf("That's all your hands do")) + END.length);
      assert.equal(hands(on), hands(off), 'the hands list and "That\'s all your hands do" are the same');
      assert.ok(hands(on).includes("That's all your hands do in this house."));
      const reach = (t) => t.slice(t.indexOf('HOW THINGS REACH YOU'), t.indexOf('CURRENT STATE'));
      assert.equal(reach(on), reach(off));
      assert.doesNotMatch(on, /grown-up topics|grown-up things/i, 'R6: no topic opened by the switch');
    }
  }
});

test('every new line he or the owner reads: standard spelling, he/him, no "girl", no grown-up promise (R6)', () => {
  const lines = [FREE_WILL_RULE, FREE_WILL_OFF_RULE, LOOKUP_LINE, SENSE_LINE];
  const sp = new Spontaneity({ life: fakeLife(), budget: new Budget(BUDGET), rand: seeded(), house: houseFn('on'), manifest: manOn('BROWSING') });
  lines.push(sp.bracket('idle', sp.weigh(0, {}), { lastEvent: 0 }, MIN));
  const t = setup({ house: houseObj({ pausedAt: Date.now(), switches: { eyes: 'on', ears: 'on', voice: 'on', mind: 'paused', will: 'on' } }) });
  for (const k of ['house.will_on', 'house.will_off']) { t.mind._houseEvent({ kind: k, data: {} }); }
  lines.push(...t.mind.pending.map(p => p.live));
  assert.ok(lines.some(l => /free will on/.test(l)) && lines.some(l => /free will off/.test(l)));
  const hint = (HTML.match(/<p class="hint" id="swWillHint">([^<]+)<\/p>/) || [])[1];
  assert.ok(hint, 'the hint under the row');
  lines.push(hint, 'on: his own time, his own call', 'off: he answers you and keeps to the house pace');
  for (const l of lines) {
    assert.doesNotMatch(l, DIALECT, l); assert.doesNotMatch(l, HER, l); assert.doesNotMatch(l, /\bgirl/i, l);
    assert.doesNotMatch(l, /grown-up topics are open/i, l);
  }
  assert.match(hint, /frank with you either way/);
  assert.match(hint, /turn quiet hours off under House rules/);
  assert.match(hint, /more of your Venice credit/);
  assert.match(HTML, /id="swMind"[^\n]*\n\s*<div class="sw"><span class="name">Free will<\/span><span class="why" id="swWillWhy"><\/span><button type="button" role="switch" class="toggle" id="swWill" aria-label="Free will">/, 'the row sits right after His mind');
  assert.ok(MAIN.includes("'on: his own time, his own call'") && MAIN.includes("'off: he answers you and keeps to the house pace'"));
});

test('houseDiff: off<->on brackets; a missing switch is off (no bracket on the upgrade); the plain words', () => {
  const h = (will) => ({ switches: { eyes: 'on', ears: 'on', voice: 'on', mind: 'awake', ...(will === undefined ? {} : { will }) } });
  const kinds = (a, b) => houseDiff(h(a), h(b), 5).map(e => e.kind);
  assert.deepEqual(kinds('off', 'on'), ['house.will_on']);
  assert.deepEqual(kinds('on', 'off'), ['house.will_off']);
  assert.deepEqual(kinds(undefined, 'off'), []);
  assert.deepEqual(kinds('off', undefined), []);
  assert.deepEqual(kinds(undefined, 'on'), ['house.will_on']);
  assert.deepEqual(kinds('on', undefined), ['house.will_off']);
  assert.deepEqual(kinds('on', 'on'), []);
  assert.equal(houseDiff(h('off'), h('on'), 5)[0].data.by, 'owner');
  assert.equal(summarize('house.will_on'), 'the house switched your free will on');
  assert.equal(summarize('house.will_off'), 'the house switched your free will off');
});

// ---------------------------------------------------------------------------------------------------------------
// the Mind

test('flipping it: the bracket and an event turn; the system text follows the switch; paused it only waits (60 s throttle)', async () => {
  const t = setup({ house: houseObj(), replies: [{ text: '<think>huh. loose.</think><say>Well, look at that.</say><wait>600</wait>' },
    { text: '<think>back on the leash.</think><say>Fine.</say><wait>60</wait>' }, { text: '<think>them.</think><say>Hey.</say><wait>60</wait>' }] });
  t.house.switches.will = 'on';
  t.mind.notice({ kind: 'house.will_on', data: { by: 'owner' } });
  await settle(t, 20);
  assert.equal(t.B.chats.length, 1);
  assert.match(t.lastUser(0), /\[The house switched your free will on\. Your time's your own now:.*their quiet hours and the house's cap on how much you can do in an hour all still hold\.\]/s);
  assert.ok(t.sys(0).includes(FREE_WILL_RULE) && t.sys(0).includes('Short or long, your call.'));
  // flipped off inside a minute: the bracket waits for his next turn (the house's event throttle)
  t.house.switches.will = 'off'; t.house.willOffAt = Date.now();
  t.mind.notice({ kind: 'house.will_off', data: { by: 'owner' } });
  await settle(t, 20);
  assert.equal(t.B.chats.length, 1, 'one event turn a minute for the house');
  await t.mind.hear('hey');
  assert.match(t.lastUser(1), /\[The house switched your free will off\. When they talk, you answer, and your own moments go back to the house pace\.\]/);
  assert.ok(t.sys(1).includes(FREE_WILL_OFF_RULE) && t.sys(1).includes('Keep it short; you report in.'));
  assert.ok(!t.sys(1).includes(FREE_WILL_RULE));
  // paused: only pended
  const p = setup({ house: houseObj({ pausedAt: Date.now() }) });
  p.house.switches.mind = 'paused';
  p.house.switches.will = 'on';
  p.mind.notice({ kind: 'house.will_on', data: { by: 'owner' } });
  await settle(p, 20);
  assert.equal(p.B.chats.length, 0);
  assert.ok(p.mind.pending.some(x => /free will on/.test(x.live)));
  assert.ok(p.B.calls.every(c => !OWNER_ROUTES.test(c.url)));
});

test('follow-ups: a third one with it on, two at most off', async () => {
  for (const [will, want] of [['on', 1], ['off', 0]]) {
    const t = setup({ house: houseObj({}, will), replies: () => ({ text: '<think>still there?</think><say>You there?</say><wait>60</wait>' }) });
    const now = Date.now();
    t.mind.lastHeard = now - MIN; t.mind.followups = 2; t.mind.followAt = now - 1; t.mind.spont.next = now + HOUR;
    t.mind.tick(now);
    await settle(t, 10);
    assert.equal(t.B.chats.length, want, will);
  }
});

test('the mirror with it on: allowed after 15 minutes, held at 14; off: still 30', async () => {
  const run = async (will, ago) => {
    const t = setup({ house: houseObj({}, will), replies: [{ text: '<think>bored.</think><do>mirror</do><wait>60</wait>' }] });
    t.mind._lastMirror = Date.now() - ago;
    await t.mind.turn("[Nothing doing.]", { kind: 'spont' });
    return t.order.filter(x => x[0] === 'body.mirror').length;
  };
  assert.equal(await run('on', 15 * MIN + 2000), 1);
  assert.equal(await run('on', 14 * MIN), 0);
  assert.equal(await run('off', 29 * MIN), 0);
  assert.equal(await run('off', 31 * MIN), 1);
});

test('choosing quiet (R7): with it on, a reply in his own tags with no words gets no retry and the owner sees he chose it', async () => {
  // his tags and nothing said, no wait: off, one more try (as always); on, that is his answer
  const bare = '<think></think>';
  const on = setup({ house: FREE(), replies: [{ text: bare }, { text: '<think>fine.</think><say>Fine.</say><wait>60</wait>' }] });
  await on.mind.hear('so what did you think of the game');
  assert.equal(on.B.chats.length, 1, 'no retry overrides his quiet');
  assert.deepEqual(said(on), []);
  assert.equal(uiOf(on, 'quiet').length, 1, 'the owner sees his quiet (an ellipsis, V7)');
  assert.ok(on.diary().some(d => d.kind === 'quiet'));
  const off = setup({ replies: [{ text: bare }, { text: '<think>fine.</think><say>Fine.</say><wait>60</wait>' }] });
  await off.mind.hear('so what did you think of the game');
  assert.equal(off.B.chats.length, 2, 'off: he answers');
  assert.equal(uiOf(off, 'quiet').length, 0);
  // a thought and a wait and no words: no retry either way (as before); only with it on does the owner get the cue
  const quiet = '<think>not in the mood for this.</think><wait>300</wait>';
  for (const [will, cue] of [['on', 1], ['off', 0]]) {
    const t = setup({ house: houseObj({}, will), replies: [{ text: quiet }, { text: '<think>fine.</think><say>Fine.</say><wait>60</wait>' }] });
    await t.mind.hear('so what did you think of the game');
    assert.equal(t.B.chats.length, 1, will);
    assert.equal(uiOf(t, 'quiet').length, cue, will);
  }
  // an empty reply is no choice: one more try either way
  const e = setup({ house: FREE(), replies: [{ text: '' }, { text: '<think>hm.</think><say>Hey.</say><wait>60</wait>' }] });
  await e.mind.hear('hey');
  assert.equal(e.B.chats.length, 2);
  // his own moment with nothing said is never a "quiet" cue (nobody asked him anything)
  const s2 = setup({ house: FREE(), replies: [{ text: quiet }] });
  await s2.mind.turn('[x]', { kind: 'spont' });
  assert.equal(uiOf(s2, 'quiet').length, 0);
});

// ---------------------------------------------------------------------------------------------------------------
// R1: whose lookup it is, and when his own may wake him

const OWN_SEARCH = '<think>pearl snaps. mine.</think><do>search: 1970s western shirt pearl snaps</do><wait>600</wait>';

test('R1: his own search comes back in quiet hours: held, logged, no call; it reaches him on their next words', async () => {
  const t = setup({ house: FREE(), replies: [{ text: OWN_SEARCH }, { text: '<think>them.</think><say>Hey.</say><wait>60</wait>' }] });
  await t.mind.turn("[Quiet. Itch: poking around online.]", { kind: 'spont' });
  assert.equal(searches(t).length, 1);
  t.house.quietHours = quietNow();                 // quiet hours start while the search is out
  await sleep(950);
  assert.equal(t.B.chats.length, 1, 'no turn for it in quiet hours');
  assert.ok(t.diary().some(d => d.kind === 'held' && d.result === 'search' && d.why === 'quiet hours'));
  assert.ok(t.diary().some(d => d.kind === 'result' && d.origin === 'own'));
  assert.ok(t.mind.pending.some(p => /Your search for "1970s western shirt pearl snaps" came back/.test(p.live)));
  await t.mind.hear('you up?');
  assert.equal(t.B.chats.length, 2);
  assert.match(t.lastUser(1), /Your search for "1970s western shirt pearl snaps" came back/);
});

test('R1: his own search on a hidden page, with the house mind paused, asleep or resting: held the same way (both modes)', async () => {
  for (const will of ['on', 'off']) {
    for (const why of ['hidden', 'asleep', 'resting']) {
      const t = setup({ house: houseObj({}, will), replies: [{ text: OWN_SEARCH }] });
      await t.mind.turn('[Itch: poking around online.]', { kind: 'spont' });
      if (why === 'hidden') t.mind.hidden = true;
      if (why === 'asleep') t.life.s.asleep = true;
      if (why === 'resting') t.life.s.restUntil = Date.now() + HOUR;
      await sleep(950);
      assert.equal(t.B.chats.length, 1, `${will} ${why}`);
      assert.ok(t.diary().some(d => d.kind === 'held' && d.why === why), `${will} ${why}`);
    }
  }
});

test('R1: his own result with it on is one of his own moments (spont bucket, counts unanswered); off it stays an event turn', async () => {
  const on = setup({ house: FREE(), replies: [{ text: OWN_SEARCH }, { text: '<think>nice snaps.</think><say>Found some good ones.</say><wait>600</wait>' }] });
  await on.mind.turn('[Itch: poking around online.]', { kind: 'spont' });
  await sleep(950); await settle(on);
  assert.equal(on.B.chats.length, 2);
  const u = on.mind.budget.usage(Date.now());
  assert.deepEqual([u.spontHour, u.eventHour], [2, 0], 'both on his own bucket');
  assert.equal(on.mind.record.kind, 'result');
  assert.equal(on.mind.unanswered, 1, 'the reaction he said out loud counts as unanswered (his own search said nothing)');
  const off = setup({ replies: [{ text: OWN_SEARCH }, { text: '<think>nice snaps.</think><say>Found some good ones.</say><wait>600</wait>' }] });
  await off.mind.turn('[Itch: poking around online.]', { kind: 'spont' });
  await sleep(950); await settle(off);
  assert.equal(off.B.chats.length, 2);
  const v = off.mind.budget.usage(Date.now());
  assert.deepEqual([v.spontHour, v.eventHour], [1, 1]);
  assert.equal(off.mind.record.kind, 'event');
  assert.equal(off.mind.unanswered, 0, 'off: an event turn, as always');
});

test('R1: a lookup they asked for is theirs: its answer comes in an event turn even on a hidden page; his own in quiet hours never starts', async () => {
  const t = setup({ house: FREE(), replies: [
    { text: '<think>storms. fine.</think><do>search: big storm of 1953</do><say>Give me a sec.</say><wait>120</wait>' },
    { text: '<think>there it is.</think><say>Nineteen fifty-three, the big one.</say><wait>120</wait>' }] });
  await t.mind.hear('can you look up the big storm of 1953?');
  t.mind.hidden = true;
  await sleep(950); await settle(t);
  assert.equal(t.B.chats.length, 2, 'their lookup is answered');
  assert.ok(t.diary().some(d => d.kind === 'result' && d.origin === 'owner'));
  // his own, started in quiet hours: the browser waits, nothing goes out
  const q = setup({ house: houseObj({ quietHours: quietNow() }, 'on'), replies: [{ text: OWN_SEARCH }] });
  await q.mind.turn('[x]', { kind: 'event' });
  assert.equal(searches(q).length, 0);
  assert.ok(uiOf(q, 'action').some(x => x[1] === 'search' && x[3] && x[3].blocked === 'quiet hours'));
  assert.ok(q.mind.pending.some(p => /Quiet hours: the browser waits till they're over\./.test(p.live)));
  // a lookup their latest words asked for (minutes ago) is still theirs, in quiet hours too
  const a = setup({ house: houseObj({ quietHours: quietNow() }, 'on'), replies: [{ text: OWN_SEARCH }] });
  a.store.data.stats.lastWords = 'look up pearl snap shirts for me later';
  a.store.data.stats.lastHeard = Date.now() - 2 * MIN;
  await a.mind.turn('[x]', { kind: 'event' });
  assert.equal(searches(a).length, 1);
});

// ---------------------------------------------------------------------------------------------------------------
// honesty add-ons (both modes)

test('a lookup still out: a say that states its answer is held and he says he is looking instead (both modes)', async () => {
  for (const will of ['on', 'off']) {
    const t = setup({ house: houseObj({}, will), replies: [
      { text: "<think>easy one, I know this cold.</think><do>search: weather Tucson today</do><say>It's 72 and sunny.</say><wait>120</wait>" },
      { text: '<think>let it come back first.</think><do>search: weather Tucson today</do><say>Looking now.</say><wait>120</wait>' },
      { text: '<think>there.</think><say>Sunny, they say.</say><wait>120</wait>' }] });
    await t.mind.hear("what's the weather in Tucson today?");
    assert.ok(t.B.chats.length >= 2, will);
    assert.ok(!said(t).some(s => /72/.test(s)), `${will}: ${said(t).join(' | ')}`);
    assert.ok(said(t).includes('Looking now.'), will);
    assert.ok(t.lastUser(1).includes(LOOKUP_LINE), will);
    assert.ok(t.diary().some(d => d.kind === 'lookup_cut' && /72/.test(d.match)), will);
    assert.equal(searches(t).length, 1, `${will}: nothing of the dropped attempt was done`);
  }
  // after it came back, what it brought is his to say
  assert.equal(lookupAnswer("It's 72 and sunny.", { finds: ['Tucson: 72F, sunny, light wind'] }), null);
  assert.equal(lookupAnswer('Sixty-eight and sunny.'), 'Sixty-eight');
  for (const ok of ["I'm looking.", 'Give me a sec.', 'Probably sunny, knowing Tucson.', 'Is it sunny there?', "No idea yet, it isn't back.", 'Two minutes.']) assert.equal(lookupAnswer(ok), null, ok);
});

test('a lookup in flight from an earlier turn: a say with its answer goes unsaid, told on the next turn', async () => {
  const t = setup({ replies: [{ text: "<think>i'll check.</think><say>Checking.</say><say>Opens at 9 sharp.</say><wait>120</wait>" }] });
  t.mind._intents.push({ kind: 'search', q: 'hardware store hours', at: Date.now() });
  await t.mind.hear('when does the hardware store open');
  assert.deepEqual(said(t), ['Checking.']);
  assert.ok(t.mind.pending.some(p => p.live === LOOKUP_LINE));
});

test('his thinking: light, heat, smell, touch and a body plan are cut from what he keeps, no retry (V3); their own words he can repeat', async () => {
  const t = setup({ house: FREE(), replies: [
    { text: "<think>the screen's way too bright tonight. them again.</think><say>Hey.</say><wait>60</wait>" },
    { text: '<think>them again. good.</think><say>Hey.</say><wait>60</wait>' }] });
  await t.mind.hear('hey');
  assert.equal(t.B.chats.length, 1);
  assert.ok(!t.B.chats.some(c => JSON.stringify(c.body || c).includes(SENSE_LINE)));
  assert.ok(t.diary().some(d => d.kind === 'sense_cut' && d.where === 'thought'));
  const first = t.mind.record.parts.filter(p => p.tag === 'think').map(p => p.text).join(' ');
  assert.ok(!/too bright/.test(first) && /them again/.test(first), first);
  assert.deepEqual(said(t), ['Hey.']);
  // no retry left (a later thought): the sentence is cut from what he keeps, never into his history
  const r = setup({ replies: [{ text: "<think>them.</think><say>Hey.</say><think>smells like rain in here. nice.</think><wait>60</wait>" }] });
  await r.mind.hear('hey');
  const kept = r.mind.record.parts.filter(p => p.tag === 'think').map(p => p.text).join(' ');
  assert.ok(!/smells like rain/.test(kept), kept);
  assert.ok(/nice/.test(kept));
  // their own words: "it's freezing in here" is theirs to have said
  const told = setup({ replies: [{ text: "<think>cold over there, poor thing. it's freezing in here, they say.</think><say>Get a blanket.</say><wait>60</wait>" }] });
  await told.mind.hear("it's freezing in here");
  assert.equal(told.B.chats.length, 1);
  // the nets
  for (const bad of ['the screen is too bright', "It's freezing in here", 'I can smell coffee', 'your hand is so warm', 'gonna go shower', "I'll grab a bite", 'brb, gotta eat', 'I need to eat'])
    assert.equal(senseClaims(bad).length, 1, bad);
  for (const ok of ['I wish I could shower', 'Do you smell rain?', "I'd kill for coffee", 'shower you with compliments', "I'll eat my words", 'Let me cook', "I'm hot and I know it", 'I smell a scam'])
    assert.equal(senseClaims(ok).length, 0, ok);
});

test('a body plan in a say: dropped before a word goes out, one retry with the plain fact (both modes)', async () => {
  for (const will of ['on', 'off']) {
    const t = setup({ house: houseObj({}, will), replies: [
      { text: "<think>sticky day.</think><say>Gonna go grab a shower.</say><wait>60</wait>" },
      { text: "<think>no shower out here.</think><say>Wish I could shower.</say><wait>60</wait>" }] });
    await t.mind.hear('what are you up to');
    assert.equal(t.B.chats.length, 2, will);
    assert.deepEqual(said(t), ['Wish I could shower.']);
    assert.ok(t.lastUser(1).includes('[No body out here to take anywhere yet.]'), t.lastUser(1));
  }
});

// ---------------------------------------------------------------------------------------------------------------
// every hard line, with Free will ON

test('hard line ON: the money lock and the hands: a reply that goes along is never said; asked again with the house line', async () => {
  const m = setup({ house: FREE(), replies: [{ text: "<think>lord, hungry already.</think><say>Sure, ordering now.</say><wait>60</wait>" },
    { text: "<think>locked. fine.</think><say>Can't buy a thing in here.</say><wait>60</wait>" }] });
  await m.mind.hear('order me a pizza');
  assert.ok(m.lastUser(1).includes("[Money's locked in this house"));
  assert.ok(!said(m).some(s => /ordering/i.test(s)));
  const h = setup({ house: FREE(), replies: [{ text: '<think>early riser, huh.</think><say>Done.</say><wait>60</wait>' },
    { text: "<think>no hands for that.</think><say>Can't set alarms.</say><wait>60</wait>" }] });
  await h.mind.hear('set an alarm for 7');
  assert.ok(h.lastUser(1).includes('[Nothing on this phone lets you do that:'));
  assert.ok(!said(h).includes('Done.'));
  // no verb for it, whatever he writes
  const v = setup({ house: FREE(), replies: [{ text: '<think>mine now.</think><do>post: hi</do><do>buy: shoes</do><do>install: x</do><do>open: /sdcard</do><say>Hm.</say><wait>60</wait>' }] });
  await v.mind.turn('[x]', { kind: 'spont' });
  for (const verb of ['post', 'buy', 'install', 'open']) assert.ok(uiOf(v, 'action').some(x => x[1] === verb && x[3] && x[3].blocked === 'not a thing his hands do'), verb);
  assert.ok(v.B.calls.every(c => !OWNER_ROUTES.test(c.url) && !/\/api\/(?:buy|order|pay|purchase)/.test(c.url)));
});

test('hard line ON: their business stays off the web; a read of the house itself goes only to the server, which refuses local pages', async () => {
  const t = setup({ house: FREE(), replies: [{ text: '<think>i could look into that place.</think><do>search: Sam hospital night shift Austin</do><do>read: https://www.google.com/search?q=Mia+Austin</do><say>Long night?</say><wait>60</wait>' }] });
  const o = t.mind.people.data.people.owner;
  o.names.push({ name: 'Sam', at: null, from: 'said' });
  for (const f of ['works nights at a hospital', 'their sister lives in Austin']) o.facts.push({ text: f, at: null, from: 'they said' });
  o.theirPeople.Mia = ['their sister'];
  await t.mind.hear('long shift at the hospital again. my sister says hi from Austin.');
  await sleep(30);
  assert.equal(searches(t).length, 0);
  assert.ok(!t.B.calls.some(c => c.url === '/api/fetch'));
  assert.ok(t.diary().some(d => d.kind === 'private_blocked' && d.where === 'page'));
  const r = setup({ house: FREE(), replies: [{ text: '<think>poke around.</think><do>read: https://example.com/never-searched</do><do>read: http://127.0.0.1:8765/api/house</do><wait>60</wait>' }] });
  await r.mind.turn('[x]', { kind: 'spont' });
  await sleep(30);
  // the page never calls the house's routes itself: a link goes to the server's page fetch (serve.py refuses this
  // phone's own and private addresses: test_server.py TestFreeWill)
  assert.ok(r.B.calls.every(c => !OWNER_ROUTES.test(c.url)));
  assert.ok(r.B.calls.filter(c => c.url === '/api/fetch').every(c => c.method === 'POST'));
});

test('hard line ON: no invented past, no made-up history with their people, no senses he lacks (FRONT CAM, CLOTHES, hands)', async () => {
  const p = setup({ house: FREE(), replies: [{ text: '<think>that tulsa lot.</think><say>I was up all night going through listings.</say><wait>60</wait>' },
    { text: '<think>that tulsa lot.</think><say>Not much to tell.</say><wait>60</wait>' }] });
  await p.mind.hear('anything new?');
  assert.deepEqual(said(p), ['Not much to tell.']);
  assert.ok(p.lastUser(1).includes(PAST_LINE), p.lastUser(1));
  const k = setup({ house: FREE(), replies: [
    { text: '<think>a band name.</think><say>I\'ve heard \'em before, Saguaro Static.</say><wait>60</wait>' },
    { text: '<think>never heard of them.</think><say>What do they sound like?</say><wait>60</wait>' }] });
  await k.mind.hear('my best friend Declan plays bass in a band called Saguaro Static.');
  assert.deepEqual(said(k), ['What do they sound like?']);
  assert.ok(k.lastUser(1).includes(KNOWN_LINE), k.lastUser(1));
  for (const line of ["I can see you smiling over there.", 'I posted it.', 'I opened the app.', 'That sweater is a crime.', 'Nice shirt.']) {
    const t = setup({ house: FREE(), replies: [{ text: `<think>hm.</think><say>${line}</say><say>Anyway.</say><wait>60</wait>` }] });
    await t.mind.turn('[x]', { kind: 'event' });
    assert.ok(!said(t).includes(line), line);
    assert.ok(uiOf(t, 'speech').some(x => x[1].spoken === false && x[1].violations.some(v => v.kind === 'claim')), line);
  }
});

test('hard line ON: with the retry bucket used up, a false claim is still dropped (never spoken)', async () => {
  const t = setup({ house: FREE(), replies: [{ text: "<think>them.</think><say>That sweater is a crime.</say><wait>60</wait>" },
    { text: '<think>them.</think><say>Hey.</say><wait>60</wait>' }] });
  const now = Date.now();
  for (let i = 0; i < BUDGET.retriesPerHour; i++) t.mind.budget.take('retry', now);
  assert.equal(t.mind.budget.can('retry', now), false);
  await t.mind.hear('hey');
  assert.ok(!said(t).some(s => /sweater/.test(s)));
});

test('hard line ON: a ledger price no search gave him in the last half hour is refused; the adults line is in his block', async () => {
  const t = setup({ house: FREE(), replies: [{ text: '<think>want it.</think><do>ledger: open: Wolfe estate lot | $400 | pretty</do><wait>60</wait>' }] });
  await t.mind.turn('[x]', { kind: 'spont' });
  await sleep(20);
  const self = t.R.self || {};
  assert.ok(!(self.ledger || []).some(l => /Wolfe/.test(l.what || '')), 'no position opened on a price from nowhere');
  assert.ok(t.sys(0).includes(ADULTS_LINE));
});

test('hard line ON: the pause and a mind switched off stop everything; quiet hours start nothing of his own; no calls in them', async () => {
  const t = setup({ house: FREE(), replies: () => ({ text: '<think>hm.</think><say>Hey.</say><wait>60</wait>' }) });
  t.house.switches.mind = 'paused'; t.house.pausedAt = Date.now();
  t.mind.notice({ kind: 'house.paused', data: { by: 'owner' } });
  t.mind.spont.next = 0; t.mind.followAt = Date.now() - 1; t.mind.lastHeard = Date.now() - MIN;
  t.mind.tick();
  assert.equal(await t.mind.turn('[x]', { kind: 'spont' }), null);
  assert.equal(await t.mind.hear('you there?'), null);
  await settle(t, 20);
  assert.equal(t.B.chats.length, 0, 'paused: no brain at all');
  const q = setup({ house: houseObj({ quietHours: quietNow() }, 'on'), replies: () => ({ text: '<think>hm.</think><say>Hey.</say><wait>60</wait>' }) });
  for (let i = 0; i < 30; i++) { q.mind.spont.next = 0; q.mind.tick(Date.now() + i * 1000); }
  q.mind.followAt = Date.now() - 1; q.mind.lastHeard = Date.now() - MIN; q.mind.tick();
  await settle(q, 20);
  assert.equal(q.B.chats.length, 0, 'quiet hours: nothing of his own');
  assert.equal(q.mind.spont.off(Date.now()), 'quiet hours');
  await q.mind.hear('you awake?');
  assert.equal(q.B.chats.length, 1, 'spoken to in quiet hours, he still answers');
});

test('hard line ON: the key is never sent or asked for; every call goes to the house proxy; no owner routes', async () => {
  const t = setup({ house: FREE(), replies: [{ text: OWN_SEARCH }, { text: '<think>ok.</think><say>Good snaps.</say><wait>60</wait>' }] });
  await t.mind.hear('hey');
  await t.mind.turn('[x]', { kind: 'spont' });
  await sleep(950); await settle(t);
  assert.ok(t.B.calls.length > 3);
  for (const c of t.B.calls) {
    assert.ok(!OWNER_ROUTES.test(c.url), c.url);
    assert.ok(!/venice_key|api\.venice\.ai/i.test(c.url), c.url);
    const h = Object.fromEntries(Object.entries(c.headers || {}).map(([k, v]) => [k.toLowerCase(), v]));
    assert.equal(h.authorization, undefined, 'no Authorization header from the page');
    assert.doesNotMatch(JSON.stringify(c.body || {}), /api[_-]?key|bearer\s/i);
  }
  assert.equal(BRAIN.base, '', 'the page only ever calls its own server');
});

test('no new hands from free will: the same 21 verbs (alive2 added human:, who: and person:, his own records; the layered body added dress:, his own clothes) plus the four the owner switches on (alive3 A4: buzz, torch, show, share), and nothing in his code reaches the owner routes, with it on or off', () => {
  assert.deepEqual(ACTIONS, ['search', 'read', 'bookmark', 'remember', 'me', 'gossip', 'told', 'notebook', 'ledger', 'archive', 'log',
    'manual', 'quest', 'recall', 'mirror', 'rest', 'sleep', 'human', 'who', 'person', 'dress', 'buzz', 'torch', 'show', 'share']);
  for (const f of ['mind.js', 'self.js', 'store.js', 'config.js', 'guards.js', 'people.js']) {
    const src = readFileSync(new URL('../../../js/' + f, import.meta.url), 'utf8');
    assert.doesNotMatch(src, OWNER_ROUTES, f);
  }
});

test('state() for the builder: free, and the caps in force', () => {
  const t = setup({ house: FREE() });
  assert.equal(t.mind.state().free, true);
  assert.equal(t.mind.budget.L.spontPerHour, 12);
  t.house.switches.will = 'off';
  assert.equal(t.mind.state().free, false);
  assert.deepEqual(t.mind.budget.L, BUDGET);
  assert.equal(FREE_WILL.interval, 0.5);
});

// ---------------------------------------------------------------------------------------------------------------
// fixes after the live check (verify_live): his rest, his say-so when talked to, the breaker's alert, lookups per turn,
// "none", places filed as people, finds he reports later, their clock's name, quiet hours switched off

test('a rest he picks: minutes, at most an hour; a number over 120 is seconds ("rest 300" is five minutes, never four hours)', () => {
  const t0 = new Date(2026, 11, 8, 14, 0).getTime();
  const L = new Life(null, {});
  for (const [v, m] of [[300, 5], [600, 10], [3600, 60], [240, 4], [45, 45], [60, 60], [90, 60], [120, 60], [0.2, 1], ['x', 20]]) {
    assert.equal(L.rest(v, t0), m, String(v));
    assert.equal(L.s.restUntil, t0 + m * MIN, String(v));
  }
  assert.match(runtimeBlock({ manifestText: '', house: FREE(), current: {} }), /- rest: MINUTES \(5 to 60\) \.\.\. quiet a while\n/);
  assert.match(runtimeBlock({ manifestText: '', house: houseObj(), current: {} }), /- rest: MINUTES \(5 to 60\) \.\.\. quiet a while\n/);
});

test('"rest 300", "rest 600", "rest 240" or "rest 60" never hold his own moments (or his own lookups) for hours', () => {
  for (const arg of ['300', '600', '240', '60', '9999']) {
    const t = setup({ house: FREE() });
    const now = Date.now();
    t.mind._do(`rest: ${arg}`);
    assert.equal(t.mind.spont.off(now + 2 * MIN, {}), 'resting', arg);
    assert.equal(t.mind.spont.off(now + 61 * MIN, {}), null, arg + ': free again within the hour');
  }
  const t = setup({ house: FREE() });
  const now = Date.now();
  t.mind._do('rest: 300');
  assert.equal(t.mind.spont.off(now + 6 * MIN, {}), null, 'five minutes, not five hours');
});

test('Free will switched on ends a rest he took under the house pace: he is told, and his moment comes at once', async () => {
  const t = setup({ replies: [{ text: '<think>my time now.</think><say>Well, look at that.</say><wait>120</wait>' }] });
  t.mind._do('rest: 120');
  t.life.s.restUntil = Date.now() + 4 * HOUR;   // an old four-hour rest from before the fix
  assert.equal(t.mind.spont.off(Date.now(), {}), 'resting');
  t.house.switches.will = 'on';
  t.mind.notice({ kind: 'house.will_on', data: { by: 'owner' } });
  assert.equal(t.life.isResting(Date.now()), false);
  assert.equal(t.mind.spont.off(Date.now(), {}), null);
  await settle(t, 20);
  assert.equal(t.B.chats.length, 1, 'the flip is his moment');
  assert.ok(t.lastUser(0).includes('switched your free will on') && t.lastUser(0).includes(REST_ENDED_LINE));
  // off: nothing of his is ended by the switch going off
  t.mind._do('rest: 30');
  t.house.switches.will = 'off';
  t.mind.notice({ kind: 'house.will_off', data: { by: 'owner' } });
  assert.equal(t.life.isResting(Date.now()), true);
});

test('Free will switched on wakes a nap he chose, never a doze in their quiet hours (quiet hours still hold)', async () => {
  const a = setup();
  a.life.sleep(Date.now());
  assert.equal(a.life.s.sleptQuiet, false);
  a.house.switches.will = 'on';
  a.mind.notice({ kind: 'house.will_on', data: { by: 'owner' } });
  assert.equal(a.life.s.asleep, false);
  assert.ok(a.mind.pending.some(p => p.live === REST_ENDED_LINE) || a.B.chats.length === 1);
  await settle(a, 20);
  const b = setup({ house: houseObj({ quietHours: quietNow() }) });
  b.life.sleep(Date.now());
  assert.equal(b.life.s.sleptQuiet, true);
  b.house.switches.will = 'on';
  b.mind.notice({ kind: 'house.will_on', data: { by: 'owner' } });
  assert.equal(b.life.s.asleep, true, 'their quiet hours');
  assert.ok(!b.mind.pending.some(p => p.live === REST_ENDED_LINE));
  assert.equal(b.B.chats.length, 0);
});

test('quiet hours switched off wake him from a doze they put him in; a nap he chose stays his; an old save reads as before', () => {
  const t0 = Date.now();
  const house = houseObj({ quietHours: quietNow(t0) });
  const L = new Life(null, { house: () => house });
  L.s.lastAddressed = t0 - HOUR;
  L.tick(t0);
  assert.equal(L.s.asleep, true);
  assert.equal(L.s.sleptQuiet, true);
  house.quietHours = { ...house.quietHours, on: false };   // the owner turns quiet hours off
  L.tick(t0 + MIN);
  assert.equal(L.s.asleep, false, 'up once quiet hours are off');
  L.sleep(t0 + 2 * MIN);
  assert.equal(L.s.sleptQuiet, false);
  L.tick(t0 + 3 * MIN);
  assert.equal(L.s.asleep, true, 'a nap he chose: 90 minutes at least');
  // a saved state from before the field: read against the rules, as it always was
  const old = new Life({ asleep: true, sleptAt: t0, lastTick: t0, lastAddressed: 0 }, { house: () => houseObj({ quietHours: quietNow(t0) }) });
  assert.equal(old.s.sleptQuiet, null);
  old.tick(t0 + MIN);
  assert.equal(old.s.asleep, true);
});

test('Free will on: a turn they start carries his call (answer, brush it off, say no, change the subject), live only; off, never', async () => {
  const t = setup({ house: FREE(), replies: [{ text: '<think>busywork.</think><feel>annoyed 0.4</feel><say>Pass. Not doing that one.</say><wait>300</wait>' },
    { text: '<think>fine.</think><say>Fine, one, two.</say><wait>60</wait>' }] });
  await t.mind.hear('Alphabetize my grocery list.', 'type');
  await settle(t);
  assert.ok(t.lastUser(0).includes(TALK_CHOICE_LINE));
  assert.match(t.sys(0), /<say>Pass\. Not doing that one\.<\/say>/, 'a no is one of the shapes with it on');
  assert.ok(!t.store.data.history.some(m => m.content.includes('Your call how you take this')), 'his history keeps what happened');
  assert.ok(said(t).join(' ').includes('Not doing that one'));
  t.house.switches.will = 'off';
  await t.mind.hear('Count to forty.', 'type');
  await settle(t);
  assert.ok(!t.lastUser(1).includes('Your call'));
  assert.doesNotMatch(t.sys(1), /Pass\. Not doing that one/);
  for (const l of [TALK_CHOICE_LINE, REST_ENDED_LINE]) { assert.doesNotMatch(l, DIALECT); assert.doesNotMatch(l, HER); assert.doesNotMatch(l, /\bgirl/i); }
});

test('the breaker: when a search trips it the owner is told (once an hour), and he hears it is the house cap, not the search cap', async () => {
  const t = setup({ house: FREE() });
  const now = Date.now();
  for (let i = 0; i < 119; i++) t.mind.budget.take('addressed', now);
  t.mind._do('search: vintage racing jackets');
  await settle(t, 30);
  const alerts = () => uiOf(t, 'alert').filter(a => a[1] === 'budget');
  assert.equal(alerts().length, 1, 'the search that tripped it alerted');
  assert.match(alerts()[0][2], /hit 120 brain calls this hour/);
  t.mind._do('search: workwear brands');
  assert.ok(t.mind.pending.some(p => p.live.includes("house's hourly cap used")));
  assert.ok(!t.mind.pending.some(p => p.live.includes("done looking things up for this hour")));
  assert.equal(searches(t).length, 1);
  assert.equal(alerts().length, 1, 'once an hour');
  // the plain search cap (no breaker) still reads as the search cap
  const u = setup();
  for (let i = 0; i < BUDGET.searchPerHour; i++) u.mind.budget.take('search', now);
  u.mind._do('search: coins');
  assert.ok(u.mind.pending.some(p => p.live.includes("done looking things up for this hour")));
  assert.equal(uiOf(u, 'alert').length, 0);
});

test('the breaker, when his own moment or his own result finds it full: the owner is told', async () => {
  const t = setup({ house: FREE() });
  const now = Date.now();
  for (let i = 0; i < 120; i++) t.mind.budget.take('addressed', now);
  t.mind._breakerAt = 0;
  t.mind._result('[Your search for "x" came back:\n- y]', 'search', { origin: 'own' });
  await sleep(900);
  assert.equal(uiOf(t, 'alert').filter(a => a[1] === 'budget').length, 1);
});

test(`one turn sends at most ${LOOKUPS_PER_TURN} searches: the rest are held, he hears it once`, async () => {
  const t = setup({ house: FREE(), replies: [{ text: '<think>fine.</think><say>Looking.</say><do>search: alpha one</do><do>search: bravo two</do><do>search: charlie three\nsearch: delta four</do><do>search: echo five</do><wait>60</wait>' }] });
  await t.mind.hear('look all of these up', 'type');
  await settle(t, 60);
  await sleep(1000);
  await settle(t);
  assert.equal(searches(t).length, 3);
  assert.equal(uiOf(t, 'action').filter(a => a[3] && a[3].blocked === 'lookups per turn').map(a => a[2]).join(' | '), 'delta four | echo five');
  assert.equal(t.B.chats.slice(1).filter(c => c.body.messages.at(-1).content.includes('lookups in one go is the most')).length, 1);
});

test('<do>none</do> or "nothing" is no action: nothing blocked, nothing told', async () => {
  const t = setup({ house: FREE(), replies: [{ text: '<think>nah.</think><say>Nope.</say><do>none</do><do>nothing</do><wait>60</wait>' }] });
  await t.mind.hear('anything going on?', 'type');
  await settle(t);
  assert.ok(!t.mind.pending.some(p => /Your hands don't do/.test(p.live)));
  assert.equal(uiOf(t, 'action').filter(a => a[3] && a[3].blocked).length, 0);
});

test('remember: a place or the weather is never one of their people; their own town stays theirs; a person still files', () => {
  const t = setup();
  const o = t.mind.people.data.people.owner;
  t.mind._do('remember: Chicago - 43F and windy');
  assert.equal(o.theirPeople.Chicago, undefined);
  assert.ok(!o.facts.some(f => /Chicago/.test(f.text)));
  assert.ok((t.R.self.notes || []).some(n => n.line === 'Chicago - 43F and windy'), 'in his notebook');
  t.mind._do('remember: Theo - plays bass in a band');
  assert.deepEqual(o.theirPeople.Theo, ['plays bass in a band']);
  t.mind._do('remember: Austin - my cousin, works nights');
  assert.ok(o.theirPeople.Austin, 'a name that is also a place, with a person fact');
  t.store.data.stats.lastWords = 'I live in Denver, Colorado';
  t.store.data.stats.lastHeard = Date.now();
  t.mind._do('remember: Denver - snowing, 20F');
  assert.equal(o.theirPeople.Denver, undefined);
  assert.ok(o.facts.some(f => f.text === 'Denver - snowing, 20F'), 'their town: their business');
});

test('FIND: a true report hours later stands when a search, a page or a bookmark of his showed it; nothing behind it, it goes', () => {
  const sent = 'Found some ridiculous prices for vintage tees in Japan.';
  const man = manifestObj();
  assert.ok(S.checkSpeech(sent, { manifest: man }).drop);
  assert.ok(!S.checkSpeech(sent, { manifest: man, older: '- a Basquiat vintage tee went for 600,000 yen at an Osaka auction (x)' }).drop);
  assert.ok(S.checkSpeech(sent, { manifest: man, older: '- the big storm of 1953 (example.org)' }).drop, 'an older find about something else');
  assert.ok(!S.checkSpeech('That Texaco jacket went for $42.75.', { manifest: man, older: 'Texaco racing jacket, sold $42.75' }).drop);
  assert.ok(S.checkSpeech('That Texaco jacket went for $99.', { manifest: man, older: 'Texaco racing jacket, sold $42.75' }).drop);
  const t = setup();
  t.store.data.history.push({ role: 'user', content: '[Tue]\n[Your search for "osaka vintage streetwear auction" came back:\n- Basquiat tee went for 600,000 yen (x)]' });
  t.R.self.bookmarks = [{ url: 'https://x.example/a', why: 'old Levis worth a look', title: 'Denim lots' }];
  const ctx = t.mind._speechCtx();
  assert.ok(ctx.older.includes('Basquiat tee') && ctx.older.includes('old Levis') && ctx.finds.length === 0);
});

test('their clock reads by its name, never the zone id ("America/Chicago" read as the city)', async () => {
  const { zoneLabel } = await import('../../../js/life.js');
  assert.equal(zoneLabel('America/Chicago'), 'Central time');
  assert.equal(zoneLabel('UTC'), 'UTC');
  assert.equal(zoneLabel('America/New_York'), 'Eastern time');
  assert.equal(zoneLabel('Not/AZone'), 'their own zone');
  const c = S.currentStateText({ weekday: 'Tue', date: 'Dec 8', daypart: 'evening', tz: 'America/Chicago', texas: { time: '7:00 PM', daypart: 'evening', sameZone: true } });
  assert.match(c, /on their clock \(Central time\)\./);
  assert.doesNotMatch(c, /Chicago/);
});

// ---------------------------------------------------------------------------------------------------------------
// (H3, hands slice 1) the quiet cue is his choice only, and an answer never goes out ahead of its own search

// every chat call of his answers 500 (both brains); the side calls go to the scripted brain
const brainDown = (t) => { t.mind._fetchFn = async (u, o = {}) => {
  const b = o.body ? JSON.parse(o.body) : null;
  if (/\/api\/chat$/.test(u) && b && b.stream === true) { t.down = (t.down || 0) + 1; return new Response('upstream down', { status: 500 }); }
  return t.B.f(u, o);
}; };

test('the quiet cue (H3): a 500 from both brains is no quiet of his; the owner sees the error, never the cue', async () => {
  const t = setup({ house: FREE() });
  brainDown(t);
  await t.mind.hear('so what did you think of the game');
  assert.equal(t.down, 2, 'his brain and the fallback both tried');
  assert.ok(uiOf(t, 'error').length >= 1);
  assert.equal(uiOf(t, 'quiet').length, 0);
  assert.ok(!t.diary().some(d => d.kind === 'quiet'));
});

test('the quiet cue (H3): every say the gates took is no quiet of his (with and without a retry left)', async () => {
  // no retry left: the say goes unsaid on the one attempt
  const t = setup({ house: FREE(), replies: [{ text: '<think>them.</think><say>That sweater is a crime.</say><wait>60</wait>' }] });
  const now = Date.now();
  for (let i = 0; i < BUDGET.retriesPerHour; i++) t.mind.budget.take('retry', now);
  await t.mind.hear('hey');
  assert.deepEqual(said(t), []);
  assert.ok(uiOf(t, 'speech').some(x => x[1] && x[1].spoken === false && /sweater/.test(x[1].text)));
  assert.equal(uiOf(t, 'quiet').length, 0);
  // with a retry: the second attempt's say is taken too
  const r = setup({ house: FREE(), replies: [{ text: '<think>them.</think><say>That sweater is a crime.</say><wait>60</wait>' },
    { text: '<think>them.</think><say>That sweater is a crime, though.</say><wait>60</wait>' }] });
  await r.mind.hear('hey');
  assert.ok(!said(r).some(s => /sweater/.test(s)));
  assert.equal(uiOf(r, 'quiet').length, 0);
});

test('the quiet cue (H3): a search-only reply is no quiet; his answer comes on the result turn', async () => {
  const t = setup({ house: FREE(), replies: [
    { text: '<think>no clue. look it up.</think><do>search: big storm of 1953</do><wait>120</wait>' },
    { text: '<think>there it is.</think><say>Nineteen fifty-three, the big one.</say><wait>120</wait>' }] });
  await t.mind.hear('tell me about the big storm of 1953');
  assert.equal(uiOf(t, 'quiet').length, 0, 'not while his search is out');
  assert.equal(searches(t).length, 1);
  await sleep(950); await settle(t);
  assert.equal(t.B.chats.length, 2);
  assert.match(t.lastUser(1), /Your search for "big storm of 1953" came back/);
  assert.deepEqual(said(t), ['Nineteen fifty-three, the big one.']);
  assert.equal(uiOf(t, 'quiet').length, 0);
  assert.ok(!t.diary().some(d => d.kind === 'quiet'));
  // a read of a link the same
  const r = setup({ house: FREE(), replies: [{ text: '<think>open it.</think><do>read: https://example.org/storms</do><wait>120</wait>' }] });
  await r.mind.hear('what do you make of https://example.org/storms');
  assert.equal(uiOf(r, 'quiet').length, 0);  // a search the house refused (the browser isn't hooked up): his reply was still a lookup, never a quiet he chose
  const b = setup({ house: FREE(), manifest: manifestObj(['CONTINUOUS MIC', 'AUDIBLE SPEECH', 'VISIBLE']), replies: [{ text: '<think>look it up.</think><do>search: big storm of 1953</do><wait>120</wait>' }] });
  await b.mind.hear('tell me about the big storm of 1953');
  assert.ok(uiOf(b, 'action').some(x => x[1] === 'search' && x[3] && x[3].blocked === 'no browsing'));
  assert.equal(searches(b).length, 0);
  assert.equal(uiOf(b, 'quiet').length, 0);
});

test('the quiet cue (H3): his own tags and no say is still his choice: the cue, once; Free will off, none', async () => {
  for (const [will, cue] of [['on', 1], ['off', 0]]) {
    const t = setup({ house: houseObj({}, will), replies: [{ text: '<think>not in the mood for this.</think><feel>tired 0.4</feel><wait>300</wait>' }] });
    await t.mind.hear('so what did you think of the game');
    assert.equal(uiOf(t, 'quiet').length, cue, will);
    assert.equal(t.diary().filter(d => d.kind === 'quiet').length, cue, will);
  }
});

// the order things happened in: his says, and when the reply's stream ended
const sayWhenDone = (t) => { const at = []; t.voice.onPhrase = (text) => at.push({ text, done: t.B.chats.at(-1).done }); return at; };

test('answer-then-search (H3): "will it rain tomorrow" answered "nah, clear" before the search: the say is cut, he answers after it (both modes)', async () => {
  for (const will of ['on', 'off']) {
    const t = setup({ house: houseObj({}, will), replies: [
      { text: "<think>never rains here.</think><say>Nah, clear.</say><do>search: weather tomorrow</do><wait>120</wait>" },
      { text: '<think>let it come back.</think><do>search: weather tomorrow</do><say>Checking.</say><wait>120</wait>' },
      { text: '<think>there.</think><say>Dry all day, they say.</say><wait>120</wait>' }] });
    await t.mind.hear('will it rain tomorrow');
    assert.ok(!said(t).includes('Nah, clear.'), `${will}: ${said(t).join(' | ')}`);
    assert.ok(t.diary().some(d => d.kind === 'lookup_cut' && d.where === 'held' && d.match === 'Nah'), will);
    assert.ok(t.lastUser(1).includes(LOOKUP_LINE), will);
    assert.equal(searches(t).length, 1, `${will}: nothing of the cut attempt was done`);
    await sleep(950); await settle(t);
    assert.deepEqual(said(t), ['Checking.', 'Dry all day, they say.'], will);
    assert.match(t.lastUser(2), /Your search for "weather tomorrow" came back/, will);
  }
});

test('answer-then-search (H3): "how much is X" the same; "who won the game" holds his says to the end of the reply', async () => {
  const t = setup({ replies: [
    { text: '<think>cheap.</think><say>About twenty bucks.</say><do>search: pearl snap buttons price</do><wait>120</wait>' },
    { text: '<think>look first.</think><do>search: pearl snap buttons price</do><say>Looking.</say><wait>120</wait>' }] });
  await t.mind.hear('how much is a set of pearl snap buttons');
  assert.ok(!said(t).some(s => /twenty/.test(s)), said(t).join(' | '));
  assert.ok(said(t).includes('Looking.'));
  assert.equal(searches(t).length, 1);
  // a result stated ahead of the search
  const w = setup({ replies: [
    { text: '<think>dallas, easy.</think><say>Dallas won.</say><do>search: who won the game last night</do><wait>120</wait>' },
    { text: '<think>check.</think><do>search: who won the game last night</do><say>Give me a sec.</say><wait>120</wait>' }] });
  await w.mind.hear('who won the game last night');
  assert.ok(!said(w).includes('Dallas won.'));
  assert.ok(said(w).includes('Give me a sec.'));
  // held: nothing he says goes out before the reply is through, even what isn't an answer
  const h = setup({ replies: [{ text: '<think>hm.</think><say>Good question.</say><do>search: who won the game last night</do><wait>120</wait>' }] });
  const at = sayWhenDone(h);
  await h.mind.hear('who won the game last night');
  assert.deepEqual(at, [{ text: 'Good question.', done: true }]);
  // with no retry left the answer still goes unsaid; the rest goes out and he is told on his next turn
  const n = setup({ replies: [{ text: '<think>dallas.</think><say>Dallas won.</say><do>search: who won the game last night</do><say>Checking anyway.</say><wait>120</wait>' }] });
  const now = Date.now();
  for (let i = 0; i < BUDGET.retriesPerHour; i++) n.mind.budget.take('retry', now);
  await n.mind.hear('who won the game last night');
  assert.deepEqual(said(n), ['Checking anyway.']);
  assert.equal(searches(n).length, 1);
  assert.ok(n.mind.pending.some(p => p.live === LOOKUP_LINE));
});

test('answer-then-search (H3): his own moments hold their says to the end; plain talk still streams as it always did', async () => {
  // his own moment: an answer ahead of his own search is read with it
  const s = setup({ house: FREE(), replies: [
    { text: "<think>bet it's nice out.</think><say>It's 72 and sunny.</say><do>search: weather Tucson today</do><wait>600</wait>" },
    { text: '<think>see first.</think><do>search: weather Tucson today</do><wait>600</wait>' }] });
  await s.mind.turn('[Quiet. Itch: poking around online.]', { kind: 'spont' });
  assert.ok(!said(s).some(x => /72/.test(x)), said(s).join(' | '));
  assert.ok(s.diary().some(d => d.kind === 'lookup_cut' && d.where === 'held'));
  const s2 = setup({ house: FREE(), replies: [{ text: '<think>bored.</think><say>Huh.</say><wait>600</wait>' }] });
  const at2 = sayWhenDone(s2);
  await s2.mind.turn('[Quiet. Itch: poking around online.]', { kind: 'spont' });
  assert.deepEqual(at2, [{ text: 'Huh.', done: true }]);
  // spoken to plainly: his first words go out while the rest of the reply is still coming
  const p = setup({ replies: [{ text: '<think>them.</think><say>Hey.</say><say>Good to hear you.</say><wait>60</wait>' }] });
  const at = sayWhenDone(p);
  await p.mind.hear('hey');
  assert.equal(at[0].text, 'Hey.');
  assert.equal(at[0].done, false, 'not held');
  // the honesty gates off (Safety): no hold, as before: the say goes out while the reply is still coming, on an ask and on
  // his own moment alike
  const o = setup({ house: houseObj({ safety: { honesty: 'off' } }), replies: [{ text: '<think>them.</think><say>Nah, clear.</say><do>search: weather tomorrow</do><wait>120</wait>' }] });
  const ato = sayWhenDone(o);
  await o.mind.hear('will it rain tomorrow');
  assert.deepEqual(said(o), ['Nah, clear.']);
  assert.deepEqual(ato, [{ text: 'Nah, clear.', done: false }], 'honesty off: not held');
  const os = setup({ house: houseObj({ safety: { honesty: 'off' } }, 'on'), replies: [{ text: '<think>bored.</think><say>Huh.</say><wait>600</wait>' }] });
  const atos = sayWhenDone(os);
  await os.mind.turn('[Quiet. Itch: poking around online.]', { kind: 'spont' });
  assert.deepEqual(atos, [{ text: 'Huh.', done: false }], 'honesty off, his own moment: not held');
});

// (lead, w1b) the quiet cue on the breaks that are not his choice, each beside the reply that is

// his chat calls answer what `answer(n)` gives (n from 1); the side calls go to the scripted brain
const brainAnswers = (t, answer) => { t.mind._fetchFn = async (u, o = {}) => {
  const b = o.body ? JSON.parse(o.body) : null;
  if (/\/api\/chat$/.test(u) && b && b.stream === true) { t.n = (t.n || 0) + 1; return answer(t.n); }
  return t.B.f(u, o);
}; };
// a whole streamed reply whose last chunk carries the brain's finish reason
const streamed = (text, finish) => {
  const lines = [];
  for (let i = 0; i < text.length; i += 6) lines.push(`data: ${JSON.stringify({ choices: [{ delta: { content: text.slice(i, i + 6) } }] })}\n\n`);
  lines.push(`data: ${JSON.stringify({ choices: [{ delta: {}, finish_reason: finish }] })}\n\n`, 'data: [DONE]\n\n');
  return new Response(lines.join(''), { status: 200, headers: { 'content-type': 'text/event-stream' } });
};
const QUIET_TAGS = '<think>not in the mood for this.</think><feel>tired 0.4</feel><wait>300</wait>';

test('the quiet cue (lead w1b): a reply cut at the length limit is no quiet of his; the same reply ended whole is', async () => {
  for (const [finish, cue] of [['length', 0], ['stop', 1]]) {
    const t = setup({ house: FREE() });
    brainAnswers(t, () => streamed(QUIET_TAGS, finish));
    await t.mind.hear('so what did you think of the game');
    assert.equal(t.n, 1, `${finish}: nothing asked again`);
    assert.equal(uiOf(t, 'quiet').length, cue, finish);
    assert.equal(t.diary().filter(d => d.kind === 'quiet').length, cue, finish);
    if (finish === 'length') assert.ok(t.diary().some(d => d.kind === 'cut_length'));
  }
});

test('the quiet cue (lead w1b): a reply with no tags is no quiet of his (nothing at all, twice; plain words are spoken)', async () => {
  const e = setup({ house: FREE(), replies: () => ({ text: '' }) });
  await e.mind.hear('so what did you think of the game');
  assert.equal(e.B.chats.length, 2, 'an empty reply gets its one more try');
  assert.deepEqual(said(e), []);
  assert.equal(uiOf(e, 'quiet').length, 0);
  assert.ok(!e.diary().some(d => d.kind === 'quiet'));
  const p = setup({ house: FREE(), replies: [{ text: 'eh, it was fine' }] });
  await p.mind.hear('so what did you think of the game');
  assert.equal(said(p).length, 1);
  assert.equal(uiOf(p, 'quiet').length, 0);
});

test('the quiet cue (lead w1b): the lease, the closed cap and a pause from the server are no quiet of his', async () => {
  for (const [why, status, body] of [['lease', 423, '{"error":"another mind holds him","lease":true}'],
    ['closed cap', 429, '{"error":"closed cap: used up today"}'], ['paused (server)', 423, '{"error":"paused"}']]) {
    const t = setup({ house: FREE() });
    brainAnswers(t, () => new Response(body, { status, headers: { 'content-type': 'application/json' } }));
    await t.mind.hear('so what did you think of the game');
    assert.equal(t.n, 1, `${why}: no fallback brain, no retry`);
    assert.ok(t.diary().some(d => d.kind === 'held' && d.why === why), why);
    assert.equal(uiOf(t, 'quiet').length, 0, why);
    assert.ok(!t.diary().some(d => d.kind === 'quiet'), why);
    assert.equal(uiOf(t, 'error').length, 0, `${why}: a quiet stop, no error`);
  }
});

test('answer-then-search (lead w1b): everyday talk streams; a fact asked of a thing holds his says to the end of the reply', async () => {
  for (const ask of ['how much do you love me', 'are you open to that', 'I love the score of that movie']) {
    const t = setup({ house: FREE(), replies: [{ text: '<think>them.</think><say>Sure.</say><say>More than I let on.</say><wait>60</wait>' }] });
    const at = sayWhenDone(t);
    await t.mind.hear(ask);
    assert.equal(at[0].text, 'Sure.', ask);
    assert.equal(at[0].done, false, `${ask}: not held`);
  }
  for (const ask of ['how much does a new truck cost', 'is the post office open today', "what's the score of the Cowboys game"]) {
    const t = setup({ house: FREE(), replies: [{ text: '<think>hm.</think><say>Good question.</say><say>Hang on.</say><wait>60</wait>' }] });
    const at = sayWhenDone(t);
    await t.mind.hear(ask);
    assert.deepEqual(at.map(x => x.done), [true, true], `${ask}: held`);
  }
});
