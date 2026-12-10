// AG0: time travel that never goes back (AGING_SPEC section 3.2, 3.4, 9; review fix 2). T1 the random-clock property,
// T2 a phone clock set back a year, T3 one pushed ten years ahead, T4 sixty days offline. A fake clock and a fake
// Date header throughout; the server is readAge, the page and the closed-app runner are modelled in lib/sim.mjs.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import * as A from '../../../js/aging/agemath.js';
import * as L from '../../../js/aging/ledger.js';
import { rng } from './lib/rng.mjs';
import { genSeq, runSeq } from './lib/sim.mjs';

const here = path.dirname(fileURLToPath(import.meta.url));
const curves = JSON.parse(fs.readFileSync(path.join(here, '../../../js/aging/curves.json'), 'utf8'));
const SEED = Number(process.env.AGING_SEED || 20261210);
const RUNS = Number(process.env.AGING_RUNS || 10000);
const BORN = Date.parse('2026-12-09T20:15:00.000Z');
const A0S = A.ageAtDay0(BORN, A.OWNER_BIRTHDAY);   // his age on day 0 by May 28 (every record starts there)
const realP = (t) => A0S + (t - BORN) / A.YEAR_MS;
const SEC_P = 1000 / A.YEAR_MS;

// a small server: the files, this run's last Date (if any), and a read at true time t with the phone showing wall
function server() {
  const s = {
    files: { ledger: null, self: { born: { at: A.isoOf(BORN), from: 'first words' }, clock: { maxSeenMs: BORN, trustedMs: BORN } } },
    lastDate: null,
    diary: [],
    read(t, wall, { online = true } = {}) {
      if (online) s.lastDate = { dateMs: Math.floor(t / 1000) * 1000, at: t };
      const net = s.lastDate ? { dateMs: s.lastDate.dateMs, sinceMs: t - s.lastDate.at } : null;
      const r = L.readAge(s.files, { wallMs: wall, net, curves, curvesSha: 'x' });
      if (r.wrote) s.files = r.files;
      s.diary.push(...r.diary);
      return r;
    },
    restart() { s.lastDate = null; },
  };
  return s;
}

test(`T1 property: ${RUNS} random sequences of phone clocks, Date on, off and skewed, restarts, tampered files: Pvis never down, never older than real`, () => {
  const r = rng(SEED);
  let reads = 0;
  let tampers = 0;
  let skewed = 0;
  for (let i = 0; i < RUNS; i++) {
    const seq = genSeq(r);
    const out = runSeq(seq, { curves, curvesSha: 'x' });
    assert.deepEqual(out.violations, [], `seed ${SEED}, sequence ${i}: ${JSON.stringify(out.violations[0])}`);
    reads += out.trace.length;
    tampers += out.tampers;
    if (seq.ops.some(o => o.op === 'skew' && o.ms !== 0)) skewed++;
    // the last read is online with a true Date (a second one ten minutes after the first, so a Date held as far ahead
    // of a phone clock set back is applied): he is his real age to the Date header's whole second, or more only where a
    // Date that ran ahead earlier and was confirmed is still being caught up with
    const last = out.trace.at(-1)[0];
    const a0 = A.ageAtDay0(seq.born, A.OWNER_BIRTHDAY);
    const real = Math.max(a0, a0 + (out.trueMs - seq.born) / A.YEAR_MS);
    const hi = Math.max(real, a0 + (Math.max(out.trueMs, out.netHi) - seq.born) / A.YEAR_MS);
    assert.ok(last <= hi + 1e-12 && last >= real - SEC_P - 1e-12, `sequence ${i}: ends at ${last}, real ${real}`);
    assert.ok(L.verifyLedger(out.files.ledger).ok, `sequence ${i}: ledger does not verify`);
  }
  assert.ok(reads > RUNS * 10);
  assert.ok(tampers > RUNS, `only ${tampers} tampers ran`);
  assert.ok(skewed > RUNS / 4, `only ${skewed} sequences had a skewed Date`);
});

test('T2 phone clock set back one year, then 10 days of real time with Date headers: P advances exactly 10 days', () => {
  const s = server();
  const t0 = BORN + 40 * A.DAY_MS;
  s.read(t0, t0);
  const P0 = s.read(t0 + 1000, t0 + 1000).Pvis;
  let prev = P0;
  const back = -Math.floor(A.YEAR_MS);
  for (let h = 1; h <= 240; h++) {
    const t = t0 + 1000 + h * A.HOUR_MS;
    const r = s.read(t, t + back);
    assert.ok(r.Pvis >= prev, 'never drops');
    prev = r.Pvis;
  }
  const P10 = prev;
  assert.ok(Math.abs((P10 - P0) - 10 / 365.2425) < 1e-9, `advanced ${(P10 - P0) * 365.2425} days`);
  assert.ok(s.diary.some(d => d.kind === 'clock_back'));
  assert.ok(s.files.ledger.chain.some(e => e.kind === 'clock_back'));
  // and through a restart with the clock still set back: on the first Date he is where real time says
  s.restart();
  const t = t0 + 1000 + 241 * A.HOUR_MS;
  const held = s.read(t, t + back, { online: false });
  assert.equal(held.Pvis, P10);
  assert.ok(Math.abs(s.read(t, t + back).Pvis - realP(t)) <= SEC_P);
});

test('T3 phone clock pushed 10 years ahead with a Date: P never passes network time; clock_ahead logged', () => {
  const s = server();
  const t0 = BORN + 5 * A.DAY_MS;
  s.read(t0, t0);
  const ahead = 10 * Math.floor(A.YEAR_MS);
  for (let m = 1; m <= 60; m++) {
    const t = t0 + m * 60000;
    const r = s.read(t, t + ahead);
    assert.ok(r.Pvis <= realP(t) + 1e-12, 'not past network time, not even by the clock\'s one-day slack');
    assert.ok(r.Pvis >= realP(t) - SEC_P);
  }
  assert.ok(s.diary.some(d => d.kind === 'clock_ahead'));
  assert.ok(s.files.ledger.chain.some(e => e.kind === 'clock_ahead'));
  assert.ok(s.files.self.clock.maxSeenMs <= t0 + 60 * 60000 + A.DAY_MS);
  // an offline restart with the phone still ahead: he holds; nothing follows the phone
  s.restart();
  const t = t0 + 2 * A.HOUR_MS;
  const r = s.read(t, t + ahead, { online: false });
  assert.ok(r.Pvis <= realP(t));
  assert.equal(r.pending, true);
});

test('T4 60 days offline, phone clock running: P stalls at most at network time + since; the first Date gives real age', () => {
  const s = server();
  const t0 = BORN + 10 * A.DAY_MS;
  s.read(t0, t0);
  // still running: Date + monotonic time since; never past real time
  for (let d = 1; d <= 30; d++) {
    const t = t0 + d * A.DAY_MS;
    const r = s.read(t, t, { online: false });
    assert.ok(r.Pvis <= realP(t) + 1e-12);
    assert.ok(r.Pvis >= realP(t) - SEC_P);
  }
  // a restart with the network still down: he holds at the record (a pause, never a step back)
  const before = s.files.ledger.hw.P;
  s.restart();
  let prev = before;
  for (let d = 31; d <= 60; d++) {
    const t = t0 + d * A.DAY_MS;
    const r = s.read(t, t, { online: false });
    assert.equal(r.Pvis, before, 'holds');
    assert.ok(r.Pvis >= prev);
    prev = r.Pvis;
  }
  // the network is back: one step to real age, to the second
  const t = t0 + 60 * A.DAY_MS + 777;
  const r = s.read(t, t);
  assert.ok(Math.abs(r.Pvis - realP(t)) <= SEC_P, `${(r.Pvis - realP(t)) / SEC_P} s off`);
  assert.ok(r.Pvis > before);
});

test('the AG4 clock change, modelled: a Date moves maxSeenMs on (a clock set back costs nothing) and caps a bad one', () => {
  // today's clock with a phone set back a year would hold for a year; with the Date it moves with real time
  let c = { maxSeenMs: BORN, trustedMs: BORN };
  for (let d = 1; d <= 10; d++) {
    const t = BORN + d * A.DAY_MS;
    c = A.clockStep(c, t - Math.floor(A.YEAR_MS), { dateMs: t, sinceMs: 0 }).clock;
    assert.equal(c.maxSeenMs, t);
  }
  // a first-ever reading 14 years ahead (nothing trusted yet) is trusted once, as today; the first Date caps it
  const bad = BORN + 14 * Math.floor(A.YEAR_MS);
  const first = A.clockStep(null, bad, null);
  assert.equal(first.clock.maxSeenMs, bad);
  const fixed = A.clockStep(first.clock, bad, { dateMs: BORN, sinceMs: 5 });
  assert.equal(fixed.capped, true);
  assert.equal(fixed.ev, 'clock_ahead');
  assert.equal(fixed.clock.maxSeenMs, BORN + 5 + A.DAY_MS);
  // without a Date nothing is pulled back (an earlier run's Date + since may be past trusted + 1 day)
  const kept = A.clockStep({ maxSeenMs: BORN + 9 * A.DAY_MS, trustedMs: BORN }, BORN, null);
  assert.equal(kept.clock.maxSeenMs, BORN + 9 * A.DAY_MS);
});
