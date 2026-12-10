// node --test tests/unit/mind/shape.test.mjs -- (MIND1 B2) the depth pass doesn't touch owner-switch text: the shape
// lines of runtimeBlock (its <think>/<say> example) are byte for byte the ones from before it, in both Free-will modes.
// fixtures/shape_lines.json was taken from the build before MIND1.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { runtimeBlock } from '../../../js/self.js';
import { houseObj } from './harness.mjs';

const PIN = JSON.parse(readFileSync(new URL('./fixtures/shape_lines.json', import.meta.url), 'utf8'));

test('runtimeBlock shape lines are unchanged, Free will off and on', () => {
  for (const will of ['off', 'on']) {
    const rb = runtimeBlock({ manifestText: '', house: houseObj({}, will), current: {} });
    assert.deepEqual(rb.split('\n').filter(l => /<think>|<say>|<\/think>|<\/say>|shape/i.test(l)), PIN[will], will);
  }
});
