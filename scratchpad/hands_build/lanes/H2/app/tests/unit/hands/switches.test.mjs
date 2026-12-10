// node --test tests/unit/hands/switches.test.mjs -- (H2) the owner's switches on the page (js/main.js), lifted out as
// they are and run against stubs: every switch the page applies fires `his:switch` in the same tick (the five of before
// and his hands' four), missing reads off, the server's copy reaches his hands' switches too (a Stop from the Wrist or
// another tab), on needs the paired page (a 403 `pair` changes nothing), and house posts go out in click order.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { houseDiff } from '../../../js/senses.js';
import { SAFETY_KEYS, HANDS_SWITCHES, limitOk, BREAKER_DEFAULT } from '../../../js/safety.js';

const MAIN = readFileSync(new URL('../../../js/main.js', import.meta.url), 'utf8');
// a top-level block of main.js from its first line to the end of the statement or function
const block = (start, endMark) => {
  const i = MAIN.indexOf(start);
  assert.ok(i >= 0, start);
  const j = MAIN.indexOf(endMark, i);
  assert.ok(j > i, start + ' ... ' + JSON.stringify(endMark));
  return MAIN.slice(i, j + endMark.length);
};
const fn = (sig) => block(sig, '\n}\n');
const line = (start) => block(start, '\n');

const SRC = [
  block('const SW_EVENT = {', '} };\n'),
  line('const SWITCHES = '),
  block('const RESTRICT = {', "quiet: 'on' };\n"),
  block('const SAFETY_NAMES = ', '\n'),
  fn('function valOf('), fn('function patchOf('), fn('function setVal('), block('const mergePatch = ', '\n};\n'),
  fn('function stricter('), line('const towardSafe = '),
  line('const voiceOff = '),
  line('const swVal = '), block('const hisSwitch = ', '\n};\n'), line('const hisSwitches = '),
  fn('function applyLocal('), fn('async function flip('), fn('async function flipHands('),
  line('const HOUSE_POST_WAIT = '), line('let houseLine = '), fn('function postHouse('), fn('async function sendHouse('),
  fn('function noteServer('), fn('function confirmHouse('), line('const holds = '), fn('function resendUnconfirmed('),
  fn('function serverHouse('), fn('async function setHouse('),
].join('\n');

// one page: its house, its switches and the stubs it talks to. api(path, body) is the test's server
function page({ house, api }) {
  const env = { events: [], bus: [], kill: [], renders: 0, needPair: 0, errors: [], eyes: 0, ears: 0 };
  const T = { metrics: { kill: env.kill }, bus: { emit: (e) => env.bus.push(e) }, mind: { pause: () => {}, spont: null },
    voice: { muted: false, stop: () => ({}) }, eyes: { stop: () => {} }, ears: { pause: () => {} }, body: { setListening: () => {} } };
  const document = { dispatchEvent: (e) => { env.events.push(e.detail); return true; } };
  class CustomEvent { constructor(type, init) { this.type = type; this.detail = init && init.detail; } }
  const f = new Function('env', 'T', 'document', 'CustomEvent', 'houseDiff', 'SAFETY_KEYS', 'HANDS_SWITCHES', 'limitOk', 'BREAKER_DEFAULT', 'api', 'house0', `
    let house = house0, unconfirmed = {}, serverSeen = 0, lastResend = 0, eyesGen = 0, eyesState = 'off', earsState = 'off';
    let housePosts = 0, pendingServerHouse = null;
    const performance = { now: () => Date.now() };
    const reprobe = () => {}, renderHud = () => {}, renderRules = () => {}, renderAlive = () => {}, renderSettingsLive = () => {};
    const renderSwitches = () => { env.renders++; };
    const startEyes = () => { env.eyes++; }, startEars = () => { env.ears++; }, showCaption = () => {};
    const needPair = () => { env.needPair++; };
    const ui = { error: (t) => env.errors.push(t) };
    ${SRC}
    return { applyLocal, flip, flipHands, postHouse, serverHouse, setHouse, hisSwitches, swVal,
      get house() { return house; }, set house(v) { house = v; }, get unconfirmed() { return unconfirmed; },
      bump() { housePosts++; } };`);
  return { P: f(env, T, document, CustomEvent, houseDiff, SAFETY_KEYS, HANDS_SWITCHES, limitOk, BREAKER_DEFAULT, api, house), env };
}
const HOUSE = () => ({ switches: { eyes: 'on', ears: 'on', voice: 'on', mind: 'awake' }, updatedAt: 1 });
const ok = (h) => async () => ({ ok: true, status: 200, data: h });

test('applyLocal fires his:switch synchronously for every switch it applies, the five of before and his hands\' four', () => {
  const { P, env } = page({ house: HOUSE(), api: ok(null) });
  const flips = [['eyes', 'off'], ['ears', 'off'], ['voice', 'off'], ['mind', 'paused'], ['will', 'on'],
    ['hands', 'on'], ['screen', 'on'], ['style', 'on'], ['addons', 'on'],
    ['addons', 'off'], ['style', 'off'], ['screen', 'off'], ['hands', 'off'], ['mind', 'awake'], ['will', 'off']];
  for (const [k, v] of flips) {
    const n = env.events.length;
    const r = P.applyLocal(k, v);
    assert.ok(r, k);
    // in the same tick: the house here already has it, and exactly one event went out for it
    assert.deepEqual(env.events.slice(n), [{ key: k, value: v }], `${k} ${v}`);
    assert.equal(P.swVal(P.house.switches, k), v);
  }
  assert.equal(new Set(env.events.map(e => e.key)).size, 9, 'all nine switches');
  assert.deepEqual([...new Set(env.events.map(e => e.key))].sort(), ['addons', 'ears', 'eyes', 'hands', 'mind', 'screen', 'style', 'voice', 'will']);
  // the same value again: nothing applied, nothing fired
  const n = env.events.length;
  assert.equal(P.applyLocal('hands', 'off'), null);
  assert.equal(P.applyLocal('eyes', 'off'), null);
  assert.equal(env.events.length, n);
});

test('missing reads off: a house with no hands switches applies "off" as no change and fires nothing; a Safety check fires no his:switch', () => {
  const { P, env } = page({ house: HOUSE(), api: ok(null) });
  for (const k of HANDS_SWITCHES) { assert.equal(P.swVal(P.house.switches, k), 'off', k); assert.equal(P.applyLocal(k, 'off'), null, k); }
  assert.equal(P.swVal({ hands: 'maybe' }, 'hands'), 'off', 'only the exact "on" is on');
  assert.equal(P.swVal(undefined, 'screen'), 'off');
  assert.deepEqual(env.events, []);
  assert.ok(P.applyLocal('safety.privacy', 'off'));
  assert.deepEqual(env.events, [], 'Safety checks are not switches of his hands');
});

test('serverHouse: the server\'s copy with a hands switch turned off (the Wrist, another tab) runs applyLocal for it here', () => {
  const h0 = { ...HOUSE(), switches: { ...HOUSE().switches, hands: 'on', screen: 'on', style: 'on', addons: 'on' } };
  const { P, env } = page({ house: h0, api: ok(null) });
  // the Wrist's Stop his screen
  P.serverHouse({ ...h0, switches: { ...h0.switches, screen: 'off' }, updatedAt: 5 });
  assert.deepEqual(env.events, [{ key: 'screen', value: 'off' }]);
  assert.equal(P.house.switches.screen, 'off');
  assert.ok(env.kill.some(k => k.switch === 'screen_off' && k.from === 'server'));
  assert.ok(env.bus.some(e => e.kind === 'house.screen_off'), 'he notices');
  // another tab: Hands off (and with it a pause)
  P.serverHouse({ ...h0, switches: { ...h0.switches, screen: 'off', hands: 'off', mind: 'paused' }, updatedAt: 6 });
  assert.deepEqual(env.events.slice(1).map(e => `${e.key} ${e.value}`).sort(), ['hands off', 'mind paused']);
  // his style and add-ons off from the server, one each
  P.serverHouse({ ...P.house, switches: { ...P.house.switches, style: 'off', addons: 'off' }, updatedAt: 7 });
  assert.deepEqual(env.events.slice(3).map(e => `${e.key} ${e.value}`), ['style off', 'addons off']);
  // an echo of what the page already has: nothing
  const n = env.events.length;
  P.serverHouse({ ...P.house, updatedAt: 8 });
  assert.equal(env.events.length, n);
  // a missing switch in the server's copy is off: no flip from "off" here
  P.serverHouse({ switches: { eyes: 'on', ears: 'on', voice: 'on', mind: 'paused' }, updatedAt: 9 });
  assert.equal(env.events.length, n);
});

test('a kill switch of his hands set here holds against an older server copy, and is sent again', async () => {
  const posts = [];
  const h0 = { ...HOUSE(), switches: { ...HOUSE().switches, hands: 'on', screen: 'on' } };
  const { P, env } = page({ house: h0, api: async (p, b) => { posts.push(b); throw new Error('down'); } });
  await P.flip('screen', 'off');
  assert.deepEqual(P.unconfirmed.screen && P.unconfirmed.screen.value, 'off');
  assert.ok(env.bus.some(e => e.kind === 'house.screen_off'));
  // the server, still on its old copy, pushes "on": the page holds "off" and sends it again
  P.serverHouse({ ...h0, updatedAt: 3 });
  assert.equal(P.house.switches.screen, 'off');
  await new Promise(r => setTimeout(r, 20));
  assert.ok(posts.length >= 2 && posts.every(b => b.patch.switches.screen === 'off'), JSON.stringify(posts));
});

test('flipHands: on waits for the house; a 403 pair changes nothing and shows the pairing; off acts at once and needs no pairing', async () => {
  let answer = { ok: false, status: 403, data: { error: 'pair', loosens: ['switches.hands'] } };
  const posts = [];
  const { P, env } = page({ house: HOUSE(), api: async (p, b) => { posts.push(b); return answer; } });
  await P.flipHands('hands', 'on');
  assert.equal(P.swVal(P.house.switches, 'hands'), 'off');
  assert.equal(env.needPair, 1);
  assert.deepEqual(env.events, []);
  assert.deepEqual(env.errors, [], 'a plain pairing line, not an error');
  assert.deepEqual(posts.map(b => b.patch), [{ switches: { hands: 'on' } }]);
  // paired: the house takes it, then the page; one his:switch, one bracket event
  answer = { ok: true, status: 200, data: { ...HOUSE(), switches: { ...HOUSE().switches, hands: 'on' }, updatedAt: 10 } };
  await P.flipHands('hands', 'on');
  assert.equal(P.house.switches.hands, 'on');
  assert.deepEqual(env.events, [{ key: 'hands', value: 'on' }]);
  assert.equal(env.bus.filter(e => e.kind === 'house.hands_on').length, 1);
  // off: here first, in the same tick, before the post is even answered
  answer = { ok: false, status: 403, data: { error: 'pair' } };   // never happens for off; even so it changes nothing here
  const p = P.flipHands('hands', 'off');
  assert.equal(P.house.switches.hands, 'off');
  assert.deepEqual(env.events.at(-1), { key: 'hands', value: 'off' });
  await p;
  assert.equal(P.house.switches.hands, 'off');
  assert.equal(P.unconfirmed.hands.value, 'off');
  // not one of his hands' switches: nothing
  await P.flipHands('eyes', 'off');
  assert.equal(P.house.switches.eyes, 'on');
});

test('setHouse: a refused move (403 pair) leaves the row as the house has it; the server\'s switches come back with his hands\' four', async () => {
  let answer = { ok: false, status: 403, data: { error: 'pair' } };
  const { P, env } = page({ house: { ...HOUSE(), hands: { phoneAllowed: {} } }, api: async () => answer });
  await P.setHouse({ hands: { phoneAllowed: { wallpaper: true } } }, null);
  assert.equal(env.needPair, 1);
  assert.deepEqual(P.house.hands, { phoneAllowed: {} });
  answer = { ok: true, status: 200, data: { ...HOUSE(), switches: { ...HOUSE().switches, hands: 'on', style: 'on' }, hands: { phoneAllowed: { wallpaper: true } }, updatedAt: 4 } };
  await P.setHouse({ hands: { phoneAllowed: { wallpaper: true } } }, null);
  assert.equal(P.house.switches.style, 'on');
  assert.deepEqual(env.events.map(e => `${e.key} ${e.value}`).sort(), ['hands on', 'style on']);
  assert.ok(env.bus.some(e => e.kind === 'house.phoneset' && e.data.added.includes('wallpaper')));
  // a local stop through setHouse fires at once, before the answer
  answer = { ok: true, status: 200, data: { ...P.house, switches: { ...P.house.switches, style: 'off' }, updatedAt: 5 } };
  const p = P.setHouse({ switches: { style: 'off' } }, (h) => ({ ...h, switches: { ...h.switches, style: 'off' } }));
  assert.deepEqual(env.events.at(-1), { key: 'style', value: 'off' });
  await p;
  assert.equal(env.events.filter(e => e.key === 'style' && e.value === 'off').length, 1, 'once, not again on the answer');
});

test('house posts go out in click order: the next waits for the one before (or at most HOUSE_POST_WAIT), each is sent once', async () => {
  const started = [], finish = [];
  const { P } = page({ house: HOUSE(), api: (p, b) => new Promise((res) => {
    started.push(b.patch.switches.eyes);
    finish.push(() => res({ ok: true, status: 200, data: { ...HOUSE(), switches: { ...HOUSE().switches, eyes: b.patch.switches.eyes }, updatedAt: 2 } }));
  }) });
  const a = P.flip('eyes', 'off'), b = P.flip('eyes', 'on'), c = P.flip('eyes', 'off');
  await new Promise(r => setTimeout(r, 30));
  assert.deepEqual(started, ['off'], 'only the first is out while it is unanswered');
  finish[0]();
  await new Promise(r => setTimeout(r, 30));
  assert.deepEqual(started, ['off', 'on']);
  finish[1]();
  await new Promise(r => setTimeout(r, 30));
  assert.deepEqual(started, ['off', 'on', 'off']);
  finish[2]();
  await Promise.all([a, b, c]);
  assert.equal(P.house.switches.eyes, 'off', 'the last click');
  // the wait is bounded: a post that never answers holds the next one HOUSE_POST_WAIT ms, no more
  assert.match(MAIN, /const HOUSE_POST_WAIT = 4000;/);
  assert.match(fnText('function postHouse('), /setTimeout\(res, HOUSE_POST_WAIT\)/);
});
const fnText = (sig) => fn(sig);

test('RESTRICT holds his hands\' switches off and every Safety key on; the page\'s lists come from js/safety.js', () => {
  const R = new Function('SAFETY_KEYS', `${block('const RESTRICT = {', "quiet: 'on' };\n")}return RESTRICT;`)(SAFETY_KEYS);
  for (const k of HANDS_SWITCHES) assert.equal(R[k], 'off', k);
  for (const k of SAFETY_KEYS) assert.equal(R['safety.' + k], 'on', k);
  assert.deepEqual(HANDS_SWITCHES, ['hands', 'screen', 'style', 'addons']);
  assert.ok(!('phone' in R), 'no Phone settings switch: four ticks under Hands');
  // the page names no `look` switch or id of his hands, and the pairing field and slot ids are the plan's
  const HTML = readFileSync(new URL('../../../index.html', import.meta.url), 'utf8');
  for (const id of ['his-card-slot', 'his-pill', 'his-pair', 'his-style', 'his-addons', 'his-phone', 'his-caps', 'swScreen', 'swStyle', 'swAddons']) assert.match(HTML, new RegExp(`id="${id}"`), id);
  assert.doesNotMatch(HTML, /id="his-look|id="swLook/);
  assert.ok(HTML.indexOf('id="his-card-slot"') > HTML.indexOf('id="top"') && HTML.indexOf('id="his-card-slot"') < HTML.indexOf('id="bar"'), 'between #top and #bar');
  assert.ok(HTML.indexOf('css/his.css') > 0 && HTML.indexOf('css/his-card.css') > 0);
});
