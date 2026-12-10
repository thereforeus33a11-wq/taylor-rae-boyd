// node --test tests/unit/hands/senses_events.test.mjs -- (H2) js/senses.js for his hands: the server's five pushes
// (style, screen, addons, phoneset, pair) each reach their own callback and nothing else; the house changes he notices
// (his screen, his closet, his add-ons, the phone settings he may reach); the `screen` stream of his own phone's events.
import test from 'node:test';
import assert from 'node:assert/strict';
import { PhoneSenses, Bus, HANDS_SSE, houseDiff, kindInfo, summarize } from '../../../js/senses.js';
import { PHONESET_TICKS } from '../../../js/safety.js';

class FakeES {
  constructor(url) { this.url = url; this.on = {}; FakeES.last = this; }
  addEventListener(type, fn) { (this.on[type] ||= []).push(fn); }
  removeEventListener() {}
  close() {}
  send(type, data) { for (const fn of this.on[type] || []) fn({ data: typeof data === 'string' ? data : JSON.stringify(data) }); }
}
const open = (cbs = {}) => {
  const got = [];
  const make = (name) => (d) => got.push([name, d]);
  const all = Object.fromEntries(Object.values(HANDS_SSE).map(cb => [cb, make(cb)]));
  const ps = new PhoneSenses(new Bus(), { nav: null, win: null, doc: null, EventSourceImpl: FakeES, fetchImpl: async () => ({ ok: false }),
    phonePoll: false, onHouse: (h) => got.push(['onHouse', h]), ...all, ...cbs }).start();
  return { ps, es: FakeES.last, got };
};

test('the five pushes about his hands each reach their own callback, once, with the server\'s object', () => {
  assert.deepEqual(HANDS_SSE, { style: 'onStyle', screen: 'onScreen', addons: 'onAddons', phoneset: 'onPhoneset', pair: 'onPair' });
  const { ps, es, got } = open();
  try {
    const sent = { style: { current: { top: 'tee' } }, screen: { state: 'open', session: 's1' }, addons: { index: [{ id: 'a' }] },
      phoneset: { change: { what: 'brightness', to: 40 } }, pair: { paired: true } };
    for (const [type, d] of Object.entries(sent)) es.send(type, d);
    assert.deepEqual(got, Object.entries(sent).map(([type, d]) => [HANDS_SSE[type], d]));
  } finally { ps.stop(); }
});

test('a push that is not an object is dropped; a callback that throws stops nothing else', () => {
  const { ps, es, got } = open({ onStyle: () => { throw new Error('boom'); } });
  const warn = console.warn; console.warn = () => {};
  try {
    for (const type of Object.keys(HANDS_SSE)) { es.send(type, 'not json{'); es.send(type, 'null'); es.send(type, '7'); es.send(type, '"text"'); }
    assert.deepEqual(got, []);
    es.send('style', { current: {} });             // throws inside, caught
    es.send('pair', { paired: false });
    es.send('house', { switches: { hands: 'off' } });
    assert.deepEqual(got.map(g => g[0]), ['onPair', 'onHouse']);
  } finally { console.warn = warn; ps.stop(); }
});

test('the callbacks default to doing nothing: a page or runner that wires none of them takes the pushes safely', () => {
  const ps = new PhoneSenses(new Bus(), { nav: null, win: null, doc: null, EventSourceImpl: FakeES, phonePoll: false }).start();
  try {
    for (const type of Object.keys(HANDS_SSE)) FakeES.last.send(type, { x: 1 });
    for (const cb of Object.values(HANDS_SSE)) assert.equal(typeof ps[cb], 'function');
  } finally { ps.stop(); }
});

const H = (sw = {}, allowed) => ({ switches: { eyes: 'on', ears: 'on', voice: 'on', mind: 'awake', ...sw }, ...(allowed ? { hands: { phoneAllowed: allowed } } : {}) });
const kinds = (a, b) => houseDiff(a, b, 1000).map(e => e.kind);

test('houseDiff: his screen, his closet and his add-ons, on and off; missing reads off, so an old house brings nothing', () => {
  for (const k of ['screen', 'style', 'addons']) {
    assert.deepEqual(kinds(H(), H({ [k]: 'on' })), [`house.${k}_on`], k);
    assert.deepEqual(kinds(H({ [k]: 'on' }), H({ [k]: 'off' })), [`house.${k}_off`], k);
    assert.deepEqual(kinds(H({ [k]: 'on' }), H()), [`house.${k}_off`], k + ' missing');
    assert.deepEqual(kinds(H(), H({ [k]: 'off' })), [], k + ' missing to off');
    assert.deepEqual(kinds(H({ [k]: 'bogus' }), H()), [], k + ' bogus reads off');
  }
  const e = houseDiff(H({ hands: 'on' }), H({ hands: 'on', screen: 'on', style: 'on' }), 1234);
  assert.deepEqual(e, [{ kind: 'house.screen_on', data: { by: 'owner', at: 1234 } }, { kind: 'house.style_on', data: { by: 'owner', at: 1234 } }]);
  // Hands off with the three: four events, hands first
  assert.deepEqual(kinds(H({ hands: 'on', screen: 'on', style: 'on', addons: 'on' }), H()),
    ['house.hands_off', 'house.screen_off', 'house.style_off', 'house.addons_off']);
});

test('houseDiff: the four phone-settings ticks are one house.phoneset (added, removed); his moves on their phone stay house.rules', () => {
  assert.deepEqual(PHONESET_TICKS, ['wallpaper', 'lockScreen', 'brightness', 'volume']);
  const a = H({ hands: 'on' }, { buzz: true, wallpaper: true });
  const b = H({ hands: 'on' }, { buzz: true, brightness: true, volume: true });
  assert.deepEqual(houseDiff(a, b, 9), [{ kind: 'house.phoneset', data: { by: 'owner', at: 9, added: ['brightness', 'volume'], removed: ['wallpaper'] } }]);
  // a move tick (not a phone setting): house.rules hands, no phoneset
  assert.deepEqual(houseDiff(a, H({ hands: 'on' }, { buzz: false, wallpaper: true }), 9),
    [{ kind: 'house.rules', data: { by: 'owner', at: 9, changed: ['hands'] } }]);
  // both at once: rules then phoneset
  assert.deepEqual(kinds(a, H({ hands: 'on' }, { torch: true, wallpaper: true, lockScreen: true })), ['house.rules', 'house.phoneset']);
  // a house with no phoneAllowed yet: the first one also counts as a rules change; after that a setting tick is phoneset alone
  assert.deepEqual(kinds(H(), H({}, { volume: true })), ['house.rules', 'house.phoneset']);
  assert.deepEqual(kinds(H({}, {}), H({}, { volume: true })), ['house.phoneset']);
  // false or junk is not ticked
  assert.deepEqual(kinds(H({}, { volume: true }), H({}, { volume: 'yes' })), ['house.phoneset']);
  assert.deepEqual(kinds(H({}, { volume: false }), H({}, {})), []);
});

test('what he remembers of them is plain words; his own phone\'s events go to the screen stream', () => {
  assert.equal(summarize('house.screen_off'), 'the house switched your screen off');
  assert.equal(summarize('house.style_off'), 'the house locked your closet');
  assert.equal(summarize('house.style_on'), 'the house opened your closet');
  assert.equal(summarize('house.addons_on'), 'the house switched your add-ons on');
  assert.equal(summarize('house.phoneset', { added: ['volume'] }), 'the house changed which of their phone settings you can reach');
  for (const k of ['house.screen_on', 'house.addons_off', 'house.phoneset']) assert.ok(!/house\./.test(summarize(k)), k);
  assert.equal(kindInfo('screen.opened').stream, 'screen');
  assert.equal(kindInfo('screen.frame').persist, false);
  assert.equal(kindInfo('house.screen_on').stream, kindInfo('house.eyes_on').stream, 'a house event stays a house event');
  assert.notEqual(kindInfo('screens.x').stream, 'screen');
});
