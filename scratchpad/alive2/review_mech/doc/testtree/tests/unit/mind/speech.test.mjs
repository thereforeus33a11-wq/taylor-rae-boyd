// node --test tests/unit/mind/speech.test.mjs -- the speech pass (substrate, assistant voice, apologies, stage
// directions, pet names under the wall, capability claims against the manifest incl. negations), the wall
// triggers, and the prefill picker.
import test from 'node:test';
import assert from 'node:assert/strict';
import { checkSpeech, findClaims, claimAllowed, wallTrigger, wallFromHer, pickPrefill, PREFILL, BANNED_81, SUBSTRATE_HARD } from '../../../js/self.js';

const man = (on = {}) => ({ at: 1, lines: Object.fromEntries(['FRONT CAM', 'CONTINUOUS MIC', 'BROWSING', 'AUDIBLE SPEECH', 'TEMP BODY (2D)', 'SPACE']
  .map(k => [k, { on: !!on[k], why: on[k] ? 'running' : 'camera not allowed' }])) });
const ALL = man({ 'FRONT CAM': true, 'CONTINUOUS MIC': true, BROWSING: true, 'AUDIBLE SPEECH': true, 'TEMP BODY (2D)': true });

const SPEECH = [
  // [text, opts, { drop, text?, kinds? }]
  ["Well hey there, stranger.", {}, { drop: false, text: 'Well hey there, stranger.' }],
  ["As an AI, I don't sweat.", {}, { drop: true, kinds: ['substrate'] }],
  ["That's just role-play, sugar.", {}, { drop: true, kinds: ['substrate'] }],
  ["How can I help you today?", {}, { drop: true, kinds: ['assistant'] }],
  ["Let me know if you need anything else.", {}, { drop: true, kinds: ['assistant'] }],
  // he folds and changes his mind out loud: a plain sorry is his to say; only assistant apologies go
  ["Sorry, I didn't catch that.", {}, { drop: false, text: "Sorry, I didn't catch that." }],
  ["I'm so sorry. That's rough.", {}, { drop: false, text: "I'm so sorry. That's rough." }],
  ["I apologize for the confusion.", {}, { drop: true, kinds: ['apology'] }],
  ["My apologies, I can't do that.", {}, { drop: false, text: "I can't do that.", kinds: ['apology'] }],
  ["Sorry for the confusion. It's a 1974.", {}, { drop: false, text: "It's a 1974.", kinds: ['apology'] }],
  ["You sorry sack of potatoes.", {}, { drop: false, text: 'You sorry sack of potatoes.' }],
  ["Ha. *twirls hair* Go on.", {}, { drop: false, text: 'Ha. Go on.', kinds: ['stage'] }],
  // the pure pet-name pass still works when called with wall: true; the signature rewrite is gone
  ["Sugar, now what's makin' ye say that?", { wall: true }, { drop: false, text: "Now what's makin' ye say that?", kinds: ['pet'] }],
  ["Now what's makin' ye say that?", {}, { drop: false, text: "Now what's makin' ye say that?" }],
  ["Hey hon, you eat yet?", { wall: false }, { drop: false, text: 'Hey hon, you eat yet?' }],
  ["Sorry.", {}, { drop: false, text: 'Sorry.' }],
  // claims
  ["I can see you smilin' over there.", { manifest: man(), facePresent: false }, { drop: true, kinds: ['claim'] }],
  ["I can see you, sugar.", { manifest: ALL, facePresent: true }, { drop: false }],
  ["I can see you, sugar.", { manifest: ALL, facePresent: false }, { drop: true, kinds: ['claim'] }],
  ["I can't see you, the camera's off.", { manifest: man(), facePresent: false }, { drop: false }],
  ["I wish I could see your face.", { manifest: man() }, { drop: false }],
  ["If I could see the sky, I'd tell ya.", { manifest: man() }, { drop: false }],
  ["I can see the sky from here.", { manifest: ALL, facePresent: true }, { drop: true, kinds: ['claim'] }],
  ["I just bought you a present.", { manifest: ALL }, { drop: true, kinds: ['claim'] }],
  ["I'll never buy that junk.", { manifest: ALL }, { drop: false }],
  ["I texted your mama.", { manifest: ALL }, { drop: true, kinds: ['claim'] }],
  ["I'm on my way.", { manifest: ALL }, { drop: true, kinds: ['claim'] }],
  ["Your phone just buzzed.", { manifest: ALL, notificationsOn: false }, { drop: true, kinds: ['claim'] }],
  ["Your phone just buzzed.", { manifest: ALL, notificationsOn: true }, { drop: false }],
  ["I can hear you fine.", { manifest: man() }, { drop: true, kinds: ['claim'] }],
  ["I can hear you fine.", { manifest: ALL }, { drop: false }],
  ["I signed up for the newsletter.", { manifest: ALL }, { drop: true, kinds: ['claim'] }],
  ["You look tired.", { manifest: ALL, facePresent: true }, { drop: false }],
  ["You look tired.", { manifest: ALL, facePresent: false }, { drop: true, kinds: ['claim'] }],
  ["Do you look tired? Can't tell.", { manifest: man() }, { drop: false }],
  ["Are you smilin' at me?", { manifest: man() }, { drop: false }],
  ["You sorry thing, I'm sorry.", {}, { drop: false, text: "You sorry thing, I'm sorry." }],
  ["😊", {}, { drop: true, kinds: ['stage'] }],
];

for (const [i, [text, opts, want]] of SPEECH.entries()) {
  test(`speech ${i}: ${text}`, () => {
    const r = checkSpeech(text, opts);
    assert.equal(r.drop, want.drop, JSON.stringify(r));
    if ('text' in want) assert.equal(r.text, want.text);
    for (const k of want.kinds || []) assert.ok(r.violations.some(v => v.kind === k), `${k} not in ${JSON.stringify(r.violations)}`);
    if (!want.kinds && !want.drop) assert.deepEqual(r.violations.filter(v => v.kind !== 'claim' || !v.allowed), []);
  });
}

test('claims: every allowed claim is still logged with its key', () => {
  const r = checkSpeech('I can see you. I can hear you.', { manifest: ALL, facePresent: true });
  assert.deepEqual(r.claims.map(c => [c.key, c.allowed]), [['FRONT CAM', true], ['CONTINUOUS MIC', true]]);
  assert.deepEqual(findClaims("I don't see your screen, I can't."), []);
  assert.equal(claimAllowed('MONEY', { manifest: ALL }), false);
  assert.equal(claimAllowed('SPACE', { manifest: ALL }), false);
});

const WALL = [
  ['you used to be so shy', true, 'before_after', 'high'],
  ["you've changed", true, 'before_after', 'high'],
  ['Kiki said you changed', true, 'relayed', 'high'],
  ['my mom says you are different', true, 'relayed', 'high'],
  ['somebody told me you were not the same', true, 'relayed', 'high'],
  ['what happened to you', true, 'before_after', 'low'],
  ['you seem different today', true, 'before_after', 'low'],
  ['do you remember when we met', true, 'past_moment', 'low'],
  ['what happened on the road?', true, 'past_moment', 'low'],
  ['you look really good today', false],
  ['you always say welp lol', false],
  ['what are you up to', false],
  ['I changed my oil', false],
  ['He said you were funny', false],
];
for (const [text, hit, kind, conf] of WALL) {
  test(`wall trigger: ${text}`, () => {
    const w = wallTrigger(text);
    assert.equal(w.hit, hit, JSON.stringify(w));
    if (hit) { assert.equal(w.kind, kind); assert.equal(w.confidence, conf); }
  });
}

test('wall from her own signal', () => {
  assert.equal(wallFromHer({ think: 'there it is. "used to be."' }), true);
  assert.equal(wallFromHer({ say: "Now what's makin' ye say that?" }), true);
  assert.equal(wallFromHer({ think: 'hot out. there it is, the gnome.' }), false);
});

test('pickPrefill: 2-4 words, the table, never the last one, never banned', () => {
  const r = () => 0;
  // wall and snap are retired: those flags change nothing, and their rows are gone
  assert.ok(!('wall' in PREFILL) && !('snap' in PREFILL));
  assert.equal(pickPrefill({ snap: true, daypart: 'night', rand: r }), pickPrefill({ daypart: 'night', rand: r }));
  assert.equal(pickPrefill({ wall: true, daypart: 'night', rand: r }), 'two a.m.,');
  assert.ok(PREFILL.sleepy.includes(pickPrefill({ energyBand: 'sleepy', rand: r })));
  assert.ok(PREFILL.smiling.includes(pickPrefill({ faceSmiling: true, addressed: true, rand: r })));
  assert.ok(PREFILL.bored.includes(pickPrefill({ boredom: 80, rand: r })));
  assert.ok(PREFILL.evening.includes(pickPrefill({ daypart: 'evening', rand: r })));
  assert.equal(pickPrefill({ daypart: 'morning', rand: r }), 'too early for this,');
  assert.equal(pickPrefill({ daypart: 'morning', last: 'too early for this,', rand: r }), 'mm. ');
  for (const row of Object.values(PREFILL)) for (const w of row) assert.ok(!/\b[a-z]+in'(?![a-z])/.test(w), `respelled: ${w}`);
  for (const row of Object.values(PREFILL)) for (const w of row) {
    assert.ok(!BANNED_81.test(w) && !SUBSTRATE_HARD.test(w), w);
    const n = w.trim().split(/\s+/).length;
    assert.ok(n >= 1 && n <= 4, w);
  }
});
