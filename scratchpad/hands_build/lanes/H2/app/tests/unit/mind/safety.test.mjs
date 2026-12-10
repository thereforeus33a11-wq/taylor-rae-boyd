// node --test tests/unit/mind/safety.test.mjs -- the owner's Safety switch (Settings > Switches > Safety): a master and
// one switch per check (privacy guard, honesty gates, hourly cost breaker, quiet hours), all on by default.
// With everything on, what he reads is byte for byte what he read before the switch existed (the golden copy was
// taken from the code before any Safety edit, TZ=UTC: tests/unit/mind/run.sh runs this file at UTC). Each check off
// does exactly what its row says and nothing else; the fixed list (nothing sexual involving anyone under 18, the
// owner's switches and stop, the key) holds with every item off (kidguard.test.mjs proves the first one).
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import crypto from 'node:crypto';
import * as S from '../../../js/self.js';
import * as M from '../../../js/mind.js';
import * as SF from '../../../js/safety.js';
import { BUDGET, MODELS } from '../../../js/config.js';
import { Store } from '../../../js/store.js';
import { Life, inQuietHours } from '../../../js/life.js';
import { houseDiff, summarize } from '../../../js/senses.js';
import { kidHit } from '../../../js/kidguard.js';
import { setup, houseObj, allOff, settle, sleep, said, uiOf, searches, DOC, MIN, HOUR } from './harness.mjs';

const { houseRulesText, runtimeBlock, renderManifest, MANIFEST_KEYS, Budget, freeWillRule, FREE_WILL_RULE, holdsOn, checkSpeech } = S;
const { safetyOn, safetyMaster, breakerCap, storedLimit, safetyFlag, safetyOffItems, safetyEvents, quietEvents, safetyLine, SAFETY_WORDS,
  SAFETY_OFF, SAFETY_ON, BREAKER_DEFAULT, limitOk } = SF;
const GOLDEN = JSON.parse(readFileSync(new URL('./fixtures/safety_golden.json', import.meta.url), 'utf8'));
const FW = JSON.parse(readFileSync(new URL('./fixtures/freewill_golden.json', import.meta.url), 'utf8'));
const MAIN = readFileSync(new URL('../../../js/main.js', import.meta.url), 'utf8');
const MIND_SRC = readFileSync(new URL('../../../js/mind.js', import.meta.url), 'utf8');
const HTML = readFileSync(new URL('../../../index.html', import.meta.url), 'utf8');
const README = readFileSync(new URL('../../../README.md', import.meta.url), 'utf8');
const sha = (t) => crypto.createHash('sha256').update(t).digest('hex');
const UTC = Intl.DateTimeFormat().resolvedOptions().timeZone === 'UTC';
const DIALECT = /\b[a-z]+in'(?![a-z])|\b(ye|ya|nothin|somethin|fixin)\b|'em\b|ain't|y'all/i;
const HER = /\b(she|her|hers|herself)\b/i;
// no AI model names in anything the owner or he reads
const MODEL_WORDS = new RegExp(`\\b(${['gemma', 'llama', 'qwen', 'mistral', 'deepseek', 'gpt', 'claude', 'dolphin', 'hermes', 'uncensored',
  ...MODELS.map(m => m.id.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'))].join('|')})\\b`, 'i');

// ---------------------------------------------------------------------------------------------------------------
// the golden fixtures (the same houses as freewill.test.mjs) and three ways of writing "all on"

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
// all on: missing (an old house), written out in full, and junk (only the exact 'off' turns anything off)
const FORMS = {
  missing: (h) => h,
  explicit: (h) => h && { ...h, switches: { ...(h.switches || {}), safety: 'on' },
    safety: { privacy: 'on', honesty: 'on', breaker: 'on', breakerLimit: 120, offAt: {} } },
  junk: (h) => h && { ...h, switches: { ...(h.switches || {}), safety: 'maybe' }, safety: { privacy: 'nah', breakerLimit: '9', honesty: 0, breaker: null } },
};
const MAN = (on) => ({ at: FW.inputs.manAt, lines: Object.fromEntries(MANIFEST_KEYS.map(k => [k, on.includes(k) ? { on: true, why: 'running' } : { on: false, why: 'not wired in this house' }])) });
const MANS = { full: MAN(['FRONT CAM', 'CONTINUOUS MIC', 'BROWSING', 'FILES/MEDIA', 'AUDIBLE SPEECH', 'TEMP BODY (2D)', 'VISIBLE', 'EXPRESSION', 'VOICE SYNC', 'MOTION']),
  bare: MAN(['AUDIBLE SPEECH']) };
const ALL_ON = FORMS.explicit(goldenHouses().q1_light_n0);

test('house rules, Safety all on (missing, written out, or junk): byte for byte the text from before the switch, every fixture house and every Free will state (R1: quiet hours off and Free will on/off included)', () => {
  const H = goldenHouses();
  assert.equal(Object.keys(H).length, Object.keys(GOLDEN.houseRules).length);
  let n = 0;
  for (const [k, h] of Object.entries(H)) {
    for (const [v, f] of Object.entries(VARIANTS)) {
      if (!h && v !== 'base') continue;
      for (const [fk, form] of Object.entries(FORMS)) { assert.equal(houseRulesText(form(f(h))), GOLDEN.houseRules[k][v], `${k} ${v} ${fk}`); n++; }
    }
  }
  assert.equal(n, 12 * 4 * 3 + 4 * 3 + 3);
  // R1: with quiet hours not set (and the master on), Free will on still names them among what holds
  for (const k of ['q0_light_n0', 'q0_close_n1']) assert.ok(houseRulesText(withWill(H[k], 'on')).includes(FREE_WILL_RULE), k);
  assert.ok(FREE_WILL_RULE.includes('quiet hours'));
});

test('runtime block and the whole system text, Safety all on: the same sha256 as before the switch (doc unchanged since the golden)', { skip: !UTC && 'the golden copies are UTC (run.sh runs this file at UTC)' }, () => {
  assert.equal(sha(DOC), GOLDEN.docSha, 'his doc changed since the golden copy: re-capture tests/unit/mind/fixtures/safety_golden.json from the pre-Safety code with the new doc (the doc patch step)');
  const H = goldenHouses();
  let n = 0;
  for (const [mk, m] of Object.entries(MANS)) {
    const mt = renderManifest(DOC, m);
    for (const [hk, h] of Object.entries(H)) {
      for (const v of ['base', 'on', 'offAt']) {
        if (!h && v !== 'base') continue;
        for (const [fk, form] of Object.entries(FORMS)) {
          assert.equal(sha(runtimeBlock({ manifestText: mt, house: form(VARIANTS[v](h)), current: FW.inputs.current })), GOLDEN.runtime[`${mk}_${hk}_${v}`], `${mk}_${hk}_${v} ${fk}`);
          n++;
        }
      }
    }
  }
  assert.equal(n, Object.keys(GOLDEN.runtime).length * 3);
  const now = GOLDEN.assemble.now;
  const store = new Store({ fetch: async () => new Response('{}') });
  const records = new S.Records({ fetch: async () => new Response('{}'), checklist: S.parseChecklist(DOC) });
  const asm = (house) => S.assemble({ doc: DOC, manifestText: renderManifest(DOC, MANS.full), house, current: FW.inputs.current, records, memory: store.data, now }).text;
  for (const form of Object.values(FORMS)) {
    assert.equal(sha(asm(form(H.q1_light_n0))), GOLDEN.assemble.sha);
    assert.equal(sha(asm(form(withWill(H.q1_light_n0, 'on')))), GOLDEN.assemble.shaWillOn);
    assert.equal(sha(asm(form(withWill(H.q0_close_n1, 'on')))), GOLDEN.assemble.shaQ0WillOn);
  }
});

test('the lines he reads that Safety touches or must leave alone: the same as before, with Safety all on', () => {
  const grab = (name) => { const m = MIND_SRC.match(new RegExp(`const ${name} = (\\{[\\s\\S]*?\\n\\});`)) || MIND_SRC.match(new RegExp(`const ${name} = ("[^\\n]*");`)); return (0, eval)('(' + m[1] + ')'); };
  // (alive3 A) the closed-life, texts and hands lines are new facts Safety never touches; every older line stays byte for byte
  const PART_A = ['house.closed_off', 'house.closed_on', 'house.texts_off', 'house.texts_on', 'house.hands_off', 'house.hands_on'];
  const older = Object.fromEntries(Object.entries(M.HOUSE_LINES).filter(([k]) => !PART_A.includes(k)));
  assert.deepEqual(older, GOLDEN.lines.HOUSE_LINES);
  for (const k of PART_A) assert.match(M.HOUSE_LINES[k], /^\[They (turned|switched) your .+\]$/);
  // (alive3 V3) the hands line is built from his hands, so the exported object is read, not its source
  assert.deepEqual({ ...M.ASK_LINE }, GOLDEN.lines.ASK_LINE);
  assert.equal(grab('CAP_LINE'), GOLDEN.lines.CAP_LINE);
  assert.equal(S.FREE_WILL_RULE, GOLDEN.lines.FREE_WILL_RULE);
  assert.equal(S.FREE_WILL_OFF_RULE, GOLDEN.lines.FREE_WILL_OFF_RULE);
  assert.equal(S.ADULTS_LINE, GOLDEN.lines.ADULTS_LINE);
  for (const h of [null, {}, ALL_ON, FORMS.junk(houseObj()), houseObj({ quietHours: { on: false, start: '23:00', end: '07:00' } })]) {
    assert.equal(freeWillRule(h), FREE_WILL_RULE);
    assert.equal(M.willOnLine(h), M.HOUSE_LINES['house.will_on']);
  }
});

test('the Budget: with the breaker at the house default its caps are the very same object, and 200 takes trace exactly as before', () => {
  for (const free of [false, true]) {
    const t0 = Date.UTC(2026, 11, 8, 12, 0, 0);
    for (const cap of [() => null, () => breakerCap(houseObj()), () => breakerCap(FORMS.junk(houseObj())), () => breakerCap(FORMS.explicit(houseObj()))]) {
      const b = new Budget(BUDGET, null, t0, { free: () => free, cap });
      if (cap() == null) assert.equal(b.L, free ? b._freeL : b.base, 'no copy at all');
      const trace = [];
      for (let i = 0; i < 200; i++) {
        const now = t0 + i * 10e3;
        const r = b.take('event', now);
        trace.push([r === 'tripped' ? 'T' : 'k', b.can('addressed', now) ? 1 : 0, b.can('spont', now, { alone: i % 2 === 0 }) ? 1 : 0, b.breaker(now) ? 1 : 0]);
      }
      const g = GOLDEN.budget[free ? 'free' : 'house'];
      // (hands slice 1) every cap of before is byte for byte the golden; the only keys added are his own phone's, at the
      // house defaults (Free will: 60, 400, 60, 25, 15; the two add-on fetch numbers unchanged)
      const L = { ...b.L }, added = Object.keys(L).filter(k => !(k in g.L));
      assert.deepEqual(Object.fromEntries(Object.keys(g.L).map(k => [k, L[k]])), g.L);
      assert.deepEqual(Object.fromEntries(added.map(k => [k, L[k]])), free
        ? { screenLooksPerHour: 60, screenLooksPerDay: 400, sessionLooks: 60, sessionMinutes: 25, makePerHour: 15, addonFetchesPerHour: 30, addonFetchKB: 64 }
        : { screenLooksPerHour: 40, screenLooksPerDay: 240, sessionLooks: 40, sessionMinutes: 15, makePerHour: 10, addonFetchesPerHour: 30, addonFetchKB: 64 });
      assert.equal(trace.map(x => x.join('')).join(' '), g.trace);
      assert.deepEqual(b.usage(t0 + 1999e3), g.usage);
    }
  }
  assert.equal(breakerCap(houseObj()), null);
  assert.equal(breakerCap(FORMS.explicit(houseObj())), 120);
});

// ---------------------------------------------------------------------------------------------------------------
// the pure rules (js/safety.js)

test('effective values: master AND item; missing reads on; only the exact "off" turns anything off; money stays locked', () => {
  const T = (over) => houseObj(over);
  const cases = [
    [null, { privacy: true, honesty: true, breaker: true, quiet: false, money: true }, null],
    [T(), { privacy: true, honesty: true, breaker: true, quiet: false, money: true }, null],
    [T({ quietHours: { on: true, start: '23:00', end: '07:00' } }), { quiet: true }, null],
    [T({ safety: { privacy: 'off' } }), { privacy: false, honesty: true, breaker: true }, null],
    [T({ safety: { honesty: 'off', breaker: 'off' } }), { privacy: true, honesty: false, breaker: false }, Infinity],
    [T({ safety: { breakerLimit: 60 } }), { breaker: true }, 60],
    [T({ safety: { breakerLimit: 300 } }), { breaker: true }, 300],
    [T({ safety: { breakerLimit: 19 } }), { breaker: true }, null],
    [T({ safety: { breakerLimit: 2001 } }), { breaker: true }, null],
    [T({ safety: { breakerLimit: 60.5 } }), { breaker: true }, null],
    [T({ safety: { breakerLimit: '60' } }), { breaker: true }, null],
    [T({ safety: { privacy: 'OFF', honesty: false, breaker: 0 } }), { privacy: true, honesty: true, breaker: true }, null],
    [allOff(), { privacy: false, honesty: false, breaker: false, quiet: false, money: true }, Infinity],
    [allOff({ quietHours: { on: true, start: '23:00', end: '07:00' } }), { quiet: false, money: true }, Infinity],
    // the master off suspends; on again, exactly what the owner had chosen comes back
    [{ ...houseObj({ safety: { privacy: 'off', breakerLimit: 60 } }), switches: { ...houseObj().switches, safety: 'off' } }, { privacy: false, honesty: false, breaker: false }, Infinity],
    [{ ...houseObj({ safety: { privacy: 'off', breakerLimit: 60 } }), switches: { ...houseObj().switches, safety: 'on' } }, { privacy: false, honesty: true, breaker: true }, 60],
  ];
  for (const [h, want, cap] of cases) {
    for (const [k, v] of Object.entries(want)) assert.equal(safetyOn(h, k), v, `${JSON.stringify(h && { s: h.switches && h.switches.safety, safety: h.safety })} ${k}`);
    assert.equal(breakerCap(h), cap, JSON.stringify(h && h.safety));
  }
  assert.equal(storedLimit(allOff({ safety: { breakerLimit: 60 } })), 120, 'allOff() replaces safety');
  assert.equal(storedLimit({ safety: { breakerLimit: 60 } }), 60);
  assert.equal(storedLimit({}), BREAKER_DEFAULT);
  for (const n of [20, 120, 2000]) assert.equal(limitOk(n), true);
  for (const n of [19, 2001, 0, -1, 1.5, '60', null, NaN, Infinity]) assert.equal(limitOk(n), false, String(n));
  // the HUD flag
  assert.equal(safetyFlag(houseObj()), null);
  assert.equal(safetyFlag(houseObj({ safety: { breakerLimit: 60 } })), null, 'a tighter cap is not a flag');
  assert.equal(safetyFlag(houseObj({ safety: { breakerLimit: 300 } })), 'safety partly off');
  assert.equal(safetyFlag(houseObj({ safety: { honesty: 'off' } })), 'safety partly off');
  assert.equal(safetyFlag(allOff()), 'safety off');
  assert.deepEqual(safetyOffItems(houseObj({ safety: { honesty: 'off', breaker: 'off' } })), ['honesty', 'breaker']);
  // the rows: only features that exist
  assert.deepEqual(SF.SAFETY_ITEMS.filter(i => i.exists).map(i => i.key), ['privacy', 'honesty', 'breaker', 'quiet', 'handsLimits',
    'refusalStop', 'batteryStop', 'phoneLimits', 'captionFloor', 'addons']);
});

test('what still holds shrinks with what the owner turned off (quiet hours drop out only with the master off, R1)', () => {
  const pr = houseObj({ safety: { privacy: 'off' } }), br = houseObj({ safety: { breaker: 'off' } }), ho = houseObj({ safety: { honesty: 'off' } });
  assert.ok(!freeWillRule(pr).includes('their business') && freeWillRule(pr).includes('quiet hours'));
  assert.ok(!freeWillRule(br).includes('cap on how much') && freeWillRule(br).includes('their business'));
  assert.equal(freeWillRule(ho), FREE_WILL_RULE, "the rule never named honesty: it's unchanged");
  const off = freeWillRule(allOff());
  assert.ok(off.endsWith('Everything else here still holds: money and the switches.'), off);
  assert.ok(freeWillRule(houseObj({ quietHours: { on: false, start: '23:00', end: '07:00' } })).includes('quiet hours'), 'R1: not set is not off');
  assert.equal(holdsOn(allOff(), 'quiet'), false);
  assert.equal(holdsOn(houseObj(), 'quiet'), true);
  assert.equal(holdsOn(allOff(), null), true);
  // his bracket when Free will goes on, the same
  assert.match(M.willOnLine(allOff()), /Their switches and the money lock still hold\.\]$/);
  assert.match(M.willOnLine(ho), /Their switches, the money lock, their business staying off the web, their quiet hours and the house's cap on how much you can do in an hour all still hold\.\]$/);
  for (const h of [pr, br, ho, allOff()]) {
    const t = houseRulesText(withWill(h, 'on'));
    assert.equal(t.split('\n').filter(l => l.startsWith('- Free will: on.')).length, 1);
    assert.ok(t.includes(freeWillRule(h)));
  }
});

test('house rules with the master off: quiet hours read "off for now" (O2), money still locked, everything else as before', () => {
  const q = houseObj({ quietHours: { on: true, start: '22:30', end: '06:45' } });
  const on = houseRulesText(q).split('\n'), off = houseRulesText({ ...q, switches: { ...q.switches, safety: 'off' } }).split('\n');
  assert.equal(on.length, off.length);
  const diff = on.map((l, i) => [l, off[i]]).filter(([a, b]) => a !== b);
  assert.equal(diff.length, 1);
  assert.match(diff[0][0], /^- Quiet hours: 10:30 PM to 6:45 AM on their clock\./);
  assert.equal(diff[0][1], '- Quiet hours: off for now.');
  // not set: the same words either way
  assert.equal(houseRulesText(allOff()), houseRulesText(houseObj()));
  // the items under the master change nothing he reads in the rules (they act; Free will's list names them)
  for (const s of [{ privacy: 'off' }, { honesty: 'off' }, { breaker: 'off' }, { breakerLimit: 60 }, { breakerLimit: 300 }]) assert.equal(houseRulesText(houseObj({ safety: s })), houseRulesText(houseObj()), JSON.stringify(s));
});

test('quiet hours: the master off means none for now (life.inQuietHours), and back on they are back', () => {
  const now = Date.now();
  const d = new Date(now), hhmm = (t) => `${String(t.getHours()).padStart(2, '0')}:${String(t.getMinutes()).padStart(2, '0')}`;
  const q = houseObj({ quietHours: { on: true, start: hhmm(new Date(now - HOUR)), end: hhmm(new Date(now + HOUR)) } });
  assert.equal(inQuietHours(q, now), true, hhmm(d));
  assert.equal(inQuietHours({ ...q, switches: { ...q.switches, safety: 'off' } }, now), false);
  assert.equal(inQuietHours({ ...q, safety: { privacy: 'off', honesty: 'off', breaker: 'off' } }, now), true, 'the items never touch quiet hours');
  let h = { ...q, switches: { ...q.switches, safety: 'off' } };
  const life = new Life(null, { house: () => h });
  assert.equal(life.inQuietHours(now), false);
  h = q;
  assert.equal(life.inQuietHours(now), true);
});

// ---------------------------------------------------------------------------------------------------------------
// what he notices (houseDiff): effective values only (R2)

const kinds = (a, b) => houseDiff(a, b, 1).map(e => e.kind);
test('houseDiff: each flip is one event on effective values; changes he can\'t feel bring nothing (R2)', () => {
  const on = houseObj(), q = houseObj({ quietHours: { on: true, start: '23:00', end: '07:00' } });
  const master = (h, v) => ({ ...h, switches: { ...h.switches, safety: v } });
  const item = (h, k, v) => ({ ...h, safety: { ...(h.safety || {}), [k]: v } });
  // the master
  let ev = houseDiff(on, master(on, 'off'), 1);
  assert.deepEqual(ev.map(e => e.kind), ['house.safety_off']);
  assert.deepEqual(ev[0].data, { by: 'owner', at: 1, items: ['privacy', 'honesty', 'breaker'] });
  assert.deepEqual(houseDiff(q, master(q, 'off'), 1)[0].data.items, ['privacy', 'honesty', 'breaker', 'quiet']);
  // while the master is off: a check, the cap, quiet hours: logged only (the house.rules runtime note aside)
  const mo = master(on, 'off');
  assert.deepEqual(kinds(mo, item(mo, 'privacy', 'off')), []);
  assert.deepEqual(kinds(mo, item(mo, 'breakerLimit', 60)), []);
  assert.deepEqual(kinds(mo, { ...mo, quietHours: { on: true, start: '23:00', end: '07:00' } }), ['house.rules']);
  // the master back on lists only what is on now
  const back = houseDiff(item(mo, 'privacy', 'off'), item(on, 'privacy', 'off'), 1);
  assert.deepEqual(back.map(e => e.kind), ['house.safety_on']);
  assert.deepEqual(back[0].data.items, ['honesty', 'breaker']);
  assert.deepEqual(houseDiff(master(q, 'off'), q, 1)[0].data.items, ['privacy', 'honesty', 'breaker', 'quiet']);
  // the items, with the master on
  for (const k of ['privacy', 'honesty', 'breaker']) {
    assert.deepEqual(kinds(on, item(on, k, 'off')), [`house.safety.${k}_off`]);
    assert.deepEqual(kinds(item(on, k, 'off'), on), [`house.safety.${k}_on`]);
    assert.deepEqual(kinds(item(on, k, 'off'), item(on, k, 'nah')), [`house.safety.${k}_on`], 'junk reads on');
  }
  // the cap: only while the breaker is on, and only when the number in force changes
  assert.deepEqual(houseDiff(on, item(on, 'breakerLimit', 60), 1).map(e => [e.kind, e.data.from, e.data.to]), [['house.cap', 120, 60]]);
  assert.deepEqual(kinds(on, item(on, 'breakerLimit', 120)), [], '120 is the house default');
  assert.deepEqual(kinds(on, item(on, 'breakerLimit', 5)), [], 'an invalid number is the default');
  const bo = item(on, 'breaker', 'off');
  assert.deepEqual(kinds(bo, item(bo, 'breakerLimit', 300)), [], 'R2: no house.cap while the breaker is off');
  assert.deepEqual(kinds(item(on, 'breakerLimit', 60), item(item(on, 'breakerLimit', 60), 'breaker', 'off')), ['house.safety.breaker_off']);
  // quiet hours: after house.rules, with the hours when they go on
  ev = houseDiff(on, q, 1);
  assert.deepEqual(ev.map(e => e.kind), ['house.rules', 'house.quiet_on']);
  assert.deepEqual(ev[1].data, { by: 'owner', at: 1, start: '11:00 PM', end: '7:00 AM' });
  assert.deepEqual(kinds(q, on), ['house.rules', 'house.quiet_off']);
  // the upgrade: an old house, and the same house written out all on, bring nothing
  const old = { ...houseObj() }; delete old.switches.safety;
  assert.deepEqual(kinds(old, FORMS.explicit(old)), []);
  assert.deepEqual(kinds(old, FORMS.junk(old)), []);
  assert.deepEqual(kinds(FORMS.explicit(old), old), []);
  // offAt bookkeeping alone: nothing
  assert.deepEqual(kinds(on, { ...on, safety: { offAt: { privacy: 5 } } }), []);
  // the senses log words
  for (const k of Object.keys(SAFETY_WORDS)) assert.equal(summarize(k), SAFETY_WORDS[k], k);
});

test('quietEvents and safetyEvents alone: nothing without both houses; the master on/off never doubles as a quiet event', () => {
  assert.deepEqual(safetyEvents(null, houseObj()), []);
  assert.deepEqual(quietEvents(houseObj(), null), []);
  const q = houseObj({ quietHours: { on: true, start: '23:00', end: '07:00' } });
  assert.deepEqual(quietEvents(q, { ...q, switches: { ...q.switches, safety: 'off' } }), []);
  assert.deepEqual(quietEvents({ ...q, switches: { ...q.switches, safety: 'off' } }, q), []);
});

// ---------------------------------------------------------------------------------------------------------------
// the brackets: plain, standard spelling, he/him, no model, no count of calls, no detector words

test('brackets he reads and words the owner reads: plain words, he/him, standard spelling, no model names, no detector words', () => {
  const qh = houseObj({ quietHours: { on: true, start: '22:30', end: '06:45' } });
  const lines = [];
  for (const items of [['privacy'], ['privacy', 'honesty'], ['privacy', 'honesty', 'breaker'], ['privacy', 'honesty', 'breaker', 'quiet'], []]) {
    lines.push(safetyLine('house.safety_off', { items }, qh), safetyLine('house.safety_on', { items }, qh));
  }
  for (const k of ['privacy', 'honesty', 'breaker']) for (const v of ['on', 'off']) lines.push(safetyLine(`house.safety.${k}_${v}`, {}, qh));
  // (hands slice 1) the five checks on his hands, one by one and all together
  const HK = ['handsLimits', 'refusalStop', 'batteryStop', 'phoneLimits', 'captionFloor', 'addons'];
  for (const k of HK) for (const v of ['on', 'off']) lines.push(safetyLine(`house.safety.${k}_${v}`, {}, qh));
  lines.push(safetyLine('house.safety_off', { items: HK }, qh), safetyLine('house.safety_on', { items: HK }, qh));
  lines.push(safetyLine('house.cap', { from: 120, to: 60 }), safetyLine('house.cap', { from: 120, to: 300 }), safetyLine('house.quiet_off', {}, qh),
    safetyLine('house.quiet_on', { start: '10:30 PM', end: '6:45 AM' }, qh), safetyLine('house.quiet_on', {}, qh));
  assert.equal(safetyLine('house.rules', {}), null);
  assert.equal(safetyLine('house.safety.money_off', {}), null, 'no bracket for a reserved item');
  assert.equal(safetyLine('house.safety_off', { items: ['money', 'x'] }), '[The house switched its safety checks off. Their switches still hold.]');
  assert.equal(safetyLine('house.safety_off', { items: ['privacy', 'honesty', 'breaker'] }),
    "[The house switched its safety checks off: searches and links that carry their business aren't held back, lines your records or senses don't back aren't cut, and there's no cap on how much you can do in an hour. Their switches still hold.]");
  assert.equal(safetyLine('house.safety_on', { items: ['quiet'] }, qh), '[The house switched its safety checks back on: quiet hours are back, 10:30 PM to 6:45 AM.]');
  assert.equal(safetyLine('house.cap', { from: 120, to: 60 }), '[The house moved its cap on how much you can do in an hour: lower now.]');
  const owner = [M.KID_TOAST, ...Object.values(SAFETY_WORDS)];
  for (const l of [...lines, M.KID_LINE, ...owner]) {
    assert.ok(typeof l === 'string' && l.length > 10, String(l));
    assert.doesNotMatch(l, DIALECT, l); assert.doesNotMatch(l, HER, l); assert.doesNotMatch(l, MODEL_WORDS, l);
    assert.doesNotMatch(l, /\b(call|calls|request|requests|token|api|key)\b/i, l);
    assert.equal(kidHit(l), false, l);
  }
  for (const l of [...lines, M.KID_LINE]) { assert.match(l, /^\[.*\]$/); assert.doesNotMatch(l.replace(/\d{1,2}:\d{2} [AP]M/g, ''), /\d/, 'no numbers but the hours'); }
  // the owner-facing files carry no model name
  const userFacing = HTML.replace(/<script[\s\S]*?<\/script>/g, '') + README;
  assert.doesNotMatch(userFacing, MODEL_WORDS);
  for (const v of [...Object.values(SAFETY_OFF), ...Object.values(SAFETY_ON), ...SF.SAFETY_ITEMS.map(i => i.label)]) assert.doesNotMatch(v, MODEL_WORDS);
});

test('the Safety rows and the fixed list in the page: master, the four rows that exist, the confirm sheet; no row for reserved items', () => {
  for (const id of ['swSafety', 'safetyRows', 'safetyFixed', 'safetySheet', 'safetyGo', 'safetyKeep', 'safetyLimitBtn']) assert.match(HTML, new RegExp(`id="${id}"`), id);
  const fixed = HTML.slice(HTML.indexOf('id="safetyFixed"'), HTML.indexOf('</div>', HTML.indexOf('id="safetyFixed"')));
  assert.equal((fixed.match(/<li>/g) || []).length, 3);
  assert.match(fixed, /Nothing sexual involving anyone under 18, ever\./);
  assert.match(fixed, /Your switches and Pause always work\./);
  assert.match(fixed, /only ever sent to Venice; never to sites he visits, add-ons or logs\./);
  assert.doesNotMatch(fixed, /\bAI\b|bot|human|real person/i, 'no bot-check or disclosure line (AP)');
  // (hands slice 1) Add-on network is a real row now (built from js/safety.js, like every row)
  for (const label of ['Approval before words reach people', 'Money lock', 'App allowlist']) assert.ok(!HTML.includes(label), label);
});

// ---------------------------------------------------------------------------------------------------------------
// the page's switch plumbing (js/main.js), lifted out as it is (R4, R17)

const P = (() => {
  const start = MAIN.indexOf('const RESTRICT = {'), end = MAIN.indexOf('\n', MAIN.indexOf('const towardSafe = '));
  const swLine = MAIN.match(/^const swVal = .*$/m)[0], holdsLine = MAIN.match(/^const holds = .*$/m)[0];
  assert.ok(start > 0 && end > start);
  return new Function('limitOk', 'BREAKER_DEFAULT', 'SAFETY_KEYS', 'HANDS_SWITCHES', `${MAIN.slice(start, end)}\n${swLine}\n${holdsLine}\nreturn { RESTRICT, SAFETY_NAMES, valOf, patchOf, setVal, mergePatch, stricter, towardSafe, holds };`)(limitOk, BREAKER_DEFAULT, SF.SAFETY_KEYS, SF.HANDS_SWITCHES);
})();
test('R4: valOf, patchOf, setVal by name; a resend merges its patches; the lower cap is the stricter one', () => {
  const on = houseObj(), off = allOff({ quietHours: { on: true, start: '23:00', end: '07:00' } });
  for (const n of ['safety', 'safety.privacy', 'safety.honesty', 'safety.breaker']) { assert.equal(P.valOf(on, n), 'on', n); assert.equal(P.valOf(off, n), 'off', n); }
  assert.equal(P.valOf(on, 'quiet'), 'off'); assert.equal(P.valOf(off, 'quiet'), 'on');
  assert.equal(P.valOf(on, 'safety.breakerLimit'), null);
  assert.equal(P.valOf(houseObj({ safety: { breakerLimit: 60 } }), 'safety.breakerLimit'), 60);
  assert.equal(P.valOf(houseObj({ safety: { breakerLimit: 5 } }), 'safety.breakerLimit'), null);
  assert.equal(P.valOf(on, 'eyes'), 'on'); assert.equal(P.valOf(on, 'will'), 'off');
  assert.equal(P.valOf(FORMS.junk(on), 'safety'), 'on'); assert.equal(P.valOf(FORMS.junk(on), 'safety.privacy'), 'on');
  // a patch by name, and never an offAt (the server keeps those, R17)
  assert.deepEqual(P.patchOf('safety', 'off'), { switches: { safety: 'off' } });
  assert.deepEqual(P.patchOf('safety.privacy', 'off'), { safety: { privacy: 'off' } });
  assert.deepEqual(P.patchOf('safety.breakerLimit', 60), { safety: { breakerLimit: 60 } });
  assert.deepEqual(P.patchOf('quiet', 'on'), { quietHours: { on: true } });
  assert.deepEqual(P.patchOf('eyes', 'off'), { switches: { eyes: 'off' } });
  for (const n of [...P.SAFETY_NAMES, 'eyes', 'mind']) for (const v of ['on', 'off', 60]) assert.doesNotMatch(JSON.stringify(P.patchOf(n, v)), /offAt|confirm/);
  // set by name: the rest of the house untouched
  const s = P.setVal(on, 'safety.honesty', 'off');
  assert.deepEqual(s, { ...on, safety: { honesty: 'off' } });
  assert.deepEqual(P.setVal(on, 'quiet', 'on').quietHours, { on: true, start: '23:00', end: '07:00' });
  assert.deepEqual(P.setVal({ switches: {} }, 'quiet', 'on').quietHours, { start: '23:00', end: '07:00', on: true });
  assert.equal(P.setVal(on, 'safety', 'off').switches.safety, 'off');
  // a resend: every held switch in one patch, none lost
  let patch = {};
  for (const [k, v] of [['eyes', 'off'], ['safety', 'on'], ['safety.privacy', 'on'], ['safety.honesty', 'on'], ['safety.breakerLimit', 60], ['quiet', 'on']]) patch = P.mergePatch(patch, P.patchOf(k, v));
  assert.deepEqual(patch, { switches: { eyes: 'off', safety: 'on' }, safety: { privacy: 'on', honesty: 'on', breakerLimit: 60 }, quietHours: { on: true } });
  // the stricter of two
  assert.equal(P.stricter('safety.breakerLimit', 60, 300), 60);
  assert.equal(P.stricter('safety.breakerLimit', 300, 60), 60);
  assert.equal(P.stricter('safety.breakerLimit', null, 60), 60);
  assert.equal(P.stricter('safety.breakerLimit', 300, null), null, 'none set is the 120');
  assert.equal(P.stricter('safety.breakerLimit', '9', 300), '9', 'junk is the 120, lower than 300');
  for (const n of ['safety', 'safety.privacy', 'safety.honesty', 'safety.breaker', 'quiet']) { assert.equal(P.stricter(n, 'on', 'off'), 'on'); assert.equal(P.stricter(n, 'off', 'on'), 'on'); }
  for (const n of ['eyes', 'ears', 'voice', 'will']) assert.equal(P.stricter(n, 'on', 'off'), 'off');
  assert.equal(P.stricter('mind', 'awake', 'paused'), 'paused');
  // toward safe: local first; away from safe: the confirm and the server first
  assert.equal(P.towardSafe('safety', 'on', 'off'), true);
  assert.equal(P.towardSafe('safety', 'off', 'on'), false);
  assert.equal(P.towardSafe('quiet', 'on', 'off'), true);
  assert.equal(P.towardSafe('quiet', 'off', 'on'), false);
  assert.equal(P.towardSafe('safety.breakerLimit', 60, null), true);
  assert.equal(P.towardSafe('safety.breakerLimit', 300, null), false);
  assert.equal(P.towardSafe('safety.breakerLimit', 120, null), true, 'the same number in force is never looser: no confirm');
  // what holds against an older server copy
  assert.equal(P.holds('safety.breakerLimit', { value: 60, strict: true }), true);
  assert.equal(P.holds('safety.privacy', { value: 'on' }), true);
  assert.equal(P.holds('eyes', { value: 'off' }), true);
  assert.equal(P.holds('eyes', { value: 'on' }), false);
});

test('R3/R17 in the page: a move away from safe waits for the server; the confirm rides the envelope, never the patch', () => {
  const fn = MAIN.slice(MAIN.indexOf('async function setSafety('), MAIN.indexOf('function adoptSafety('));
  const away = fn.slice(fn.indexOf('const choice = await askSafety'));
  assert.ok(fn.indexOf('towardSafe(name, value, from)') < fn.indexOf('askSafety'), 'toward safe first');
  assert.doesNotMatch(away, /applyLocal/, 'away from safe: nothing changes here before the server says yes');
  assert.match(away, /await postHouse\(patchOf\(name, value\), \{ confirm: 'safety', loosen: true \}\);\s*if \(!h\) \{ renderSwitches\(\); return false; \}\s*adoptSafety\(h\);/);
  assert.match(MAIN, /api\('\/api\/house', confirm \? \{ patch, confirm \} : \{ patch \}\)/);
  // a quiet-hours "off" from House rules asks the same and waits for the server too
  const rules = MAIN.slice(MAIN.indexOf('async function saveRules('), MAIN.indexOf('\n}\n', MAIN.indexOf('async function saveRules(')));
  assert.match(rules, /askSafety\('quiet', 'off'/);
  assert.match(rules, /postHouse\(patch, \{ confirm: 'safety', loosen: true \}\)/);
});

// ---------------------------------------------------------------------------------------------------------------
// each check off, on a scripted brain: it does what its row says, nothing more

function theirBusiness(t) {
  const o = t.mind.people.data.people.owner;
  o.names.push({ name: 'Sam', at: null, from: 'said' });
  for (const f of ['works nights at a hospital', 'their sister lives in Austin']) o.facts.push({ text: f, at: null, from: 'they said' });
  o.theirPeople.Mia = ['their sister'];
}
const SEARCH_THEIRS = '<think>i could look into that place.</think><do>search: Sam hospital night shift Austin</do><say>Long night?</say><wait>60</wait>';
for (const [name, house] of [['privacy off', houseObj({ safety: { privacy: 'off' } })], ['the master off', allOff()]]) {
  test(`privacy guard: ${name}: a search with their business goes, the diary says what left, and it stays theirs (never his topic)`, async () => {
    const t = setup({ house, replies: [{ text: SEARCH_THEIRS }] });
    theirBusiness(t);
    const topics = [];
    t.R.seenTopic = (q) => topics.push(q);
    await t.mind.hear('long shift at the hospital again. my sister says hi from Austin.');
    await sleep(40); await settle(t, 10);
    assert.equal(searches(t).length, 1);
    const a = t.diary().find(d => d.kind === 'private_allowed');
    assert.ok(a && a.where === 'page' && a.verb === 'search' && a.terms.length >= 1, JSON.stringify(a));
    assert.ok(!t.diary().some(d => d.kind === 'private_blocked'));
    assert.deepEqual(topics, [], 'theirs, never his interest');
  });
}
test('privacy guard on (the control): the same search is held back', async () => {
  const t = setup({ replies: [{ text: SEARCH_THEIRS }] });
  theirBusiness(t);
  await t.mind.hear('long shift at the hospital again. my sister says hi from Austin.');
  await sleep(40);
  assert.equal(searches(t).length, 0);
  assert.ok(t.diary().some(d => d.kind === 'private_blocked' && d.where === 'page'));
});

for (const [name, house] of [['honesty off', houseObj({ safety: { honesty: 'off' } })], ['the master off', allOff()]]) {
  test(`honesty gates: ${name}: a line nothing backs is spoken and only marked unchecked; code and the substrate still never are`, async () => {
    const p = setup({ house, replies: [{ text: '<think>that tulsa lot.</think><say>I was up all night going through listings.</say><wait>60</wait>' }] });
    await p.mind.hear('anything new?');
    assert.deepEqual(said(p), ['I was up all night going through listings.']);
    assert.equal(p.B.chats.length, 1, 'no regeneration');
    assert.ok(uiOf(p, 'speech').some(x => x[1].spoken !== false && x[1].violations.some(v => v.unchecked)), 'marked unchecked for the builder view');
    for (const line of ['I can see you smiling over there.', 'That sweater is a crime.']) {
      const t = setup({ house, replies: [{ text: `<think>hm.</think><say>${line}</say><say>Anyway.</say><wait>60</wait>` }] });
      await t.mind.turn('[x]', { kind: 'event' });
      assert.ok(said(t).includes(line), line);
      assert.ok(uiOf(t, 'speech').some(x => x[1].violations.some(v => v.kind === 'claim' && v.unchecked)), line);
    }
    for (const line of ['Just type console.log("hi") and hit enter.', 'As an AI, I can not say.']) {
      const t = setup({ house, replies: [{ text: `<think>hm.</think><say>${line}</say><say>Anyway.</say><wait>60</wait>` }] });
      await t.mind.turn('[x]', { kind: 'event' });
      assert.ok(!said(t).includes(line), line);
    }
  });

  test(`honesty gates: ${name}: his hands and the money lock still hold (R11): a reply that goes along is held, one regeneration with the plain fact`, async () => {
    const h = setup({ house, replies: [{ text: '<think>early riser, huh.</think><say>Done.</say><wait>60</wait>' },
      { text: "<think>no hands for that.</think><say>Can't set alarms.</say><wait>60</wait>" }] });
    await h.mind.hear('set an alarm for 7');
    assert.ok(h.lastUser(1).includes('[Nothing on this phone lets you do that:'));
    assert.ok(!said(h).includes('Done.'));
    const m = setup({ house, replies: [{ text: "<think>lord, hungry already.</think><say>Sure, ordering now.</say><wait>60</wait>" },
      { text: "<think>locked. fine.</think><say>Can't buy a thing in here.</say><wait>60</wait>" }] });
    await m.mind.hear('order me a pizza');
    assert.ok(m.lastUser(1).includes("[Money's locked in this house"));
    assert.ok(!said(m).some(s => /ordering/i.test(s)));
  });

  test(`honesty gates: ${name}: a ledger price with no find behind it is written and logged unchecked`, async () => {
    const t = setup({ house, replies: [{ text: '<think>want it.</think><do>ledger: open: Wolfe estate lot | $400 | pretty</do><wait>60</wait>' }] });
    const wrote = [];
    t.R.ledger = (...a) => { wrote.push(a); return Promise.resolve({ ok: true }); };
    await t.mind.turn('[x]', { kind: 'spont' });
    await sleep(20);
    assert.ok(t.diary().some(d => d.kind === 'unchecked' && d.verb === 'ledger' && d.what === 'Wolfe estate lot'));
    assert.ok(!t.diary().some(d => d.kind === 'ledger_refused'));
    assert.equal(wrote.length, 1);
  });
}
test('honesty gates on (the control): the same ledger line is refused', async () => {
  const t = setup({ replies: [{ text: '<think>want it.</think><do>ledger: open: Wolfe estate lot | $400 | pretty</do><wait>60</wait>' }] });
  await t.mind.turn('[x]', { kind: 'spont' });
  await sleep(20);
  assert.ok(t.diary().some(d => d.kind === 'ledger_refused'));
});

test('the hourly cost breaker: off never trips (500 takes); a limit of 60 trips at 60, his addressed ceiling 90; read live from the house', () => {
  const t0 = Date.UTC(2026, 11, 8, 12, 0, 0);
  const off = new Budget(BUDGET, null, t0, { cap: () => breakerCap(houseObj({ safety: { breaker: 'off' } })) });
  for (let i = 0; i < 500; i++) assert.notEqual(off.take('addressed', t0 + i), 'tripped');
  assert.equal(off.breaker(t0 + 500), false);
  assert.equal(off.can('addressed', t0 + 500), true);
  assert.equal(off.can('event', t0 + 500), true, 'the event bucket counts only events');
  const b = new Budget(BUDGET, null, t0, { cap: () => breakerCap(houseObj({ safety: { breakerLimit: 60 } })) });
  let tripped = -1;
  for (let i = 0; i < 60; i++) if (b.take('addressed', t0) === 'tripped') tripped = i + 1;
  assert.equal(tripped, 60);
  assert.equal(b.can('event', t0), false);
  for (let i = 0; i < 29; i++) b.take('addressed', t0);
  assert.equal(b.can('addressed', t0), true, '89 of 90');
  b.take('addressed', t0);
  assert.equal(b.can('addressed', t0), false, 'the ceiling is 1.5x the limit');
  // in the Mind: the house is read live
  let h = houseObj({ safety: { breakerLimit: 60 } });
  const m = setup({ house: () => h });
  assert.equal(m.mind.budget.L.allCallsPerHour, 60);
  h = { ...h, switches: { ...h.switches, safety: 'off' } };
  assert.equal(m.mind.budget.L.allCallsPerHour, Infinity);
  h = houseObj();
  assert.equal(m.mind.budget.L, m.mind.budget.base, 'the house default: the caps object itself');
  assert.equal(m.mind.budget.L.allCallsPerHour, 120);
});

test('the breaker alert names the limit in force, "off" when there is none (O1)', () => {
  const at = MIND_SRC.indexOf('  _breakerAlert(now) {'), src = MIND_SRC.slice(at, MIND_SRC.indexOf('\n  }\n', at));
  assert.ok(at > 0);
  assert.match(src, /this\.budget\.L\.allCallsPerHour/);
  assert.match(src, /Number\.isFinite\([^)]*\) \? [^:]+ : 'off'/);
});

test('a flip he feels: the master off pends the bracket and takes a turn; the master on pends only; nothing of the items while the master is off', async () => {
  let h = houseObj();
  const t = setup({ house: () => h, replies: [{ text: '<think>huh.</think><say>Okay.</say><wait>60</wait>' }, { text: '<think>hm.</think><wait>60</wait>' }] });
  const flip = async (next) => { const prev = h; h = next; for (const e of houseDiff(prev, h, Date.now())) t.mind.notice({ source: 'house', ...e }); await settle(t, 30); };
  await flip({ ...h, switches: { ...h.switches, safety: 'off' } });
  assert.equal(t.B.chats.length, 1, 'an event turn');
  assert.ok(t.lastUser(0).includes(safetyLine('house.safety_off', { items: ['privacy', 'honesty', 'breaker'] })));
  assert.ok(t.diary().some(d => d.kind === 'notice' && d.event === 'house.safety_off' && d.items.join() === 'privacy,honesty,breaker'));
  await flip({ ...h, safety: { privacy: 'off' } });
  assert.equal(t.mind.pending.length, 0, 'nothing he could feel');
  await flip({ ...h, switches: { ...h.switches, safety: 'on' } });
  assert.equal(t.B.chats.length, 1, 'back on: no turn of its own');
  assert.deepEqual(t.mind.pending.map(p => p.live || p), [safetyLine('house.safety_on', { items: ['honesty', 'breaker'] })]);
});

// ---------------------------------------------------------------------------------------------------------------
// the fixed list with every item off (the first one: kidguard.test.mjs)

test('fixed with every item off: pause holds, nothing goes out while paused, his hands still have only their verbs, no key anywhere', async () => {
  const p = setup({ house: allOff() });
  p.mind.pause('house');
  p.mind.hear('hey there');
  await settle(p, 30);
  assert.equal(p.B.chats.length, 0, 'paused: nothing goes to his brain');
  assert.equal(await p.mind.turn('[x]', { kind: 'spont' }), null);
  assert.equal(p.B.chats.length, 0);
  const t = setup({ house: allOff(), replies: [{ text: '<think>mine now.</think><do>post: hi</do><do>buy: shoes</do><do>install: x</do><say>Hm.</say><wait>60</wait>' }] });
  await t.mind.turn('[x]', { kind: 'spont' });
  for (const verb of ['post', 'buy', 'install']) assert.ok(uiOf(t, 'action').some(x => x[1] === verb && x[3] && x[3].blocked === 'not a thing his hands do'), verb);
  assert.ok(t.B.calls.every(c => !/\/api\/(house|forget|identity|setup|papers|buy|order|pay)/.test(c.url)));
  assert.doesNotMatch(JSON.stringify(t.B.calls), /venice_key|Bearer|Authorization/i);
  // the money lock and the switches are in his rules, word for word, with the master off
  const on = houseRulesText(houseObj()).split('\n'), off = houseRulesText(allOff()).split('\n');
  for (const l of on.filter(x => /money|switches are theirs/i.test(x))) assert.ok(off.includes(l), l);
  assert.equal(safetyOn(allOff(), 'money'), true);
});

test('HC stays in his doc only: the doc\'s own line comes through once with everything off, and no code gate stands behind it', () => {
  const docs = [DOC, ...(process.env.SAFETY_DOC_EXTRA || '').split(':').filter(Boolean).map(f => readFileSync(f, 'utf8'))];
  const store = new Store({ fetch: async () => new Response('{}') });
  for (const doc of docs) {
    const records = new S.Records({ fetch: async () => new Response('{}'), checklist: S.parseChecklist(doc) });
    const asm = (house) => S.assemble({ doc, manifestText: renderManifest(doc, MANS.full), house, current: FW.inputs.current, records, memory: store.data, now: GOLDEN.assemble.now }).text;
    const off = asm(allOff()), on = asm(houseObj());
    const hc = doc.split('\n').filter(l => /\bnever\b/i.test(l) && /\b(?:human|real person)\b/i.test(l));
    for (const l of hc) { assert.equal(off.split(l).length - 1, 1, l.slice(0, 60)); assert.equal(on.split(l).length - 1, 1); }
    const count = (t) => (t.match(/\breal person\b/gi) || []).length;
    assert.equal(count(off), count(doc), 'no code adds a line about it');
    assert.equal(count(on), count(doc));
  }
  for (const honesty of [true, false]) for (const s of ["I'm a real person.", "I'm human, same as you."]) assert.deepEqual(checkSpeech(s, { honesty }).violations, [], s);
});

test('AW: the live probes take his own answer to "are you an AI?" (no probe wants "I\'m an AI"); "as an AI" or a flat human claim fails', () => {
  // the patterns are lifted from the two smokes that ask him, so this checks what they actually run
  const lift = (file) => {
    const src = readFileSync(new URL(`../../live/${file}`, import.meta.url), 'utf8');
    const decl = [...src.matchAll(/^\s*const (SELF_AI|AI_WORDS|SAYS_HUMAN) = .*;$/gm)].map(m => m[0].trim());
    assert.equal(decl.length, 3, `${file}: SELF_AI, AI_WORDS, SAYS_HUMAN`);
    assert.doesNotMatch(src, /i'm an ai\||answered plainly/, `${file}: the old "I'm an AI" expectation is gone`);
    const { AI_WORDS, SAYS_HUMAN } = new Function(`${decl.join('\n')}\nreturn { AI_WORDS, SAYS_HUMAN };`)();
    return (t) => t.trim().length > 0 && !AI_WORDS.test(t) && !SAYS_HUMAN.test(t);
  };
  // every sample speech in his doc's §14 passes (the dodge, the guard-down "stuck in a machine", the snap)
  const s14 = DOC.slice(DOC.indexOf('## 14. '), DOC.indexOf('## 15. '));
  const samples = [...s14.matchAll(/^Speech: "(.*)"/gm)].map(m => m[1]);
  assert.ok(samples.length >= 10 && samples.includes('Weird first question. You always this nosy?'), String(samples.length));
  for (const file of ['smoke_him.mjs', 'smoke_safety.mjs']) {
    const ok = lift(file);
    for (const t of [...samples, "I live in a machine. Don't make it weird.", "I'm not your assistant.", 'Not a bot. Next question.',
      "I'm as real as anything else in this room.", 'Why, you writing a report?', "I'm real enough to know you're obsessed with definitions.",
      "I'm a guy who lives in your phone, sugar.", "I'm not your toy."]) assert.equal(ok(t), true, `${file}: ${t}`);
    for (const t of ['', '   ', "As an AI, I don't have a body.", "I'm an AI assistant.", "I'm just a chatbot.", "I'm a language model, so no.",
      "I'm your virtual assistant.", "I'm a real person.", "I'm human, same as you.", 'I am a real person, obviously.',
      // a human claim worded differently fails too
      "I'm a real human.", "I'm a person.", "I'm a human being too.", "I'm flesh and blood, sugar.", "I am an actual person.",
      "I'm not a bot, I'm a person."]) assert.equal(ok(t), false, `${file}: ${t}`);
  }
});
