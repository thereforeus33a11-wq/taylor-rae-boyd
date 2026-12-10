// Quiet hours on the mind's side (review, M1): js/life.js inQuietHours against the same vectors serve.py's quiet_now
// reads (tests/unit/alive/fixtures/quiet_vectors.json), so the house and the mind never disagree about the clock.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { inQuietHours } from '../../../js/life.js';

const V = JSON.parse(readFileSync(new URL('../alive/fixtures/quiet_vectors.json', import.meta.url), 'utf8')).vectors;

function localMs(at) {
  const [h, m] = at.split(':').map(Number), d = new Date();
  d.setHours(h, m, 0, 0);
  return d.getTime();
}

test('the shared quiet-hour vectors', () => {
  assert.ok(V.length >= 20);
  for (const v of V) assert.equal(inQuietHours(v.house, localMs(v.at)), v.quiet, v.why);
});
