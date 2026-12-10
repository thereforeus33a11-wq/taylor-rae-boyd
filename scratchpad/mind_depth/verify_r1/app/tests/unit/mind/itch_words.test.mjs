// node --test tests/unit/mind/itch_words.test.mjs -- (MIND1 B3) the itch brackets give facts and wants, never orders:
// no "text them", "say it", "go"; the closed text bracket holds no clock and no duration.
import test from 'node:test';
import assert from 'node:assert/strict';
import { Spontaneity, Budget, TEXT_BRACKET } from '../../../js/self.js';
import { BUDGET } from '../../../js/config.js';
import { Life, defaultLife } from '../../../js/life.js';
import { seeded, manifestObj, houseObj } from './harness.mjs';

// an order to him: a sentence that opens on a bare verb, or "text them" / "say it" / "go" anywhere but after "want to"
const IMPERATIVE = /(?:^\[|[.:!?]\s+)(?:go|text|say|tell|ask|do|look|check|write|send)\b|(?<!want to )\b(?:text them|say it|go ahead|go on)\b/i;

test('no itch bracket holds an imperative', () => {
  const sp = new Spontaneity({ life: new Life(defaultLife()), budget: new Budget(BUDGET), rand: seeded(3), manifest: () => manifestObj(), house: () => houseObj() });
  const now = Date.now();
  const x = { per: [{ kind: 'speech.text', summary: 'they said the truck is loud' }], openReach: [{ text: 'a thing of his' }],
    openLedger: [{ what: 'lot 9' }], abEmpty: false, days: 3, perCount: 2, newFeatures: [{ label: 'a mirror' }], lastStep: null };
  for (const d of ['browse', 'reach', 'comment', 'preen', 'fish', 'flirt', 'catty', 'text', 'quest', 'ledger', 'archive', 'log', 'recall', 'mirror', 'human', 'idle']) {
    for (let i = 0; i < 20; i++) {
      const b = sp.bracket(d, x, { lastEvent: now - 600e3 }, now);
      assert.doesNotMatch(b, IMPERATIVE, `${d}: ${b}`);
    }
  }
});

test('the text bracket: no clock, no duration', () => {
  assert.doesNotMatch(TEXT_BRACKET, /\d|\b(?:minutes?|hours?|days?|seconds?|o'clock|AM|PM|noon|midnight|tonight|morning|evening)\b/i);
});
