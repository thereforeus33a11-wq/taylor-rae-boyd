// His aging record (AGING_SPEC section 3.3, review fix 1, lead decisions 3 and 5): a hash-chained ledger that can't be
// rolled back by a restore, bounds that every stored copy must pass before it counts, and the merge of the copies.
// Pure and synchronous (its own SHA-256, so the page can verify without a promise). The server's copy is
// alive/aging.py; tests/unit/aging/test_aging.py checks the two give the same results.
//
//   ledgerNew(o)                 genesis: day 0, A0 (written once), the birthday if the owner gave one, the curves' sha
//   append(ledger, e)            one chain entry, hash-linked to the one before
//   tick(ledger, o)              a daily entry (at most one a day)
//   fold(ledger, cap)            older ticks folded into a checkpoint entry that keeps the hash link
//   verifyLedger(ledger)         genesis hash, every link, P never down along the chain
//   copyFromLedger / copyFromSelf / copyFromPapers / copyFromPage   the four kinds of stored copy
//   useAdd(use, add, now)         one hourly write of his face's use, no faster than real time, never dated back
//   setBirthday(ledger, req, now) the owner's month/day on the record (calendar only after genesis)
//   mergeCopies(copies, ctx)     bounds first (a failing value is dropped and logged aging_repair), then the merge rule.
//                                With a Date no copy is believed above network time (a value a little above it, inside
//                                the clock slack and vouched for by the phone's own record, is held, not cut). With
//                                none, nothing above the phone's own verified aging.json (+ a day) is believed: it waits.
//   readAge(files, ctx)          what the server does on a request: clock, merge, genesis, tick -> files to write + Pvis.
//                                A genesis is only ever written with a Date; while a value waits nothing is written.

import {
  A0_DAY0, A0_LIMIT, AGING_EPOCH_MS, CLOCK_SLACK_MS, DAY_MS, HOUR_MS, MAX_MS, PMAX_SLACK_MS, YEAR_MS,
  ageAtDay0, birthdaySet, birthdayValid, clockClean, clockStep, isoOf, lineMax, netOf, physicalAge, rowOf, toMs,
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

// o: { at (iso), bornAt (iso), A0?, birthday?, curvesSha, P?, clockMs? }
export function ledgerNew(o) {
  const bornMs = toMs(o.bornAt);
  const A0 = fin(o.A0) ? o.A0 : ageAtDay0(bornMs, o.birthday);
  const g = { at: o.at, bornAt: o.bornAt, A0, birthday: birthdayValid(o.birthday) ? clone(o.birthday) : null,
    curves: o.curvesSha || null };
  if (o.rebuilt) g.rebuilt = true;
  g.hash = genesisHash(g);
  const P = fin(o.P) ? o.P : A0;
  const clockMs = fin(o.clockMs) ? o.clockMs : bornMs;
  return {
    version: 1, genesis: g, birthday: g.birthday, hw: { P, clockMs, at: isoOf(clockMs) },
    use: { since: o.at }, lines: {}, milestones: [], told: { birthdayN: [], notice: {} }, chain: [],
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
// each: { from, bornAt, A0, a0Birthday, hwP, clock, use, lines, ledger, birthday }. hwP is the raw hw.P field only (it
// sits outside the hash chain); a ledger's chain is read in the merge, once it has been verified. a0Birthday is the
// birthday A0 was made from (genesis.birthday; self.json carries it beside A0), so an A0 can be checked without the
// ledger.

export function copyFromLedger(ledger, from = 'ledger') {
  if (!isObj(ledger)) return null;
  const g = isObj(ledger.genesis) ? ledger.genesis : {};
  const hw = isObj(ledger.hw) ? ledger.hw : {};
  return { from, ledger, bornAt: g.bornAt ?? null, A0: g.A0 ?? null, a0Birthday: g.birthday ?? null, hwP: hw.P ?? null,
    clock: null, use: isObj(ledger.use) ? ledger.use : null,
    lines: isObj(ledger.lines) ? ledger.lines : null, birthday: ledger.birthday ?? null };
}
export function copyFromSelf(s, from = 'self') {
  if (!isObj(s)) return null;
  const hw = isObj(s.agingHw) ? s.agingHw : {};
  return { from, ledger: null, bornAt: isObj(s.born) ? s.born.at ?? null : null,
    A0: hw.A0 ?? null, a0Birthday: hw.birthday ?? null, hwP: hw.P ?? null, clock: isObj(s.clock) ? s.clock : null, use: null, lines: null,
    birthday: null };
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
  return { from: 'page', ledger: null, bornAt: null, A0: null, a0Birthday: null, hwP: cache.P ?? null, clock: null,
    use: null, lines: null, birthday: null };
}

// --- bounds, then the merge ---------------------------------------------------------------------------------------

const ORDER = ['ledger', 'self', 'papers', 'papersSelf', 'page'];
const PAPERS = new Set(['papers', 'papersSelf']);
const near = (a, b) => Math.abs(a - b) <= 1e-9;

// copies: as above (null entries ignored). ctx: { netMs (Date + since this run, or null), curves, curvesSha, nowMs?,
// epochMs?, clockMaxMs? (the run's maxSeenMs after its step), birthday? (the owner's, before genesis), expectLedger?
// (a ledger existed: its absence is a repair), restore? ({ confirmOlderBorn }), selfBornBad? ({ value }) }
// -> { bornAt, A0, a0Birthday, P, Pmax, Pkeep, hwP, pending, held, waiting, clock, use, lines, birthday, told,
//      milestones, ledger, waits, repairs, diary, ask }
//
// The ceiling every stored value is held to:
//   tEv   the latest time the phone's own record shows: aging.json's verified chain (of this day 0) at its last
//         verified time + 1 day (a tick is written at most a day after the last entry, and hw is written between
//         ticks). With a Date this run, the phone's own self.json clock counts too, once capped at the network bound.
//         Never the papers (anyone can write a file whose hashes check out) and, without a Date, never raised by a
//         stored clock (the first phone reading is trusted, and papers_restore merges clocks uncapped).
//   With a Date:  Pmax from network time. A value up to Pmax is taken. A value above it but within the clock's one-day
//                 slack, and no later than tEv, is kept as it is ("held": shown, P waits for it): that is a Date that
//                 stepped back across a restart, or one that ran ahead earlier, never a reason to make him younger.
//                 Anything higher is dropped and logged.
//   Without one:  P isn't computed, and tEv is the earlier of aging.json's chain (+ 1 day) and self.json's clock: what
//                 both of the phone's own files vouch for. A value up to it is taken. A value above it is neither
//                 believed nor dropped: it waits for the first Date ("waiting"), which then takes it or drops it.
//                 While anything waits nothing is written, and Pvis is not given (readAge): he holds what he shows.
//                 With no verified aging.json of this day 0 (or no self.json clock), nothing above A0 is taken.
export function mergeCopies(copiesIn, ctx) {
  const curves = ctx.curves;
  const netMs = fin(ctx.netMs) ? ctx.netMs : null;
  const epoch = fin(ctx.epochMs) ? ctx.epochMs : AGING_EPOCH_MS;
  // day 0 was stamped from his clock, which may run up to a day past network time: that much is allowed. Without a
  // Date this run there is no upper check (a later day 0 only ever makes him younger, and P isn't computed then)
  const upper = netMs != null ? netMs + CLOCK_SLACK_MS : Infinity;
  // only a Date gives a time to stamp new things with (a new genesis, use.at): without one nothing new is dated
  const nowMs = netMs == null ? null : fin(ctx.nowMs) ? ctx.nowMs : netMs;
  const repairs = [];
  const held = [];
  const drop = (from, what, value, why) => repairs.push({ from, what, value: value === undefined ? null : value, why });
  let copies = ORDER.flatMap(f => copiesIn.filter(c => c && c.from === f));
  for (const c of copies) c.check = c.ledger ? verifyLedger(c.ledger) : null;

  const main = copies.find(c => c.from === 'ledger') || null;
  if (!main && ctx.expectLedger) drop('ledger', 'ledger', null, 'missing');
  if (main && !main.check.ok) drop('ledger', 'chain', main.check.good, main.check.why);
  // self.json's day 0 missing or unreadable (a half-written file): readAge only goes on when aging.json's genesis
  // verifies, and day 0 is then taken from it
  if (ctx.selfBornBad) drop('self', 'born.at', ctx.selfBornBad.value, 'missing or unreadable');
  for (const c of copies) if (c.from === 'papers' && !c.check.ok) drop('papers', 'chain', c.check.good, c.check.why);

  // day 0 and A0: each copy's value must lie in its bounds. The A0 of a genesis whose hash fails is not believed at
  // all (it is the one field an edit would raise), so it never joins the pool.
  const bornMsOf = new Map();
  const a0Of = new Map();
  const a0Unverified = [];
  for (const c of copies) {
    if (c.bornAt != null) {
      const ms = toMs(c.bornAt);
      if (ms == null || ms < epoch || ms > upper) drop(c.from, 'bornAt', c.bornAt, 'outside AGING_EPOCH..network date');
      else bornMsOf.set(c, ms);
    }
    if (c.A0 != null) {
      if (!fin(c.A0) || c.A0 < A0_DAY0 || c.A0 >= A0_LIMIT) drop(c.from, 'A0', c.A0, 'outside [22, 23)');
      else if (c.ledger && !c.check.genesisOk) a0Unverified.push(c);
      else a0Of.set(c, c.A0);
    }
  }
  const mainOk = !!(main && main.check.ok && bornMsOf.has(main));
  // aging.json's genesis verifies (whatever became of the chain after it): its day 0 and A0 are the record's own, and
  // no other copy may move them. Otherwise one broken entry let self.json pull day 0 earlier or carry a higher A0 with
  // a birthday of its own, nearly a year older at once.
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
    return { bornAt: null, A0: null, a0Birthday: null, P: null, Pmax: null, Pkeep: null, hwP: null, pending: true, held,
      waiting: [], clock: null, use: null, lines: null, birthday: null, told: null, milestones: [], ledger: null, waits: false, repairs,
      diary: diaryOf(repairs), ask, noBorn: true };
  }
  for (const c of copies) {
    if (bornMsOf.has(c) && bornMsOf.get(c) !== bornMs && !(restoreOlder && c.from !== 'papers' && c.from !== 'papersSelf')) {
      drop(c.from, 'bornAt', c.bornAt, 'disagrees with day 0');
    }
  }
  // a ledger is a record of this day 0 only if its genesis verifies and names it
  const ofThisBorn = (c) => !!(c && c.ledger && c.check.genesisOk && toMs(c.ledger.genesis.bornAt) === bornMs);

  // A0: genesis if the chain verifies (or, after a confirmed restore, the papers' genesis). Else the copies': a verified
  // genesis of this day 0, or a value some birthday on record gives (22 needs none); the larger if they disagree.
  const bdays = [];
  for (const c of copies) if (ofThisBorn(c) && birthdayValid(c.ledger.genesis.birthday)) bdays.push(c.ledger.genesis.birthday);
  for (const c of copies) if (!c.ledger && birthdayValid(c.a0Birthday)) bdays.push(c.a0Birthday);
  if (birthdayValid(ctx.birthday)) bdays.push(ctx.birthday);
  bdays.push(null);
  const a0Fits = (a) => bdays.some(b => near(ageAtDay0(bornMs, b), a));
  const papersLedger = copies.find(c => c.from === 'papers') || null;
  let A0;
  if (restoreOlder && papersLedger && papersLedger.check.ok && a0Of.has(papersLedger)) A0 = a0Of.get(papersLedger);
  else if (mainG && a0Of.has(main) && !restoreOlder) A0 = a0Of.get(main);
  else {
    const vals = [];
    for (const c of (restoreOlder ? fromPapers : copies).filter(x => a0Of.has(x))) {
      const a = a0Of.get(c);
      if (ofThisBorn(c) || a0Fits(a)) vals.push(a);
      else { drop(c.from, 'A0', c.A0, 'no birthday on record gives it'); a0Of.delete(c); }
    }
    A0 = vals.length ? Math.max(...vals) : ageAtDay0(bornMs, ctx.birthday);
  }
  for (const c of a0Unverified) if (c.A0 !== A0) drop(c.from, 'A0', c.A0, 'its genesis does not verify');
  for (const c of copies) {
    if (a0Of.has(c) && a0Of.get(c) !== A0 && !(restoreOlder && !PAPERS.has(c.from))) drop(c.from, 'A0', c.A0, 'disagrees with genesis');
  }
  const a0BirthdayFound = bdays.find(b => near(ageAtDay0(bornMs, b), A0));
  const a0Birthday = a0BirthdayFound === undefined ? null : a0BirthdayFound;
  // the phone's own record: aging.json, its genesis verified and naming this day 0 (its chain is read up to the
  // first entry that fails)
  const own = ofThisBorn(main) ? main : null;

  // clocks: any stored maxSeenMs past the network bound is capped there (logged). With a Date, the phone's own
  // clocks (capped) count toward tEv; without one a clock can only lower it (below), never raise it.
  const bound = netMs != null ? Math.floor(netMs) + CLOCK_SLACK_MS : null;
  let clock = null;
  let tEv = null;
  const seen = (t) => { if (fin(t) && (tEv == null || t > tEv)) tEv = t; };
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
    if (bound != null && !PAPERS.has(c.from) && k.maxSeenMs > 0) seen(k.maxSeenMs);
    clock = clock ? { maxSeenMs: Math.max(clock.maxSeenMs, k.maxSeenMs), trustedMs: Math.max(clock.trustedMs, k.trustedMs) } : k;
  }
  const chainOf = (c) => (Array.isArray(c.ledger.chain) ? c.ledger.chain : []);
  let ownT = null;
  if (own) {
    let t = toMs(own.ledger.genesis.at);
    for (const e of chainOf(own).slice(0, own.check.good)) {
      const a = isObj(e) ? toMs(e.at) : null;
      if (a != null && (t == null || a > t)) t = a;
    }
    // hw may be up to a day past the last entry (ticks are daily). This is needed with a Date too: an old self.json
    // backup next to a Date that stepped back leaves the chain as the only witness of the honest hw
    if (t != null) ownT = t + DAY_MS;
  }
  if (bound != null) seen(ownT);
  else {
    // without a Date: only as far as both of the phone's own files vouch. aging.json's chain, and self.json's clock,
    // which readAge always writes at or past the time its hw stands for. A far-future clock can't lift this (it is a
    // minimum), and to lift it by hand both files would have to be rewritten, the chain with fresh hashes
    const sc = copies.find(c => c.from === 'self' && c.clock);
    const selfT = sc ? clockClean(sc.clock).maxSeenMs : 0;
    if (ownT != null && selfT > 0) tEv = Math.min(ownT, selfT);
  }

  // P from real network time; Pmax the oldest he can be by it; Pkeep the most any stored value may be (above). Offline
  // with nothing to vouch, that is day 0 itself (nothing above A0 is taken; everything else waits)
  const tNet = netMs != null ? netMs + PMAX_SLACK_MS : null;
  const tEvS = tEv != null ? tEv + PMAX_SLACK_MS : null;
  const tKeep = netMs != null ? Math.max(tNet, Math.min(tNet + CLOCK_SLACK_MS, tEvS ?? -Infinity)) : tEvS ?? bornMs;
  let P = null;
  let Pmax = null;
  if (netMs != null) {
    const cm = fin(ctx.clockMaxMs) && ctx.clockMaxMs > 0 ? ctx.clockMaxMs : netMs;
    P = physicalAge(Math.min(cm, netMs), bornMs, A0);
    Pmax = Math.max(A0, physicalAge(tNet, bornMs, A0));
  }
  const Pkeep = tKeep != null ? Math.max(A0, physicalAge(tKeep, bornMs, A0)) : A0;

  // each verified chain of this day 0 is good up to its first entry past that ceiling (by P, or by its time). Without
  // a Date the rest waits (it may be honest; only a Date can tell)
  const waiting = [];
  const wait = (from, what, value) => waiting.push({ from, what, value: value === undefined ? null : value });
  const keepGood = new Map();
  for (const c of copies) {
    if (!ofThisBorn(c)) continue;
    const cut = chainOf(c).slice(0, c.check.good).findIndex((e) => {
      const a = toMs(e.at);
      return e.P > Pkeep || a == null || (tKeep != null && a > tKeep);
    });
    keepGood.set(c, cut >= 0 ? cut : c.check.good);
    if (cut >= 0) {
      if (netMs == null) wait(c.from, 'chain', cut);
      else drop(c.from, 'chain', cut, 'entry past real time');
    }
  }

  // without a Date a value the phone's own files can't vouch for is not judged: it waits for the Date
  const waitsOffline = () => netMs == null;
  const hwVals = [];
  const take = (c, what, v, log) => {
    if (netMs != null && v <= Pmax) hwVals.push(v);
    else if (v <= Pkeep) {
      hwVals.push(v);
      if (netMs != null) held.push({ from: c.from, what, value: v });
    } else if (waitsOffline(c)) wait(c.from, what, v);
    else if (log) drop(c.from, what, v, 'above Pmax');
  };
  for (const c of copies) if (c.hwP != null && !fin(c.hwP)) drop(c.from, 'hw.P', c.hwP, 'not a number');
  for (const c of copies) if (fin(c.hwP)) take(c, 'hw.P', c.hwP, true);
  for (const c of copies) {
    const g = keepGood.get(c);
    if (g) take(c, 'chain.P', chainOf(c)[g - 1].P, false);
  }
  let hwP = Math.max(A0, ...hwVals, P ?? -Infinity);

  // use: per AU key, finite and >= 0; no more AU-hours than hours from day 0 to the copy's own save (never later than
  // the ceiling), nor than the copy's own running hours (an AU is at most 1 while he runs); and ahead of the verified
  // record by no more than the real hours between the two saves, whichever came first (so a copy dated just before the
  // record can't carry more than it either; one from long before may, as when the record was rebuilt after a loss).
  const base = mainOk && !restoreOlder && main.use ? main.use : null;
  let baseAt = base ? toMs(base.at) ?? toMs(main.ledger.hw && main.ledger.hw.at) : null;
  if (baseAt != null && tKeep != null && baseAt > tKeep) baseAt = tKeep;
  const use = {};
  let since = null;
  if (tKeep != null) {
    for (const c of copies) {
      if (!isObj(c.use)) continue;
      let cAt = toMs(c.use.at);
      if (cAt == null || cAt > tKeep) cAt = tKeep;
      for (const [k, v] of Object.entries(c.use)) {
        if (k === 'since') { const s = toMs(v); if (s != null && (since == null || s < since)) since = s; continue; }
        if (k === 'at') continue;
        if (!AU_KEY.test(k) && k !== 'runH') { drop(c.from, `use.${k}`, v, 'unknown key'); continue; }
        if (!fin(v) || v < 0) { drop(c.from, `use.${k}`, v, 'not a non-negative number'); continue; }
        const b = base && fin(base[k]) ? base[k] : 0;
        if (v > (cAt + PMAX_SLACK_MS - bornMs) / HOUR_MS) {
          if (waitsOffline(c)) wait(c.from, `use.${k}`, v); else drop(c.from, `use.${k}`, v, 'more hours than since day 0');
          continue;
        }
        if (k !== 'runH' && v > (fin(c.use.runH) && c.use.runH > 0 ? c.use.runH : 0) + PMAX_SLACK_MS / HOUR_MS) {
          drop(c.from, `use.${k}`, v, 'more than his running hours'); continue;
        }
        if (base && c !== main && baseAt != null && v > b && v - b > (Math.abs(cAt - baseAt) + PMAX_SLACK_MS) / HOUR_MS) {
          if (waitsOffline(c)) wait(c.from, `use.${k}`, v); else drop(c.from, `use.${k}`, v, 'grew faster than real time');
          continue;
        }
        use[k] = Math.max(use[k] ?? 0, v);
      }
    }
  }
  use.since = since != null ? isoOf(since) : isoOf(bornMs);
  if (nowMs != null) use.at = isoOf(nowMs);
  else if (baseAt != null) use.at = isoOf(baseAt);

  // lines: known line rows only, each at most its curve at Pkeep times 1.6
  const lines = {};
  for (const c of copies) {
    if (!isObj(c.lines)) continue;
    for (const [k, v] of Object.entries(c.lines)) {
      const row = rowOf(curves, k);
      if (!row || !row.line) { drop(c.from, `lines.${k}`, v, 'unknown line'); continue; }
      if (!fin(v) || v < 0) { drop(c.from, `lines.${k}`, v, 'not a non-negative number'); continue; }
      if (v > lineMax(curves, k, Pkeep, A0) + 1e-12) {
        if (waitsOffline(c)) wait(c.from, `lines.${k}`, v);
        else drop(c.from, `lines.${k}`, v, 'above its curve at Pmax x 1.6');
        continue;
      }
      lines[k] = Math.max(lines[k] ?? 0, v);
    }
  }

  // the birthday, told, milestones: the verified ledger's, else what the other ledgers carry
  const ledgers = copies.filter(c => c.ledger);
  const src = restoreOlder ? papersLedger : mainOk ? main : null;
  let birthday = src && birthdayValid(src.ledger.birthday) ? src.ledger.birthday : null;
  if (!birthday) for (const c of ledgers) if (birthdayValid(c.ledger.birthday)) { birthday = c.ledger.birthday; break; }
  if (!birthday && birthdayValid(ctx.birthday)) birthday = ctx.birthday;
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
  if (netMs == null && waiting.length) waits = true;
  else if (copies.some(c => c.ledger) || ctx.expectLedger) {
    let keepFrom = null;
    if (restoreOlder) {
      if (ofThisBorn(papersLedger)) keepFrom = papersLedger;
    } else if (ofThisBorn(main) && a0Of.get(main) === A0) keepFrom = main;
    else if (ofThisBorn(papersLedger) && a0Of.get(papersLedger) === A0) keepFrom = papersLedger;
    if (netMs == null && keepFrom !== own) keepFrom = null;
    if (keepFrom) {
      ledger = clone(keepFrom.ledger);
      const good = keepGood.get(keepFrom);
      ledger.chain = chainOf(keepFrom).slice(0, good).map(clone);
    } else if (netMs != null) {
      ledger = ledgerNew({ at: isoOf(nowMs), bornAt: isoOf(bornMs), A0, birthday: a0Birthday, curvesSha: ctx.curvesSha, rebuilt: true });
    } else waits = true;
    if (ledger) {
      // the time new entries carry: this run's network time, else the latest time already on the verified record
      let tMs;
      if (netMs != null) tMs = Math.min(fin(ctx.clockMaxMs) && ctx.clockMaxMs > 0 ? ctx.clockMaxMs : netMs, netMs);
      else {
        tMs = toMs(ledger.genesis.at) ?? bornMs;
        for (const e of ledger.chain) { const a = toMs(e.at); if (a != null && a > tMs) tMs = a; }
      }
      ledger.birthday = birthday;
      ledger.hw = { P: hwP, clockMs: tMs, at: isoOf(tMs) };
      ledger.use = use;
      ledger.lines = lines;
      ledger.told = told;
      ledger.milestones = milestones;
      // the chain's P must not go down: an entry carries at least the last one's
      const lastP = ledger.chain.length ? ledger.chain[ledger.chain.length - 1].P : -Infinity;
      const eP = Math.max(hwP, lastP);
      if (restoreOlder) ledger = append(ledger, { at: isoOf(tMs), kind: 'restore', P: eP, clockMs: tMs, olderBorn: true });
      if (repairs.length || (main && !main.check.ok)) {
        ledger = append(ledger, { at: isoOf(tMs), kind: 'repair', P: eP, clockMs: tMs,
          found: repairs.slice(0, 20).map(r => `${r.from} ${r.what}: ${r.why}`) });
      }
      if (eP > hwP) ledger.hw.P = hwP = eP;
    }
  }
  return { bornAt: isoOf(bornMs), A0, a0Birthday, P, Pmax, Pkeep, hwP, pending: netMs == null, held, waiting, clock, use,
    lines, birthday, told, milestones, ledger, waits, repairs, diary: diaryOf(repairs), ask };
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

// --- one request on the server (the AG4 flow, as a pure function) --------------------------------------------------
// files: { ledger, self, page?, papers? }; ctx: { wallMs, net: { dateMs, sinceMs } | null, curves, curvesSha, herEra?,
// birthday?, restore? } -> { files: { ledger, self }, Pvis, floor, P, Pmax, pending, diary, ask, wrote, held, waiting }
// A net reading that can't be real (netOf) counts as no Date; a wallMs that isn't a time is no phone reading.
// Without a Date, a copy above what the phone's own verified record allows waits ("waiting"): nothing is written and
// Pvis is null (he holds what he shows; "floor" is the least his own record vouches for) until a Date judges it.
// A self.json whose day 0 is missing or unreadable is repaired from aging.json's genesis when that verifies.
export function readAge(files, ctx) {
  const s0 = files.self;
  const bail = (why) => ({ files: { ledger: files.ledger ?? null, self: s0 ?? null }, Pvis: null, floor: null, P: null,
    Pmax: null, pending: true, diary: [], ask: null, wrote: false, held: [], waiting: [], why });
  if (ctx.herEra) return bail('her era');
  let s = s0;
  let selfBornBad = null;
  if (!isObj(s) || !isObj(s.born) || toMs(s.born.at) == null) {
    // day 0 is missing from self.json (or the file is): only a verified genesis can give it back
    const g = isObj(files.ledger) && verifyLedger(files.ledger).genesisOk ? files.ledger.genesis : null;
    if (!g || toMs(g.bornAt) == null) return bail('no day 0 yet');
    selfBornBad = { value: !isObj(s) ? null : isObj(s.born) ? (s.born.at ?? null) : (s.born ?? null) };
    s = isObj(s) ? s : {};
  }
  const netMs = netOf(ctx.net);
  const net = netMs != null ? ctx.net : null;
  const selfCopy = copyFromSelf(s);
  if (selfBornBad) selfCopy.bornAt = null;
  const copies = [copyFromLedger(files.ledger), selfCopy, ...copyFromPapers(files.papers), copyFromPage(files.page)]
    .filter(Boolean);
  // the stored clocks, bounded, then this request's step
  let stored = null;
  const bound = netMs != null ? Math.floor(netMs) + CLOCK_SLACK_MS : null;
  for (const c of copies) {
    if (!c.clock) continue;
    const k = clockClean(c.clock);
    if (bound != null) { k.maxSeenMs = Math.min(k.maxSeenMs, bound); k.trustedMs = Math.min(k.trustedMs, bound); }
    stored = stored ? { maxSeenMs: Math.max(stored.maxSeenMs, k.maxSeenMs), trustedMs: Math.max(stored.trustedMs, k.trustedMs) } : k;
  }
  const step = clockStep(stored, ctx.wallMs, net);
  const first = files.ledger == null && !isObj(s.agingHw);
  const m = mergeCopies(copies, { curves: ctx.curves, curvesSha: ctx.curvesSha, netMs, nowMs: netMs,
    clockMaxMs: step.clock.maxSeenMs, expectLedger: !first, birthday: ctx.birthday, restore: ctx.restore, selfBornBad });
  if (m.ask) {
    const r = { ...bail(null), ask: m.ask };
    delete r.why;
    return r;
  }
  if (m.noBorn) return { ...bail('no day 0 inside its bounds'), diary: m.diary };
  if (m.waiting.length) {
    // no Date this run, and a copy above what the phone's own record allows: it waits, nothing is written, and no age
    // is given (he holds what he shows, never steps back to the floor and never up to an unchecked value)
    const hwWaits = m.waiting.some(w => w.what === 'hw.P' || w.what === 'chain');
    return { ...bail('waits for a Date'), Pvis: hwWaits ? null : m.hwP, floor: m.hwP, diary: m.diary, waiting: m.waiting };
  }
  let ledger = m.ledger;
  if (!ledger && netMs == null) {
    // no Date this run and no verified record to carry on: a new genesis (the first, or a rebuilt one) waits for the
    // first Date, so nothing is ever dated from an unchecked clock. He is shown the merged value; nothing is written.
    return { ...bail('genesis waits for a Date'), Pvis: m.hwP, floor: m.hwP, diary: m.diary, held: m.held };
  }
  const tMs = netMs != null ? Math.min(step.clock.maxSeenMs, netMs) : null;
  if (!ledger) {
    // genesis: the first time the aging record is written (day 0 already on record), dated by the network
    ledger = ledgerNew({ at: isoOf(netMs), bornAt: m.bornAt, A0: m.A0, birthday: m.a0Birthday, curvesSha: ctx.curvesSha,
      P: m.hwP, clockMs: tMs });
    ledger.birthday = m.birthday;
    ledger.hw.P = Math.max(ledger.hw.P, m.hwP);
  }
  const diary = [...m.diary];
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
    ask: null, wrote: true, held: m.held, waiting: [] };
}
