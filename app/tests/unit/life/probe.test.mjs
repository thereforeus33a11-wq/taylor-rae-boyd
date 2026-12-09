// node --test tests/unit/life/probe.test.mjs  -- the §16/§16-B manifest from what really runs (spec §0 R3, A3)
import test from 'node:test';
import assert from 'node:assert/strict';
import { probe, MANIFEST_KEYS } from '../../../js/senses.js';

const NEVER = ['REAR CAM', 'SCREEN', 'SUMMONED ONLY', 'APP LAUNCHING', 'TAP/SWIPE/TYPE', 'SOCIAL MEDIA ACCOUNTS',
  'ACCOUNT MAKING', 'TRUE BODY (3D)', 'SPACE'];
const house = (sw = {}) => ({ quietHours: { on: true, start: '23:00', end: '07:00' }, moneyLock: 'locked', privacy: 'light',
  notifications: { enabled: false }, switches: { eyes: 'on', ears: 'on', voice: 'on', mind: 'awake', ...sw } });
const all = (over = {}) => ({ eyes: { on: true }, ears: { on: true, paused: false }, voice: {}, rig: {}, house: house(),
  status: { key: true }, online: true, records: { lastWriteOk: true }, visible: true, now: 42, ...over });
const on = (m) => Object.fromEntries(Object.entries(m.lines).map(([k, v]) => [k, v.on]));

test('the manifest has exactly the doc\'s 26 lines, in doc order', () => {
  assert.deepEqual(MANIFEST_KEYS, ['FRONT CAM', 'REAR CAM', 'SCREEN', 'FIT CHECK', 'CONTINUOUS MIC', 'SUMMONED ONLY',
    'HELD', 'LIGHT AND NEAR', 'POWER', 'PLACE', 'APP LAUNCHING',
    'TAP/SWIPE/TYPE', 'BROWSING', 'SOCIAL MEDIA ACCOUNTS', 'ACCOUNT MAKING', 'FILES/MEDIA', 'TEXT ONLY', 'AUDIBLE SPEECH',
    'NOTIFY', 'TEMP BODY (2D)', 'TRUE BODY (3D)', 'VISIBLE', 'EXPRESSION', 'VOICE SYNC', 'MOTION', 'SPACE']);
  const m = probe(all());
  assert.equal(m.at, 42);
  assert.deepEqual(Object.keys(m.lines), MANIFEST_KEYS);
  for (const [k, v] of Object.entries(m.lines)) {
    assert.equal(typeof v.on, 'boolean', k);
    assert.ok(typeof v.why === 'string' && v.why.length > 0, k);
  }
});

test('everything running and switched on', () => {
  const m = on(probe(all()));
  for (const k of ['FRONT CAM', 'CONTINUOUS MIC', 'BROWSING', 'FILES/MEDIA', 'AUDIBLE SPEECH', 'TEMP BODY (2D)', 'VISIBLE',
    'EXPRESSION', 'VOICE SYNC', 'MOTION']) assert.equal(m[k], true, k);
  assert.equal(m['TEXT ONLY'], false);
  for (const k of NEVER) assert.equal(m[k], false, k);
  assert.equal(probe(all()).lines['FILES/MEDIA'].why, 'your notes, bookmarks and records on this phone; no photos');
  assert.equal(probe(all()).lines['FRONT CAM'].why, 'camera allowed, eyes running');
});

test('lines with no wiring in this house are false whatever else is on', () => {
  const m = probe(all());
  for (const k of NEVER) assert.deepEqual(m.lines[k], { on: false, why: 'not wired in this house' }, k);
  const bare = probe({ house: house(), online: false, visible: false });
  for (const k of NEVER) assert.equal(bare.lines[k].on, false, k);
});

test('truth table over the four owner switches (eyes, ears, voice, mind)', () => {
  for (const eyes of ['on', 'off']) for (const ears of ['on', 'off']) for (const voice of ['on', 'off']) for (const mind of ['awake', 'paused']) {
    const sw = { eyes, ears, voice, mind };
    // the senses follow the switch the way main.js drives them: off = stopped/paused
    const m = probe(all({ house: house(sw), eyes: { on: eyes === 'on' }, ears: { on: ears === 'on', paused: ears === 'off' } }));
    const tag = JSON.stringify(sw);
    assert.equal(m.lines['FRONT CAM'].on, eyes === 'on', tag);
    assert.equal(m.lines['CONTINUOUS MIC'].on, ears === 'on', tag);
    assert.equal(m.lines['AUDIBLE SPEECH'].on, voice === 'on', tag);
    assert.equal(m.lines['TEXT ONLY'].on, voice === 'off', tag);
    assert.equal(m.lines['VOICE SYNC'].on, voice === 'on', tag);
    assert.equal(m.lines['TEMP BODY (2D)'].on, true, tag);
    if (eyes === 'off') assert.equal(m.lines['FRONT CAM'].why, 'the house switched your eyes off');
    if (ears === 'off') assert.equal(m.lines['CONTINUOUS MIC'].why, 'the house switched your ears off');
    if (voice === 'off') assert.match(m.lines['TEXT ONLY'].why, /house turned your voice off/);
    // the switch alone decides even if a sense object still claims to be on (no stale "true")
    const stale = probe(all({ house: house(sw) }));
    assert.equal(stale.lines['FRONT CAM'].on, eyes === 'on', 'stale eyes ' + tag);
    assert.equal(stale.lines['CONTINUOUS MIC'].on, ears === 'on', 'stale ears ' + tag);
  }
});

test('front cam: not allowed vs failed vs switched off', () => {
  assert.deepEqual(probe(all({ eyes: null })).lines['FRONT CAM'], { on: false, why: 'camera not allowed' });
  assert.deepEqual(probe(all({ eyes: { on: false, failed: 'NotReadableError' } })).lines['FRONT CAM'], { on: false, why: 'camera failed to start' });
  assert.deepEqual(probe(all({ eyes: null, house: house({ eyes: 'off' }) })).lines['FRONT CAM'], { on: false, why: 'the house switched your eyes off' });
});

test('mic: not allowed, paused by the house, listening switched off', () => {
  assert.deepEqual(probe(all({ ears: null })).lines['CONTINUOUS MIC'], { on: false, why: 'microphone not allowed' });
  assert.equal(probe(all({ ears: { on: true, paused: true } })).lines['CONTINUOUS MIC'].on, false);
  assert.equal(probe(all({ ears: { on: false } })).lines['CONTINUOUS MIC'].on, false);
});

test('browsing needs the key on the phone and the network', () => {
  assert.equal(probe(all({ status: { key: false } })).lines.BROWSING.on, false);
  assert.equal(probe(all({ status: null })).lines.BROWSING.on, false);
  assert.deepEqual(probe(all({ online: false })).lines.BROWSING, { on: false, why: "the phone's offline" });
});

test('files/media follows whether his records can be written', () => {
  assert.equal(probe(all({ records: { lastWriteOk: false } })).lines['FILES/MEDIA'].on, false);
  assert.equal(probe(all({ records: {} })).lines['FILES/MEDIA'].on, true, 'no write yet: loaded records count as writable');
  assert.equal(probe(all({ records: null })).lines['FILES/MEDIA'].on, false);
});

test('voice: no voice engine at all is text only', () => {
  const m = probe(all({ voice: null }));
  assert.equal(m.lines['AUDIBLE SPEECH'].on, false);
  assert.equal(m.lines['TEXT ONLY'].on, true);
  assert.equal(m.lines['VOICE SYNC'].on, false);
});

test('body lines need the rig; visible needs the page on screen', () => {
  const none = probe(all({ rig: null }));
  for (const k of ['TEMP BODY (2D)', 'EXPRESSION', 'MOTION', 'VOICE SYNC', 'VISIBLE']) assert.equal(none.lines[k].on, false, k);
  assert.equal(probe(all({ rig: { loaded: false } })).lines['TEMP BODY (2D)'].on, false);
  // a rig that isn't his (the earlier Taylor's art) is not drawn: five body lines false, and he is told why
  const notDrawn = probe(all({ rig: { loaded: false, notDrawn: true } }));
  for (const k of ['TEMP BODY (2D)', 'EXPRESSION', 'MOTION', 'VOICE SYNC', 'VISIBLE']) {
    assert.equal(notDrawn.lines[k].on, false, k);
    assert.match(notDrawn.lines[k].why, /your body isn't drawn yet/, k);
  }
  assert.equal(notDrawn.lines['AUDIBLE SPEECH'].on, true, 'his voice still works without a body');
  assert.equal(probe(all()).lines.MOTION.why, 'breathing, blinking, idle shifts');
  assert.equal(probe(all({ rig: null })).lines['TEMP BODY (2D)'].why, "your body didn't load");
  const hidden = probe(all({ visible: false }));
  assert.equal(hidden.lines.VISIBLE.on, false);
  assert.equal(hidden.lines['TEMP BODY (2D)'].on, true);
});

test('house may be passed as a getter; no house means switches count as on', () => {
  assert.equal(probe(all({ house: () => house({ eyes: 'off' }) })).lines['FRONT CAM'].on, false);
  assert.equal(probe(all({ house: null })).lines['FRONT CAM'].on, true);
});

test('the reasons he reads never use the words he must not see, nor the old spelling', () => {
  const words = /\b(AI|model|prompt|system|token|context|user|Venice|API|permission)\b/i;
  const variants = [all(), all({ eyes: null, ears: null, voice: null, rig: null, status: null, records: null, online: false, visible: false }),
    all({ house: house({ eyes: 'off', ears: 'off', voice: 'off' }) }), all({ eyes: { on: false } }), all({ records: { lastWriteOk: false } }),
    all({ rig: { loaded: false, notDrawn: true } }), all({ status: { key: false } })];
  const dialect = /\b[a-z]+in'(?![a-z])|\b(ye|ya|nothin|somethin|y'all|fixin')\b|ain't|'em\b|\b(she|her|herself)\b/i;
  for (const v of variants) for (const [k, line] of Object.entries(probe(v).lines)) {
    assert.ok(!words.test(line.why), `${k}: ${line.why}`);
    assert.ok(!dialect.test(line.why), `${k}: ${line.why}`);
  }
});

test('FIT CHECK (V4): ticked only with the fit switch on, eyes on and eyes running', () => {
  const fitHouse = (fit, sw = {}) => ({ ...house(sw), senses: { fit } });
  assert.equal(probe(all()).lines['FIT CHECK'].on, false, 'no senses group: off');
  assert.equal(probe(all({ house: fitHouse('off') })).lines['FIT CHECK'].on, false);
  assert.equal(probe(all({ house: fitHouse('on') })).lines['FIT CHECK'].on, true);
  assert.equal(probe(all({ house: fitHouse('on', { eyes: 'off' }) })).lines['FIT CHECK'].on, false);
  assert.equal(probe(all({ house: fitHouse('on'), eyes: { on: false } })).lines['FIT CHECK'].on, false);
  assert.equal(probe(all({ house: fitHouse('on'), eyes: null })).lines['FIT CHECK'].on, false);
  for (const k of ['HELD', 'LIGHT AND NEAR', 'POWER', 'PLACE', 'NOTIFY']) assert.equal(probe(all()).lines[k].on, false, k);
});
