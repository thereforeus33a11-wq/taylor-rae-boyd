// node --test tests/unit/hands/foundations.test.mjs -- (H2) the shared pieces his hands stand on: the Safety checks of
// his own phone (each only where he could feel it), the house caps of his phone and what Free will makes of them, and
// the page's fence for his hands' routes.
import test from 'node:test';
import assert from 'node:assert/strict';
import { SAFETY_ITEMS, SAFETY_KEYS, HANDS_SWITCHES, PHONESET_TICKS, safetyNeeds, safetyOn, safetyEvents, safetyOffItems,
  SAFETY_OFF, SAFETY_ON, SAFETY_WORDS } from '../../../js/safety.js';
import { BUDGET, FREE_WILL, budgetFor } from '../../../js/config.js';
import { isFenced, FENCED_PREFIXES, FENCE_EXEMPT } from '../../../js/store.js';

const NEW = ['refusalStop', 'batteryStop', 'phoneLimits', 'captionFloor', 'addons'];
const house = (sw = {}, allowed = null, safety = null) => ({ switches: { eyes: 'on', mind: 'awake', ...sw },
  ...(allowed ? { hands: { phoneAllowed: allowed } } : {}), ...(safety ? { safety } : {}) });

test('the nine Safety checks, in row order; the three reserved stay reserved; there is no Phone settings switch', () => {
  assert.deepEqual(SAFETY_KEYS, ['privacy', 'honesty', 'breaker', 'handsLimits', ...NEW]);
  assert.deepEqual(SAFETY_ITEMS.filter(i => i.exists && i.key !== 'quiet').map(i => i.key), SAFETY_KEYS);
  assert.deepEqual(SAFETY_ITEMS.filter(i => !i.exists).map(i => i.key), ['approval', 'money', 'apps']);
  for (const k of NEW) {
    const it = SAFETY_ITEMS.find(i => i.key === k);
    assert.ok(it.label && it.hint && typeof it.needs === 'function', k);
    assert.ok(SAFETY_OFF[k] && SAFETY_ON[k], k + ' words');
    assert.ok(SAFETY_WORDS[`house.safety.${k}_off`] && SAFETY_WORDS[`house.safety.${k}_on`], k + ' memory words');
    assert.doesNotMatch(SAFETY_OFF[k] + SAFETY_ON[k], /\d/, k + ': no digits in his bracket');
  }
  assert.deepEqual(HANDS_SWITCHES, ['hands', 'screen', 'style', 'addons']);
  assert.ok(!HANDS_SWITCHES.includes('phone'));
  assert.deepEqual(PHONESET_TICKS, ['wallpaper', 'lockScreen', 'brightness', 'volume']);
});

test('each check of his hands is only there when he could feel it', () => {
  const off = house();
  for (const k of ['handsLimits', ...NEW]) assert.equal(safetyNeeds(off, k), false, k + ' with hands off');
  for (const k of ['privacy', 'honesty', 'breaker', 'quiet', 'nope']) assert.equal(safetyNeeds(off, k), true, k);
  // Hands on alone: none of them yet
  for (const k of ['handsLimits', ...NEW]) assert.equal(safetyNeeds(house({ hands: 'on' }), k), false, k + ' with only hands');
  // the three switches each bring their own; a switch of his own phone without Hands brings nothing
  assert.deepEqual(['refusalStop', 'batteryStop'].map(k => safetyNeeds(house({ hands: 'on', screen: 'on' }), k)), [true, true]);
  assert.equal(safetyNeeds(house({ screen: 'on' }), 'refusalStop'), false);
  assert.equal(safetyNeeds(house({ hands: 'on', style: 'on' }), 'captionFloor'), true);
  assert.equal(safetyNeeds(house({ hands: 'on', style: 'on' }), 'refusalStop'), false);
  assert.equal(safetyNeeds(house({ hands: 'on', addons: 'on' }), 'addons'), true);
  assert.equal(safetyNeeds(house({ hands: 'on', addons: 'yes' }), 'addons'), false, 'only the exact "on"');
  // the phone-setting ticks bring phoneLimits; the move ticks bring handsLimits; neither brings the other
  assert.equal(safetyNeeds(house({ hands: 'on' }, { volume: true }), 'phoneLimits'), true);
  assert.equal(safetyNeeds(house({ hands: 'on' }, { volume: true }), 'handsLimits'), false);
  assert.equal(safetyNeeds(house({ hands: 'on' }, { buzz: true }), 'handsLimits'), true);
  assert.equal(safetyNeeds(house({ hands: 'on' }, { buzz: true }), 'phoneLimits'), false);
  assert.equal(safetyNeeds(house({}, { volume: true, buzz: true }), 'phoneLimits'), false, 'ticks without Hands');
});

test('missing reads on; the master off takes the new checks with it; a move he can\'t feel brings no bracket', () => {
  const h = house({ hands: 'on', screen: 'on', style: 'on', addons: 'on' }, { volume: true, buzz: true });
  for (const k of NEW) assert.equal(safetyOn(h, k), true, k);
  assert.deepEqual(safetyOffItems(h), []);
  const masterOff = { ...h, switches: { ...h.switches, safety: 'off' } };
  for (const k of NEW) assert.equal(safetyOn(masterOff, k), false, k);
  assert.deepEqual(safetyOffItems(masterOff), SAFETY_KEYS);
  // the master's bracket lists what was on and could be felt
  const [ev] = safetyEvents(h, masterOff, 5);
  assert.equal(ev.kind, 'house.safety_off');
  for (const k of NEW) assert.ok(ev.data.items.includes(k), k);
  const plain = house();
  const [ev2] = safetyEvents(plain, { ...plain, switches: { ...plain.switches, safety: 'off' } }, 5);
  for (const k of ['handsLimits', ...NEW]) assert.ok(!ev2.data.items.includes(k), k + ' not in the master bracket with hands off');
  // one check off: one bracket, only where it is felt
  for (const k of NEW) {
    assert.deepEqual(safetyEvents(h, { ...h, safety: { [k]: 'off' } }, 6), [{ kind: `house.safety.${k}_off`, data: { by: 'owner', at: 6, items: [k] } }], k);
    assert.deepEqual(safetyEvents({ ...h, safety: { [k]: 'off' } }, h, 6).map(e => e.kind), [`house.safety.${k}_on`], k);
    assert.deepEqual(safetyEvents(plain, { ...plain, safety: { [k]: 'off' } }, 6), [], k + ' with hands off');
  }
});

test('the house caps of his own phone, and Free will on them', () => {
  const NUM = { screenLooksPerHour: 40, screenLooksPerDay: 240, sessionLooks: 40, sessionMinutes: 15, makePerHour: 10, addonFetchesPerHour: 30, addonFetchKB: 64 };
  for (const [k, v] of Object.entries(NUM)) assert.equal(BUDGET[k], v, k);
  const free = budgetFor(true);
  assert.deepEqual({ a: free.screenLooksPerHour, b: free.screenLooksPerDay, c: free.sessionLooks, d: free.sessionMinutes, e: free.makePerHour },
    { a: 60, b: 400, c: 60, d: 25, e: 15 });
  assert.equal(free.addonFetchesPerHour, 30);
  assert.equal(free.addonFetchKB, 64);
  for (const k of Object.keys(NUM)) assert.ok(Number.isInteger(free[k]), k + ' whole');
  assert.equal(budgetFor(false), BUDGET);
  assert.equal(free.allCallsPerHour, BUDGET.allCallsPerHour, 'the breaker never moves');
  // a test's own limits without his phone's numbers: none appear
  const mine = budgetFor(true, { spontPerHour: 1, spontPerHourAlone: 1, spontPerDay: 1, eventPerHour: 1, searchPerHour: 1 });
  assert.ok(!('screenLooksPerHour' in mine) && !('makePerHour' in mine));
  assert.ok(Object.isFrozen(FREE_WILL));
});

test('the page fences his hands\' routes by path segment; Stop his screen and the owner\'s own routes are not fenced', () => {
  assert.deepEqual(FENCED_PREFIXES, ['/api/screen', '/api/style', '/api/addons', '/api/phoneset', '/api/meter']);
  for (const p of ['/api/screen', '/api/screen/look', '/api/style/wear?x=1', 'http://127.0.0.1:8080/api/addons/run', '/api/phoneset/volume', '/api/meter'])
    assert.equal(isFenced(p), true, p);
  for (const p of FENCE_EXEMPT) assert.equal(isFenced(p), false, p);
  for (const p of ['/api/stylex', '/api/screens', '/api/addonsx/a', '/api/house', '/api/pair', '/api/screen/close?why=owner'])
    assert.equal(isFenced(p), false, p);
  // the routes fenced before stay fenced
  for (const p of ['/api/chat', '/api/hand', '/api/phone/clip']) assert.equal(isFenced(p), true, p);
});
