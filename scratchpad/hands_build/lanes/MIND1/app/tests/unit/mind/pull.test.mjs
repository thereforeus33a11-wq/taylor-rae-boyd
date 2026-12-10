// node --test tests/unit/mind/pull.test.mjs -- (MIND1) how much each itch toward somebody weighs, from his own marks
// on them (liking, interest, irritation as they stand now) and where he stands with them. It only reads his marks.
import test from 'node:test';
import assert from 'node:assert/strict';
import { pullOf, freshRecord, IRRITATION_HALF } from '../../../js/people.js';

const NOW = Date.UTC(2026, 11, 9, 18, 0);
const near = (a, b) => Math.abs(a - b) < 1e-9;
const rec = (feel = {}, stance = 'open') => {
  const r = freshRecord('x', 'other', NOW);
  r.lastSeen = new Date(NOW).toISOString();
  Object.assign(r.feel, { at: NOW, fadeAt: NOW }, feel);
  r.stance = { is: stance, at: null, why: '' };
  return r;
};
const KEYS = ['reach', 'comment', 'fish', 'flirt', 'text'];

test('no marks: every pull is 1 (nobody, or a fresh record)', () => {
  for (const p of [pullOf(null, NOW), pullOf(rec(), NOW)]) for (const k of KEYS) assert.equal(p[k], 1, k);
});

test('the table: liking, interest and irritation each move the pulls their own way', () => {
  const L = pullOf(rec({ liking: 1 }), NOW);
  assert.ok(near(L.reach, 1.5) && near(L.comment, 1) && near(L.fish, 1.4) && near(L.flirt, 1.6) && near(L.text, 1.6));
  const I = pullOf(rec({ interest: 1 }), NOW);
  assert.ok(near(I.reach, 1.4) && near(I.comment, 1.3) && near(I.fish, 1) && near(I.flirt, 1) && near(I.text, 1.3));
  const R = pullOf(rec({ irritation: 1 }), NOW);
  assert.ok(near(R.reach, 1.3) && near(R.comment, 1.5), 'irritated, he still cuts in and needles');
  assert.ok(near(R.fish, 0.4) && near(R.flirt, 0) && near(R.text, 0.5), "but doesn't fish for their eyes or flirt");
  const sour = pullOf(rec({ liking: -1, irritation: 1 }), NOW);
  assert.ok(near(sour.reach, 0.8) && near(sour.fish, 0) && near(sour.flirt, 0));
  const big = pullOf(rec({ liking: 5, interest: 5 }), NOW);
  for (const k of KEYS) assert.ok(big[k] <= 2, `${k} capped at 2`);
  const low = pullOf(rec({ liking: -5, interest: -5 }), NOW);
  assert.ok(low.reach >= 0.2 && low.comment >= 0.2, 'reach and comment floor at 0.2');
});

test('irritation fades on its clock: after one half-life it counts half', () => {
  const r = rec({ irritation: 1 });
  assert.ok(near(pullOf(r, NOW + IRRITATION_HALF).comment, 1.25));
});

test('where he stands: cut off or avoided, every pull is 0; cool scales by 0.4 and takes flirting off', () => {
  for (const s of ['cut', 'avoid']) {
    const p = pullOf(rec({ liking: 1, interest: 1 }, s), NOW);
    for (const k of KEYS) assert.equal(p[k], 0, `${s} ${k}`);
  }
  const c = pullOf(rec({ liking: 1 }, 'cool'), NOW);
  assert.ok(near(c.reach, 0.6) && near(c.text, 0.64));
  assert.equal(c.flirt, 0, 'flirting needs him open with them');
});

test('it reads his marks and never writes one', () => {
  const r = rec({ liking: 0.4, irritation: 0.7 });
  const before = JSON.stringify(r);
  pullOf(r, NOW + 3600e3);
  assert.equal(JSON.stringify(r), before);
});
