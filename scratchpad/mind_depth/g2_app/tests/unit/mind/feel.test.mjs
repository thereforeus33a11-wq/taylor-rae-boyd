// node --test tests/unit/mind/feel.test.mjs -- <feel> in his own words (V5): his word kept, a face found for it.
import test from 'node:test';
import assert from 'node:assert/strict';
import { feelOf, FACES, VALENCE, familyOf, affectOf, FAMILIES, WANTING_RE, WORD_COUNT } from '../../../js/feel.js';
import { VALENCE as OLD_VALENCE } from '../../../js/mind.js';

test('known words and phrases', () => {
  assert.deepEqual(feelOf('sore 0.6'), { word: 'sore', face: 'annoyed', valence: -0.4, strength: 0.6, about: null });
  assert.equal(feelOf('pleased with myself').face, 'smug');
  assert.equal(feelOf('pleased').face, 'smile');
  assert.equal(feelOf('horny').face, 'grin');
  assert.equal(feelOf('turned on 0.9').face, 'grin');
  assert.equal(feelOf('caught off guard').face, 'surprised');
  assert.equal(feelOf('pissed').face, 'angry');
  assert.equal(feelOf('lonesome').face, 'sad');
  assert.equal(feelOf('Pissed off, 0.9').strength, 0.9);
});

test('his sweet words are not shy: only shy and embarrassed are', () => {
  assert.equal(feelOf('smitten').face, 'smile');
  assert.equal(feelOf('soft').face, 'smile');
  assert.equal(feelOf('flustered').face, 'pout');
  assert.equal(feelOf('shy').face, 'shy');
  assert.equal(feelOf('embarrassed').face, 'shy');
});

test('the longest known word inside wins', () => {
  assert.equal(feelOf('pleased as punch').face, 'smile');
  assert.equal(feelOf('kinda pissed off tbh').face, 'angry');
  assert.equal(feelOf('so done with this').face, 'annoyed');
  assert.equal(feelOf('all hot and bothered').face, 'grin');
});

test('a face name used as a word', () => {
  assert.equal(feelOf('grinning').face, 'grin');
  assert.equal(feelOf('pouting a little').face, 'pout');
});

test('an unknown word: neutral, valence 0, and the word kept as he wrote it', () => {
  const f = feelOf('Blorpy 0.7');
  assert.equal(f.word, 'Blorpy');
  assert.equal(f.face, 'neutral');
  assert.equal(f.valence, 0);
  assert.equal(f.strength, 0.7);
  assert.ok(feelOf('not great').valence < 0, 'a low word in it sits a little low');
});

test('strength parse and clamp', () => {
  assert.equal(feelOf('sore').strength, 0.5);
  assert.equal(feelOf('sore 2').strength, 1);
  assert.equal(feelOf('sore -1').strength, 0);
  assert.equal(feelOf('sore .3').strength, 0.3);
  assert.equal(feelOf('sore, 0.8').strength, 0.8);
  assert.equal(feelOf('sore 80%').strength, 0.8);
  assert.equal(feelOf('').face, 'neutral');
});

test('| about: passes through', () => {
  const f = feelOf('pissed 0.8 | about: the landlord');
  assert.equal(f.word, 'pissed');
  assert.equal(f.strength, 0.8);
  assert.equal(f.about, 'the landlord');
  assert.equal(feelOf('smug | about: my nails').about, 'my nails');
});

test('every mapped face is one of the 13, and VALENCE is the same table mind.js exported', () => {
  assert.equal(FACES.length, 13);
  const words = ['pleased', 'smug', 'tickled', 'cackling', 'smitten', 'flustered', 'wanting', 'horny', 'hungry', 'vain',
    'preening', 'cute', 'petty', 'catty', 'bitchy', 'sore', 'put out', 'sulky', 'fed up', 'pissed', 'mean', 'bored',
    'restless', 'curious', 'nosy', 'worried', 'on edge', 'tender', 'soft', 'hurt', 'lonesome', 'low', 'tired', 'stunned'];
  for (const w of words) assert.ok(FACES.includes(feelOf(w).face), w);
  for (const f of FACES) assert.ok(f in VALENCE, f);
  assert.equal(OLD_VALENCE, VALENCE);
});

// (MIND1) his words read right: a family for every word, negation, the sharp words sharp, hungry is food -------------
test('MIND1: "not pleased" is a sulk and sits low; "not mad" is no feeling to steer by', () => {
  assert.equal(familyOf('not pleased'), 'sulk');
  assert.ok(feelOf('not pleased').valence < 0);
  assert.equal(affectOf('not pleased').scale, 0.6, 'at 0.6 of his strength');
  assert.equal(familyOf("ain't happy"), 'sulk');
  assert.equal(familyOf('not mad'), null);
  assert.equal(familyOf('no longer bothered'), null);
  assert.ok(feelOf('not mad').valence > 0);
  assert.equal(familyOf('pleased'), 'glow', 'no negator, no turn');
  assert.equal(familyOf('not great'), null, 'a word nothing knows stays neutral');
  assert.equal(feelOf('not mad 0.7').word, 'not mad', 'his word kept as he wrote it');
});

test('MIND1: pissy, miffed, ticked off, hangry and impatient are hot; bitchy, catty, petty, mean, shady and snide are edge', () => {
  for (const w of ['pissy', 'miffed', 'ticked', 'ticked off', 'hangry', 'impatient', 'annoyed', 'irritated', 'fed up']) assert.equal(familyOf(w), 'hot', w);
  for (const w of ['bitchy', 'catty', 'petty', 'mean', 'shady', 'snide']) assert.equal(familyOf(w), 'edge', w);
  for (const w of ['pissy', 'miffed', 'ticked off', 'hangry', 'impatient']) assert.ok(['annoyed', 'angry'].includes(feelOf(w).face), w);
  for (const w of ['shady', 'snide']) assert.equal(feelOf(w).face, 'smug', w);
  // their faces and valence numbers are as they were (the face tests above hold)
  assert.equal(feelOf('bitchy').valence, 0.1); assert.equal(feelOf('catty').face, 'smug');
});

test('MIND1: "hungry" is food, not him wanting; every word has a family', () => {
  assert.ok(!WANTING_RE.test('hungry'));
  assert.notEqual(familyOf('hungry'), 'want');
  for (const w of ['horny', 'wanting', 'turned on', 'thirsty', 'hot and bothered']) assert.equal(familyOf(w), 'want', w);
  assert.ok(WORD_COUNT > 150);
  // every key of his feel list (each of the words this file and feel.js know) lands in one of the nine
  const keys = ['pleased', 'pleased with myself', 'smug', 'tickled', 'cackling', 'giggly', 'giddy', 'silly', 'delighted', 'happy', 'glad',
    'good', 'content', 'cozy', 'relaxed', 'relieved', 'grateful', 'sweet', 'warm', 'loved', 'adored', 'seen', 'pampered', 'cute',
    'pretty', 'tender', 'soft', 'smitten', 'amused', 'excited', 'hyped', 'thrilled', 'eager', 'keen', 'vain', 'preening', 'proud',
    'cocky', 'confident', 'gorgeous', 'hot', 'fabulous', 'serving', 'feeling myself', 'full of myself', 'dolled up', 'done up',
    'primped', 'spoiled', 'triumphant', 'admired', 'unbothered', 'sly', 'sneer', 'smirk', 'sassy', 'wanting', 'horny', 'turned on',
    'hungry', 'thirsty', 'flirty', 'frisky', 'naughty', 'slutty', 'lusty', 'hot and bothered', 'teasing', 'playful', 'cheeky',
    'devilish', 'wicked', 'mischievous', 'needy', 'bratty', 'petty', 'catty', 'bitchy', 'mean', 'snippy', 'salty', 'spiteful', 'sore',
    'cranky', 'irritated', 'annoyed', 'offended', 'bitter', 'grossed out', 'disgusted', 'fed up', 'over it', 'done', 'bothered',
    'pissy', 'miffed', 'ticked', 'ticked off', 'hangry', 'impatient', 'shady', 'snide', 'mad', 'angry', 'pissed', 'pissed off',
    'insulted', 'furious', 'livid', 'put out', 'sulky', 'pouty', 'huffy', 'grumpy', 'moody', 'in a mood', 'whiny', 'jealous',
    'envious', 'ignored', 'left on read', 'neglected', 'bent out of shape', 'achy', 'hungover', 'flustered', 'sad', 'blue', 'down',
    'low', 'gloomy', 'hurt', 'stung', 'lonesome', 'lonely', 'homesick', 'wistful', 'lost', 'rejected', 'ashamed', 'drained',
    'exhausted', 'miserable', 'heartbroken', 'crushed', 'worried', 'on edge', 'nervous', 'anxious', 'scared', 'unsure', 'guilty',
    'sorry', 'awkward', 'shy', 'embarrassed', 'curious', 'nosy', 'interested', 'intrigued', 'thoughtful', 'pensive', 'confused',
    'restless', 'stunned', 'caught off guard', 'surprised', 'startled', 'shocked', 'taken aback', 'spooked', 'bored', 'tired',
    'sleepy', 'wiped', 'lazy', 'chill', 'calm', 'fine', 'okay', 'meh'];
  assert.equal(keys.length, WORD_COUNT, 'the list above is every word feel.js knows');
  for (const k of keys) assert.ok(FAMILIES.includes(familyOf(k)), `${k}: ${familyOf(k)}`);
  assert.equal(familyOf('Blorpy'), null, 'an unknown word: no family');
});
