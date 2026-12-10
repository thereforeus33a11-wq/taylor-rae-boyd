// His aging record (AGING_SPEC section 3.3, review fix 1, lead decisions 3 and 5): a hash-chained ledger that can't be
// rolled back by a restore, bounds that every stored copy must pass before it counts, and the merge of the copies.
// Pure and synchronous (its own SHA-256, so the page can verify without a promise). The server's copy is
// alive/aging.py; tests/unit/aging/test_aging.py checks the two give the same results.
//
//   ledgerNew(o)                 genesis: day 0, A0 (his exact age on day 0, derived, never taken from a file), the
//                                birthday it was made from (the owner's, May 28), the curves' sha; the owner's answers
//   append(ledger, e)            one chain entry, hash-linked to the one before
//   tick(ledger, o)              a daily entry (at most one a day)
//   fold(ledger, cap)            older ticks folded into a checkpoint entry that keeps the hash link
//   verifyLedger(ledger)         genesis hash, every link, P never down along the chain
//   copyFromLedger / copyFromSelf / copyFromPapers / copyFromPage   the four kinds of stored copy
//   useAdd(use, add, now)         one hourly write of his face's use, no faster than real time, never dated back
//   setBirthday(ledger, req, now) the owner's month/day on the record (calendar only after genesis)
//   setChestBellyHair(ledger, req, now) the owner's chest and belly hair answer (latest answeredAt wins; history kept)
//   mergeCopies(copies, ctx)     bounds first (a failing value is dropped and logged aging_repair), then the merge rule.
//                                With a Date no copy is believed more than a day above the highest trusted time (the
//                                Date, or a later time both of the phone's own files show); a value above network time
//                                but inside that day is held, not cut. With none, nothing above the phone's own
//                                verified aging.json (+ a day) is believed: it waits.
//   readAge(files, ctx)          what the server does on a request: the Date (held if it runs far ahead), clock, merge,
//                                genesis, tick -> files to write + Pvis. A genesis is only ever written with a Date;
//                                while a value waits nothing is written.

import {
  A0_DAY0, A0_LIMIT, AGING_EPOCH_MS, CLOCK_SLACK_MS, DAY_MS, HOUR_MS, LIFE_MAX, MAX_MS, OWNER_BIRTHDAY, PMAX_SLACK_MS,
  YEAR_MS, ageAtDay0, amount, birthdaySet, birthdayValid, clockClean, clockStep, dateGate, genesisBirthday, isoOf, lineMax,
  netOf, physicalAge, rowOf, toMs,
} from './agemath.js';

export const CHAIN_CAP = 2000;
export const CHAIN_KEEP = 1000;         // a fold brings the chain back down to about this many entries
export const KINDS = ['tick', 'birthday', 'milestone', 'clock_back', 'clock_ahead', 'restore', 'repair', 'checkpoint'];
const AU_KEY = /^AU\d+(?:_[LR])?$/;
const fin = (x) => typeof x === 'number' && Number.isFinite(x);
// a plain object (not an array): the same test as Python's isinstance(x, dict), so both copies read a malformed file alike
const isObj = (x) => x !== null && typeof x === 'object' && !Array.isArray(x);
const clone = (x) => (x == null ? x : JSON.parse(JSON.stringify(x)));

// --- SHA-256 (FIPS 180-4), over the UTF-8 bytes of a string -------------------------------------------------------

const K = new Uint32Array([
  0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5, 0xd807aa98, 0x12835b01,
  0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174, 0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc,
  0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da, 0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147,
  0x06ca6351, 0x14292967, 0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85,
  0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070, 0x19a4c116, 0x1e376c08,
  0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3, 0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208,
  0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2]);
const rotr = (x, n) => (x >>> n) | (x << (32 - n));

export function sha256Hex(str) {
  const bytes = new TextEncoder().encode(str);
  const len = bytes.length;
  const n = ((len + 9 + 63) >> 6) << 6;
  const m = new Uint8Array(n);
  m.set(bytes);
  m[len] = 0x80;
  const dv = new DataView(m.buffer);
  dv.setUint32(n - 8, Math.floor(len / 0x20000000));
  dv.setUint32(n - 4, (len << 3) >>> 0);
  const H = [0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a, 0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19];
  const w = new Uint32Array(64);
  for (let off = 0; off < n; off += 64) {
    for (let i = 0; i < 16; i++) w[i] = dv.getUint32(off + i * 4);
    for (let i = 16; i < 64; i++) {
      const x = w[i - 15];
      const y = w[i - 2];
      const s0 = rotr(x, 7) ^ rotr(x, 18) ^ (x >>> 3);
      const s1 = rotr(y, 17) ^ rotr(y, 19) ^ (y >>> 10);
      w[i] = (w[i - 16] + s0 + w[i - 7] + s1) >>> 0;
    }
    let [a, b, c, d, e, f, g, h] = H;
    for (let i = 0; i < 64; i++) {
      const S1 = rotr(e, 6) ^ rotr(e, 11) ^ rotr(e, 25);
      const ch = (e & f) ^ (~e & g);
      const t1 = (h + S1 + ch + K[i] + w[i]) >>> 0;
      const S0 = rotr(a, 2) ^ rotr(a, 13) ^ rotr(a, 22);
      const maj = (a & b) ^ (a & c) ^ (b & c);
      const t2 = (S0 + maj) >>> 0;
      h = g; g = f; f = e; e = (d + t1) >>> 0; d = c; c = b; b = a; a = (t1 + t2) >>> 0;
    }
    H[0] = (H[0] + a) >>> 0; H[1] = (H[1] + b) >>> 0; H[2] = (H[2] + c) >>> 0; H[3] = (H[3] + d) >>> 0;
    H[4] = (H[4] + e) >>> 0; H[5] = (H[5] + f) >>> 0; H[6] = (H[6] + g) >>> 0; H[7] = (H[7] + h) >>> 0;
  }
  return H.map(x => x.toString(16).padStart(8, '0')).join('');
}

// --- the canonical text that is hashed (the same bytes in Python) --------------------------------------------------
// keys sorted, no spaces. Numbers: whole numbers up to 2^53 as plain digits; any other number by the shortest digits
// that read back as the same number (no rounding, so no tie rule to disagree on), written out plainly when the
// exponent is from -7 to 20, else as d.ddde+N / d.ddde-N. -0 is 0. Python's canon_num writes exactly the same text.

export function canonNum(x) {
  if (typeof x !== 'number' || !Number.isFinite(x)) throw new Error('not a finite number in a ledger entry');
  if (x === 0) return '0';
  if (Number.isSafeInteger(x)) return String(x);
  const [mant, ex] = Math.abs(x).toExponential().split('e');
  const digits = mant.replace('.', '').replace(/0+$/, '') || '0';
  return (x < 0 ? '-' : '') + plainOrExp(digits, Number(ex));
}
// digits d1 d2 ... dn and the exponent E of d1.d2...dn x 10^E -> the text (shared rule with Python)
function plainOrExp(digits, E) {
  if (E >= -7 && E < 21) {
    if (E >= digits.length - 1) return digits + '0'.repeat(E - digits.length + 1);
    if (E >= 0) return `${digits.slice(0, E + 1)}.${digits.slice(E + 1)}`;
    return `0.${'0'.repeat(-E - 1)}${digits}`;
  }
  return `${digits[0]}${digits.length > 1 ? `.${digits.slice(1)}` : ''}e${E < 0 ? '-' : '+'}${Math.abs(E)}`;
}
export function canon(v) {
  if (v === null || v === undefined) return 'null';
  if (typeof v === 'boolean') return v ? 'true' : 'false';
  if (typeof v === 'number') return canonNum(v);
  if (typeof v === 'string') return JSON.stringify(v);
  if (Array.isArray(v)) return `[${v.map(canon).join(',')}]`;
  const keys = Object.keys(v).filter(k => v[k] !== undefined).sort();
  return `{${keys.map(k => `${JSON.stringify(k)}:${canon(v[k])}`).join(',')}}`;
}
const withoutHash = (o) => {
  const c = { ...o };
  delete c.hash;
  return c;
};
export const genesisHash = (g) => sha256Hex(canon(withoutHash(g)));
export const entryHash = (e) => sha256Hex((e.prev || '') + canon(withoutHash(e)));

// --- the ledger --------------------------------------------------------------------------------------------------

// A0 is derived, never read from a file (lead ruling FZ): his exact age on day 0 by the owner's birthday (28 May 2004,
// Texas). Only a record from an older build, whose genesis carries no birthday, was made at 22 exactly, and keeps it
// (AG-1: its genesis and A0 stay as they are). A stored A0 that disagrees is ignored and logged.
export const a0For = (bornMs, genesisBirthdayField) => ageAtDay0(bornMs, birthdayValid(genesisBirthdayField) ? OWNER_BIRTHDAY : null);

// the owner's answers on the record (DECISIONS GB ruling 1): chest and belly hair, yes, answered 10 Dec 2026
export const OWNER_CHEST = Object.freeze({ share: 1, answeredAt: '2026-12-10T00:00:00.000-06:00', via: 'DECISIONS GB' });
export const ownerSeed = () => ({ chestBellyHair: { ...OWNER_CHEST, history: [{ ...OWNER_CHEST }] } });

// o: { at (iso), bornAt (iso), birthday? (the calendar one, if the owner set one before genesis), curvesSha, P?,
// clockMs?, rebuilt? }. Genesis carries the owner's birthday, first set at genesis (so its one correction runs 24
// hours from there), and A0 made from it.
export function ledgerNew(o) {
  const bornMs = toMs(o.bornAt);
  const gb = genesisBirthday(null, o.at);
  const A0 = a0For(bornMs, gb);
  const g = { at: o.at, bornAt: o.bornAt, A0, birthday: gb, curves: o.curvesSha || null };
  if (o.rebuilt) g.rebuilt = true;
  g.hash = genesisHash(g);
  const P = fin(o.P) ? o.P : A0;
  const clockMs = fin(o.clockMs) ? o.clockMs : bornMs;
  return {
    version: 1, genesis: g, birthday: birthdayValid(o.birthday) ? clone(o.birthday) : clone(gb),
    hw: { P, clockMs, at: isoOf(clockMs) }, use: { since: o.at }, life: { since: o.at }, aged: {}, lines: {},
    milestones: [], told: { birthdayN: [], notice: {} }, owner: ownerSeed(), chain: [],
  };
}

const lastHashOf = (ledger) => {
  const c = ledger.chain;
  if (!c.length) return ledger.genesis.hash;
  const e = c[c.length - 1];
  return e.kind === 'checkpoint' ? e.last : e.hash;
};

// e: { at, kind, P, clockMs, ...more } -> a new ledger with the entry linked on
export function append(ledger, e) {
  const L = clone(ledger);
  const entry = { ...clone(e), prev: lastHashOf(L) };
  delete entry.hash;
  entry.hash = entryHash(entry);
  L.chain.push(entry);
  return L.chain.length > CHAIN_CAP ? fold(L) : L;
}

// the daily entry: only when the last entry (or genesis) is a day old or more, by his clock
export function tick(ledger, { atMs, P }) {
  const c = ledger.chain;
  const lastMs = c.length ? toMs(c[c.length - 1].at) : toMs(ledger.genesis.at);
  if (lastMs != null && atMs - lastMs < DAY_MS) return ledger;
  return append(ledger, { at: isoOf(atMs), kind: 'tick', P, clockMs: atMs });
}

// fold older ticks into checkpoints until the chain is back near CHAIN_KEEP; only when every tick run is folded and it
// is still over the cap are the oldest events folded too (their kinds counted). A checkpoint carries the first folded
// entry's prev and the last folded entry's hash ("last"), so the next entry still links.
export function fold(ledger, cap = CHAIN_CAP, keep = CHAIN_KEEP) {
  const L = clone(ledger);
  if (L.chain.length <= cap) return L;
  const foldable = (e) => e.kind === 'tick' || e.kind === 'checkpoint';
  const mk = (run) => {
    const first = run[0];
    const last = run[run.length - 1];
    const kinds = {};
    let folded = 0;
    for (const e of run) {
      if (e.kind === 'checkpoint') {
        folded += e.folded;
        for (const [k, n] of Object.entries(e.kinds || {})) kinds[k] = (kinds[k] || 0) + n;
      } else {
        folded += 1;
        kinds[e.kind] = (kinds[e.kind] || 0) + 1;
      }
    }
    const cp = { at: last.at, kind: 'checkpoint', P: last.P, clockMs: last.clockMs, prev: first.prev,
      last: last.kind === 'checkpoint' ? last.last : last.hash, folded, fromAt: first.fromAt || first.at, kinds };
    cp.hash = entryHash(cp);
    return cp;
  };
  let chain = L.chain;
  const limit = chain.length - 100;            // the newest 100 entries always stay as they are
  // pass 1: runs of ticks (and earlier checkpoints), oldest first, each folded into one entry
  let excess = chain.length - keep;
  const out = [];
  let i = 0;
  while (i < chain.length) {
    if (excess > 0 && i < limit && foldable(chain[i])) {
      let j = i;
      while (j < limit && foldable(chain[j]) && j - i < excess + 1) j++;
      const run = chain.slice(i, j);
      if (run.length >= 2) {
        out.push(mk(run));
        excess -= run.length - 1;
      } else out.push(run[0]);
      i = j;
    } else {
      out.push(chain[i]);
      i++;
    }
  }
  chain = out;
  // pass 2: still over the cap (a long run of events): fold the oldest prefix, whatever its kinds
  if (chain.length > cap) {
    const k = chain.length - keep + 1;
    chain = [mk(chain.slice(0, k)), ...chain.slice(k)];
  }
  L.chain = chain;
  return L;
}

// -> { ok, genesisOk, good (how many entries verify, from the start), why, P (the last verified P) }
export function verifyLedger(ledger) {
  const bad = (why, good = 0, genesisOk = false, P = null) => ({ ok: false, genesisOk, good, why, P });
  if (!isObj(ledger) || ledger.version !== 1) return bad('not a ledger');
  const g = ledger.genesis;
  if (!isObj(g) || typeof g.hash !== 'string') return bad('no genesis');
  let h;
  try { h = genesisHash(g); } catch (e) { return bad('genesis unreadable'); }
  if (h !== g.hash) return bad('genesis hash');
  if (!Array.isArray(ledger.chain)) return bad('no chain', 0, true);
  let prev = g.hash;
  let lastP = fin(g.A0) ? g.A0 : -Infinity;
  for (let i = 0; i < ledger.chain.length; i++) {
    const e = ledger.chain[i];
    if (!isObj(e) || !KINDS.includes(e.kind)) return bad(`entry ${i} kind`, i, true, lastP);
    if (e.prev !== prev) return bad(`entry ${i} link`, i, true, lastP);
    let eh;
    try { eh = entryHash(e); } catch (err) { return bad(`entry ${i} unreadable`, i, true, lastP); }
    if (eh !== e.hash) return bad(`entry ${i} hash`, i, true, lastP);
    if (!fin(e.P) || e.P < lastP) return bad(`entry ${i} P went down`, i, true, lastP);
    lastP = e.P;
    prev = e.kind === 'checkpoint' ? e.last : e.hash;
  }
  return { ok: true, genesisOk: true, good: ledger.chain.length, why: null, P: lastP };
}

// --- the copies ----------------------------------------------------------------------------------------------------
// each: { from, bornAt, A0, hwP, clock, use, life, aged, owner, lines, ledger, birthday }. hwP is the raw hw.P field
// only (it sits outside the hash chain); a ledger's chain is read in the merge, once it has been verified. A0 is only
// checked against his age on day 0, never taken.

export function copyFromLedger(ledger, from = 'ledger') {
  if (!isObj(ledger)) return null;
  const g = isObj(ledger.genesis) ? ledger.genesis : {};
  const hw = isObj(ledger.hw) ? ledger.hw : {};
  const obj = (k) => (isObj(ledger[k]) ? ledger[k] : null);
  return { from, ledger, bornAt: g.bornAt ?? null, A0: g.A0 ?? null, hwP: hw.P ?? null, clock: null, use: obj('use'),
    life: obj('life'), aged: obj('aged'), owner: obj('owner'), lines: obj('lines'), birthday: ledger.birthday ?? null };
}
export function copyFromSelf(s, from = 'self') {
  if (!isObj(s)) return null;
  const hw = isObj(s.agingHw) ? s.agingHw : {};
  return { from, ledger: null, bornAt: isObj(s.born) ? s.born.at ?? null : null, A0: hw.A0 ?? null, hwP: hw.P ?? null,
    clock: isObj(s.clock) ? s.clock : null, use: null, life: null, aged: null, owner: null, lines: null, birthday: null };
}
// the papers bundle: its aging ledger (papers_bundle adds it) and its self part, as two copies
export function copyFromPapers(bundle) {
  if (!isObj(bundle)) return [];
  const out = [];
  if (isObj(bundle.aging)) out.push(copyFromLedger(bundle.aging, 'papers'));
  if (isObj(bundle.self)) out.push(copyFromSelf(bundle.self, 'papersSelf'));
  return out.filter(Boolean);
}
export function copyFromPage(cache) {
  if (!isObj(cache)) return null;
  return { from: 'page', ledger: null, bornAt: null, A0: null, hwP: cache.P ?? null, clock: null, use: null, life: null,
    aged: null, owner: null, lines: null, birthday: null };
}

// the latest time a verified ledger shows: its genesis and every entry up to the first that fails (null if its genesis
// does not verify)
export function lastVerifiedMs(ledger, check) {
  if (!isObj(ledger) || !check || !check.genesisOk) return null;
  let t = toMs(ledger.genesis.at);
  const chain = Array.isArray(ledger.chain) ? ledger.chain : [];
  for (const e of chain.slice(0, check.good)) {
    const a = isObj(e) ? toMs(e.at) : null;
    if (a != null && (t == null || a > t)) t = a;
  }
  return t;
}
// The highest trusted time this run (lead ruling FZ), with a Date only: the Date, or, when both of the phone's own files
// show a later time, the earlier of the two (aging.json's verified record and self.json's clock). A Date that stepped
// back never lowers him: what the phone already saw stays the bar. One file alone can't raise it, and neither file can
// take it below the Date. copies need .check on their ledgers (readAge and mergeCopies set it).
export function trustHighOf(copies, netMs) {
  if (!fin(netMs)) return null;
  const main = copies.find(c => c && c.from === 'ledger') || null;
  const sc = copies.find(c => c && c.from === 'self' && c.clock) || null;
  const last = main ? lastVerifiedMs(main.ledger, main.check || verifyLedger(main.ledger)) : null;
  const selfMax = sc ? clockClean(sc.clock).maxSeenMs : 0;
  return last != null && selfMax > 0 ? Math.max(netMs, Math.min(last, selfMax)) : netMs;
}

// --- bounds, then the merge ---------------------------------------------------------------------------------------

const ORDER = ['ledger', 'self', 'papers', 'papersSelf', 'page'];
const PAPERS = new Set(['papers', 'papersSelf']);
const near = (a, b) => Math.abs(a - b) <= 1e-9;
const USE_UNIT = (k) => (AU_KEY.test(k) || k === 'runH' ? HOUR_MS : 0);
// life (AG-6): hours under stress, asleep and moving, and days of health readings
const LIFE_UNITS = { stressH: HOUR_MS, sleepH: HOUR_MS, moveH: HOUR_MS, healthDays: DAY_MS };
const LIFE_UNIT = (k) => (Object.prototype.hasOwnProperty.call(LIFE_UNITS, k) ? LIFE_UNITS[k] : 0);
// a row that may carry an aged amount: one with life feeds in the curves
export const agedRow = (curves, k) => !!(isObj(curves.lifeFeeds) && Object.prototype.hasOwnProperty.call(curves.lifeFeeds, k)
  && isObj(curves.lifeFeeds[k]) && rowOf(curves, k));
const byAnswered = (list) => list.map((e, i) => [toMs(e.answeredAt), i, e]).sort((a, b) => a[0] - b[0] || a[1] - b[1]).map(x => x[2]);

// copies: as above (null entries ignored). ctx: { netMs (Date + since this run, or null), curves, curvesSha, nowMs?,
// epochMs?, clockMaxMs? (the run's maxSeenMs after its step), birthday? (the owner's calendar one, before genesis),
// expectLedger? (a ledger existed: its absence is a repair), restore? ({ confirmOlderBorn }), selfBornBad? ({ value }) }
// -> { bornAt, A0, P, Pmax, Pkeep, high, hwP, pending, held, waiting, clock, use, life, aged, owner, lines, birthday,
//      told, milestones, ledger, waits, repairs, diary, ask }
//
// A0 is never taken from a copy: it is his age on day 0 by the owner's birthday (a0For). A stored A0 that disagrees is
// dropped and logged, and a ledger whose genesis carries one is rebuilt (day 0 and the chain's values still count).
//
// The ceiling every stored value is held to:
//   With a Date:  high is the highest trusted time (trustHighOf: the Date, or a later time both of the phone's own files
//                 show). Pmax from network time. A value up to Pmax is taken. A value above it but no more than a day
//                 past high is kept as it is ("held": shown, P waits for it): a Date that stepped back, or self.json a
//                 little ahead, is never a reason to make him younger. Anything higher is dropped and logged.
//   Without one:  P isn't computed, and tEv is the earlier of aging.json's chain (+ 1 day) and self.json's clock: what
//                 both of the phone's own files vouch for. A value up to it is taken. A value above it is neither
//                 believed nor dropped: it waits for the first Date ("waiting"), which then takes it or drops it.
//                 While anything waits nothing is written, and Pvis is not given (readAge): he holds what he shows.
//                 With no verified aging.json of this day 0 (or no self.json clock), nothing above A0 is taken.
export function mergeCopies(copiesIn, ctx) {
  const curves = ctx.curves;
  const netMs = fin(ctx.netMs) ? ctx.netMs : null;
  const epoch = fin(ctx.epochMs) ? ctx.epochMs : AGING_EPOCH_MS;
  // only a Date gives a time to stamp new things with (a new genesis, use.at): without one nothing new is dated
  const nowMs = netMs == null ? null : fin(ctx.nowMs) ? ctx.nowMs : netMs;
  const repairs = [];
  const held = [];
  const drop = (from, what, value, why) => repairs.push({ from, what, value: value === undefined ? null : value, why });
  let copies = ORDER.flatMap(f => copiesIn.filter(c => c && c.from === f));
  for (const c of copies) c.check = c.ledger ? (isObj(c.check) ? c.check : verifyLedger(c.ledger)) : null;
  const high = trustHighOf(copies, netMs);
  // day 0 was stamped from his clock, which may run up to a day past the highest trusted time: that much is allowed.
  // Without a Date this run there is no upper check (a later day 0 only ever makes him younger, and P isn't computed then)
  const upper = high != null ? high + CLOCK_SLACK_MS : Infinity;

  const main = copies.find(c => c.from === 'ledger') || null;
  if (!main && ctx.expectLedger) drop('ledger', 'ledger', null, 'missing');
  if (main && !main.check.ok) drop('ledger', 'chain', main.check.good, main.check.why);
  // self.json's day 0 missing or unreadable (a half-written file): readAge only goes on when aging.json's genesis
  // verifies, and day 0 is then taken from it
  if (ctx.selfBornBad) drop('self', 'born.at', ctx.selfBornBad.value, 'missing or unreadable');
  for (const c of copies) if (c.from === 'papers' && !c.check.ok) drop('papers', 'chain', c.check.good, c.check.why);

  // day 0: each copy's value must lie in its bounds
  const bornMsOf = new Map();
  for (const c of copies) {
    if (c.bornAt != null) {
      const ms = toMs(c.bornAt);
      if (ms == null || ms < epoch || ms > upper) drop(c.from, 'bornAt', c.bornAt, 'outside AGING_EPOCH..network date');
      else bornMsOf.set(c, ms);
    }
  }
  const mainOk = !!(main && main.check.ok && bornMsOf.has(main));
  // aging.json's genesis verifies (whatever became of the chain after it): its day 0 is the record's own, and no other
  // copy may move it
  const mainG = !!(main && main.check.genesisOk && bornMsOf.has(main));
  const phone = copies.filter(c => !PAPERS.has(c.from));
  const fromPapers = copies.filter(c => PAPERS.has(c.from));
  const earliest = (list) => {
    let best = null;
    for (const c of list) if (bornMsOf.has(c) && (best == null || bornMsOf.get(c) < best)) best = bornMsOf.get(c);
    return best;
  };
  let bornMs = mainG ? bornMsOf.get(main) : earliest(phone);
  let restoreOlder = false;
  let ask = null;
  if (ctx.restore) {
    const pb = earliest(fromPapers);
    if (pb != null && bornMs != null && pb < bornMs) {
      if (ctx.restore.confirmOlderBorn) { restoreOlder = true; bornMs = pb; } else {
        // older papers onto a newer day 0: the owner is asked first, with the gap; until then the papers' aging is set aside
        ask = { papersBornAt: isoOf(pb), phoneBornAt: isoOf(bornMs), gapMs: bornMs - pb };
        copies = phone;
      }
    }
  }
  if (bornMs == null) bornMs = earliest(copies);
  if (bornMs == null) {
    return { bornAt: null, A0: null, P: null, Pmax: null, Pkeep: null, high, hwP: null, pending: true, held, waiting: [],
      clock: null, use: null, life: null, aged: null, owner: null, lines: null, birthday: null, told: null, milestones: [],
      ledger: null, waits: false, repairs, diary: diaryOf(repairs), ask, noBorn: true };
  }
  for (const c of copies) {
    if (bornMsOf.has(c) && bornMsOf.get(c) !== bornMs && !(restoreOlder && c.from !== 'papers' && c.from !== 'papersSelf')) {
      drop(c.from, 'bornAt', c.bornAt, 'disagrees with day 0');
    }
  }
  // a ledger is a record of this day 0 only if its genesis verifies and names it
  const ofThisBorn = (c) => !!(c && c.ledger && c.check.genesisOk && toMs(c.ledger.genesis.bornAt) === bornMs);
  const papersLedger = copies.find(c => c.from === 'papers') || null;

  // A0, derived (lead ruling FZ). A verified genesis whose stored A0 is not his age on day 0 by its own birthday (a
  // hash-correct edit, or a bug) is not carried on: its day 0 and chain still count, the record is rebuilt around them.
  const a0Bad = new Set();
  for (const c of copies) {
    if (c.A0 == null || !c.ledger || !c.check.genesisOk) continue;
    const gms = toMs(c.ledger.genesis.bornAt);
    if (!fin(c.A0) || (gms != null && !near(c.A0, a0For(gms, c.ledger.genesis.birthday)))) a0Bad.add(c);
  }
  const a0Src = (restoreOlder ? [papersLedger, main] : [main, papersLedger]).find(c => ofThisBorn(c) && !a0Bad.has(c)) || null;
  const A0 = a0Src ? a0For(bornMs, a0Src.ledger.genesis.birthday) : ageAtDay0(bornMs, OWNER_BIRTHDAY);
  for (const c of copies) {
    if (c.A0 == null) continue;
    if (!fin(c.A0) || c.A0 < A0_DAY0 || c.A0 >= A0_LIMIT) {
      drop(c.from, 'A0', c.A0, 'outside [22, 23)');
      if (c.ledger) a0Bad.add(c);
    } else if (c.ledger && !c.check.genesisOk) {
      if (!near(c.A0, A0)) drop(c.from, 'A0', c.A0, 'its genesis does not verify');
    } else if (a0Bad.has(c)) drop(c.from, 'A0', c.A0, 'not his age on day 0 by its birthday');
    else if (c.ledger) {
      if (ofThisBorn(c) && !near(c.A0, A0)) { drop(c.from, 'A0', c.A0, 'disagrees with his age on day 0'); a0Bad.add(c); }
    } else if (!near(c.A0, A0) && !(restoreOlder && !PAPERS.has(c.from))) drop(c.from, 'A0', c.A0, 'disagrees with his age on day 0');
  }
  // the phone's own record: aging.json, its genesis verified and naming this day 0 (its chain is read up to the
  // first entry that fails)
  const own = ofThisBorn(main) ? main : null;

  // clocks: any stored maxSeenMs more than a day past the highest trusted time is capped there (logged)
  const bound = high != null ? Math.floor(high) + CLOCK_SLACK_MS : null;
  let clock = null;
  for (const c of copies) {
    if (!c.clock) continue;
    const k = clockClean(c.clock);
    // (a few seconds over is the Date header's whole seconds, not an error: capped without a log line)
    if (bound != null && k.maxSeenMs > bound) {
      if (k.maxSeenMs > bound + PMAX_SLACK_MS) drop(c.from, 'clock.maxSeenMs', k.maxSeenMs, 'past the network bound');
      k.maxSeenMs = bound;
    }
    if (bound != null && k.trustedMs > bound) {
      if (k.trustedMs > bound + PMAX_SLACK_MS) drop(c.from, 'clock.trustedMs', k.trustedMs, 'past the network bound');
      k.trustedMs = bound;
    }
    clock = clock ? { maxSeenMs: Math.max(clock.maxSeenMs, k.maxSeenMs), trustedMs: Math.max(clock.trustedMs, k.trustedMs) } : k;
  }
  const chainOf = (c) => (Array.isArray(c.ledger.chain) ? c.ledger.chain : []);
  // without a Date: only as far as both of the phone's own files vouch. aging.json's chain (+ a day: hw may be up to a
  // day past the last entry, ticks are daily), and self.json's clock, which readAge always writes at or past the time
  // its hw stands for. A far-future clock can't lift this (it is a minimum), and to lift it by hand both files would
  // have to be rewritten, the chain with fresh hashes
  let tEv = null;
  if (netMs == null) {
    const ownLast = own ? lastVerifiedMs(own.ledger, own.check) : null;
    const ownT = ownLast != null ? ownLast + DAY_MS : null;
    const sc = copies.find(c => c.from === 'self' && c.clock);
    const selfT = sc ? clockClean(sc.clock).maxSeenMs : 0;
    if (ownT != null && selfT > 0) tEv = Math.min(ownT, selfT);
  }

  // P from real network time; Pmax the oldest he can be by it; Pkeep the most any stored value may be (above). Offline
  // with nothing to vouch, that is day 0 itself (nothing above A0 is taken; everything else waits)
  const tNet = netMs != null ? netMs + PMAX_SLACK_MS : null;
  const tKeep = high != null ? high + CLOCK_SLACK_MS + PMAX_SLACK_MS : tEv != null ? tEv + PMAX_SLACK_MS : bornMs;
  let P = null;
  let Pmax = null;
  if (netMs != null) {
    const cm = fin(ctx.clockMaxMs) && ctx.clockMaxMs > 0 ? ctx.clockMaxMs : netMs;
    P = physicalAge(Math.min(cm, netMs), bornMs, A0);
    Pmax = Math.max(A0, physicalAge(tNet, bornMs, A0));
  }
  const Pkeep = Math.max(A0, physicalAge(tKeep, bornMs, A0));

  // each verified chain of this day 0 is good up to its first entry past that ceiling (by P, or by its time). Without
  // a Date the rest waits (it may be honest; only a Date can tell)
  const waiting = [];
  const wait = (from, what, value) => waiting.push({ from, what, value: value === undefined ? null : value });
  const keepGood = new Map();
  for (const c of copies) {
    if (!ofThisBorn(c)) continue;
    const cut = chainOf(c).slice(0, c.check.good).findIndex((e) => {
      const a = toMs(e.at);
      return e.P > Pkeep || a == null || a > tKeep;
    });
    keepGood.set(c, cut >= 0 ? cut : c.check.good);
    if (cut >= 0) {
      if (netMs == null) wait(c.from, 'chain', cut);
      else drop(c.from, 'chain', cut, 'entry past real time');
    }
  }

  // without a Date a value the phone's own files can't vouch for is not judged: it waits for the Date
  const offline = netMs == null;
  const hwVals = [];
  const take = (c, what, v, log) => {
    if (netMs != null && v <= Pmax) hwVals.push(v);
    else if (v <= Pkeep) {
      hwVals.push(v);
      if (netMs != null) held.push({ from: c.from, what, value: v });
    } else if (offline) wait(c.from, what, v);
    else if (log) drop(c.from, what, v, 'above Pmax');
  };
  for (const c of copies) if (c.hwP != null && !fin(c.hwP)) drop(c.from, 'hw.P', c.hwP, 'not a number');
  for (const c of copies) if (fin(c.hwP)) take(c, 'hw.P', c.hwP, true);
  for (const c of copies) {
    const g = keepGood.get(c);
    if (g) take(c, 'chain.P', chainOf(c)[g - 1].P, false);
  }
  let hwP = Math.max(A0, ...hwVals, P ?? -Infinity);

  // use and life: per key, finite and >= 0; no more than the time from day 0 to the copy's own save (never later than
  // the ceiling); and ahead of the verified record by no more than the real time between the two saves, whichever came
  // first (so a copy dated just before the record can't carry more than it either; one from long before may, as when the
  // record was rebuilt after a loss). use also: no AU more than the copy's own running hours (an AU is at most 1 while
  // he runs). Unknown keys are dropped.
  const counters = (field, unitOf, tooMany, extra) => {
    const base = mainOk && !restoreOlder && isObj(main[field]) ? main[field] : null;
    let baseAt = base ? toMs(base.at) ?? toMs(isObj(main.ledger.hw) ? main.ledger.hw.at : null) : null;
    if (baseAt != null && baseAt > tKeep) baseAt = tKeep;
    const out = {};
    let since = null;
    for (const c of copies) {
      const u = c[field];
      if (!isObj(u)) continue;
      let cAt = toMs(u.at);
      if (cAt == null || cAt > tKeep) cAt = tKeep;
      for (const [k, v] of Object.entries(u)) {
        if (k === 'since') { const s = toMs(v); if (s != null && (since == null || s < since)) since = s; continue; }
        if (k === 'at') continue;
        const unit = unitOf(k);
        if (!unit) { drop(c.from, `${field}.${k}`, v, 'unknown key'); continue; }
        if (!fin(v) || v < 0) { drop(c.from, `${field}.${k}`, v, 'not a non-negative number'); continue; }
        if (v > (cAt + PMAX_SLACK_MS - bornMs) / unit) {
          if (offline) wait(c.from, `${field}.${k}`, v); else drop(c.from, `${field}.${k}`, v, tooMany);
          continue;
        }
        if (extra && extra(c, u, k, v)) continue;
        const b = base && fin(base[k]) ? base[k] : 0;
        if (base && c !== main && baseAt != null && v > b && v - b > (Math.abs(cAt - baseAt) + PMAX_SLACK_MS) / unit) {
          if (offline) wait(c.from, `${field}.${k}`, v); else drop(c.from, `${field}.${k}`, v, 'grew faster than real time');
          continue;
        }
        out[k] = Math.max(out[k] ?? 0, v);
      }
    }
    out.since = since != null ? isoOf(since) : isoOf(bornMs);
    if (nowMs != null) out.at = isoOf(nowMs);
    else if (baseAt != null) out.at = isoOf(baseAt);
    return out;
  };
  const use = counters('use', USE_UNIT, 'more hours than since day 0', (c, u, k, v) => {
    if (k !== 'runH' && v > (fin(u.runH) && u.runH > 0 ? u.runH : 0) + PMAX_SLACK_MS / HOUR_MS) {
      drop(c.from, `use.${k}`, v, 'more than his running hours');
      return true;
    }
    return false;
  });
  const life = counters('life', LIFE_UNIT, 'more than the time since day 0', null);

  // aged (AG-6): each life-factor row's amount, from 0 to 1.15 x its curve at Pkeep (no lower bound: an honest older
  // copy just loses the max-merge)
  const aged = {};
  for (const c of copies) {
    if (!isObj(c.aged)) continue;
    for (const [k, v] of Object.entries(c.aged)) {
      if (!agedRow(curves, k)) { drop(c.from, `aged.${k}`, v, 'unknown row'); continue; }
      if (!fin(v) || v < 0) { drop(c.from, `aged.${k}`, v, 'not a non-negative number'); continue; }
      if (v > LIFE_MAX * amount(curves, k, Pkeep, A0) + 1e-12) {
        if (offline) wait(c.from, `aged.${k}`, v);
        else drop(c.from, `aged.${k}`, v, 'above 1.15 x its curve at Pmax');
        continue;
      }
      aged[k] = Math.max(aged[k] ?? 0, v);
    }
  }

  // lines: known line rows only, each at most its curve at Pkeep times 1.6
  const lines = {};
  for (const c of copies) {
    if (!isObj(c.lines)) continue;
    for (const [k, v] of Object.entries(c.lines)) {
      const row = rowOf(curves, k);
      if (!row || !row.line) { drop(c.from, `lines.${k}`, v, 'unknown line'); continue; }
      if (!fin(v) || v < 0) { drop(c.from, `lines.${k}`, v, 'not a non-negative number'); continue; }
      if (v > lineMax(curves, k, Pkeep, A0) + 1e-12) {
        if (offline) wait(c.from, `lines.${k}`, v);
        else drop(c.from, `lines.${k}`, v, 'above its curve at Pmax x 1.6');
        continue;
      }
      lines[k] = Math.max(lines[k] ?? 0, v);
    }
  }

  // the owner's answers (DECISIONS GB): every readable answer any ledger copy carries (without a Date, only the phone's
  // own record's), with a Date never one answered after the ceiling, and the seed; the history is kept in answer order
  // and the latest answeredAt is the current answer
  const answers = [{ ...OWNER_CHEST }];
  const answer = (from, e) => {
    const a = isObj(e) ? toMs(e.answeredAt) : null;
    if (!isObj(e) || !fin(e.share) || e.share < 0 || e.share > 1 || a == null) {
      drop(from, 'owner.chestBellyHair', null, 'unreadable answer');
      return;
    }
    if (!offline && a > tKeep) { drop(from, 'owner.chestBellyHair', e.answeredAt, 'answered after real time'); return; }
    const x = { share: e.share, answeredAt: e.answeredAt, via: typeof e.via === 'string' ? e.via : null };
    if (!answers.some(y => toMs(y.answeredAt) === a && y.share === x.share && y.via === x.via)) answers.push(x);
  };
  for (const c of copies) {
    if (!c.ledger || !isObj(c.owner) || (offline && c !== own)) continue;
    for (const k of Object.keys(c.owner)) if (k !== 'chestBellyHair') drop(c.from, `owner.${k}`, null, 'unknown key');
    const ch = c.owner.chestBellyHair;
    if (ch === undefined) continue;
    if (!isObj(ch)) { drop(c.from, 'owner.chestBellyHair', null, 'unreadable answer'); continue; }
    if (Array.isArray(ch.history)) for (const e of ch.history) answer(c.from, e);
    else if (ch.history !== undefined) drop(c.from, 'owner.chestBellyHair.history', null, 'not a list');
    answer(c.from, { share: ch.share, answeredAt: ch.answeredAt, via: ch.via });
  }
  const history = byAnswered(answers);
  const cur = history[history.length - 1];
  const owner = { chestBellyHair: { share: cur.share, answeredAt: cur.answeredAt, via: cur.via, history } };

  // the birthday, told, milestones: the verified ledger's, else what the other ledgers carry
  const ledgers = copies.filter(c => c.ledger);
  const src = restoreOlder ? papersLedger : mainOk ? main : null;
  let birthday = src && birthdayValid(src.ledger.birthday) ? src.ledger.birthday : null;
  if (!birthday) for (const c of ledgers) if (birthdayValid(c.ledger.birthday)) { birthday = c.ledger.birthday; break; }
  if (!birthday && birthdayValid(ctx.birthday)) birthday = ctx.birthday;
  birthday = clone(birthday);
  const told = { birthdayN: [], notice: {} };
  const ms = new Map();
  for (const c of ledgers) {
    const t = isObj(c.ledger.told) ? c.ledger.told : {};
    for (const n of Array.isArray(t.birthdayN) ? t.birthdayN : []) if (Number.isInteger(n) && !told.birthdayN.includes(n)) told.birthdayN.push(n);
    for (const [k, v] of Object.entries(isObj(t.notice) ? t.notice : {})) {
      const a = toMs(v);
      if (a != null && (told.notice[k] == null || a < toMs(told.notice[k]))) told.notice[k] = isoOf(a);
    }
    for (const m of Array.isArray(c.ledger.milestones) ? c.ledger.milestones : []) {
      if (m && fin(m.P) && m.P <= Pkeep && !ms.has(m.P)) ms.set(m.P, clone(m));
    }
  }
  told.birthdayN.sort((a, b) => a - b);
  const milestones = [...ms.values()].sort((a, b) => a.P - b.P);

  // the ledger to write: the verified one with the merged values; after a repair or a restore, rebuilt from them with
  // a repair (or restore) entry. Nothing that passed the bounds is lowered. Without a Date only the phone's own
  // verified record is carried on, and only while nothing waits: a new genesis would be dated from an unchecked clock,
  // and a waiting value written over would be lost. Either way it waits for the first Date ("waits").
  let ledger = null;
  let waits = false;
  if (offline && waiting.length) waits = true;
  else if (copies.some(c => c.ledger) || ctx.expectLedger) {
    const a0Ok = (c) => ofThisBorn(c) && !a0Bad.has(c) && fin(c.A0) && near(c.A0, A0);
    let keepFrom = null;
    if (restoreOlder) {
      if (a0Ok(papersLedger)) keepFrom = papersLedger;
    } else if (a0Ok(main)) keepFrom = main;
    else if (a0Ok(papersLedger)) keepFrom = papersLedger;
    if (offline && keepFrom !== own) keepFrom = null;
    if (keepFrom) {
      ledger = clone(keepFrom.ledger);
      const good = keepGood.get(keepFrom);
      ledger.chain = chainOf(keepFrom).slice(0, good).map(clone);
    } else if (!offline) {
      ledger = ledgerNew({ at: isoOf(nowMs), bornAt: isoOf(bornMs), birthday, curvesSha: ctx.curvesSha, rebuilt: true });
    } else waits = true;
    if (ledger) {
      // the time new entries carry: this run's network time, else the latest time already on the verified record
      let tMs;
      if (!offline) tMs = Math.min(fin(ctx.clockMaxMs) && ctx.clockMaxMs > 0 ? ctx.clockMaxMs : netMs, netMs);
      else {
        tMs = toMs(ledger.genesis.at) ?? bornMs;
        for (const e of ledger.chain) { const a = toMs(e.at); if (a != null && a > tMs) tMs = a; }
      }
      // a record whose calendar birthday is lost falls back to its genesis' (the owner's, first set at genesis); one from
      // an older build, with none anywhere, gets the owner's as its first setting, with a birthday entry (AG-1)
      let seeded = false;
      if (!birthday && birthdayValid(ledger.genesis.birthday)) birthday = clone(ledger.genesis.birthday);
      if (!birthday) { birthday = genesisBirthday(null, isoOf(tMs)); seeded = true; }
      ledger.birthday = birthday;
      ledger.hw = { P: hwP, clockMs: tMs, at: isoOf(tMs) };
      ledger.use = use;
      ledger.life = life;
      ledger.aged = aged;
      ledger.lines = lines;
      ledger.told = told;
      ledger.milestones = milestones;
      ledger.owner = owner;
      // the chain's P must not go down: an entry carries at least the last one's
      const lastP = ledger.chain.length ? ledger.chain[ledger.chain.length - 1].P : -Infinity;
      const eP = Math.max(hwP, lastP);
      if (restoreOlder) ledger = append(ledger, { at: isoOf(tMs), kind: 'restore', P: eP, clockMs: tMs, olderBorn: true });
      if (repairs.length || (main && !main.check.ok)) {
        ledger = append(ledger, { at: isoOf(tMs), kind: 'repair', P: eP, clockMs: tMs,
          found: repairs.slice(0, 20).map(r => `${r.from} ${r.what}: ${r.why}`) });
      }
      if (seeded) {
        ledger = append(ledger, { at: isoOf(tMs), kind: 'birthday', P: eP, clockMs: tMs, month: birthday.month,
          day: birthday.day, corrected: 0, seeded: true });
      }
      if (eP > hwP) ledger.hw.P = hwP = eP;
    }
  }
  return { bornAt: isoOf(bornMs), A0, P, Pmax, Pkeep, high, hwP, pending: offline, held, waiting, clock, use, life, aged,
    owner, lines, birthday, told, milestones, ledger, waits, repairs, diary: diaryOf(repairs), ask };
}

const diaryOf = (repairs) => repairs.map(r => ({ kind: 'aging_repair', from: r.from, what: r.what, value: r.value, why: r.why }));

// --- one hourly write of his face's use (the page's applied AU-hours since the last save) ---------------------------
// add: { AU12_L: 0.4, ..., runH: 1 }. Each increment must be a number >= 0 and no more than the real hours since the
// last save (an AU can't be held above 1 for more than an hour per hour); one that isn't is dropped and logged. A clock
// reading earlier than the last save gives no hours, and the save time never moves back (so alternating clock readings
// can't add hours twice). -> { use, repairs }
export function useAdd(use, add, nowMs) {
  const u = { ...(isObj(use) ? use : {}) };
  const repairs = [];
  const last = toMs(u.at);
  const now = fin(nowMs) && nowMs >= 0 && nowMs <= MAX_MS ? nowMs : null;
  const hours = last == null ? 1 : now == null ? 0 : Math.max(0, (now - last) / HOUR_MS);
  for (const [k, v] of Object.entries(isObj(add) ? add : {})) {
    if (!AU_KEY.test(k) && k !== 'runH') { repairs.push({ from: 'page', what: `use.${k}`, value: v, why: 'unknown key' }); continue; }
    if (!fin(v) || v < 0) { repairs.push({ from: 'page', what: `use.${k}`, value: v, why: 'not a non-negative number' }); continue; }
    if (now == null) { repairs.push({ from: 'page', what: `use.${k}`, value: v, why: 'no clock reading' }); continue; }
    if (v > hours + PMAX_SLACK_MS / HOUR_MS) { repairs.push({ from: 'page', what: `use.${k}`, value: v, why: 'grew faster than real time' }); continue; }
    u[k] = (fin(u[k]) ? u[k] : 0) + v;
  }
  if (now != null) u.at = isoOf(last != null && last > now ? last : now);
  return { use: u, repairs };
}

// --- the owner's birthday on the record --------------------------------------------------------------------------
// After genesis it changes only the calendar (the age he says, when he celebrates): genesis and A0 never change, so his
// body never jumps. -> { status, ledger, error? } (the ledger unchanged unless status is 200)
export function setBirthday(ledger, req, nowMs, P) {
  if (!isObj(ledger) || !isObj(ledger.genesis) || !isObj(ledger.hw) || !Array.isArray(ledger.chain)) {
    return { status: 500, ledger, error: 'no aging record' };
  }
  const bornMs = toMs(ledger.genesis.bornAt);
  const r = birthdaySet(ledger.birthday, req, nowMs, bornMs);
  if (r.status !== 200) return { status: r.status, ledger, error: r.error };
  if (r.same) return { status: 200, ledger };
  let L = clone(ledger);
  L.birthday = r.birthday;
  L = append(L, { at: isoOf(nowMs), kind: 'birthday', P: Math.max(fin(P) ? P : -Infinity, L.hw.P, chainP(L)), clockMs: nowMs,
    month: r.birthday.month, day: r.birthday.day, corrected: r.birthday.corrected });
  return { status: 200, ledger: L };
}
const chainP = (L) => (L.chain.length ? L.chain[L.chain.length - 1].P : -Infinity);

// --- the owner's chest and belly hair answer (DECISIONS GB) -------------------------------------------------------
// req: { share } from 0 (no) to 1 (yes), or true / false. The answer joins the history, dated now, by the route; the
// latest answeredAt is the current one (the owner can change it any time; what it does to the hair is AG1's row).
// -> { status, ledger, error? } (the ledger unchanged unless status is 200)
export function setChestBellyHair(ledger, req, nowMs) {
  if (!(fin(nowMs) && nowMs >= 0 && nowMs <= MAX_MS)) return { status: 500, ledger, error: 'no time to date it by' };
  const r = isObj(req) ? req : {};
  const share = r.share === true ? 1 : r.share === false ? 0 : r.share;
  if (!fin(share) || share < 0 || share > 1) return { status: 400, ledger, error: 'a share from 0 (no) to 1 (yes)' };
  const L = clone(ledger);
  const o = isObj(L.owner) ? L.owner : {};
  const cur = isObj(o.chestBellyHair) ? o.chestBellyHair : ownerSeed().chestBellyHair;
  const list = (Array.isArray(cur.history) ? cur.history : [])
    .filter(e => isObj(e) && fin(e.share) && e.share >= 0 && e.share <= 1 && toMs(e.answeredAt) != null);
  list.push({ share, answeredAt: isoOf(nowMs), via: 'route' });
  const history = byAnswered(list);
  const last = history[history.length - 1];
  L.owner = { ...o, chestBellyHair: { share: last.share, answeredAt: last.answeredAt, via: last.via, history } };
  return { status: 200, ledger: L };
}

// --- one request on the server (the AG4 flow, as a pure function) --------------------------------------------------
// files: { ledger, self, page?, papers? }; ctx: { wallMs, net: { dateMs, sinceMs } | null, datePending?, curves,
// curvesSha, herEra?, birthday?, restore? } -> { files: { ledger, self }, Pvis, floor, P, Pmax, pending, diary, ask,
// wrote, held, waiting, datePending, dateApplied }
// A net reading that can't be real (netOf) counts as no Date; a wallMs that isn't a time is no phone reading. A Date
// more than a day ahead of the phone's own estimate is held (dateGate): this run goes on as with no Date, and
// datePending is handed back for the caller to keep in memory and pass as ctx.datePending next time; a second Date at
// least 10 minutes later that agrees applies it.
// Without a Date, a copy above what the phone's own verified record allows waits ("waiting"): nothing is written and
// Pvis is null (he holds what he shows; "floor" is the least his own record vouches for) until a Date judges it.
// A self.json whose day 0 is missing or unreadable is repaired from aging.json's genesis when that verifies.
export function readAge(files, ctx) {
  const s0 = files.self;
  let gate = null;
  let gateDiary = [];
  const bail = (why) => ({ files: { ledger: files.ledger ?? null, self: s0 ?? null }, Pvis: null, floor: null, P: null,
    Pmax: null, pending: true, diary: [...gateDiary], ask: null, wrote: false, held: [], waiting: [], why,
    datePending: gate ? gate.pending : null, dateApplied: !!(gate && gate.netMs != null) });
  if (ctx.herEra) return bail('her era');
  let s = s0;
  let selfBornBad = null;
  const check = isObj(files.ledger) ? verifyLedger(files.ledger) : null;
  if (!isObj(s) || !isObj(s.born) || toMs(s.born.at) == null) {
    // day 0 is missing from self.json (or the file is): only a verified genesis can give it back
    const g = check && check.genesisOk ? files.ledger.genesis : null;
    if (!g || toMs(g.bornAt) == null) return bail('no day 0 yet');
    selfBornBad = { value: !isObj(s) ? null : isObj(s.born) ? (s.born.at ?? null) : (s.born ?? null) };
    s = isObj(s) ? s : {};
  }
  const selfCopy = copyFromSelf(s);
  if (selfBornBad) selfCopy.bornAt = null;
  const ledgerCopy = copyFromLedger(files.ledger);
  if (ledgerCopy) ledgerCopy.check = check;
  const copies = [ledgerCopy, selfCopy, ...copyFromPapers(files.papers), copyFromPage(files.page)].filter(Boolean);

  // the Date, unless it runs far ahead of the phone's own estimate of now: the latest of its wall reading, day 0, and
  // the time both of its own files vouch for (the earlier of the verified record's latest time and self.json's clock,
  // so one file alone can't turn the hold off)
  const wall = fin(ctx.wallMs) && ctx.wallMs > 0 && ctx.wallMs <= MAX_MS ? Math.floor(ctx.wallMs) : 0;
  const lastV = ledgerCopy ? lastVerifiedMs(files.ledger, check) : null;
  const selfMax = clockClean(selfCopy.clock).maxSeenMs;
  const est = Math.max(wall, toMs(selfCopy.bornAt) ?? 0, lastV != null && selfMax > 0 ? Math.min(lastV, selfMax) : 0);
  gate = dateGate(ctx.net, est, ctx.wallMs, ctx.datePending);
  if (gate.fresh) gateDiary = [{ kind: 'date_held', dateMs: gate.pending.dateMs, netMs: gate.pending.netMs, estMs: est }];
  const netMs = gate.netMs;
  const net = netMs != null ? ctx.net : null;
  // the stored clocks, bounded a day past the highest trusted time, then this request's step
  const high = trustHighOf(copies, netMs);
  let stored = null;
  const bound = high != null ? Math.floor(high) + CLOCK_SLACK_MS : null;
  for (const c of copies) {
    if (!c.clock) continue;
    const k = clockClean(c.clock);
    if (bound != null) { k.maxSeenMs = Math.min(k.maxSeenMs, bound); k.trustedMs = Math.min(k.trustedMs, bound); }
    stored = stored ? { maxSeenMs: Math.max(stored.maxSeenMs, k.maxSeenMs), trustedMs: Math.max(stored.trustedMs, k.trustedMs) } : k;
  }
  const step = clockStep(stored, ctx.wallMs, net, high);
  const first = files.ledger == null && !isObj(s.agingHw);
  const m = mergeCopies(copies, { curves: ctx.curves, curvesSha: ctx.curvesSha, netMs, nowMs: netMs,
    clockMaxMs: step.clock.maxSeenMs, expectLedger: !first, birthday: ctx.birthday, restore: ctx.restore, selfBornBad });
  const mDiary = [...gateDiary, ...m.diary];
  if (m.ask) {
    const r = { ...bail(null), ask: m.ask };
    delete r.why;
    return r;
  }
  if (m.noBorn) return { ...bail('no day 0 inside its bounds'), diary: mDiary };
  if (m.waiting.length) {
    // no Date this run, and a copy above what the phone's own record allows: it waits, nothing is written, and no age
    // is given (he holds what he shows, never steps back to the floor and never up to an unchecked value)
    const hwWaits = m.waiting.some(w => w.what === 'hw.P' || w.what === 'chain');
    return { ...bail('waits for a Date'), Pvis: hwWaits ? null : m.hwP, floor: m.hwP, diary: mDiary, waiting: m.waiting };
  }
  let ledger = m.ledger;
  if (!ledger && netMs == null) {
    // no Date this run and no verified record to carry on: a new genesis (the first, or a rebuilt one) waits for the
    // first Date, so nothing is ever dated from an unchecked clock. He is shown the merged value; nothing is written.
    return { ...bail('genesis waits for a Date'), Pvis: m.hwP, floor: m.hwP, diary: mDiary, held: m.held };
  }
  const tMs = netMs != null ? Math.min(step.clock.maxSeenMs, netMs) : null;
  if (!ledger) {
    // genesis: the first time the aging record is written (day 0 already on record), dated by the network. The owner's
    // birthday is seeded there, and A0 made from it
    ledger = ledgerNew({ at: isoOf(netMs), bornAt: m.bornAt, birthday: m.birthday, curvesSha: ctx.curvesSha, P: m.hwP,
      clockMs: tMs });
    ledger.hw.P = Math.max(ledger.hw.P, m.hwP);
  }
  const diary = [...mDiary];
  if (step.ev) diary.push({ kind: step.ev, phoneMs: Math.floor(ctx.wallMs), clockMs: step.clock.maxSeenMs });
  if (step.ev === 'clock_back' || step.ev === 'clock_ahead') {
    // dated by the network, else by the record's own last time (never by the phone's clock)
    const lastKind = ledger.chain.length ? ledger.chain[ledger.chain.length - 1].kind : null;
    if (lastKind !== step.ev) ledger = append(ledger, { at: isoOf(tMs ?? ledger.hw.clockMs), kind: step.ev, P: ledger.hw.P, clockMs: step.clock.maxSeenMs });
  }
  if (tMs != null) ledger = tick(ledger, { atMs: tMs, P: ledger.hw.P });
  // self.json's clock is never behind the time its own hw.P stands for (that value passed the bounds, so the time is
  // one his records already showed): an old self.json restored, then a Date that stepped back, could otherwise leave a
  // clock that no longer vouches for the age written beside it, and a later loss of aging.json would lower him
  const tHw = Math.min(MAX_MS, Math.ceil(toMs(ledger.genesis.bornAt) + (ledger.hw.P - ledger.genesis.A0) * YEAR_MS) + 1);
  const clock = { ...step.clock, maxSeenMs: Math.max(step.clock.maxSeenMs, tHw) };
  const self = { ...s, clock,
    agingHw: { P: ledger.hw.P, A0: ledger.genesis.A0, birthday: ledger.genesis.birthday ?? null } };
  if (selfBornBad) {
    // a half-written day 0 put back from genesis (logged above as aging_repair)
    const b = isObj(s.born) ? s.born : {};
    self.born = { ...b, at: ledger.genesis.bornAt, from: typeof b.from === 'string' ? b.from : 'aging record' };
  } else if (toMs(s.born.at) !== toMs(ledger.genesis.bornAt)) self.born = { ...s.born, at: ledger.genesis.bornAt };
  return { files: { ledger, self }, Pvis: ledger.hw.P, floor: ledger.hw.P, P: m.P, Pmax: m.Pmax, pending: m.pending, diary,
    ask: null, wrote: true, held: m.held, waiting: [], datePending: gate.pending, dateApplied: netMs != null };
}
