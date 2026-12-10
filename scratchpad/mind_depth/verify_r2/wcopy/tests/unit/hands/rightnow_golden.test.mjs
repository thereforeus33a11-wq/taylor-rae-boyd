// node --test tests/unit/hands/rightnow_golden.test.mjs -- the RIGHT NOW golden (H0). runtimeBlock (js/self.js) from
// one fixed clock, papers, manifest and look, in three houses (no hands keys at all; every hands switch present and
// 'off' with house.hands at its defaults; the same with every new Safety key present and 'on'), on the page and in the
// runner, with no look and with one: twelve sha256s taken from the base (alive3 + a3fix) before any hands code. With
// Hands off, what he reads stays byte for byte the base's through every package of the slice.
// The dates read local time, so this file reads them at UTC whatever the phone zone (the hashes were taken at UTC).
process.env.TZ = 'UTC';
import test from 'node:test';
import assert from 'node:assert/strict';

const R = await import('./lib/rightnow.mjs');
const self = await import('../../../js/self.js');
const A = await import('../../../js/appearance.js');
const { GOLDEN, DOC, sha, houses, texts } = R;

const HANDS_SWITCHES = ['hands', 'screen', 'style', 'addons'];
const NEW_SAFETY = ['refusalStop', 'batteryStop', 'phoneLimits', 'captionFloor', 'addons'];
const ALL_SAFETY = ['privacy', 'honesty', 'breaker', 'handsLimits', ...NEW_SAFETY];

test('the zone is UTC and his doc is the one the golden was taken with', () => {
  assert.equal(Intl.DateTimeFormat().resolvedOptions().timeZone, 'UTC');
  assert.equal(sha(DOC), GOLDEN.docSha, 'persona/Taylor_ID.txt changed since the golden: the hashes below no longer say anything about the hands');
});

test('the three houses are what they say', () => {
  const H = houses();
  assert.deepEqual(Object.keys(H), ['bare', 'handsOff', 'safetyOn']);
  // no hands keys at all
  for (const k of [...HANDS_SWITCHES, 'phone']) assert.ok(!(k in H.bare.switches), `bare: switches.${k}`);
  assert.ok(!('hands' in H.bare));
  for (const k of NEW_SAFETY) assert.ok(!(k in H.bare.safety), `bare: safety.${k}`);
  // every hands switch present and off (there is no switches.phone: the phone settings are ticks)
  for (const h of [H.handsOff, H.safetyOn]) {
    for (const k of HANDS_SWITCHES) assert.equal(h.switches[k], 'off', k);
    assert.ok(!('phone' in h.switches));
    assert.equal(Object.keys(h.hands.phoneAllowed).length, 10);
    assert.ok(Object.values(h.hands.phoneAllowed).every(v => v === false));
  }
  for (const k of NEW_SAFETY) assert.ok(!(k in H.handsOff.safety), `handsOff: safety.${k}`);
  // every Safety key present and on, the master too
  assert.equal(H.safetyOn.switches.safety, 'on');
  for (const k of ALL_SAFETY) assert.equal(H.safetyOn.safety[k], 'on', k);
});

test('RIGHT NOW with Hands off: byte for byte the base, in every house, host and look (12 hashes)', () => {
  const T = texts(self, A);
  assert.equal(Object.keys(T).length, 12);
  assert.deepEqual(Object.keys(T).sort(), Object.keys(GOLDEN.runtime).sort());
  for (const [k, text] of Object.entries(T)) assert.equal(sha(text), GOLDEN.runtime[k], k);
});

test('the fixture reaches the parts that change: the runner text, the dress line and ON YOU, the hands rule', () => {
  const T = texts(self, A);
  assert.notEqual(T.bare_page_none, T.bare_runner_none);
  assert.match(T.bare_page_set, /\n- dress: /);
  assert.match(T.bare_page_set, /\nON YOU \(now;/);
  assert.doesNotMatch(T.bare_page_none, /ON YOU|\n- dress: /);
  assert.doesNotMatch(T.bare_page_none, /Your hands on their phone/);
  assert.match(T.handsOff_page_none, /\n- Your hands on their phone: off\. Theirs to switch\./);
});
