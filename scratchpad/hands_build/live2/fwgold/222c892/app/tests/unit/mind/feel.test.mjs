// node --test tests/unit/mind/feel.test.mjs -- <feel> in his own words (V5): his word kept, a face found for it.
import test from 'node:test';
import assert from 'node:assert/strict';
import { feelOf, FACES, VALENCE } from '../../../js/feel.js';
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
