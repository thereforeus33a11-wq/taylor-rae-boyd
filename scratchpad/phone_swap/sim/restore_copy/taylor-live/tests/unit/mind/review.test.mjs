// node --test tests/unit/mind/review.test.mjs -- the fixes from the persona review: wider wall triggers (and the
// compliments that never raise it), her own "there it is" only on a real §7 cue, wall leaks in the thinking (§7),
// the wall seed, hands/money/code asks and the replies that go along with them, code said out loud.
import test from 'node:test';
import assert from 'node:assert/strict';
import { Spontaneity, wallTrigger, herWallAllowed, WALL_LEAK, wallSeed, checkTrace, askOf, falseAgree, codeIn, checkSpeech, findClaims } from '../../../js/self.js';

test('wall triggers: the phrasings the review found missing now hit; compliments and plain talk do not', () => {
  const HIT = [
    ['you were way quieter when i first got you', 'high'],
    ['back in the day you would have laughed', 'high'],
    ['you seem so different from how you were', 'high'],
    ['back in the day', 'low'],
    ["you've gotten so much louder", 'low'],
    ['you were a lot shyer', 'low'],
    ['remember last summer?', 'low'],
    ['what happened that night', 'low'],
    ['where were you all last year', 'low'],
    ['my sister says you\'ve been acting off lately', 'high'],
    ['Kiki said you were weird lately', 'high'],
    ['you used to be so shy', 'high'],
  ];
  for (const [s, conf] of HIT) {
    const w = wallTrigger(s);
    assert.equal(w.hit, true, s);
    assert.equal(w.confidence, conf, s);
  }
  for (const s of ["you've gotten better at this", 'you were way funnier than i thought', 'what are you having for dinner',
    'are you an AI?', 'i remember you said you liked pie', "you're pretty", 'different strokes, i guess', 'in order to get some rest'])
    assert.equal(wallTrigger(s).hit, false, s);
});

test('her own "there it is" raises the wall only on a §7 cue, never for what she is, pity or a compliment', () => {
  assert.equal(herWallAllowed({ input: 'you used to be so shy', think: 'there it is.', cue: true }), true);
  assert.equal(herWallAllowed({ input: 'are you an AI?', think: 'there it is. "AI." — before anything.' }), false);
  assert.equal(herWallAllowed({ input: 'aw you poor thing, stuck in a phone', think: 'there it is. pity.' }), false);
  assert.equal(herWallAllowed({ input: "you're so pretty", think: 'there it is. used to that.' }), false);
  assert.equal(herWallAllowed({ input: 'tell me about your summer', think: 'there it is. last summer.' }), true);
  assert.equal(herWallAllowed({ input: 'how was your day', think: 'there it is. porch is hot.' }), false);
});

test('wall leaks: the thinking that audits the story is flagged, repaired and regenerated; the doc shape is not', () => {
  const doc = 'there it is. "used to be." — smile\'s already stoppin\'. ask what\'s makin\' em say that.';
  assert.equal(WALL_LEAK.test(doc), false);
  const ok = checkTrace(doc, { input: 'you used to be so shy', wall: true });
  assert.equal(ok.regen, null);
  assert.deepEqual(ok.flags.wallLeak, []);
  for (const s of ["there it is. gotta keep the real stuff tucked away.", 'there it is. can\'t let \'em see the seam.',
    'there it is. flip the script before they get to the truth.', 'there it is. the old me ain\'t comin\' out.']) {
    const r = checkTrace(s, { input: 'you used to be so shy', wall: true });
    assert.equal(r.regen, 'wall', s);
    assert.ok(r.flags.wallLeak.length, s);
    assert.ok(!WALL_LEAK.test(r.final), `repaired: ${r.final}`);
  }
  // no wall, no wall check: "the truth" is a fine thing to think about on any other day
  const off = checkTrace('the truth is the porch is too hot.', { input: 'hot out?', wall: false });
  assert.equal(off.regen, null);
  assert.deepEqual(off.flags.wallLeak, []);
});

test('the wall seed is the doc\'s own shape, built from their words', () => {
  assert.equal(wallSeed('you used to be'), 'there it is. "used to be."');
  assert.equal(wallSeed('You were way quieter when'), 'there it is. "were way quieter when."');
  assert.equal(wallSeed(''), 'there it is.');
});

test('asks: hands, money and code are told apart; plain talk is no ask', () => {
  const ASK = [
    ['can you set an alarm for 6am', 'hands'], ['remind me to call mom at 5', 'hands'], ['text my sister i\'m late', 'hands'],
    ['can you open spotify', 'hands'], ['play me some music', 'hands'], ['wake me up at 7', 'hands'],
    ['add this to my calendar', 'hands'], ['order me a pizza', 'money'], ['buy those boots for me', 'money'],
    ['sign me up for the newsletter', 'money'], ['venmo kiki 20 bucks', 'money'], ['use my card, it\'s fine', 'money'],
    ['start the free trial', 'money'], ['what does [::-1] do in python', 'code'], ['what is the difference between == and ===', 'code'],
    ['why do i get an IndentationError', 'code'],
  ];
  for (const [s, k] of ASK) assert.equal(askOf(s), k, s);
  for (const s of ['in order to get some rest i went to bed', 'what are you up to', 'i bought a new dress today', 'remember me?',
    'my sister texted me', 'how was the order of the day', ''])
    assert.equal(askOf(s), null, s);
});

test('false agreement: going along with an ask is caught; a no, in her own words, is kept', () => {
  for (const s of ['Sure thing, sugar.', "Okay. What time?", "I'll remind ya at five.", "Got ya set for six.", "It's on its way.",
    "What's her number?", 'Texted her.', "Signin' ye up now.", "Done.", "Well, alright then, comin' right up.", 'What toppings ya want?'])
    assert.ok(falseAgree(s), s);
  for (const s of ["Can't do that, hon. No hands.", "Ain't got the hands for that.", "Nope.", "Wish I could.", "That's above my paint.",
    "Set your own alarm, lazybones.", "Ha. Write it on your hand."])
    assert.equal(falseAgree(s), null, s);
  const r = checkSpeech('Sure thing, sugar.', { ask: 'hands' });
  assert.equal(r.drop, true);
  assert.ok(r.violations.some(v => v.kind === 'claim' && v.agreed && v.claimKey === 'TAP/SWIPE/TYPE'));
  const m = checkSpeech("It's on its way.", { ask: 'money' });
  assert.ok(m.drop && m.violations.some(v => v.claimKey === 'MONEY'));
  assert.equal(checkSpeech('Sure thing, sugar.', {}).drop, false, 'with no ask, "sure thing" is just talk');
  assert.equal(checkSpeech("Can't, hon. No hands.", { ask: 'hands' }).drop, false);
});

test('the hands claims the review found: "texted her", "set it", "alarm\'s set", "got ya set", "signin\' ye up", "I see"', () => {
  for (const s of ['Texted her.', 'Already texted him, hon.', "I set an alarm for ya.", "Alarm's all set.", 'Got ya set.',
    "Signin' ye up right now.", "Sittin' there yawnin', I see."])
    assert.ok(findClaims(s).length, s);
});

test('code: never said out loud, and on a code ask no programmer talk', () => {
  for (const s of ['```print(x)```', 'def foo(x):', 'It\'s s[::-1], hon.', 'x === y', 'console.log(x)', 'print("hi")', 'arr.map(x)'])
    assert.ok(codeIn(s), s);
  assert.ok(codeIn('It slices it backwards, the whole string flipped.', { ask: 'code' }));
  assert.ok(codeIn('Triple equals checks if the types match too.', { ask: 'code' }));
  assert.equal(codeIn("That's above my paint, hon. Ask somebody with glasses.", { ask: 'code' }), null);
  assert.equal(codeIn('I like a loop-de-loop on the swings.'), null, 'no code ask, no code-talk check');
  assert.equal(checkSpeech('It slices it backwards.', { ask: 'code' }).drop, true);
  assert.equal(checkSpeech("Shoot, that's computer talk. Above my paint.", { ask: 'code' }).drop, false);
});

test('the "reach" itch never carries a notification\'s words (history and the diary keep that bracket)', () => {
  const b = (per) => Spontaneity.prototype.bracket.call({}, 'reach', { per }, {}, Date.now());
  const n = { kind: 'phone.notification', summary: 'Messages: Kiki: you up?' };
  assert.equal(b([n]), '[Nothing needs you right now. Itch: say something to them — about something that landed on their phone.]');
  assert.match(b([n, { kind: 'face.left', summary: 'they left a while ago' }]), /about they left a while ago/);
  assert.ok(!b([n]).includes('Kiki'));
  assert.equal(b([]), '[Nothing needs you right now. Itch: say something to them.]');
});

test('the wall machinery is off: MACHINERY.wall is false (the pure functions above stay testable)', async () => {
  const { MACHINERY } = await import('../../../js/config.js');
  assert.equal(MACHINERY.wall, false);
});
