// LIVE_SIGHT_SPEC §4.2 step 6: the One Euro filter (minimum cutoff 1.0 Hz, beta 0.05 on mm).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { OneEuro, OneEuroVec, ONE_EURO_DEFAULTS } from '../../../js/livesight/filter.js';
import { rng } from './lib/face_fixture.mjs';

const STEP = 1000 / 12;

test('the spec\'s settings are the defaults', () => {
  assert.deepEqual({ ...ONE_EURO_DEFAULTS }, { minCutoff: 1.0, beta: 0.05, dCutoff: 1.0 });
});

test('at rest it takes out landmark jitter', () => {
  const r = rng(1), f = new OneEuro();
  const raw = [], out = [];
  for (let i = 0; i < 600; i++) {
    const x = 350 + r.normal() * 3;
    raw.push(x); out.push(f.filter(x, i * STEP));
  }
  const sd = (xs) => { const m = xs.reduce((a, b) => a + b, 0) / xs.length; return Math.sqrt(xs.reduce((a, b) => a + (b - m) ** 2, 0) / xs.length); };
  assert.ok(sd(out.slice(50)) < 0.6 * sd(raw.slice(50)), `${sd(out.slice(50))} vs ${sd(raw.slice(50))}`);
});

test('it keeps up when they move', () => {
  const f = new OneEuro();
  let y = 0;
  for (let i = 0; i < 36; i++) y = f.filter(i * 25, i * STEP);    // 300 mm/s sideways
  const lag = 35 * 25 - y;
  assert.ok(lag < 25, `lags ${lag} mm behind at 300 mm/s`);
});

test('a frame handed in twice changes nothing; reset starts over', () => {
  const f = new OneEuro();
  f.filter(10, 0); const a = f.filter(20, 100);
  assert.equal(f.filter(500, 100), a);
  assert.equal(f.filter(500, 50), a);
  f.reset();
  assert.equal(f.filter(7, 200), 7);
  const v = new OneEuroVec(3);
  assert.deepEqual(v.filter([1, 2, 3], 0), [1, 2, 3]);
});
