// AG0: his aging record (AGING_SPEC section 3.3; review fix 1; lead decision 5). The hash chain, the checkpoint fold,
// verify; the bounds every copy passes before it counts; the merge (T6 restore, T7 tamper, T19 upward tamper).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import * as A from '../../../js/aging/agemath.js';
import * as L from '../../../js/aging/ledger.js';
import { rng } from './lib/rng.mjs';

const here = path.dirname(fileURLToPath(import.meta.url));
const curvesBytes = fs.readFileSync(path.join(here, '../../../js/aging/curves.json'));
const curves = JSON.parse(curvesBytes.toString('utf8'));
const curvesSha = crypto.createHash('sha256').update(curvesBytes).digest('hex');
const BORN = Date.parse('2026-12-09T20:15:00.000Z');
const clone = (x) => JSON.parse(JSON.stringify(x));
const net = (t) => ({ dateMs: Math.floor(t / 1000) * 1000, sinceMs: t % 1000 });
const realP = (t) => 22 + (t - BORN) / A.YEAR_MS;
const SLACK_P = A.PMAX_SLACK_MS / A.YEAR_MS;

// a record that has been running honestly: day 0, then reads every few days until t
function lived(days, { use = true } = {}) {
  let files = { ledger: null, self: { born: { at: A.isoOf(BORN), from: 'first words' }, clock: { maxSeenMs: BORN, trustedMs: BORN } } };
  for (let d = 0; d <= days; d += 3) {
    const t = BORN + d * A.DAY_MS + 1234;
    const r = L.readAge(files, { wallMs: t, net: net(t), curves, curvesSha });
    assert.deepEqual(r.diary.filter(x => x.kind === 'aging_repair'), []);
    files = r.files;
  }
  if (use) {
    const t = BORN + days * A.DAY_MS;
    files.ledger.use = { ...files.ledger.use, AU12_L: 20, AU14_L: 8, AU6_L: 3, runH: 200, at: A.isoOf(t) };
    files.ledger.lines = { staticLines_forehead: 0, staticLines_nasolabial_L: 0 };
  }
  return files;
}
const readAt = (files, t, more = {}) => L.readAge(files, { wallMs: t, net: net(t), curves, curvesSha, ...more });
const repairs = (r) => r.diary.filter(d => d.kind === 'aging_repair');

test('SHA-256 matches the platform (ASCII, UTF-8, block edges)', () => {
  const r = rng(3);
  for (const n of [0, 1, 55, 56, 63, 64, 65, 119, 120, 1000]) {
    const s = 'é✓a'.repeat(n).slice(0, n) + String(n);
    assert.equal(L.sha256Hex(s), crypto.createHash('sha256').update(s, 'utf8').digest('hex'));
  }
  for (let i = 0; i < 200; i++) {
    const s = Array.from({ length: r.int(300) }, () => String.fromCharCode(32 + r.int(0x2000))).join('');
    assert.equal(L.sha256Hex(s), crypto.createHash('sha256').update(s, 'utf8').digest('hex'));
  }
});

test('genesis: day 0, A0 22 with no birthday, the curves sha; every entry links; any edit breaks verify', () => {
  const at = A.isoOf(BORN);
  let led = L.ledgerNew({ at, bornAt: at, curvesSha });
  assert.equal(led.genesis.A0, 22);
  assert.equal(led.genesis.birthday, null);
  assert.equal(led.birthday, null);
  assert.equal(led.genesis.curves, curvesSha);
  for (let i = 1; i <= 50; i++) led = L.append(led, { at: A.isoOf(BORN + i * A.DAY_MS), kind: i % 7 ? 'tick' : 'clock_back', P: realP(BORN + i * A.DAY_MS), clockMs: BORN + i * A.DAY_MS });
  assert.deepEqual(L.verifyLedger(led), { ok: true, genesisOk: true, good: 50, why: null, P: realP(BORN + 50 * A.DAY_MS) });
  const edits = [
    (x) => { x.genesis.A0 = 22.5; }, (x) => { x.genesis.bornAt = A.isoOf(BORN - A.DAY_MS); }, (x) => { x.chain[10].P += 1e-6; },
    (x) => { x.chain[10].at = A.isoOf(BORN); }, (x) => { x.chain.splice(5, 1); }, (x) => { x.chain[3].kind = 'restore'; },
    (x) => { x.chain[20].prev = x.chain[18].hash; }, (x) => { x.chain[49].hash = 'f'.repeat(64); }, (x) => { x.version = 2; },
  ];
  for (const e of edits) {
    const x = clone(led);
    e(x);
    assert.equal(L.verifyLedger(x).ok, false);
  }
  // P going down along the chain is refused even when the hashes are right
  const down = L.append(led, { at: A.isoOf(BORN + 60 * A.DAY_MS), kind: 'tick', P: 22.0, clockMs: BORN + 60 * A.DAY_MS });
  assert.match(L.verifyLedger(down).why, /P went down/);
});

test('T9 her era (or no day 0 yet): nothing written, no genesis', () => {
  const s = { identity: { sha256: 'hers' }, born: null, clock: { maxSeenMs: BORN, trustedMs: BORN } };
  const r = L.readAge({ ledger: null, self: s }, { wallMs: BORN, net: net(BORN), curves, curvesSha, herEra: true });
  assert.equal(r.wrote, false);
  assert.equal(r.files.ledger, null);
  assert.equal(r.files.self, s);
  const r2 = L.readAge({ ledger: null, self: { born: null } }, { wallMs: BORN, net: net(BORN), curves, curvesSha });
  assert.equal(r2.wrote, false);
  assert.equal(r2.Pvis, null);
});

test('tick at most once a day', () => {
  const at = A.isoOf(BORN);
  let led = L.ledgerNew({ at, bornAt: at, curvesSha });
  led = L.tick(led, { atMs: BORN + A.HOUR_MS, P: 22 });
  assert.equal(led.chain.length, 0);
  led = L.tick(led, { atMs: BORN + A.DAY_MS, P: 22.003 });
  led = L.tick(led, { atMs: BORN + A.DAY_MS + 5 * A.HOUR_MS, P: 22.004 });
  assert.equal(led.chain.length, 1);
});

test('fold: capped at 2,000, older ticks become checkpoints that keep the hash link; events stay', () => {
  const at = A.isoOf(BORN);
  const led = L.ledgerNew({ at, bornAt: at, curvesSha });
  let prev = led.genesis.hash;
  for (let i = 1; i <= 2400; i++) {
    const t = BORN + i * A.DAY_MS;
    const e = { at: A.isoOf(t), kind: i % 100 === 0 ? 'repair' : 'tick', P: realP(t), clockMs: t, prev };
    e.hash = L.entryHash(e);
    prev = e.hash;
    led.chain.push(e);
  }
  const f = L.fold(led);
  assert.ok(f.chain.length <= L.CHAIN_CAP);
  assert.ok(L.verifyLedger(f).ok);
  const repairsKept = f.chain.filter(e => e.kind === 'repair').length;
  assert.equal(repairsKept, 24, 'every event is kept as it was');
  const folded = f.chain.filter(e => e.kind === 'checkpoint').reduce((a, e) => a + e.folded, 0);
  assert.equal(folded + f.chain.filter(e => e.kind !== 'checkpoint').length, 2400);
  // appending past the cap folds on its own, and the chain still verifies and links on
  let g = f;
  for (let i = 0; i < 1200; i++) g = L.append(g, { at: A.isoOf(BORN + (2401 + i) * A.DAY_MS), kind: 'tick', P: realP(BORN + (2401 + i) * A.DAY_MS), clockMs: BORN + (2401 + i) * A.DAY_MS });
  assert.ok(g.chain.length <= L.CHAIN_CAP);
  assert.ok(L.verifyLedger(g).ok);
  // folding again folds the checkpoints into one
  assert.ok(L.verifyLedger(L.fold(g, 1100, 500)).ok);
});

test('T6 restore papers 90 days old: day 0 the earliest (the same), hw not lower, use and lines per key max', () => {
  const papersFiles = lived(30);
  const papers = { aging: clone(papersFiles.ledger), self: clone(papersFiles.self) };
  papers.aging.use.AU14_L = 30;                     // the papers' copy has more of one key
  papers.aging.lines = { staticLines_forehead: 0, staticLines_nasolabial_L: 0 };
  // the phone went on 90 more days
  let files = clone(papersFiles);
  for (let d = 33; d <= 120; d += 3) files = readAt(files, BORN + d * A.DAY_MS).files;
  files.ledger.use = { ...files.ledger.use, AU12_L: 25, at: A.isoOf(BORN + 120 * A.DAY_MS) };
  const before = files.ledger.hw.P;
  const t = BORN + 120 * A.DAY_MS + 5000;
  const r = readAt({ ...files, papers }, t, { restore: { confirmOlderBorn: false } });
  assert.equal(r.ask, null);
  assert.equal(r.files.ledger.genesis.bornAt, A.isoOf(BORN));
  assert.ok(r.Pvis >= before);
  assert.equal(r.files.ledger.use.AU12_L, 25);
  assert.equal(r.files.ledger.use.AU14_L, 30);
  assert.deepEqual(repairs(r), []);
});

test('lead decision 5: older papers onto a newer day 0 ask the owner with the gap; yes = the earliest day 0 wins', () => {
  // the papers: a first install, day 0 BORN, lived 200 days
  const old = lived(200);
  const papers = { aging: clone(old.ledger), self: clone(old.self) };
  // the phone was wiped with no papers; a new day 0 300 days after the first
  const born2 = BORN + 300 * A.DAY_MS;
  let files = { ledger: null, self: { born: { at: A.isoOf(born2), from: 'first words' }, clock: { maxSeenMs: born2, trustedMs: born2 } } };
  files = readAt(files, born2 + 1000).files;
  const t = born2 + 20 * A.DAY_MS;
  const asked = readAt({ ...files, papers }, t, { restore: { confirmOlderBorn: false } });
  assert.deepEqual(asked.ask, { papersBornAt: A.isoOf(BORN), phoneBornAt: A.isoOf(born2), gapMs: 300 * A.DAY_MS });
  assert.equal(asked.wrote, false);
  // declined: the papers' aging is set aside, the phone's day 0 holds
  const no = readAt(files, t);
  assert.equal(no.files.ledger.genesis.bornAt, A.isoOf(born2));
  // yes: the earliest day 0 wins, the papers' genesis (and A0) with it, a restore entry on the chain
  const yes = readAt({ ...files, papers }, t, { restore: { confirmOlderBorn: true } });
  assert.equal(yes.files.ledger.genesis.bornAt, A.isoOf(BORN));
  assert.deepEqual(yes.files.ledger.genesis, papers.aging.genesis);
  assert.equal(yes.files.self.born.at, A.isoOf(BORN));
  assert.ok(yes.files.ledger.chain.some(e => e.kind === 'restore' && e.olderBorn === true));
  assert.ok(L.verifyLedger(yes.files.ledger).ok);
  assert.ok(Math.abs(yes.Pvis - realP(t)) < 2 / A.YEAR_MS * 1000);
  assert.deepEqual(repairs(yes), []);
});

test('T7 tamper: self.json born moved later, aging.json deleted, a chain entry edited, hw lowered everywhere', () => {
  const files = lived(60);
  const t = BORN + 63 * A.DAY_MS;
  const honest = readAt(files, t);
  const P0 = honest.Pvis;
  // born moved later in self.json: genesis wins, self is written back, logged
  {
    const f = clone(honest.files);
    f.self.born.at = A.isoOf(BORN + 30 * A.DAY_MS);
    const r = readAt(f, t + 1000);
    assert.equal(r.files.self.born.at, A.isoOf(BORN));
    assert.ok(repairs(r).some(d => d.from === 'self' && d.what === 'bornAt'));
    assert.ok(r.Pvis >= P0);
    assert.equal(r.files.ledger.chain.at(-1).kind, 'repair');
    assert.ok(L.verifyLedger(r.files.ledger).ok);
  }
  // aging.json deleted: rebuilt from self.json and real time
  {
    const f = clone(honest.files);
    f.ledger = null;
    const r = readAt(f, t + 1000);
    assert.ok(repairs(r).some(d => d.what === 'ledger' && d.why === 'missing'));
    assert.equal(r.files.ledger.genesis.bornAt, A.isoOf(BORN));
    assert.equal(r.files.ledger.genesis.A0, 22);
    assert.equal(r.files.ledger.genesis.rebuilt, true);
    assert.ok(r.Pvis >= P0);
    assert.ok(L.verifyLedger(r.files.ledger).ok);
  }
  // a chain entry edited: the good part is kept, a repair entry follows, P not lower
  {
    const f = clone(honest.files);
    f.ledger.chain[4].P -= 0.0001;
    const r = readAt(f, t + 1000);
    assert.ok(repairs(r).some(d => d.what === 'chain'));
    assert.equal(r.files.ledger.chain.length, 4 + 1 + (r.files.ledger.chain.at(-1).kind === 'tick' ? 1 : 0));
    assert.ok(r.Pvis >= P0);
    assert.ok(L.verifyLedger(r.files.ledger).ok);
  }
  // hw lowered in every file (and the chain cut back to genesis): the next start with a Date computes the true P
  {
    const f = clone(honest.files);
    f.ledger = L.ledgerNew({ at: f.ledger.genesis.at, bornAt: f.ledger.genesis.bornAt, curvesSha });
    f.self.agingHw = { P: 22, A0: 22 };
    const r = readAt(f, t + 1000);
    assert.ok(r.Pvis >= P0);
    assert.ok(Math.abs(r.Pvis - realP(t + 1000)) < 1e-9);
  }
  // the genesis A0 itself edited (its hash now fails): that A0 is never believed. With no birthday on record only 22
  // passes, so the record is rebuilt at 22 from self.json, and he is not made older by the edit
  {
    const f = clone(honest.files);
    f.ledger.genesis.A0 = 22.4;
    const r = readAt(f, t + 1000);
    assert.equal(r.files.ledger.genesis.A0, 22, 'an edited genesis A0 is not taken');
    assert.ok(repairs(r).some(d => d.what === 'chain' && /genesis/.test(d.why)));
    assert.ok(repairs(r).some(d => d.from === 'ledger' && d.what === 'A0' && d.value === 22.4));
    assert.ok(r.Pvis >= P0);
    assert.ok(r.Pvis <= realP(t + 1000) + SLACK_P);
  }
});

test('verifier case 4: a broken genesis A0 (22.9) never ages him, with or without a Date; self.json A0 needs a birthday', () => {
  const files = lived(60);
  const t = BORN + 63 * A.DAY_MS;
  const honest = readAt(files, t).files;
  const f = clone(honest);
  f.ledger.genesis.A0 = 22.9;
  for (const net0 of [true, false]) {
    const r = net0 ? readAt(f, t + 1000) : L.readAge(f, { wallMs: t + 1000, net: null, curves, curvesSha });
    assert.ok(repairs(r).some(d => d.from === 'ledger' && d.what === 'A0'));
    if (net0) {
      assert.ok(r.Pvis <= realP(t + 1000) + SLACK_P, `${net0}: ${r.Pvis}`);
      assert.ok(r.Pvis >= honest.ledger.hw.P);
      assert.equal(r.files.ledger.genesis.A0, 22);
    } else {
      // with its genesis broken the phone has no verified record to vouch for anything: self.json's value waits
      assert.equal(r.wrote, false, 'offline the rebuilt genesis waits for a Date');
      assert.equal(r.Pvis, null);
      assert.equal(r.floor, 22);
      assert.ok(r.waiting.some(w => w.from === 'self' && w.what === 'hw.P'));
    }
  }
  // self.json alone (aging.json lost) with an A0 no birthday gives: only 22 passes
  const g = clone(honest);
  g.ledger = null;
  g.self.agingHw.A0 = 22.7;
  const r = readAt(g, t + 1000);
  assert.equal(r.files.ledger.genesis.A0, 22);
  assert.ok(repairs(r).some(d => d.from === 'self' && d.what === 'A0'));
  // with an owner birthday in genesis, self.json carries it beside A0, so a lost aging.json keeps A0 exactly
  const bday = { month: 3, day: 3, feb29: 'feb28', from: 'owner', setAt: A.isoOf(BORN), firstSetAt: A.isoOf(BORN), corrected: 0 };
  let h = { ledger: null, self: { born: { at: A.isoOf(BORN), from: 'first words' }, clock: { maxSeenMs: BORN, trustedMs: BORN } } };
  h = L.readAge(h, { wallMs: BORN + 1000, net: net(BORN + 1000), curves, curvesSha, birthday: bday }).files;
  const a0 = h.ledger.genesis.A0;
  assert.ok(a0 > 22.7 && a0 < 23, `A0 ${a0}`);
  assert.deepEqual(h.self.agingHw.birthday, h.ledger.genesis.birthday);
  h = readAt(h, BORN + 5 * A.DAY_MS).files;
  const lost = { ...clone(h), ledger: null };
  const r2 = readAt(lost, BORN + 6 * A.DAY_MS);
  assert.equal(r2.files.ledger.genesis.A0, a0);
  assert.ok(Math.abs(r2.Pvis - (a0 + (BORN + 6 * A.DAY_MS - BORN) / A.YEAR_MS)) < 1e-9);
  assert.ok(!repairs(r2).some(d => d.what === 'A0'));
});

test('T19 upward tamper and bad first readings: each dropped and logged, nothing shown older than real age', () => {
  const files = lived(90);
  const t = BORN + 93 * A.DAY_MS;
  const cap = realP(t) + SLACK_P;
  const cases = [
    ['hw.P 60 in papers', (f) => { f.papers = { aging: { ...clone(f.ledger), hw: { ...f.ledger.hw, P: 60 } } }; }, 'papers', 'hw.P'],
    ["self.json maxSeenMs in 2060", (f) => { f.self.clock.maxSeenMs = Date.UTC(2060, 0, 1); }, 'self', 'clock.maxSeenMs'],
    ['papers clock in 2060', (f) => { f.papers = { self: { ...clone(f.self), clock: { maxSeenMs: Date.UTC(2060, 0, 1), trustedMs: Date.UTC(2060, 0, 1) } } }; }, 'papersSelf', 'clock.maxSeenMs'],
    ['born.at 1990 in one copy', (f) => { f.self.born.at = '1990-06-01T00:00:00.000Z'; }, 'self', 'bornAt'],
    ['A0 25', (f) => { f.self.agingHw.A0 = 25; }, 'self', 'A0'],
    ['the page cache sending hw.P 40', (f) => { f.page = { P: 40 }; }, 'page', 'hw.P'],
    ['use +10,000 AU-hours in one write', (f) => { f.ledger.use.AU12_L += 10000; }, 'ledger', 'use.AU12_L'],
    ['a newer copy ahead of the record by more AU-hours than hours between them',
      (f) => { f.papers = { aging: { ...clone(f.ledger), use: { ...f.ledger.use, AU12_L: f.ledger.use.AU12_L + 2 + (t - Date.parse(f.ledger.use.at)) / A.HOUR_MS, at: A.isoOf(t) } } }; }, 'papers', 'use.AU12_L'],
    ['a line above its curve', (f) => { f.ledger.lines.staticLines_forehead = 0.01; }, 'ledger', 'lines.staticLines_forehead'],
    ['hw.P in the ledger past real time', (f) => { f.ledger.hw.P = realP(t) + 0.01; }, 'ledger', 'hw.P'],
    ['A0 out of range in the papers ledger', (f) => { f.papers = { aging: { ...clone(f.ledger), genesis: { ...f.ledger.genesis, A0: 23 } } }; }, 'papers', 'A0'],
  ];
  for (const [name, edit, from, what] of cases) {
    const f = clone(files);
    edit(f);
    // the same file with no Date this run: never shown older than real, never lower than the honest record
    // (or, for a copy the phone's own record can't vouch for, no age at all: it waits and nothing is written)
    const off = L.readAge(clone(f), { wallMs: t, net: null, curves, curvesSha });
    if (off.Pvis == null) {
      assert.ok(off.waiting.length > 0 && !off.wrote, `${name} offline: no age and nothing waiting`);
      assert.ok(off.floor >= files.ledger.hw.P && off.floor <= cap, `${name} offline: floor ${off.floor}`);
    } else {
      assert.ok(off.Pvis <= cap, `${name} offline: Pvis ${off.Pvis} > ${cap}`);
      assert.ok(off.Pvis >= files.ledger.hw.P, `${name} offline: below the record`);
    }
    if (off.wrote) assert.ok(off.files.ledger.hw.P <= cap && L.verifyLedger(off.files.ledger).ok, `${name} offline: wrote ${off.files.ledger.hw.P}`);
    const r = readAt(f, t);
    assert.ok(r.Pvis <= cap, `${name}: Pvis ${r.Pvis} > ${cap}`);
    assert.ok(r.Pvis >= realP(t) - 1e-9, `${name}: Pvis below real age`);
    assert.ok(repairs(r).some(d => d.from === from && d.what === what), `${name}: not logged (${JSON.stringify(repairs(r))})`);
    assert.ok(r.files.ledger.chain.some(e => e.kind === 'repair'), `${name}: no repair entry on the chain`);
    // the dropped value is not in what's written
    assert.ok(r.files.ledger.hw.P <= cap);
    assert.ok(r.files.self.clock.maxSeenMs <= t + A.DAY_MS + 1000);
    assert.ok((r.files.ledger.use.AU12_L ?? 0) <= 20 + (t - Date.parse(files.ledger.use.at)) / A.HOUR_MS + 1);
  }
  // a first-ever phone reading 14 years ahead, before any Date: day 0 stamped from it is out of bounds once a Date comes
  {
    const bad = BORN + 14 * Math.floor(A.YEAR_MS);
    const f = { ledger: null, self: { born: { at: A.isoOf(bad), from: 'first words' }, clock: { maxSeenMs: bad, trustedMs: bad } } };
    const r = readAt(f, BORN + 1000);
    assert.equal(r.Pvis, null);
    assert.equal(r.wrote, false);
    assert.ok(r.diary.some(d => d.kind === 'aging_repair' && d.what === 'bornAt'));
  }
  // the same reading with day 0 on time: the clock is capped at the network, P from the network
  {
    const bad = BORN + 14 * Math.floor(A.YEAR_MS);
    const f = { ledger: null, self: { born: { at: A.isoOf(BORN), from: 'first words' }, clock: { maxSeenMs: bad, trustedMs: bad } } };
    const r = readAt(f, BORN + 1000);
    assert.ok(r.Pvis <= realP(BORN + 1000) + SLACK_P);
    assert.ok(r.files.self.clock.maxSeenMs <= BORN + 1000 + A.DAY_MS);
  }
});

const offline = (files, wall) => L.readAge(files, { wallMs: wall, net: null, curves, curvesSha });

test('without a Date this run: a copy above what the phone\'s own record allows waits (not shown, not written); a Date judges it', () => {
  const files = lived(30);
  const f = clone(files);
  f.page = { P: 22.5 };
  f.self.agingHw.P = 22.4;
  const r = offline(f, BORN + 400 * A.DAY_MS);
  assert.equal(r.pending, true);
  assert.equal(r.Pvis, null, 'no age is given while a copy waits');
  assert.equal(r.floor, files.ledger.hw.P);
  assert.equal(r.wrote, false);
  assert.deepEqual(r.waiting.map(w => [w.from, w.what]).sort(), [['page', 'hw.P'], ['self', 'hw.P']]);
  assert.deepEqual(repairs(r), [], 'not judged yet');
  // the next start with a Date: both are above real age, so both are dropped and logged; he is his real age
  const t = BORN + 33 * A.DAY_MS;
  const r2 = readAt(f, t);
  assert.ok(Math.abs(r2.Pvis - realP(t)) < 1e-9);
  assert.deepEqual(repairs(r2).map(d => [d.from, d.what]).sort(), [['page', 'hw.P'], ['self', 'hw.P']]);
  // honest copies and no Date: his own record's value, and it is written as before
  const h = offline(clone(files), BORN + 400 * A.DAY_MS);
  assert.equal(h.Pvis, files.ledger.hw.P);
  assert.equal(h.wrote, true);
  assert.deepEqual(h.waiting, []);
});

test('verifier case 1: hw raised in aging.json, then a start with no Date: never shown or written; dropped when the Date comes', () => {
  const files = lived(60);
  const t = BORN + 61 * A.DAY_MS;
  const honest = readAt(files, t);
  const f = clone(honest.files);
  f.ledger.hw.P = 60;
  const r = offline(f, t + 5000);
  assert.equal(r.Pvis, null, 'no age while it waits');
  assert.equal(r.floor, honest.Pvis, 'the record vouches for the honest value');
  assert.equal(r.wrote, false);
  assert.ok(r.waiting.some(w => w.from === 'ledger' && w.what === 'hw.P' && w.value === 60));
  const r2 = readAt(f, t + 9000);
  assert.ok(repairs(r2).some(d => d.from === 'ledger' && d.what === 'hw.P' && d.value === 60));
  assert.ok(Math.abs(r2.Pvis - realP(t + 9000)) < 1e-9);
  assert.ok(L.verifyLedger(r2.files.ledger).ok);
  assert.equal(r2.files.ledger.chain.at(-1).kind === 'repair' || r2.files.ledger.chain.at(-2).kind === 'repair', true);
  // and a raise of the raw field past the chain: the same, it waits
  const g = clone(honest.files);
  g.ledger.hw = { ...g.ledger.hw, P: honest.Pvis + 2 / 365.2425, clockMs: t + 2 * A.DAY_MS, at: A.isoOf(t + 2 * A.DAY_MS) };
  const r3 = offline(g, t + 5000);
  assert.equal(r3.Pvis, null);
  assert.ok(r3.waiting.some(w => w.from === 'ledger' && w.what === 'hw.P'));
});

test('verifier case 2: aging.json lost and self.json raised, no Date: not shown, not written; the Date drops it', () => {
  const files = lived(60);
  const t = BORN + 61 * A.DAY_MS;
  const honest = readAt(files, t);
  const f = { ...clone(honest.files), ledger: null };
  f.self.agingHw.P = 40;
  const r = offline(f, t + 5000);
  assert.equal(r.Pvis, null);
  assert.equal(r.wrote, false, 'nothing is written without a Date');
  assert.ok(r.waiting.some(w => w.from === 'self' && w.what === 'hw.P' && w.value === 40));
  assert.ok(repairs(r).some(d => d.what === 'ledger' && d.why === 'missing'));
  const r2 = readAt(f, t + 9000);
  assert.ok(Math.abs(r2.Pvis - realP(t + 9000)) < 1e-9);
  assert.ok(repairs(r2).some(d => d.from === 'self' && d.what === 'hw.P' && d.value === 40));
  // the page's own highest sent up waits the same way (nothing vouches for it either)
  const rp = L.readAge({ ...f, page: { P: honest.Pvis } }, { wallMs: t + 5000, net: null, curves, curvesSha });
  assert.equal(rp.Pvis, null);
  // aging.json lost and self.json honest: no age until a Date (he holds), nothing written
  const g = { ...clone(honest.files), ledger: null };
  const rg = offline(g, t + 5000);
  assert.equal(rg.Pvis, null);
  assert.equal(rg.floor, 22);
  assert.equal(rg.wrote, false);
  assert.ok(repairs(rg).some(d => d.what === 'ledger' && d.why === 'missing'));
  const rg2 = readAt(g, t + 9000);
  assert.ok(rg2.Pvis >= honest.Pvis);
  assert.deepEqual(repairs(rg2).filter(d => d.what === 'hw.P'), []);
  assert.equal(rg2.files.ledger.genesis.at, A.isoOf(net(t + 9000).dateMs + net(t + 9000).sinceMs));
});

test('verifier case 3: an old aging.json backup with a current self.json (and the reverse), no Date: never shown younger or written over', () => {
  const files = lived(30);
  const tOld = BORN + 31 * A.DAY_MS;
  const old = readAt(files, tOld).files;
  let cur = old;
  for (let d = 32; d <= 61; d++) cur = readAt(cur, BORN + d * A.DAY_MS + 77).files;
  const now = cur.ledger.hw.P;
  assert.ok(now - old.ledger.hw.P > 29 / 365.2425);
  // the 30-day-old aging.json restored next to the current self.json: the current value waits (the old record can't
  // vouch for it); no age is given rather than the older one, and self.json is not written over
  const a = offline({ ledger: clone(old.ledger), self: clone(cur.self) }, BORN + 62 * A.DAY_MS);
  assert.equal(a.Pvis, null);
  assert.equal(a.floor, old.ledger.hw.P);
  assert.equal(a.wrote, false);
  assert.deepEqual(repairs(a), []);
  assert.equal(a.files.self.agingHw.P, now, 'the waiting copy is left as it was');
  // the old self.json restored next to the current aging.json: its clock no longer vouches for aging.json's value
  // (both files must), so that waits too, and nothing is written
  const b = offline({ ledger: clone(cur.ledger), self: clone(old.self) }, BORN + 62 * A.DAY_MS);
  assert.equal(b.Pvis, null);
  assert.equal(b.wrote, false);
  assert.deepEqual(repairs(b), []);
  // and either way, a Date: real age, never lower, nothing logged
  const t = BORN + 62 * A.DAY_MS;
  for (const x of [a, b]) {
    const r = readAt(x.files, t);
    assert.ok(r.Pvis >= now);
    assert.ok(Math.abs(r.Pvis - realP(t)) < 1e-9);
    assert.deepEqual(repairs(r), []);
  }
});

// verifier round 2, must-fix 1: with no Date, nothing the phone's own files can't vouch for is shown or written
const Y2060 = Date.UTC(2060, 0, 1);
// a papers ledger whose chain ends in one entry dated 2060 with P 55, hashed afresh (the hashes are not secret)
function fakedChain(ledger) {
  return L.append(clone(ledger), { at: A.isoOf(Y2060), kind: 'tick', P: 55, clockMs: Y2060 });
}
test('verifier round 2 (T1/T19): a 2060 clock with a high copy, two bad fields in one file, papers offline, a faked chain', () => {
  const files = lived(30);
  const t = BORN + 31 * A.DAY_MS;
  const honest = readAt(files, t);
  const cap = realP(t + 5000) + SLACK_P;
  const cases = [
    // [name, edit, ctx extra, what waits offline, what the Date then logs]
    ['self.json clock 2060 and the page sending 40', (f) => { f.self.clock.maxSeenMs = Y2060; f.page = { P: 40 }; }, {},
      [['page', 'hw.P']], [['page', 'hw.P'], ['self', 'clock.maxSeenMs']]],
    ['self.json clock 2060 and agingHw.P 40 (two fields, one file)', (f) => { f.self.clock.maxSeenMs = Y2060; f.self.agingHw.P = 40; }, {},
      [['self', 'hw.P']], [['self', 'hw.P'], ['self', 'clock.maxSeenMs']]],
    ['self.json clock 2060, trusted 2060 and agingHw.P 40', (f) => { f.self.clock = { maxSeenMs: Y2060, trustedMs: Y2060 }; f.self.agingHw.P = 40; }, {},
      [['self', 'hw.P']], [['self', 'hw.P'], ['self', 'clock.maxSeenMs'], ['self', 'clock.trustedMs']]],
    ['a papers bundle with clock 2060 and hw.P 40, restored', (f) => {
      f.papers = { aging: { ...clone(f.ledger), hw: { ...f.ledger.hw, P: 40 } },
        self: { ...clone(f.self), clock: { maxSeenMs: Y2060, trustedMs: Y2060 }, agingHw: { ...f.self.agingHw, P: 40 } } };
    }, { restore: { confirmOlderBorn: false } },
      [['papers', 'hw.P'], ['papersSelf', 'hw.P']], [['papers', 'hw.P'], ['papersSelf', 'hw.P'], ['papersSelf', 'clock.maxSeenMs']]],
    ['a papers ledger with a re-hashed chain entry dated 2060, P 55', (f) => { f.papers = { aging: fakedChain(f.ledger) }; },
      { restore: { confirmOlderBorn: false } }, [['papers', 'chain']], [['papers', 'chain']]],
    ['the same faked chain as the papers ledger with hw.P 55', (f) => { f.papers = { aging: { ...fakedChain(f.ledger), hw: { ...f.ledger.hw, P: 55 } } }; },
      { restore: { confirmOlderBorn: false } }, [['papers', 'chain'], ['papers', 'hw.P']], [['papers', 'chain'], ['papers', 'hw.P']]],
    ['aging.json itself with a re-hashed entry dated 2060 (self.json honest)', (f) => { f.ledger = fakedChain(f.ledger); }, {},
      [['ledger', 'chain']], [['ledger', 'chain']]],
    ['aging.json re-hashed to 2060 and hw 55, self.json clock 2060 (two files)', (f) => {
      f.ledger = { ...fakedChain(f.ledger), hw: { ...f.ledger.hw, P: 55 } }; f.self.clock.maxSeenMs = Y2060;
    }, {}, null, [['ledger', 'chain'], ['ledger', 'hw.P']]],
  ];
  for (const [name, edit, more, waits, logs] of cases) {
    const f = clone(honest.files);
    edit(f);
    const before = clone(f);
    const off = L.readAge(f, { wallMs: t + 5000, net: null, curves, curvesSha, ...more });
    assert.deepEqual(f, before, `${name}: the input was changed`);
    if (waits) {
      assert.equal(off.Pvis, null, `${name}: shown ${off.Pvis} offline`);
      assert.equal(off.wrote, false, `${name}: written offline`);
      assert.deepEqual(off.waiting.map(w => [w.from, w.what]).sort(), waits.sort(), `${name}: ${JSON.stringify(off.waiting)}`);
      assert.deepEqual(repairs(off), [], `${name}: judged before a Date`);
      assert.equal(off.floor, honest.Pvis, `${name}: floor`);
    } else {
      // both of the phone's files rewritten by hand: the one case believed offline. Said in the notes (residual)
      assert.ok(off.Pvis == null || off.Pvis >= honest.Pvis, name);
    }
    // the Date: real age, each bad value dropped and logged, nothing higher written
    const r = readAt(f, t + 5000, more);
    assert.ok(Math.abs(r.Pvis - realP(t + 5000)) < 1e-9, `${name}: Pvis ${r.Pvis}`);
    assert.ok(r.Pvis <= cap);
    const got = repairs(r).map(d => [d.from, d.what]);
    for (const l of logs) assert.ok(got.some(g => g[0] === l[0] && g[1] === l[1]), `${name}: ${l} not logged (${JSON.stringify(got)})`);
    assert.ok(r.files.ledger.hw.P <= cap && r.files.self.agingHw.P <= cap);
    assert.ok(r.files.ledger.chain.every(e => e.P <= cap), `${name}: a chain entry above real age was written`);
    assert.ok(L.verifyLedger(r.files.ledger).ok);
    assert.ok(r.files.self.clock.maxSeenMs <= t + 5000 + A.DAY_MS + 1000);
  }
  // a stored clock of 2060 alone changes nothing offline: his own record's value, written as before
  const f = clone(honest.files);
  f.self.clock.maxSeenMs = Y2060;
  const r = L.readAge(f, { wallMs: t + 5000, net: null, curves, curvesSha });
  assert.equal(r.Pvis, honest.Pvis);
  assert.ok(r.files.ledger.hw.P === honest.Pvis);
});

// verifier round 2, must-fix 2: a half-written self.json (day 0 missing or unreadable) is repaired from genesis
test('verifier round 2 (T7): self.json born missing or unreadable, aging.json verified: day 0 from genesis, written back, logged', () => {
  const files = lived(30);
  const t = BORN + 31 * A.DAY_MS;
  const honest = readAt(files, t);
  const bads = [
    ['born.at "x"', (s) => { s.born.at = 'x'; }], ['born.at ""', (s) => { s.born.at = ''; }],
    ['born.at null', (s) => { s.born.at = null; }], ['born.at missing', (s) => { delete s.born.at; }],
    ['born.at a number out of range', (s) => { s.born.at = -5; }], ['born.at an array', (s) => { s.born.at = [1]; }],
    ['born {}', (s) => { s.born = {}; }], ['born a number', (s) => { s.born = 7; }], ['born ""', (s) => { s.born = ''; }],
    ['born null', (s) => { s.born = null; }], ['born missing', (s) => { delete s.born; }], ['born an array', (s) => { s.born = []; }],
    ['born.at "2026-02-30T00:00:00Z"', (s) => { s.born.at = '2026-02-30T00:00:00Z'; }],
  ];
  for (const [name, edit] of bads) {
    for (const dated of [true, false]) {
      const f = clone(honest.files);
      edit(f.self);
      const r = dated ? readAt(f, t + 5000) : offline(f, t + 5000);
      assert.equal(r.wrote, true, `${name} ${dated}: ${r.why}`);
      assert.equal(r.files.self.born.at, A.isoOf(BORN), name);
      assert.equal(r.files.self.born.from, 'first words' === (f.self.born && f.self.born.from) ? 'first words' : 'aging record', name);
      assert.ok(repairs(r).some(d => d.from === 'self' && d.what === 'born.at' && d.why === 'missing or unreadable'), name);
      assert.ok(r.Pvis >= honest.Pvis, name);
      if (dated) assert.ok(Math.abs(r.Pvis - realP(t + 5000)) < 1e-9);
      assert.equal(r.files.ledger.chain.at(-1).kind === 'repair' || r.files.ledger.chain.at(-2).kind === 'repair', true, name);
      assert.ok(L.verifyLedger(r.files.ledger).ok);
      // and the next read is clean
      const r2 = readAt(r.files, t + 9000);
      assert.deepEqual(repairs(r2), [], name);
    }
  }
  // self.json gone altogether: the same, rebuilt around genesis's day 0
  const g = { ledger: clone(honest.files.ledger), self: null };
  const rg = readAt(g, t + 5000);
  assert.equal(rg.files.self.born.at, A.isoOf(BORN));
  assert.ok(repairs(rg).some(d => d.from === 'self' && d.what === 'born.at'));
  // with no verified genesis there is nothing to repair from: no day 0 yet (born_startup's job)
  const h = clone(honest.files);
  h.self.born.at = 'x';
  h.ledger.genesis.at = A.isoOf(BORN + 1);
  const rh = readAt(h, t + 5000);
  assert.equal(rh.wrote, false);
  assert.equal(rh.why, 'no day 0 yet');
  // her era still writes nothing at all, whatever the files hold
  const he = clone(honest.files);
  he.self.born = 'x';
  assert.equal(readAt(he, t + 5000, { herEra: true }).wrote, false);
});

test('verifier case 5: a Date that steps back across a restart (or ran ahead before) holds him; it never cuts honest records', () => {
  const files = lived(30);
  const t = BORN + 31 * A.DAY_MS;
  const honest = readAt(files, t);
  const chainLen = honest.files.ledger.chain.length;
  for (const back of [3 * 60000, 10 * 60000, 2 * A.HOUR_MS, 20 * A.HOUR_MS]) {
    const t2 = t + 5000;
    const behind = { dateMs: Math.floor((t2 - back) / 1000) * 1000, sinceMs: 0 };
    const r = L.readAge(clone(honest.files), { wallMs: t2, net: behind, curves, curvesSha });
    assert.equal(r.Pvis, honest.Pvis, `${back / 60000} min behind: held, not lowered`);
    assert.deepEqual(repairs(r), [], `${back / 60000} min behind: nothing logged as tampering`);
    assert.ok(r.files.ledger.chain.length >= chainLen, 'no honest entry cut');
    assert.ok(r.held.some(h => h.what === 'hw.P'));
    // once real time passes the held value, he moves on with it again
    const r2 = L.readAge(r.files, { wallMs: t2 + back, net: { dateMs: behind.dateMs, sinceMs: 2 * back }, curves, curvesSha });
    assert.ok(r2.Pvis > honest.Pvis);
  }
  // a Date 10 minutes ahead, then a true one: the true one does not take the 10 minutes back
  const ahead = L.readAge(clone(honest.files), { wallMs: t + 5000, net: { dateMs: Math.floor((t + 5000 + 600000) / 1000) * 1000, sinceMs: 0 }, curves, curvesSha });
  const back = readAt(ahead.files, t + 9000);
  assert.ok(back.Pvis >= ahead.Pvis);
  assert.deepEqual(repairs(back), []);
});

test('bad clock inputs are no reading: no throw, the stored clock kept; an impossible Date or since is no Date', () => {
  const files = lived(10);
  const t = BORN + 11 * A.DAY_MS;
  const stored = files.self.clock.maxSeenMs;
  for (const wall of [NaN, undefined, null, '2026-12-20T00:00:00Z', Infinity, -5, 1e300]) {
    const on = L.readAge(clone(files), { wallMs: wall, net: net(t), curves, curvesSha });
    assert.ok(Number.isFinite(on.files.self.clock.maxSeenMs) && on.files.self.clock.maxSeenMs >= t, String(wall));
    assert.ok(Math.abs(on.Pvis - realP(t)) < 1e-9);
    const off = L.readAge(clone(files), { wallMs: wall, net: null, curves, curvesSha });
    assert.equal(off.files.self.clock.maxSeenMs, stored, `${wall}: kept`);
    assert.equal(A.clockStep(files.self.clock, wall, null).ev, null);
  }
  for (const n of [{ dateMs: 1e16, sinceMs: 0 }, { dateMs: t, sinceMs: 1e15 }, { dateMs: t, sinceMs: NaN }, { dateMs: NaN },
    { dateMs: Date.UTC(2020, 0, 1), sinceMs: 0 }, { dateMs: t, sinceMs: Infinity }]) {
    const r = L.readAge(clone(files), { wallMs: t, net: n, curves, curvesSha });
    assert.equal(r.pending, true, JSON.stringify(n));
    assert.ok(r.Pvis < 22.1, `${JSON.stringify(n)} gives ${r.Pvis}`);
    assert.equal(A.netOf(n), null);
  }
  assert.equal(A.netOf({ dateMs: t, sinceMs: -5 }), t, 'a negative since counts as 0');
});

test('times: only real calendar dates (no roll-over); the canonical number text has no tie rule to disagree on', () => {
  for (const bad of ['2026-02-30T00:00:00Z', '2026-02-29T00:00:00Z', '2026-12-01T24:00:00Z', '0000-01-01T00:00:00Z',
    '2026-12-01T00:00:00+24:00', '2026-12-01T00:60:00Z', '2026-13-01T00:00:00Z', '1969-12-31T23:59:59Z', 1e16, -1]) {
    assert.equal(A.toMs(bad), null, String(bad));
  }
  assert.equal(A.toMs('2028-02-29T12:00:00.5Z'), Date.UTC(2028, 1, 29, 12, 0, 0, 500));
  assert.equal(A.toMs('2026-12-01T00:00:00-23:59'), Date.UTC(2026, 11, 1, 23, 59));
  const cases = [[22.0009765625, '22.0009765625'], [1e21, '1e+21'], [2 ** 53, '9007199254740992'], [-0, '0'],
    [0.1 + 0.2, '0.30000000000000004'], [1e-7, '0.0000001'], [1e-8, '1e-8'], [5e-324, '5e-324'], [22, '22'],
    [-3.25, '-3.25'], [123456789012345680000, '123456789012345680000'], [1.7976931348623157e308, '1.7976931348623157e+308']];
  for (const [x, txt] of cases) assert.equal(L.canonNum(x), txt, String(x));
  // two numbers that round to the same 9 decimals are different numbers on the record
  assert.notEqual(L.canon({ P: 22.0000000001 }), L.canon({ P: 22.0000000002 }));
});

test('use: a copy dated just before the record may not carry more; an AU never exceeds its running hours', () => {
  const files = lived(30);
  const savedAt = Date.parse(files.ledger.use.at);
  const t = savedAt + 3 * A.HOUR_MS;
  const papers = { ...clone(files.ledger), use: { ...files.ledger.use, AU12_L: 600, runH: 700, at: A.isoOf(savedAt - A.HOUR_MS) } };
  // (inside every other bound: fewer AU-hours than hours since day 0, and than its own running hours)
  const m = L.mergeCopies([L.copyFromLedger(clone(files.ledger)), L.copyFromSelf(files.self), L.copyFromLedger(papers, 'papers')],
    { curves, curvesSha, netMs: t, clockMaxMs: t, expectLedger: true });
  assert.equal(m.use.AU12_L, 20);
  assert.ok(m.repairs.some(x => x.from === 'papers' && x.what === 'use.AU12_L' && /faster/.test(x.why)));
  // an AU above the copy's own running hours
  const g = clone(files.ledger);
  g.use = { ...g.use, AU14_L: 250 };
  const m2 = L.mergeCopies([L.copyFromLedger(g), L.copyFromSelf(files.self)], { curves, curvesSha, netMs: t, clockMaxMs: t, expectLedger: true });
  assert.equal(m2.use.AU14_L, undefined);
  assert.ok(m2.repairs.some(x => x.what === 'use.AU14_L' && /running hours/.test(x.why)));
});

test('an hourly use write never dates back: alternating clock readings add no extra hours', () => {
  const t0 = BORN + 10 * A.DAY_MS;
  let u = { AU12_L: 5, runH: 30, since: A.isoOf(BORN), at: A.isoOf(t0) };
  let added = 0;
  for (let i = 0; i < 10; i++) {
    const now = i % 2 ? t0 : t0 + 10 * 60000;
    const r = L.useAdd(u, { AU12_L: 0.15 }, now);
    if (r.repairs.length === 0) added += 0.15;
    u = r.use;
    assert.equal(u.at, A.isoOf(t0 + 10 * 60000), 'the save time never moves back');
  }
  assert.ok(added <= 10 / 60 + 1e-9, `added ${added} AU-hours in 10 minutes`);
  // a reading that isn't a time adds nothing
  const bad = L.useAdd(u, { AU12_L: 0.01 }, NaN);
  assert.equal(bad.use.AU12_L, u.AU12_L);
  assert.equal(bad.repairs[0].why, 'no clock reading');
});

test('a genesis is never written without a Date (so never dated from a 2060 clock)', () => {
  const s = { born: { at: A.isoOf(BORN), from: 'first words' }, clock: { maxSeenMs: Date.UTC(2060, 0, 1), trustedMs: Date.UTC(2060, 0, 1) } };
  const r = L.readAge({ ledger: null, self: s }, { wallMs: Date.UTC(2060, 0, 1), net: null, curves, curvesSha });
  assert.equal(r.wrote, false);
  assert.equal(r.Pvis, 22);
  const t = BORN + 2 * A.DAY_MS;
  const r2 = readAt({ ledger: null, self: s }, t);
  assert.equal(r2.files.ledger.genesis.at, A.isoOf(t));
  assert.equal(r2.files.ledger.use.since, A.isoOf(t));
  assert.ok(r2.files.self.clock.maxSeenMs <= t + A.DAY_MS);
});

test('the Feb 29 flag on any other date is the same birthday (no correction used); amount() never NaN', () => {
  const now = BORN + A.HOUR_MS;
  const b = A.birthdaySet(null, { month: 3, day: 3, feb29: 'mar1' }, now, BORN).birthday;
  assert.equal(b.feb29, 'feb28');
  const again = A.birthdaySet(b, { month: 3, day: 3, feb29: 'mar1' }, now + 1000, BORN);
  assert.equal(again.same, true);
  assert.equal(again.birthday.corrected, 0);
  const leap = A.birthdaySet(null, { month: 2, day: 29, feb29: 'mar1' }, now, BORN).birthday;
  assert.equal(leap.feb29, 'mar1');
  for (const bad of [NaN, null, 'x', Infinity]) assert.equal(A.amount(curves, 'earLength', 30, bad), 0);
});

test('use grows no faster than real time; increments within it are taken; unknown keys dropped', () => {
  const files = lived(30);
  const savedAt = Date.parse(files.ledger.use.at);
  const t = savedAt + 3 * A.HOUR_MS;
  const ok = clone(files);
  ok.page = null;
  const copies = [L.copyFromLedger({ ...ok.ledger, use: { ...ok.ledger.use } }), L.copyFromSelf(ok.self),
    { from: 'papers', ledger: { ...clone(ok.ledger), use: { ...ok.ledger.use, AU12_L: 20 + 2.9, AU6_L: 3 + 3.5, BAD: 1, AU99_X: 2, at: A.isoOf(t) } } }];
  copies[2] = L.copyFromLedger(copies[2].ledger, 'papers');
  const m = L.mergeCopies(copies, { curves, curvesSha, netMs: t, nowMs: t, clockMaxMs: t, expectLedger: true });
  assert.equal(m.use.AU12_L, 22.9);
  assert.equal(m.use.AU6_L, 3, 'grew 3.5 AU-hours in 3 hours: dropped');
  assert.ok(m.repairs.some(x => x.what === 'use.AU6_L' && /faster/.test(x.why)));
  assert.ok(m.repairs.some(x => x.what === 'use.BAD'));
  assert.ok(m.repairs.some(x => x.what === 'use.AU99_X'));
});

test('an hourly use write: increments up to the real hours since the last save; more is dropped and logged', () => {
  const t0 = BORN + 10 * A.DAY_MS;
  const u0 = { AU12_L: 5, runH: 30, since: A.isoOf(BORN), at: A.isoOf(t0) };
  const a = L.useAdd(u0, { AU12_L: 0.8, AU14_L: 0.3, runH: 1 }, t0 + A.HOUR_MS);
  assert.deepEqual(a.repairs, []);
  assert.equal(a.use.AU12_L, 5.8);
  assert.equal(a.use.AU14_L, 0.3);
  assert.equal(a.use.runH, 31);
  assert.equal(a.use.at, A.isoOf(t0 + A.HOUR_MS));
  const b = L.useAdd(u0, { AU12_L: 1.5, AU6_L: -1, AU4_X: 1, runH: 10000 }, t0 + A.HOUR_MS);
  assert.equal(b.use.AU12_L, 5);
  assert.equal(b.use.runH, 30);
  assert.deepEqual(b.repairs.map(r => [r.what, r.why]), [['use.AU12_L', 'grew faster than real time'],
    ['use.AU6_L', 'not a non-negative number'], ['use.AU4_X', 'unknown key'], ['use.runH', 'grew faster than real time']]);
});

test('a dropped value is never clamped into use; nothing that passed is lowered to make copies agree', () => {
  const files = lived(30);
  const t = BORN + 31 * A.DAY_MS;
  const f = clone(files);
  f.ledger.hw.P = realP(t) + 1;                   // too high: dropped, not taken at the cap
  const r = readAt(f, t);
  assert.ok(Math.abs(r.Pvis - realP(t)) < 1e-9);
  const f2 = clone(files);
  f2.self.agingHw.P = realP(t) - 0.001;            // a little lower than the ledger: fine, no repair, no lowering
  const r2 = readAt(f2, t);
  assert.deepEqual(repairs(r2), []);
  assert.ok(r2.Pvis >= files.ledger.hw.P);
});

test('cross-check: one broken chain entry never lets self.json move day 0 earlier or raise A0 (the genesis still verifies)', () => {
  const t = BORN + 61 * A.DAY_MS;
  const honest = readAt(lived(60), t).files;
  const bd = { month: 12, day: 11 };            // a birthday two days after day 0 would give A0 near 23
  for (const bornEarly of [false, true]) for (const withDate of [true, false]) {
    const g = clone(honest);
    g.ledger.chain[1].clockMs += 1;              // one entry no longer hashes
    g.self.agingHw.A0 = A.ageAtDay0(BORN, bd);
    g.self.agingHw.birthday = bd;
    if (bornEarly) g.self.born.at = A.AGING_EPOCH;
    const r = withDate ? readAt(g, t + 5000) : offline(g, t + 5000);
    const label = `bornEarly ${bornEarly}, Date ${withDate}`;
    if (r.Pvis != null) assert.ok(r.Pvis <= realP(t + 5000) + SLACK_P, label);
    if (r.floor != null) assert.ok(r.floor <= realP(t + 5000) + SLACK_P, label);
    if (r.wrote) {
      assert.equal(r.files.ledger.genesis.bornAt, A.isoOf(BORN), label);
      assert.equal(r.files.ledger.genesis.A0, 22, label);
      assert.equal(r.files.self.agingHw.A0, 22, label);
    }
    const whats = repairs(r).map(d => `${d.from} ${d.what}`);
    assert.ok(whats.includes('self A0'), label);
    if (bornEarly) assert.ok(whats.includes('self bornAt'), label);
  }
});
