// The JS side of the parity test (test_aging.py runs this, then gives alive/aging.py the same inputs and compares).
//   node parity_driver.mjs <seed> <sequences>   -> JSON on stdout: every case with its inputs and the JS results
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import * as A from '../../../js/aging/agemath.js';
import * as L from '../../../js/aging/ledger.js';
import { rng } from './lib/rng.mjs';
import { genSeq, runSeq } from './lib/sim.mjs';

const here = path.dirname(fileURLToPath(import.meta.url));
const curves = JSON.parse(fs.readFileSync(path.join(here, '../../../js/aging/curves.json'), 'utf8'));
const seed = Number(process.argv[2] || 7);
const nSeq = Number(process.argv[3] || 200);
const r = rng(seed);
const Y = Math.floor(A.YEAR_MS);
const out = { seed, calendar: [], canon: [], curves: [], clock: [], birthday: [], merge: [], fold: null, sims: [], toMs: [], useAdd: [],
  garbage: [], lineNext: [] };

const randBirthday = () => {
  if (r() < 0.25) return null;
  const month = 1 + r.int(12);
  const b = { month, day: 1 + r.int(A.daysInMonth(2000, month)) };
  if (r() < 0.1) { b.month = 2; b.day = 29; }
  if (r() < 0.2) b.feb29 = 'mar1';
  return b;
};

// 1. the calendar, N, A0 and P
for (let i = 0; i < 3000; i++) {
  const born = A.AGING_EPOCH_MS + Math.floor(r.range(0, 8 * Y));
  const now = born + Math.floor(r.range(0, 60 * Y));
  const birthday = randBirthday();
  if (birthday && r() < 0.5) birthday.setAt = birthday.firstSetAt = A.isoOf(born + Math.floor(r.range(0, 3 * Y)));
  const told = { birthdayN: r() < 0.5 ? [] : [23, 24], notice: {} };
  const bracket = A.birthdayBracket({ nowMs: now, bornAtMs: born, birthday, told });
  out.calendar.push({ born, now, birthday, told, bracket, N: A.statedAge(now, born, birthday), A0: A.ageAtDay0(born, birthday),
    td: A.texasDate(now), last: A.lastBirthday(now, born, birthday), mid: A.texasMidnightMs(A.texasDate(now).y, A.texasDate(now).m, A.texasDate(now).d),
    P: A.physicalAge(now, born, A.ageAtDay0(born, birthday)) });
}
// 2. the canonical text and its hash
const randVal = (d) => {
  const x = r();
  if (d > 2 || x < 0.3) return r.pick([null, true, false, 0, -0, 22, 22.5, 1e-10, -3.25, 0.1 + 0.2, Math.floor(r.range(0, 2e12)),
    r.range(-100, 100), 'tick', 'héllo ✓ "quoted"\n', '', 22.0009765625, 1e21, 1e-7, 1e-8, 5e-324, 2 ** 53, 2 ** 53 + 2,
    1.7976931348623157e308, 123456789012345680000, -1e-300, 22 + r.int(1 << 20) / (1 << 21), r.range(22, 23) * 10 ** r.int(30) / 1e15]);
  if (x < 0.6) return Array.from({ length: r.int(4) }, () => randVal(d + 1));
  const o = {};
  for (let i = r.int(5); i > 0; i--) o[r.pick(['P', 'at', 'kind', 'z', 'a', 'clockMs', 'found', 'ü'])] = randVal(d + 1);
  return o;
};
for (let i = 0; i < 500; i++) {
  const v = randVal(0);
  out.canon.push({ v, canon: L.canon(v), hash: L.sha256Hex(L.canon(v)) });
}
// 2b. times as text: real dates, and ones that would roll over (a day the month doesn't have, hour 24, year 0, ...)
{
  const pad = (n, w) => String(n).padStart(w, '0');
  const fixed = ['2026-02-30T00:00:00Z', '2026-02-29T00:00:00Z', '2028-02-29T00:00:00Z', '2026-12-01T24:00:00Z', '0000-01-01T00:00:00Z',
    '0001-01-01T00:00:00Z', '1969-12-31T23:59:59Z', '1970-01-01T00:00:00Z', '9999-12-31T23:59:59.999Z', '2026-12-01T00:00:00+24:00',
    '2026-12-01T00:00:00-23:59', '2026-12-01T00:00:00.5Z', '2026-12-01T00:00:00.05+05:30', '2026-12-01 00:00:00Z', '2026-12-01T00:00Z',
    'x', '', '2026-04-31T10:00:00Z', '2026-06-30T23:59:60Z'];
  for (const v of fixed) out.toMs.push({ v, ms: A.toMs(v) });
  for (let i = 0; i < 400; i++) {
    const v = `${pad(r.int(10000), 4)}-${pad(r.int(14), 2)}-${pad(r.int(33), 2)}T${pad(r.int(26), 2)}:${pad(r.int(62), 2)}:${pad(r.int(62), 2)}`
      + r.pick(['', '.1', '.12', '.123']) + r.pick(['Z', '+00:00', '-05:00', '+23:59', '+24:00', `+${pad(r.int(30), 2)}:${pad(r.int(70), 2)}`]);
    out.toMs.push({ v, ms: A.toMs(v) });
  }
}
// 2c. hourly use writes with clock readings that go back and forth (and some that aren't times)
for (let i = 0; i < 100; i++) {
  let use = { AU12_L: r.range(0, 50), runH: r.range(0, 100), since: A.isoOf(A.AGING_EPOCH_MS), at: A.isoOf(A.AGING_EPOCH_MS + r.int(30 * A.DAY_MS)) };
  const steps = [];
  for (let k = 0; k < 6; k++) {
    const now = r() < 0.1 ? null : Date.parse(use.at) + Math.floor(r.range(-2, 3) * A.HOUR_MS);
    const add = { AU12_L: r.range(0, 3), runH: r.range(0, 2), ...(r() < 0.2 ? { AU4_X: 1 } : {}) };
    const res = L.useAdd(use, add, now);
    steps.push({ use, add, now, res });
    use = res.use;
  }
  out.useAdd.push(steps);
}
// 3. the curves and the use factor
for (let i = 0; i < 400; i++) {
  const P = r.range(21, 75);
  const A0v = r() < 0.5 ? 22 : r.range(22, 23);
  const use = { runH: r() < 0.2 ? 0 : r.range(0, 5000) };
  for (const au of ['AU1_L', 'AU1_R', 'AU2_L', 'AU2_R', 'AU4_L', 'AU6_L', 'AU6_R', 'AU9_L', 'AU10_L', 'AU12_L', 'AU12_R', 'AU14_L']) use[au] = r.range(0, 3000);
  const amounts = {};
  for (const row of curves.rows) amounts[row.id] = A.amount(curves, row.id, P, A0v, r() < 0.5 ? 1 : 1.6);
  const uf = {};
  for (const line of Object.keys(curves.lineFeeds)) uf[line] = A.useFactor(curves, line, use);
  out.curves.push({ P, A0: A0v, use, amounts, uf, lineNext: A.lineNext(curves, 'staticLines_nasolabial_L', r.range(0, 0.1), P, A0v, use) });
}
// 4. the clock step
for (let i = 0; i < 300; i++) {
  let cur = r() < 0.2 ? null : { maxSeenMs: Math.floor(r.range(1.7e12, 2.5e12)), trustedMs: r() < 0.2 ? 0 : Math.floor(r.range(1.7e12, 2.5e12)) };
  const steps = [];
  for (let k = 0; k < 6; k++) {
    const wall = r() < 0.1 ? r.pick([null, '2026-12-20T00:00:00Z', -5, 1e300]) : Math.floor(r.range(1.7e12, 2.6e12));
    const net = r() < 0.5 ? null : r() < 0.1 ? r.pick([{ dateMs: 1e16, sinceMs: 0 }, { dateMs: 1.8e12, sinceMs: 1e15 }, { dateMs: 1.8e12, sinceMs: -5 }, { dateMs: 1.8e12 }])
      : { dateMs: Math.floor(r.range(1.7e12, 2.5e12) / 1000) * 1000, sinceMs: r() < 0.3 ? r.range(0, 1e7) : r.int(1e8) };
    const s = A.clockStep(cur, wall, net);
    steps.push({ cur, wall, net, res: s });
    cur = s.clock;
  }
  out.clock.push(steps);
}
// 5. the owner's birthday
for (let i = 0; i < 400; i++) {
  const born = A.AGING_EPOCH_MS + Math.floor(r.range(0, 4 * Y));
  const now = born + Math.floor(r.range(0, 3 * Y));
  const cur = r() < 0.3 ? null : A.birthdaySet(null, randBirthday() || { month: 5, day: 5 }, now - r.int(2 * A.DAY_MS), born).birthday;
  if (cur && r() < 0.2) cur.corrected = 1;
  const req = r() < 0.1 ? { month: r.pick([0, 13, '4', 'x', 2]), day: r.pick([30, 31, '12', 0, 29]) } : randBirthday() || { month: 1, day: 1 };
  out.birthday.push({ cur, req, now, born, res: A.birthdaySet(cur, req, now, born) });
}
// 8. whole sequences (the time travel), then 6. merges of their files with tampering
for (let i = 0; i < nSeq; i++) {
  const seq = genSeq(r);
  const res = runSeq(seq, { curves, curvesSha: 'c0ffee' });
  out.sims.push({ seq, trace: res.trace, files: res.files, violations: res.violations.length });
  if (i < 150 && res.files.ledger) {
    const f = JSON.parse(JSON.stringify(res.files));
    const t = res.trueMs;
    // give the record some use and lines, then tamper
    f.ledger.use = { ...f.ledger.use, AU12_L: 3, AU6_L: 1, runH: 10, at: A.isoOf(t - 3600e3) };
    f.ledger.lines = { staticLines_forehead: 0, staticLines_nasolabial_L: 0 };
    const kind = i % 12;
    if (kind === 1) f.self.born.at = A.isoOf(A.toMs(f.self.born.at) + 5 * A.DAY_MS);
    if (kind === 2) f.ledger.chain.length && (f.ledger.chain[0].P += 1);
    if (kind === 3) f.ledger.hw.P = 60;
    if (kind === 4) f.self.clock.maxSeenMs = Date.UTC(2060, 0, 1);
    if (kind === 5) { f.ledger.use.AU12_L = 10003; f.self.agingHw.A0 = 25; }
    if (kind === 6) f.ledger = null;
    if (kind === 7) f.ledger.lines.staticLines_forehead = 0.9;
    if (kind === 8) f.ledger.genesis.A0 = 22.9;
    if (kind === 9) f.ledger.hw.P += 0.5 / 365.2425;                     // inside the clock's one-day slack
    if (kind === 10) { f.ledger = null; f.self.agingHw && (f.self.agingHw.P = 40); }
    if (kind === 11) { f.self.agingHw && (f.self.agingHw.A0 = 22.6); f.ledger.chain.length && (f.ledger.chain[0].P += 1); }
    const copies = [L.copyFromLedger(f.ledger), L.copyFromSelf(f.self), L.copyFromPage(r() < 0.5 ? { P: r.pick([40, 22.1]) } : null)].filter(Boolean);
    const ctx = { curves, curvesSha: 'c0ffee', netMs: r() < 0.8 ? t : null, nowMs: t, clockMaxMs: t, expectLedger: true };
    const m = L.mergeCopies(copies, ctx);
    out.merge.push({ files: f, page: copies.find(c => c.from === 'page') ? { P: copies.find(c => c.from === 'page').hwP } : null,
      ctx: { netMs: ctx.netMs, nowMs: t, clockMaxMs: t, expectLedger: true }, res: { ...m } });
  }
}
// 9. readAge on files with one or two fields replaced by garbage (the second review found the two copies wrote
// different files for a version of true, lines as an array and use as {}): with and without a Date, the same result
{
  const PATHS = ['', 'version', 'genesis', 'genesis.bornAt', 'genesis.A0', 'genesis.at', 'genesis.birthday', 'hw', 'hw.P',
    'hw.at', 'use', 'use.at', 'use.AU12_L', 'use.runH', 'use.since', 'lines', 'lines.staticLines_forehead', 'told',
    'told.birthdayN', 'told.notice', 'milestones', 'chain', 'chain.0', 'chain.0.P', 'chain.0.at', 'birthday'];
  const SPATHS = ['', 'born', 'born.at', 'born.from', 'clock', 'clock.maxSeenMs', 'clock.trustedMs', 'agingHw', 'agingHw.P',
    'agingHw.A0', 'agingHw.birthday'];
  const VALS = [true, false, 0, 1, -1, '', 'x', '2060-01-01T00:00:00.000Z', '1990-06-01T00:00:00.000Z', [], {}, [1, 2], { a: 1 },
    null, 1e308, -5, 22.5, 60, 2.5e12, 'DELETE'];
  const put = (obj, p, v) => {
    if (p === '') return v === 'DELETE' ? null : v;
    if (obj === null || typeof obj !== 'object') return obj;
    const keys = p.split('.');
    let o = obj;
    for (const k of keys.slice(0, -1)) { if (o === null || typeof o !== 'object' || !(k in o)) return obj; o = o[k]; }
    if (o === null || typeof o !== 'object') return obj;
    const last = keys.at(-1);
    if (v === 'DELETE') delete o[last]; else o[last] = v;
    return obj;
  };
  const bases = out.sims.filter(x => x.files.ledger).slice(0, 120);
  // every single field with every value, on one record, with and without a Date
  if (bases.length) {
    const b = bases[0];
    const t = A.toMs(b.files.ledger.hw.at) + A.DAY_MS / 3;
    for (const [which, paths] of [['ledger', PATHS], ['self', SPATHS]]) {
      for (const p of paths) {
        for (const v0 of VALS) {
          for (const dated of [true, false]) {
            const f = JSON.parse(JSON.stringify(b.files));
            f.ledger.use = { ...f.ledger.use, AU12_L: 2, runH: 5 };
            f.ledger.lines = { staticLines_forehead: 0 };
            f[which] = put(f[which], p, JSON.parse(JSON.stringify(v0)));
            const net = dated ? { dateMs: Math.floor(t / 1000) * 1000, sinceMs: t % 1000 } : null;
            const files = { ledger: f.ledger, self: f.self, page: null };
            out.garbage.push({ files, wall: t, net, res: L.readAge(JSON.parse(JSON.stringify(files)), { wallMs: t, net, curves, curvesSha: 'c0ffee' }) });
          }
        }
      }
    }
  }
  // and random pairs of fields across many records
  for (let i = 0; i < 500 && bases.length; i++) {
    const b = bases[i % bases.length];
    const f = JSON.parse(JSON.stringify(b.files));
    f.ledger.use = { ...f.ledger.use, AU12_L: 2, runH: 5 };
    f.ledger.lines = { staticLines_forehead: 0 };
    for (let k = 0; k < 1 + r.int(2); k++) {
      const v = JSON.parse(JSON.stringify(r.pick(VALS)));
      if (r() < 0.6) f.ledger = put(f.ledger, r.pick(PATHS), v); else f.self = put(f.self, r.pick(SPATHS), v);
    }
    const t = b.seq.ops.length ? A.toMs(b.files.ledger.hw.at) + r.int(3 * A.DAY_MS) : 0;
    const net = r() < 0.5 ? { dateMs: Math.floor(t / 1000) * 1000, sinceMs: t % 1000 } : null;
    const page = r() < 0.3 ? { P: r.pick([22.01, 40, 'x', null]) } : null;
    const files = { ledger: f.ledger, self: f.self, page };
    const res = L.readAge(JSON.parse(JSON.stringify(files)), { wallMs: t, net, curves, curvesSha: 'c0ffee' });
    out.garbage.push({ files, wall: t, net, res });
  }
}
// 10. a line's next value with the per-day limit (the budget), at random days and use
for (let i = 0; i < 300; i++) {
  const P = 22 + r.range(0, 30);
  const use = { runH: r.range(0, 5e4), AU12_L: r.range(0, 5e4), AU14_L: r.range(0, 1e4) };
  const prev = r() < 0.2 ? null : r.range(0, 0.3);
  const days = r.pick([undefined, 0, 1, 0.5, 30, 365, r.range(0, 10)]);
  const id = r.pick(['staticLines_nasolabial_L', 'staticLines_forehead', 'staticLines_crowsFeet_R']);
  out.lineNext.push({ id, P, use, prev, days: days === undefined ? null : days, res: A.lineNext(curves, id, prev, P, 22, use, days) });
}
// 7. a long chain folded
{
  // built by hand (append clones the whole ledger each time), then folded once
  const led = L.ledgerNew({ at: '2027-01-01T00:00:00.000Z', bornAt: '2027-01-01T00:00:00.000Z', curvesSha: 'c0ffee' });
  let t = Date.parse('2027-01-01T00:00:00.000Z');
  let P = 22;
  let prev = led.genesis.hash;
  for (let i = 0; i < 2600; i++) {
    t += A.DAY_MS;
    P += A.DAY_MS / A.YEAR_MS;
    const e = { at: A.isoOf(t), kind: r() < 0.85 ? 'tick' : r.pick(['clock_back', 'clock_ahead', 'repair']), P, clockMs: t, prev };
    e.hash = L.entryHash(e);
    prev = e.hash;
    led.chain.push(e);
  }
  const folded = L.fold(led);
  // and a chain of events only (nothing to fold but events)
  const ev = L.ledgerNew({ at: '2027-01-01T00:00:00.000Z', bornAt: '2027-01-01T00:00:00.000Z', curvesSha: 'c0ffee' });
  prev = ev.genesis.hash;
  for (let i = 0; i < 2100; i++) {
    const e = { at: A.isoOf(t + i), kind: i % 2 ? 'clock_back' : 'clock_ahead', P, clockMs: t + i, prev };
    e.hash = L.entryHash(e);
    prev = e.hash;
    ev.chain.push(e);
  }
  out.fold = { unfolded: led, folded, verify: L.verifyLedger(folded), verifyBefore: L.verifyLedger(led),
    events: ev, eventsFolded: L.fold(ev), eventsVerify: L.verifyLedger(L.fold(ev)) };
}
process.stdout.write(JSON.stringify(out));
