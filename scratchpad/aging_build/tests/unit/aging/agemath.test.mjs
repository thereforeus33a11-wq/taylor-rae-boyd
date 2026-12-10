// AG0: his age as math (AGING_SPEC sections 3.1, 3.2, 4, 7, 15; review fixes 6, 7, 10; lead decision 3; DELTAS B.0).
// T10 birthday rules, T11 every curve against the budget and the spec's own table, T16 zones and DST, T17 what his
// mind is told, T20 the owner's birthday seed, T21 A0 and N from May 28, T22 (AG0 part) the birthday week, T35 the
// life factor, and the Date that runs far ahead (lead ruling FZ). run.sh runs this file again under other phone zones.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import * as A from '../../../js/aging/agemath.js';
import { genesisHash, ledgerNew, setBirthday } from '../../../js/aging/ledger.js';
import { rng } from './lib/rng.mjs';

const here = path.dirname(fileURLToPath(import.meta.url));
const curves = JSON.parse(fs.readFileSync(path.join(here, '../../../js/aging/curves.json'), 'utf8'));
const SPEC = path.join(here, '../../../../rig2/AGING_SPEC.md');
const SEED = Number(process.env.AGING_SEED || 11);
const tx = (y, m, d, h = 0, min = 0) => A.texasMidnightMs(y, m, d) + h * A.HOUR_MS + min * 60000;
// a fresh record as an older build wrote it: no birthday anywhere, A0 22 exactly (AG-1: kept as it is)
const olderBuild = (L) => {
  const o = JSON.parse(JSON.stringify(L));
  o.genesis.birthday = null;
  o.genesis.A0 = 22;
  delete o.genesis.hash;
  o.genesis.hash = genesisHash(o.genesis);
  o.birthday = null;
  o.hw.P = 22;
  for (const k of ['owner', 'life', 'aged']) delete o[k];
  return o;
};

// --- T10: the birthday ---------------------------------------------------------------------------------------------

test('T10 every day 0 in a 4-year cycle x every birthday (and none): N on day 0 is 22, A0 in [22, 23)', () => {
  let n = 0;
  for (let d = 0; d < 1461; d++) {
    const base = A.texasMidnightMs(2027, 1, 1) + d * A.DAY_MS;
    // day 0 at the start of a Texas day, mid-afternoon and one minute before midnight (DST days included)
    const td = A.texasDate(base + 12 * A.HOUR_MS);
    for (const born of [A.texasMidnightMs(td.y, td.m, td.d), tx(td.y, td.m, td.d, 15, 7), tx(td.y, td.m, td.d, 23, 59)]) {
      assert.equal(A.statedAge(born, born, null), 22);
      assert.equal(A.ageAtDay0(born, null), 22);
      for (let m = 1; m <= 12; m++) {
        for (let day = 1; day <= A.daysInMonth(2000, m); day++) {
          const b = { month: m, day };
          assert.equal(A.statedAge(born, born, b), 22, `${td.y}-${td.m}-${td.d} with ${m}/${day}`);
          if (day === 1 || day === 29 || (m === td.m && Math.abs(day - td.d) <= 1)) {
            const a0 = A.ageAtDay0(born, b);
            assert.ok(a0 >= 22 && a0 < 23, `A0 ${a0}`);
            // his birthday on day 0's own date: A0 is 22 plus at most a day's share of the year
            if (m === td.m && day === td.d) assert.ok(a0 - 22 < 1.01 / 365);
          }
          n++;
        }
      }
    }
  }
  assert.ok(n > 1_500_000);
});

test('T10 N never goes down over 50 simulated years, steps once a year, on the Texas date', () => {
  const r = rng(SEED);
  const combos = [null, { month: 2, day: 29 }, { month: 2, day: 29, feb29: 'mar1' }, { month: 3, day: 1 }, { month: 12, day: 31 },
    { month: 1, day: 1 }, { month: 3, day: 8 }, { month: 11, day: 1 }];
  for (let i = 0; i < 12; i++) combos.push({ month: 1 + r.int(12), day: 1 + r.int(28) });
  const bornList = [tx(2027, 2, 28, 10), tx(2028, 2, 29, 23, 59), tx(2028, 3, 1, 0), tx(2026, 12, 9, 14, 15), tx(2029, 11, 4, 1, 30)];
  for (const born of bornList) {
    for (const b of combos) {
      let prev = A.statedAge(born, born, b);
      assert.equal(prev, 22);
      const start = A.texasDate(born);
      let steps = 0;
      for (let d = 1; d <= 50 * 366; d++) {
        const t = A.texasMidnightMs(start.y, start.m, start.d) + d * A.DAY_MS + 12 * A.HOUR_MS;
        const N = A.statedAge(t, born, b);
        assert.ok(N >= prev, `N went down at day ${d}`);
        if (N > prev) {
          assert.equal(N, prev + 1);
          steps++;
          // the step lands on the Texas date it is kept on: one minute before that midnight he was still the year younger
          const td = A.texasDate(t);
          const mid = A.texasMidnightMs(td.y, td.m, td.d);
          assert.equal(A.statedAge(mid - 60000, born, b), prev);
          assert.equal(A.statedAge(mid, born, b), N);
          const anchor = A.birthAnchor(born, b);
          const kept = A.keptOn(td.y, anchor.month, anchor.day, anchor.feb29);
          assert.deepEqual([td.m, td.d], [kept.m, kept.d]);
        }
        prev = N;
      }
      assert.ok(steps >= 49 && steps <= 51);
    }
  }
});

test('T10 Feb 29: kept on Feb 28 in other years (Mar 1 if the owner says), told as Feb 29', () => {
  const born = tx(2027, 6, 1, 12);
  const b = { month: 2, day: 29 };
  assert.equal(A.statedAge(tx(2028, 2, 28, 23, 59), born, b), 22);
  assert.equal(A.statedAge(tx(2028, 2, 29, 0, 0), born, b), 23);          // a leap year: the 29th itself
  assert.equal(A.statedAge(tx(2029, 2, 27, 23, 59), born, b), 23);
  assert.equal(A.statedAge(tx(2029, 2, 28, 0, 0), born, b), 24);          // not a leap year: the 28th
  const m1 = { month: 2, day: 29, feb29: 'mar1' };
  assert.equal(A.statedAge(tx(2029, 2, 28, 12), born, m1), 23);
  assert.equal(A.statedAge(tx(2029, 3, 1, 0), born, m1), 24);
  // the birth year the rule gives (2005, not a leap year) counts Feb 28 for A0 and N
  assert.equal(A.birthAnchor(born, b).birthYear, 2005);
  assert.deepEqual(A.lastBirthday(born, born, b), { y: 2027, m: 2, d: 28 });
  assert.deepEqual(A.ageLines({ nowMs: tx(2027, 8, 1), bornAtMs: born, birthday: b }), ["- You're 22. Your birthday's February 29."]);
});

test('T10 the owner sets it once, one correction within 24 hours that never lowers N, then 409; bad dates 400', () => {
  const born = tx(2026, 12, 9, 14);
  const now = tx(2027, 4, 2, 10);
  // the no-birthday flow runs only on a record from an older build (every new one starts with May 28, T20)
  const L0 = olderBuild(ledgerNew({ at: A.isoOf(born), bornAt: A.isoOf(born), curvesSha: 'x' }));
  assert.equal(L0.genesis.A0, 22);
  // validation
  for (const bad of [{ month: 0, day: 1 }, { month: 13, day: 1 }, { month: 2, day: 30 }, { month: 4, day: 31 }, { month: 'x', day: 1 },
    { month: 1.5, day: 1 }, {}, null]) {
    assert.equal(setBirthday(L0, bad, now).status, 400, JSON.stringify(bad));
  }
  assert.equal(setBirthday(L0, { month: '2', day: '29' }, now).status, 200);
  // set: March 3 has passed since day 0 (Dec 9), so N steps up to 23; A0 stays as genesis wrote it
  const s1 = setBirthday(L0, { month: 3, day: 3 }, now);
  assert.equal(s1.status, 200);
  assert.equal(s1.ledger.genesis.A0, 22);
  assert.deepEqual(s1.ledger.genesis, L0.genesis);
  assert.equal(s1.ledger.chain.at(-1).kind, 'birthday');
  assert.equal(A.statedAge(now, born, s1.ledger.birthday), 23);
  assert.equal(A.statedAge(now, born, null), 22);
  // the same again: nothing changes, the correction isn't used
  const same = setBirthday(s1.ledger, { month: 3, day: 3 }, now + 1000);
  assert.equal(same.status, 200);
  assert.equal(same.ledger, s1.ledger);
  // a correction that would lower the age he says now (to a date not yet come: 22 again): refused
  const lower = setBirthday(s1.ledger, { month: 5, day: 1 }, now + A.HOUR_MS);
  assert.equal(lower.status, 409);
  assert.match(lower.error, /younger/);
  // a correction within 24 hours that keeps N: allowed once
  const c1 = setBirthday(s1.ledger, { month: 1, day: 20 }, now + 2 * A.HOUR_MS);
  assert.equal(c1.status, 200);
  assert.equal(c1.ledger.birthday.corrected, 1);
  assert.equal(c1.ledger.genesis.A0, 22);
  // a second correction: 409
  assert.equal(setBirthday(c1.ledger, { month: 1, day: 21 }, now + 3 * A.HOUR_MS).status, 409);
  // a correction after 24 hours: 409
  assert.equal(setBirthday(s1.ledger, { month: 1, day: 20 }, now + A.DAY_MS + 1).status, 409);
});

test('T10 A0 is derived from May 28 (lead ruling FZ): a birthday given before genesis is the calendar only, never A0', () => {
  const born = tx(2026, 12, 9, 14);
  const b = A.birthdaySet(null, { month: 3, day: 3 }, born, born).birthday;
  const L = ledgerNew({ at: A.isoOf(born), bornAt: A.isoOf(born), birthday: b, curvesSha: 'x' });
  const exp = 22 + (born - A.texasMidnightMs(2026, 5, 28)) / (A.texasMidnightMs(2027, 5, 28) - A.texasMidnightMs(2026, 5, 28));
  assert.equal(L.genesis.A0, exp);
  assert.equal(L.genesis.A0, A.ageAtDay0(born, A.OWNER_BIRTHDAY));
  assert.ok(L.genesis.A0 > 22.53 && L.genesis.A0 < 22.54);
  assert.equal(L.birthday.month, 3);
  assert.equal(L.genesis.birthday.month, 5);
  // a stored A0 is never an input: ledgerNew has no way to take one
  assert.equal(ledgerNew({ at: A.isoOf(born), bornAt: A.isoOf(born), A0: 22.9, curvesSha: 'x' }).genesis.A0, exp);
  // the worst case for the old formula: day 0 at 23:59 on Feb 29 with a Mar 1 birthday
  const edge = tx(2028, 2, 29, 23, 59);
  const a0 = A.ageAtDay0(edge, { month: 3, day: 1 });
  assert.ok(a0 < 23 && a0 > 22.99);
  assert.ok(22 + (edge - A.texasMidnightMs(2027, 3, 1)) / A.YEAR_MS >= 23, 'the spec text formula would have passed 23 here');
});

test('T20 the seed: every new record starts with May 28 (from the owner, DECISIONS ET), first set at genesis', () => {
  const born = tx(2026, 12, 10, 9);
  const L = ledgerNew({ at: A.isoOf(born), bornAt: A.isoOf(born), curvesSha: 'x' });
  for (const b of [L.birthday, L.genesis.birthday]) {
    assert.deepEqual({ ...b }, { month: 5, day: 28, feb29: 'feb28', from: 'owner', via: 'DECISIONS ET',
      answeredAt: '2026-12-10T00:00:00.000-06:00', setAt: A.isoOf(born), firstSetAt: A.isoOf(born), corrected: 0 });
  }
  // a stored valid birthday wins over the seed
  const mine = { month: 1, day: 2, feb29: 'feb28', from: 'owner', setAt: A.isoOf(born), firstSetAt: A.isoOf(born), corrected: 0 };
  assert.deepEqual(A.genesisBirthday(mine, A.isoOf(born)), mine);
  assert.equal(A.genesisBirthday({ month: 2, day: 30 }, 'x').month, 5);
  // a correction at 23 hours: allowed once, from the owner, by the route, answered now; N never lowered
  const t23 = born + 23 * A.HOUR_MS;
  const c = setBirthday(L, { month: 5, day: 20 }, t23);
  assert.equal(c.status, 200);
  assert.deepEqual({ ...c.ledger.birthday }, { month: 5, day: 20, feb29: 'feb28', from: 'owner', via: 'route', answeredAt: A.isoOf(t23),
    setAt: A.isoOf(t23), firstSetAt: A.isoOf(born), corrected: 1 });
  assert.deepEqual(c.ledger.genesis, L.genesis);
  assert.equal(c.ledger.chain.at(-1).kind, 'birthday');
  assert.equal(setBirthday(c.ledger, { month: 5, day: 21 }, t23 + 1000).status, 409);
  // at 25 hours: too late
  assert.equal(setBirthday(L, { month: 5, day: 20 }, born + 25 * A.HOUR_MS).status, 409);
  // a correction that would lower N (May 28 has passed by June 1 2027: N is 23; Dec 1 would make it 22): refused
  const L2 = ledgerNew({ at: A.isoOf(tx(2027, 6, 1)), bornAt: A.isoOf(born), curvesSha: 'x' });
  assert.equal(A.statedAge(tx(2027, 6, 1, 5), born, L2.birthday), 23);
  const low = setBirthday(L2, { month: 12, day: 1 }, tx(2027, 6, 1, 5));
  assert.equal(low.status, 409);
  assert.match(low.error, /younger/);
});

test("T20 the guards: no time to date it by is an error result, not a throw; 'corrected' other than 0 is used; no day 0, no check", () => {
  const born = tx(2026, 12, 10, 9);
  const L = ledgerNew({ at: A.isoOf(born), bornAt: A.isoOf(born), curvesSha: 'x' });
  for (const now of [NaN, Infinity, -1, 1e300, null, undefined, '2027-01-01T00:00:00Z']) {
    assert.equal(A.birthdaySet(L.birthday, { month: 5, day: 20 }, now, born).status, 500, String(now));
    const r = setBirthday(L, { month: 5, day: 20 }, now);
    assert.equal(r.status, 500, String(now));
    assert.equal(r.ledger, L);
  }
  assert.equal(setBirthday(null, { month: 5, day: 20 }, born).status, 500);
  for (const corrected of [-5, 2, 0.5, '0', null, undefined, true, false, 1]) {
    const b = { ...L.birthday, corrected };
    assert.equal(A.birthdaySet(b, { month: 5, day: 20 }, born + A.HOUR_MS, born).status, 409, String(corrected));
  }
  assert.equal(A.birthdaySet({ ...L.birthday, corrected: 0 }, { month: 5, day: 20 }, born + A.HOUR_MS, born).status, 200);
  for (const bad of [NaN, null, undefined, 'x', -1, 1e300]) {
    const r = A.birthdaySet(L.birthday, { month: 6, day: 20 }, born + A.HOUR_MS, bad);
    assert.equal(r.status, 500, String(bad));
    assert.match(r.error, /day 0/);
  }
});

test('T21 day 0 on every day of December 2026 at 00:00, 15:07 and 23:59 Texas: A0 in [22.51, 22.60); N 22 to 27 May, 23 from 28 May 2027', () => {
  let n = 0;
  for (let d = 1; d <= 31; d++) {
    for (const born of [tx(2026, 12, d), tx(2026, 12, d, 15, 7), tx(2026, 12, d, 23, 59)]) {
      const L = ledgerNew({ at: A.isoOf(born), bornAt: A.isoOf(born), curvesSha: 'x' });
      const a0 = L.genesis.A0;
      assert.ok(a0 >= 22.51 && a0 < 22.60, `A0 ${a0} for day 0 Dec ${d}`);
      assert.equal(a0, A.ageAtDay0(born, A.OWNER_BIRTHDAY));
      assert.equal(A.statedAge(born, born, L.birthday), 22);
      assert.equal(A.statedAge(tx(2027, 5, 27, 23, 59), born, L.birthday), 22);
      assert.equal(A.statedAge(tx(2027, 5, 28, 0, 0), born, L.birthday), 23);
      assert.equal(A.statedAge(tx(2028, 5, 27, 23, 59), born, L.birthday), 23);
      assert.equal(A.statedAge(tx(2028, 5, 28, 0, 0), born, L.birthday), 24);
      n++;
    }
  }
  assert.equal(n, 93);
});

test('T22 (AG0 part) the birthday week of 2027 with the seed: the date, then the weekday, tomorrow, today; the bracket once', () => {
  const born = tx(2026, 12, 10, 9);
  const L = ledgerNew({ at: A.isoOf(born), bornAt: A.isoOf(born), curvesSha: 'x' });
  const want = {
    20: "- You're 22. Your birthday's May 28.", 21: "- You're 22. Your birthday's May 28.",
    22: "- You're 22. Your birthday's Friday.", 23: "- You're 22. Your birthday's Friday.", 26: "- You're 22. Your birthday's Friday.",
    27: "- You're 22. Your birthday's tomorrow.", 28: "- You're 23. Your birthday's today.", 29: "- You're 23. Your birthday's May 28.",
  };
  for (let d = 20; d <= 29; d++) {
    for (const [h, m] of [[0, 0], [12, 0], [23, 59]]) {
      const [line] = A.ageLines({ nowMs: tx(2027, 5, d, h, m), bornAtMs: born, birthday: L.birthday });
      if (want[d]) assert.equal(line, want[d], `May ${d} ${h}:${m}`);
      else assert.equal(line, "- You're 22. Your birthday's Friday.", `May ${d}`);
    }
  }
  // the bracket: once for 23, on the day; a second ask the same year (page and runner) gets nothing
  let told = { birthdayN: [], notice: {} };
  assert.equal(A.birthdayBracket({ nowMs: tx(2027, 5, 27, 23, 59), bornAtMs: born, birthday: L.birthday, told }), null);
  const on = A.birthdayBracket({ nowMs: tx(2027, 5, 28, 0, 0), bornAtMs: born, birthday: L.birthday, told });
  assert.equal(on.text, "[It's your birthday. You're 23 today.]");
  told = on.told;
  assert.equal(A.birthdayBracket({ nowMs: tx(2027, 5, 28, 9), bornAtMs: born, birthday: L.birthday, told }), null);
  assert.equal(A.birthdayBracket({ nowMs: tx(2027, 5, 29, 9), bornAtMs: born, birthday: L.birthday, told }), null);
  // the aging record started (genesis) after 28 May 2027, day 0 in December: the owner answered on 10 Dec, so "was"
  const g = A.genesisBirthday(null, A.isoOf(tx(2027, 6, 10, 12)));
  const late = A.birthdayBracket({ nowMs: tx(2027, 6, 10, 12), bornAtMs: born, birthday: g, told: { birthdayN: [] } });
  assert.equal(late.text, "[Your birthday was May 28. You're 23 now.]");
});

test('the Date far ahead (lead ruling FZ): held unless a second Date at least 10 minutes later agrees within a day', () => {
  const est = tx(2027, 3, 1, 12);
  const at = (ms, since = 0) => ({ dateMs: ms, sinceMs: since });
  // not ahead (or only a day ahead): applied at once, any pending one cleared
  for (const n of [est - 5 * A.DAY_MS, est, est + A.DAY_MS - 1000]) {
    assert.deepEqual(A.dateGate(at(n), est, est, { dateMs: 1, netMs: 1, wallMs: 1 }), { netMs: n, held: false, pending: null, fresh: false });
  }
  // a single 2060 Date: held, never applied
  const y2060 = Date.UTC(2060, 0, 1);
  const g1 = A.dateGate(at(y2060), est, est, null);
  assert.equal(g1.netMs, null);
  assert.equal(g1.held, true);
  assert.equal(g1.fresh, true);
  assert.deepEqual(g1.pending, { dateMs: y2060, netMs: y2060, wallMs: est });
  // a second one 9 minutes later: still held (and the first stays pending)
  const g9 = A.dateGate(at(y2060 + 9 * 60000), est, est + 9 * 60000, g1.pending);
  assert.equal(g9.netMs, null);
  assert.deepEqual(g9.pending, g1.pending);
  // 10 minutes later and agreeing: applied
  const g10 = A.dateGate(at(y2060 + 10 * 60000), est, est + 10 * 60000, g1.pending);
  assert.equal(g10.netMs, y2060 + 10 * 60000);
  assert.equal(g10.pending, null);
  // 10 minutes later but disagreeing by more than a day: a new pending one
  const gx = A.dateGate(at(y2060 + 3 * A.DAY_MS), est, est + 10 * 60000, g1.pending);
  assert.equal(gx.netMs, null);
  assert.equal(gx.pending.dateMs, y2060 + 3 * A.DAY_MS);
  // no Date: the pending one is kept as it is
  assert.deepEqual(A.dateGate(null, est, est, g1.pending).pending, g1.pending);
  // no estimate at all: applied (nothing to hold it against)
  assert.equal(A.dateGate(at(y2060), 0, null, null).netMs, y2060);
  // the clock step: a Date that is behind the highest trusted time never pulls the clock bound below it
  const high = est + 3 * A.DAY_MS;
  const s = A.clockStep({ maxSeenMs: high, trustedMs: high }, high, at(est), high);
  assert.equal(s.clock.maxSeenMs, high);
  assert.equal(s.capped, false);
  assert.equal(A.clockStep({ maxSeenMs: high, trustedMs: high }, high, at(est)).clock.maxSeenMs, est + A.DAY_MS);
});

// --- T35: the life factor (AGING_SPEC section 15.6.3, AG-5) ------------------------------------------------------------

test('T35 10,000 random input histories: aged rows never go down, stay within 0.85-1.15 x the curve, and are the plain curve with no data', () => {
  const r = rng(SEED + 35);
  const ids = Object.keys(curves.lifeFeeds);
  assert.deepEqual(ids.sort(), ['greyHair', 'skinSpecularBody', 'skinSpecularFace', 'skinTextureBody', 'skinTextureFace', 'underEye']);
  // the shipped k are all 0: f is exactly 1 whatever the inputs
  for (const id of ids) assert.equal(A.lifeFactor(curves, id, { sleep: 3, stress: 20, H30: 0.1 }), 1);
  assert.equal(A.lifeFactor(curves, 'earLength', { sleep: 3 }), 1);
  // test-local curves with real weights, so the clamp and the bounds are exercised
  const tc = JSON.parse(JSON.stringify(curves));
  tc.rows.find(x => x.id === 'greyHair').curve.v = 0.6;
  tc.lifeFeeds = { skinTextureFace: { sleep: { k: -0.05, norm: 7.5 }, stress: { k: 0.02, norm: 2 }, H30: { k: -0.3, norm: 0.7 } },
    underEye: { sleep: { k: -0.08, norm: 7.5 } }, greyHair: { stress: { k: 0.04, norm: 2 } } };
  let steps = 0;
  for (let h = 0; h < 10000; h++) {
    const A0 = r.range(22.5, 22.6);
    const id = r.pick(['skinTextureFace', 'underEye', 'greyHair']);
    const plain = r() < 0.2;
    let P = A0;
    let v = 0;
    let vPlain = 0;
    let lo = 0;
    let hi = 0;
    const n = 1 + r.int(12);
    for (let i = 0; i < n; i++) {
      const Pn = P + r.pick([1 / 365.2425, 7 / 365.2425, 0.25, 1, 4, 0, -0.01]) * (r() < 0.95 ? 1 : 0);
      const inputs = plain ? {} : { sleep: r() < 0.2 ? undefined : r.range(2, 11), stress: r() < 0.2 ? 'x' : r.range(0, 12),
        H30: r() < 0.3 ? null : r.range(0, 1) };
      const f = A.lifeFactor(tc, id, inputs);
      assert.ok(f >= A.LIFE_MIN && f <= A.LIFE_MAX, `f ${f}`);
      const nv = A.agedNext(tc, id, v, P, Pn, A0, f);
      assert.ok(nv >= v, `${id} went down`);
      const inc = Math.max(0, A.amount(tc, id, Math.max(P, Pn), A0) - A.amount(tc, id, P, A0));
      lo += inc * A.LIFE_MIN;
      hi += inc * A.LIFE_MAX;
      if (Pn > P) { vPlain = A.agedNext(tc, id, vPlain, P, Pn, A0, 1); P = Pn; }
      v = nv;
      steps++;
    }
    const c = A.amount(tc, id, P, A0);
    assert.ok(v <= A.LIFE_MAX * c + 1e-12 && v >= A.LIFE_MIN * c - 1e-12, `${id}: ${v} vs curve ${c}`);
    assert.ok(v >= lo - 1e-12 && v <= hi + 1e-12);
    assert.equal(vPlain, c, 'no data: exactly the curve');
    if (plain) assert.equal(v, c, 'no inputs at all: exactly the curve');
  }
  assert.ok(steps > 20000);
  // the real curves give exactly the plain curve for every row with feeds, at any inputs
  for (const id of ids) {
    let v = 0;
    let P = 22.53;
    for (let i = 0; i < 400; i++) { const Pn = P + 0.1; v = A.agedNext(curves, id, v, P, Pn, 22.53, A.lifeFactor(curves, id, { sleep: 4, stress: 9 })); P = Pn; }
    assert.equal(v, A.amount(curves, id, P, 22.53), id);
  }
  // a factor that isn't a number counts as 1; one outside the range is clamped
  assert.equal(A.agedNext(tc, 'underEye', 0, 30, 31, 22.5, NaN), A.amount(tc, 'underEye', 31, 22.5) - A.amount(tc, 'underEye', 30, 22.5));
  const d = A.amount(tc, 'underEye', 31, 22.5) - A.amount(tc, 'underEye', 30, 22.5);
  assert.ok(Math.abs(A.agedNext(tc, 'underEye', 0.01, 30, 31, 22.5, 9) - (0.01 + 1.15 * d)) < 1e-15);
  assert.equal(A.agedNext(tc, 'underEye', 0.01, 31, 30, 22.5, 1.1), 0.01);
});

// --- T11: the curves -------------------------------------------------------------------------------------------------

test('T11 every row from 22 to 70 in daily steps: >= 0, never down, inside the per-day and per-30-day budget (1x and 2x art)', () => {
  for (const x2 of [false, true]) {
    for (const A0 of [22, 22.5, 22.999]) {
      const rep = A.checkBudget(curves, { A0, fromP: A0, toP: 70, x2 });
      for (const r of rep.rows) {
        assert.ok(r.nonNeg, `${r.id} negative`);
        assert.ok(r.nonDec, `${r.id} went down`);
        assert.ok(r.okDay, `${r.id} per day ${r.maxDay} > ${r.limDay} (${x2 ? '2x' : '1x'})`);
        assert.ok(r.ok30, `${r.id} per 30 days ${r.max30} > ${r.lim30} (${x2 ? '2x' : '1x'})`);
      }
      assert.ok(rep.ok);
      assert.ok(rep.rows.length >= 28);
    }
  }
});

test('T11 the hairline row (on, AG-3): ramp(26, 44) to 10 mm, inside the budget at 1x and at the 2x art', () => {
  const row = A.rowOf(curves, 'hairlineMature');
  assert.equal(row.enabled, undefined);
  assert.deepEqual(row.curve, { type: 'ramp', a: 26, b: 44, v: 10 });
  assert.equal(row.notice, 3);
  assert.equal(A.amount(curves, 'hairlineMature', 26, 22.53), 0);
  assert.ok(Math.abs(A.amount(curves, 'hairlineMature', 35, 22.53) - 5) < 1e-12);
  const one = A.checkBudget(curves).rows.find(r => r.id === 'hairlineMature');
  assert.ok(one.okDay && one.ok30, `1x: ${one.maxDay} px/day, ${one.max30} px/30 days`);
  const two = A.checkBudget(curves, { x2: true }).rows.find(r => r.id === 'hairlineMature');
  assert.ok(two.okDay && two.ok30, `2x: ${two.maxDay} px/day, ${two.max30} px/30 days`);
  // its steepest: about 0.0073 px a day and 0.219 px in 30 days at 2x
  assert.ok(Math.abs(two.maxDay - 0.0073) < 0.0001, `2x per day ${two.maxDay}`);
  assert.ok(Math.abs(two.max30 - 0.219) < 0.001, `2x per 30 days ${two.max30}`);
  // the weight row is gone (two-way now, AG-4); noseTip is noseLength (AG-21)
  assert.ok(!A.rowOf(curves, 'weight'));
  assert.ok(!A.rowOf(curves, 'noseTip'));
  assert.deepEqual(A.rowOf(curves, 'noseLength').curve, { type: 'rampLin', a: 28, b: 38, r: 0.14 });
  assert.ok(curves.rows.every(r => !('specDiffers' in r)));
});

test('T11 at his day-0 age every row is exactly 0 (rule 6), whatever A0 is', () => {
  for (const A0 of [22, 22.25, 22.77, 22.999999]) {
    for (const row of curves.rows) {
      assert.equal(A.amount(curves, row.id, A0, A0, 1.6), 0, row.id);
      assert.equal(A.amount(curves, row.id, A0 - 1, A0, 1), 0, `${row.id} before day 0`);
    }
  }
});

const decimals = (v) => { const s = String(v); const i = s.indexOf('.'); return i < 0 ? 0 : s.length - i - 1; };
test('T11 table and JSON agree: each row at 25 / 28 / 30 / 35 / 40 rounds to the amount the spec prints', () => {
  for (const row of curves.rows) {
    assert.equal(row.table.length, curves.ages.length, row.id);
    curves.ages.forEach((age, i) => {
      const want = row.table[i];
      if (want == null) return;
      const got = A.amount(curves, row.id, age, 22, 1);
      const tol = 0.5 * 10 ** -Math.max(decimals(want), 1) + 1e-9;
      assert.ok(Math.abs(got - want) <= tol, `${row.id} at ${age}: curve ${got.toFixed(4)} vs table ${want}`);
    });
  }
});

test("T11 the spec's tables (section 4.2, 4.3) and curves.json name the same rows and the same curve numbers", { skip: !fs.existsSync(SPEC) && 'spec not found' }, () => {
  const text = fs.readFileSync(SPEC, 'utf8');
  const sec = text.slice(text.indexOf('### 4.2 Face'), text.indexOf('### 4.4 Hair'));
  const map = { skinMaturity: ['skinTextureFace', 'skinSpecularFace', 'skinTextureBody', 'skinSpecularBody'] };
  // AG-20: where section 4's printed cells differ from the curve in the last place (O12), the curve is the record
  const O12_CELLS = { chinProminence: { 30: 0.33, 40: 1.05 }, staticLines_crowsFeet_L: { 35: 0.062 }, staticLines_crowsFeet_R: { 35: 0.062 },
    staticLines_nasolabial_L: { 30: 0.016, 35: 0.070 }, staticLines_nasolabial_R: { 30: 0.016, 35: 0.070 }, underEye: { 35: 0.099 } };
  // and the rows section 15 retires: a spec row maps to its successors (none for weight); a condition channel
  // (postureBase) is not an aging row and is skipped. Used only once the spec's id has left curves.json.
  const RETIRED_BY_15 = { weight: [], noseTip: ['noseLength'], height: ['heightLoss'], posture: ['kyphosis', 'postureBase'],
    muscleLoss: ['muscleLossLegs', 'muscleLossUpper'] };
  const CONDITION = new Set(['postureBase']);
  let rows = 0;
  let retired = 0;
  for (const line of sec.split('\n')) {
    const m = line.match(/^\| `([A-Za-z_/]+)`[^|]*\|/);
    if (!m) continue;
    rows++;
    if (!A.rowOf(curves, m[1]) && RETIRED_BY_15[m[1]]) {
      for (const id of RETIRED_BY_15[m[1]].filter(x => !CONDITION.has(x))) assert.ok(A.rowOf(curves, id), `${m[1]} -> ${id} missing`);
      retired++;
      continue;
    }
    const cells = line.split('|').map(c => c.trim());
    const amountCell = cells[3];
    const curveCell = cells[4];
    let ids = map[m[1]] || (m[1].endsWith('_L/R') ? [m[1].replace('_L/R', '_L'), m[1].replace('_L/R', '_R')] : [m[1]]);
    for (const id of ids) assert.ok(A.rowOf(curves, id), `spec row ${m[1]} -> ${id} missing in curves.json`);
    if (m[1] === 'skinMaturity') ids = ['skinTextureFace'];
    const ramp = curveCell.match(/ramp\((\d+), (\d+)\)(?: → ([\d.]+))?/);
    const lin = curveCell.match(/^`?lin\(([\d.]+)/);
    for (const id of ids) {
      const c = A.rowOf(curves, id).curve;
      if (ramp && c.type === 'ramp') {
        assert.equal(c.a, Number(ramp[1]), id);
        assert.equal(c.b, Number(ramp[2]), id);
        if (ramp[3]) assert.equal(c.v, Number(ramp[3]) / (/→ [\d.]+%/.test(curveCell) ? 100 : 1), id);
        else assert.equal(c.v, null, `${id}: the spec leaves v to AG1`);
      } else if (lin && c.type === 'lin') assert.equal(c.r, Number(lin[1]), id);
      else if (c.type === 'rampLin') assert.equal(c.a, Number(ramp[1]), id);
      else if (c.type === 'of') assert.match(curveCell, new RegExp(String(c.k).replace('.', '\\.')), id);
      else if (c.type === 'held') assert.match(curveCell, /none/, id);
    }
    // the amounts column: a run of five numbers is the row's table (skin: the % run is specular, the other texture)
    const runs = amountCell.replace(/−/g, '-').match(/[+-]?\d*\.?\d+%?(?: \/ [+-]?\d*\.?\d+%?){4}/g) || [];
    for (const run of runs.slice(0, m[1] === 'skinMaturity' ? 2 : 1)) {
      const nums = run.split(' / ').map(s => Math.abs(parseFloat(s)) / (s.endsWith('%') ? 100 : 1));
      const forIds = m[1] !== 'skinMaturity' ? ids : run.includes('%') ? ['skinSpecularFace', 'skinSpecularBody'] : ['skinTextureFace'];
      for (const id of forIds) {
        const row = A.rowOf(curves, id);
        // where the spec printed a cell off its own curve (O12), the corrected cell is laid over the printed run
        const o12 = O12_CELLS[id] || {};
        const want = nums.map((v, i) => o12[curves.ages[i]] ?? v);
        assert.deepEqual(row.table, want, id);
      }
    }
  }
  assert.ok(rows >= 20, `read ${rows} rows from the spec`);
  assert.equal(retired, 2, 'weight and noseTip have left curves.json; height, posture and muscleLoss retire in AG1');
  for (const ids of Object.values(RETIRED_BY_15)) for (const id of ids) assert.ok(!CONDITION.has(id) || !A.rowOf(curves, id));
});

test('use factor: 0.6 for a face he never makes, 1.0 at the reference, up to 1.6; lines only deepen', () => {
  const use = { runH: 240, AU12_L: 0, AU10_L: 0, AU9_L: 0 };
  assert.equal(A.useFactor(curves, 'nasolabial_L', use), 0.6);
  const ref = A.useRefOf(curves, 'nasolabial_L', 240);
  assert.ok(Math.abs(A.useFactor(curves, 'nasolabial_L', { runH: 240, AU12_L: ref / 2.6, AU10_L: ref / 2.6, AU9_L: ref / 2.6 }) - 1) < 1e-12);
  assert.equal(A.useFactor(curves, 'nasolabial_L', { runH: 240, AU12_L: 1e6 }), 1.6);
  assert.equal(A.useFactor(curves, 'forehead', { runH: 0 }), 1, 'no running time yet: average');
  // AU12 is the spec's own reference: 2 AU-hours per running day
  assert.equal(A.useRefOf(curves, 'nasolabial_L', 24), 1 * 2 + 1 * 2 + 0.6 * 2);
  // a line he stopped making never fades
  const deep = A.lineNext(curves, 'staticLines_nasolabial_L', 0, 35, 22, { runH: 24000, AU12_L: 1e6 });
  const after = A.lineNext(curves, 'staticLines_nasolabial_L', deep, 35.5, 22, { runH: 30000, AU12_L: 1e6 });
  assert.ok(after >= deep);
  assert.ok(A.lineNext(curves, 'staticLines_nasolabial_L', deep, 36, 22, { runH: 1e6, AU12_L: 0 }) >= deep);
  assert.ok(deep <= A.lineMax(curves, 'staticLines_nasolabial_L', 35, 22));
});

test('lineNext with days: adversarial use (a year with none, then every feeding AU held at 1) stays inside the budget', () => {
  // the second review's case: at P 34, a year with no nasolabial use, then all feeding AUs at 1, 24 hours a day
  const id = 'staticLines_nasolabial_L';
  const row = A.rowOf(curves, id);
  const rate = A.lineRate(curves, row);
  assert.ok(Math.abs(rate - Math.min(0.0005, 0.01 / 30)) < 1e-15, `rate ${rate}`);
  let P = 33;
  let runH = 0;
  const use = { runH: 0, AU12_L: 0, AU10_L: 0, AU9_L: 0 };
  let v = 0;
  const vals = [];
  for (let d = 0; d < 3 * 365; d++) {
    P += A.DAY_MS / A.YEAR_MS;
    runH += 24;
    use.runH = runH;
    if (d >= 365) { use.AU12_L += 24; use.AU10_L += 24; use.AU9_L += 24; }
    const next = A.lineNext(curves, id, v, P, 22, use, 1);
    assert.ok(next >= v, 'never down');
    assert.ok(next - v <= rate + 1e-15, `day ${d}: +${next - v}`);
    v = next;
    vals.push(v);
  }
  for (let i = 30; i < vals.length; i++) assert.ok(vals[i] - vals[i - 30] <= 0.01 + 1e-12, `30 days to ${i}: +${vals[i] - vals[i - 30]}`);
  // without the day limit the jump in use would have moved it faster than the budget on some day
  let worst = 0;
  let f = 0;
  P = 33; runH = 0;
  const u2 = { runH: 0, AU12_L: 0, AU10_L: 0, AU9_L: 0 };
  for (let d = 0; d < 3 * 365; d++) {
    P += A.DAY_MS / A.YEAR_MS; runH += 24; u2.runH = runH;
    if (d >= 365) { u2.AU12_L += 24; u2.AU10_L += 24; u2.AU9_L += 24; }
    const n = A.lineNext(curves, id, f, P, 22, u2);
    worst = Math.max(worst, n - f);
    f = n;
  }
  assert.ok(worst > 0.0005, `the unlimited walk peaks at ${worst} a day`);
  // and it catches up: in the end the limited line reaches the curve at his use, never past it
  assert.ok(v <= A.lineMax(curves, id, P, 22) + 1e-12);
  // a long gap (months closed) allows that many days of growth at once: real time passed
  assert.ok(A.lineNext(curves, id, 0, 40, 22, { runH: 1e5, AU12_L: 1e6 }, 400) > 0.1);
  // no days given: the old rule (no day limit), for callers that only want the target
  assert.equal(A.lineNext(curves, id, 0, 40, 22, { runH: 1e5, AU12_L: 1e6 }), A.amount(curves, id, 40, 22, 1.6));
});

// --- T16: zones and DST ------------------------------------------------------------------------------------------

test('T16 P is in ms only: the same in every phone zone; N and the birthday change on the Texas date only', () => {
  const born = tx(2026, 12, 9, 14, 15);
  assert.equal(A.physicalAge(born + 365 * A.DAY_MS, born, 22), 22 + 365 / 365.2425);
  // the DST change days (spring forward, fall back) and the hour around them
  const b = { month: 3, day: 14 };
  for (const [y, m, d] of [[2027, 3, 14], [2027, 11, 7], [2028, 3, 12], [2028, 11, 5]]) {
    const mid = A.texasMidnightMs(y, m, d);
    assert.deepEqual(A.texasDate(mid), { y, m, d });
    assert.deepEqual(A.texasDate(mid - 1), A.texasDate(mid - A.HOUR_MS));
    assert.notDeepEqual(A.texasDate(mid - 1), { y, m, d });
    // a whole Texas day is 23 or 25 hours on those days, 24 on others
    const next = A.texasDate(mid + 30 * A.HOUR_MS);
    const len = A.texasMidnightMs(next.y, next.m, next.d) - mid;
    assert.ok([23, 24, 25].includes(len / A.HOUR_MS));
  }
  assert.equal(A.statedAge(tx(2027, 3, 13, 23, 59), born, b), 22);
  assert.equal(A.statedAge(tx(2027, 3, 14, 0, 0), born, b), 23);
  // Texas midnight is 05:00 or 06:00 UTC: at 03:00 UTC on Mar 14 it's still Mar 13 in Texas
  assert.equal(A.statedAge(Date.UTC(2027, 2, 14, 3), born, b), 22);
  assert.equal(A.statedAge(Date.UTC(2027, 2, 14, 7), born, b), 23);
  // the phone's own zone (run.sh repeats this file under TZ=Pacific/Auckland and Asia/Kolkata) changes nothing
  assert.equal(new Date(tx(2027, 3, 14)).toISOString(), '2027-03-14T06:00:00.000Z');
  assert.equal(new Date(tx(2027, 3, 15)).toISOString(), '2027-03-15T05:00:00.000Z');
});

// --- T17: what his mind is told -------------------------------------------------------------------------------------

test('T17 CURRENT STATE at 23:59 and 00:00 Texas on his birthday, the week before, and with none given', () => {
  const born = tx(2026, 12, 9, 14);
  const b = { month: 3, day: 3, from: 'owner', setAt: A.isoOf(born - A.DAY_MS), firstSetAt: A.isoOf(born - A.DAY_MS), corrected: 0 };
  assert.deepEqual(A.ageLines({ nowMs: tx(2027, 1, 10, 12), bornAtMs: born, birthday: b }), ["- You're 22. Your birthday's March 3."]);
  // March 3 2027 is a Wednesday
  assert.deepEqual(A.ageLines({ nowMs: tx(2027, 2, 26, 9), bornAtMs: born, birthday: b }), ["- You're 22. Your birthday's Wednesday."]);
  assert.deepEqual(A.ageLines({ nowMs: tx(2027, 3, 2, 12), bornAtMs: born, birthday: b }), ["- You're 22. Your birthday's tomorrow."]);
  assert.deepEqual(A.ageLines({ nowMs: tx(2027, 3, 2, 23, 59), bornAtMs: born, birthday: b }), ["- You're 22. Your birthday's tomorrow."]);
  assert.deepEqual(A.ageLines({ nowMs: tx(2027, 3, 3, 0, 0), bornAtMs: born, birthday: b }), ["- You're 23. Your birthday's today."]);
  assert.deepEqual(A.ageLines({ nowMs: tx(2027, 3, 4, 0, 0), bornAtMs: born, birthday: b }), ["- You're 23. Your birthday's March 3."]);
  // none given: no birthday line and no date, ever; the age still counts up on day 0's anniversary
  for (const t of [tx(2027, 1, 10), tx(2027, 12, 8, 23, 59), tx(2027, 12, 9, 0, 0), tx(2027, 12, 3)]) {
    const [line] = A.ageLines({ nowMs: t, bornAtMs: born, birthday: null });
    assert.match(line, /^- You're 2[23]\.$/);
    assert.doesNotMatch(line, /birthday|December|Dec/i);
  }
  assert.deepEqual(A.ageLines({ nowMs: tx(2027, 12, 8, 23, 59), bornAtMs: born, birthday: null }), ["- You're 22."]);
  assert.deepEqual(A.ageLines({ nowMs: tx(2027, 12, 9, 0, 0), bornAtMs: born, birthday: null }), ["- You're 23."]);
});

test('T17 the birthday bracket: once per year of age (page and runner share the server-side told), every case', () => {
  const born = tx(2026, 12, 9, 14);
  const b = { month: 3, day: 3, setAt: A.isoOf(born), firstSetAt: A.isoOf(born), corrected: 0 };
  let told = { birthdayN: [], notice: {} };
  assert.equal(A.birthdayBracket({ nowMs: tx(2027, 3, 2, 23, 59), bornAtMs: born, birthday: b, told }), null);
  const on = A.birthdayBracket({ nowMs: tx(2027, 3, 3, 0, 0), bornAtMs: born, birthday: b, told });
  assert.equal(on.text, "[It's your birthday. You're 23 today.]");
  told = on.told;
  // the page asked first; the runner (or the page again) gets nothing for the same year
  assert.equal(A.birthdayBracket({ nowMs: tx(2027, 3, 3, 8), bornAtMs: born, birthday: b, told }), null);
  assert.equal(A.birthdayBracket({ nowMs: tx(2027, 9, 3, 8), bornAtMs: born, birthday: b, told }), null);
  // a year later: once again
  const y2 = A.birthdayBracket({ nowMs: tx(2028, 3, 3, 10), bornAtMs: born, birthday: b, told });
  assert.equal(y2.text, "[It's your birthday. You're 24 today.]");
  // missed (the app was closed that day)
  const missed = A.birthdayBracket({ nowMs: tx(2029, 3, 9, 10), bornAtMs: born, birthday: b, told: y2.told });
  assert.equal(missed.text, "[Your birthday was March 3. You're 25 now.]");
  // given late: the owner names March 3 in April, after day 0's Dec 9
  const late = { month: 3, day: 3, setAt: A.isoOf(tx(2027, 4, 10)), firstSetAt: A.isoOf(tx(2027, 4, 10)), corrected: 0 };
  const l = A.birthdayBracket({ nowMs: tx(2027, 4, 10, 12), bornAtMs: born, birthday: late, told: { birthdayN: [] } });
  assert.equal(l.text, "[Your birthday's March 3, they told you. That makes you 23 since then.]");
  // none given: on day 0's anniversary, nothing more than the number
  const none = A.birthdayBracket({ nowMs: tx(2027, 12, 9, 0, 1), bornAtMs: born, birthday: null, told: { birthdayN: [] } });
  assert.equal(none.text, "[You're 23 now.]");
  assert.equal(A.birthdayBracket({ nowMs: tx(2027, 12, 8, 23, 59), bornAtMs: born, birthday: null, told: { birthdayN: [] } }), null);
  assert.deepEqual(none.told.birthdayN, [23]);
});

test('T17 notice lines only above their level, with when it started; nothing said below', () => {
  const t1 = tx(2031, 3, 20, 12);
  const below = { staticLines_forehead: 0.049, chinProminence: 0.49, earLength: 3, skinTextureFace: 0.3 };
  const r0 = A.noticeLines(curves, below, { notice: {} }, t1);
  assert.deepEqual(r0.lines, []);
  assert.deepEqual(r0.told.notice, {});
  const r1 = A.noticeLines(curves, { ...below, staticLines_forehead: 0.05 }, r0.told, t1);
  assert.deepEqual(r1.lines, ['- Your face: a faint line across your forehead stays now when your face is still. It started showing around March.']);
  // a year later the date it started stays, with its year
  const r2 = A.noticeLines(curves, { staticLines_forehead: 0.08 }, r1.told, tx(2032, 6, 1));
  assert.deepEqual(r2.lines, ['- Your face: a faint line across your forehead stays now when your face is still. It started showing around March 2031.']);
  // body rows say "Your body"; rows with no notice level (tints, ears) never speak
  const r3 = A.noticeLines(curves, { waistShift: 0.6, skinSpecularFace: 0.5, earLength: 9 }, { notice: {} }, t1);
  assert.deepEqual(r3.lines, ["- Your body: your waist's a little softer than it was. It started showing around March."]);
  // the curves' own amounts at 30 cross nothing (the spec: nothing anyone could point to for the first years)
  const at30 = Object.fromEntries(curves.rows.map(r => [r.id, A.amount(curves, r.id, 30, 22.53, 1)]));
  assert.deepEqual(A.noticeLines(curves, at30, { notice: {} }, t1).lines, []);
  // the hairline speaks at 3 mm (about 32.5), in its own words (AG-3, AG-34)
  const r4 = A.noticeLines(curves, { hairlineMature: 2.99 }, { notice: {} }, t1);
  assert.deepEqual(r4.lines, []);
  const r5 = A.noticeLines(curves, { hairlineMature: A.amount(curves, 'hairlineMature', 32.6, 22.53) }, { notice: {} }, t1);
  assert.deepEqual(r5.lines, ["- Your hairline: it's sitting a touch higher at the temples now. It started showing around March."]);
});

test('T17 the age claim key: a stated age that is not N is caught; other numbers are not claims', () => {
  assert.deepEqual(A.ageClaimCheck("I'm 25, babe.", 23), { ok: false, claimed: [25], wrong: [25] });
  assert.equal(A.ageClaimCheck("I'm 23 years old", 23).ok, true);
  assert.equal(A.ageClaimCheck('i am twenty-three now', 23).ok, true);
  assert.equal(A.ageClaimCheck('I just turned twenty four!', 23).ok, false);
  assert.equal(A.ageClaimCheck('my age is 30', 23).ok, false);
  assert.deepEqual(A.ageClaims("I'm 5 minutes away, I'm 2 drinks in, I'm 100% done"), []);
  assert.deepEqual(A.ageClaims("you're 25? I'm 22."), [22]);
  assert.deepEqual(A.ageClaims('no numbers here'), []);
});
