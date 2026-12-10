// node --test tests/unit/mind/eyes_words.test.mjs -- (MIND1 B3) what the camera tells him is labels, not prose:
// "camera off", "no face", or "face" with close/far, looking at you/looking away/eyes closed, smiling, mouth open.
import test from 'node:test';
import assert from 'node:assert/strict';
import { Eyes } from '../../../js/eyes.js';

const PROSE = /nobody in view|they're here|right up close|a ways back/i;

test('every describe() output is comma-joined labels of three words or fewer', () => {
  const e = new Eyes(null);
  assert.equal(e.describe(), 'camera off');
  e.on = true;
  assert.equal(e.describe(), 'no face');
  const seen = new Set();
  for (const size of [0.1, 0.3, 0.7]) for (const yaw of [0, 0.6]) for (const eyesClosed of [false, true])
    for (const smile of [0, 0.8]) for (const mouthOpen of [0, 0.6]) {
      e.face = { present: true, x: 0, y: 0, size, yaw, pitch: 0, smile, eyesClosed, mouthOpen };
      const d = e.describe();
      seen.add(d);
      assert.doesNotMatch(d, PROSE, d);
      const bits = d.split(', ');
      assert.equal(bits[0], 'face', d);
      for (const b of bits) assert.ok(b.split(' ').length <= 3 && /^[a-z ]+$/.test(b), d);
    }
  assert.ok(seen.has('face, close, looking at you, smiling'));
  assert.ok(seen.has('face, far, eyes closed'));
  assert.ok(seen.has('face, looking away, mouth open'));
});
