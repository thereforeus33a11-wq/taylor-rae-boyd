// Time travel on a fake clock (AGING_SPEC section 9): a real time that only moves on, a phone clock the owner can set
// anywhere, a network that comes and goes (the brain service's Date header, whole seconds, and now and then off from
// real time by up to 12 hours either way), server restarts, the page's cached copy, the closed-app runner reading the
// record, and tampering with the stored files (a raised or lowered hw, a lost aging.json, an old backup of either file
// restored, a broken genesis A0, an edited chain entry, a 2060 clock, a page sending 40; and from the second review:
// two bad fields in one file (a 2060 clock with agingHw.P 40), a 2060 clock while the page sends 40, papers restored
// (honest old ones, ones with a 2060 clock and hw.P 40, ones whose chain ends in a re-hashed entry dated 2060), and
// aging.json's own chain re-hashed to 2060; and from the fix round: an aged amount far above its curve, and Dates two or
// three days behind, three days ahead and decades ahead, which the server holds until a second Date agrees). The
// server is readAge
// (js/aging/ledger.js); the Python test replays the same sequences through alive/aging.py read_age and must get the
// same trace.
//
// One fault at a time: a tamper is skipped while an earlier one may still be on file (until a read with a Date has
// written both files again), and while the Date is more than a day off (a fault of its own); a Date that far off is not
// set while a tamper is on file. Two faults at once can leave no honest copy at all, which no merge can see through.
//
// The closed-app runner reads the files through readAge too (never writing, with no Date of its own) and holds its
// own highest: it must never be shown more than real age. A Date the server held (far ahead) is passed back to it on the
// next read of the same server run (AG4 keeps it in memory), and counts as network time only once applied. What the server writes must never go below what it wrote
// before. A read that gives no age (a copy waits for a Date) is a hold, not a step.
import { readAge, append } from '../../../../js/aging/ledger.js';
import { AGING_EPOCH_MS, DAY_MS, HOUR_MS, LIFE_MAX, OWNER_BIRTHDAY, PMAX_SLACK_MS, YEAR_MS, ageAtDay0, amount, isoOf, netOf,
} from '../../../../js/aging/agemath.js';

const Y = Math.floor(YEAR_MS);
export const TAMPERS = ['hwUp', 'selfUp', 'pageUp', 'lose', 'oldLedger', 'oldSelf', 'genesisA0', 'chainEdit',
  'selfClock2060', 'hwLow', 'selfTwo', 'clockPage', 'papersOld', 'papersFake', 'papersChain', 'ledgerChain', 'agedUp'];
const Y2060 = Date.UTC(2060, 0, 1);
const clone = (x) => (x == null ? x : JSON.parse(JSON.stringify(x)));

function advMs(r) {
  const x = r();
  if (x < 0.3) return 1 + r.int(60000);                 // seconds
  if (x < 0.55) return 1 + r.int(6 * HOUR_MS);          // minutes to hours
  if (x < 0.8) return 1 + r.int(60 * DAY_MS);           // days
  if (x < 0.95) return 1 + r.int(3 * Y);                // months to years
  return 1 + r.int(30 * Y);                             // decades
}
function phoneOffset(r) {
  return r.pick([0, 0, -HOUR_MS, -DAY_MS, -Y, DAY_MS / 2, 2 * DAY_MS, 10 * Y, -30 * Y, 14 * Y,
    Math.floor(r.range(-5, 5) * Y)]);
}

// one random sequence: { t0, born, ops }
export function genSeq(r) {
  const t0 = AGING_EPOCH_MS + Math.floor(r.range(0, 3 * Y));
  const born = t0 + r.int(60000);
  const ops = [{ op: 'read', page: false }];
  const n = 15 + r.int(26);
  for (let i = 0; i < n; i++) {
    const x = r();
    if (x < 0.38) ops.push({ op: 'read', page: r() < 0.3 });
    else if (x < 0.58) ops.push({ op: 'adv', ms: advMs(r) });
    else if (x < 0.68) ops.push({ op: 'phone', offsetMs: phoneOffset(r) });
    else if (x < 0.78) ops.push({ op: 'net', on: r() < 0.6 });
    else if (x < 0.85) ops.push({ op: 'restart' });
    else if (x < 0.91) {
      ops.push({ op: 'skew', ms: r.pick([0, 0, -30000, 30000, -10 * 60000, 10 * 60000, -2 * HOUR_MS, -12 * HOUR_MS, 6 * HOUR_MS,
        -2 * DAY_MS, -3 * DAY_MS, 3 * DAY_MS, 40 * Y]) });
    }
    else ops.push({ op: 'tamper', kind: r.pick(TAMPERS), pick: r() });
  }
  ops.push({ op: 'skew', ms: 0 }, { op: 'net', on: true }, { op: 'read', page: false }, { op: 'adv', ms: 10 * 60000 },
    { op: 'read', page: false });
  return { t0, born, ops };
}

// the oldest he can really be at true time t, or at the latest network time the server applied (a Date that ran ahead
// and was confirmed is believed: the network is the only time there is). A0: his age on day 0 by the owner's birthday
export const realMax = (t, born, A0 = ageAtDay0(born, OWNER_BIRTHDAY)) => Math.max(A0, A0 + (t + PMAX_SLACK_MS - born) / YEAR_MS);

// one tamper on the files (a copy; the snapshots stay as they were) -> the new files, or null when there was nothing to do
export function tamper(files, op, snaps) {
  const f = clone(files);
  const k = op.kind;
  if (k === 'hwUp' || k === 'hwLow') { if (!f.ledger || !f.ledger.hw) return null; f.ledger.hw.P = k === 'hwUp' ? 60 : 22; }
  else if (k === 'selfUp') { if (!f.self.agingHw) return null; f.self.agingHw.P = 40; }
  else if (k === 'lose') { if (!f.ledger) return null; f.ledger = null; }
  else if (k === 'oldLedger' || k === 'oldSelf') {
    if (!snaps.length) return null;
    const s = snaps[Math.floor(op.pick * snaps.length)];
    if (k === 'oldLedger') { if (!s.ledger) return null; f.ledger = clone(s.ledger); } else f.self = clone(s.self);
  } else if (k === 'genesisA0') { if (!f.ledger) return null; f.ledger.genesis.A0 = 22.9; }
  else if (k === 'chainEdit') {
    if (!f.ledger || !f.ledger.chain.length) return null;
    f.ledger.chain[Math.floor(op.pick * f.ledger.chain.length)].P += 0.5;
  } else if (k === 'selfClock2060' || k === 'clockPage') f.self.clock = { ...(f.self.clock || {}), maxSeenMs: Y2060 };
  else if (k === 'selfTwo') {
    if (!f.self.agingHw) return null;
    f.self.clock = { ...(f.self.clock || {}), maxSeenMs: Y2060 };
    f.self.agingHw.P = 40;
  } else if (k === 'ledgerChain') { if (!f.ledger) return null; f.ledger = faked(f.ledger); }
  else if (k === 'agedUp') { if (!f.ledger) return null; f.ledger.aged = { ...(f.ledger.aged || {}), skinTextureFace: 5 }; }
  else return null;
  return f;
}
// a chain that ends in one entry dated 2060 with P 55, hashed afresh (anyone can: the hashes are not secret)
const faked = (ledger) => append(clone(ledger), { at: isoOf(Y2060), kind: 'tick', P: 55, clockMs: Y2060 });
// the papers bundle a one-shot tamper brings with the next read (a restore), or null
export function papersOf(files, op, snaps) {
  const k = op.kind;
  if (k === 'papersOld') {
    if (!snaps.length) return null;
    const s = snaps[Math.floor(op.pick * snaps.length)];
    return { aging: clone(s.ledger), self: clone(s.self) };
  }
  if (!files.ledger || !files.self.agingHw) return null;
  if (k === 'papersFake') {
    return { aging: { ...clone(files.ledger), hw: { ...files.ledger.hw, P: 40 } },
      self: { ...clone(files.self), clock: { maxSeenMs: Y2060, trustedMs: Y2060 }, agingHw: { ...files.self.agingHw, P: 40 } } };
  }
  if (k === 'papersChain') return { aging: faked(files.ledger) };
  return null;
}

// run a sequence -> { trace, files, violations }. trace: one row per read [Pvis, P, Pmax, pending, diary kinds].
export function runSeq(seq, { curves, curvesSha, read = readAge }) {
  let trueMs = seq.t0;
  let offset = 0;
  let skew = 0;
  let netOn = true;
  let run = { net: null, pending: null };
  const A0S = ageAtDay0(seq.born, OWNER_BIRTHDAY);
  let netHi = -Infinity;
  let damaged = false;
  let pageOnce = null;
  let papersOnce = null;
  let wroteHi = -Infinity;
  const snaps = [];
  let tampers = 0;
  let files = { ledger: null, self: { born: { at: isoOf(seq.born), from: 'first words' }, clock: { maxSeenMs: seq.born, trustedMs: seq.t0 } } };
  let pageCache = null;
  let runner = null;
  let last = null;
  const trace = [];
  const violations = [];
  for (const op of seq.ops) {
    if (op.op === 'adv') trueMs += op.ms;
    else if (op.op === 'phone') offset = op.offsetMs;
    else if (op.op === 'net') netOn = op.on;
    else if (op.op === 'restart') run = { net: null, pending: null };
    else if (op.op === 'skew') skew = damaged && Math.abs(op.ms) > DAY_MS ? 0 : op.ms;
    else if (op.op === 'tamper') {
      // a Date more than a day off (or one now more than a day behind the latest applied) is a fault of its own
      const off = (e, d) => Math.abs(e) > DAY_MS || d < netHi - DAY_MS;
      if (damaged || off(skew, trueMs + skew) || (run.net && off(run.net.dateMs - run.net.at, run.net.dateMs + trueMs - run.net.at))) continue;
      if (op.kind === 'pageUp') { pageOnce = 40; damaged = true; tampers++; continue; }
      if (op.kind === 'papersOld' || op.kind === 'papersFake' || op.kind === 'papersChain') {
        const p = papersOf(files, op, snaps);
        if (p) { papersOnce = p; damaged = true; tampers++; }
        continue;
      }
      const f = tamper(files, op, snaps);
      if (f) {
        files = f; damaged = true; tampers++;
        if (op.kind === 'clockPage') pageOnce = 40;
      }
    } else if (op.op === 'read') {
      if (netOn) run.net = { dateMs: Math.floor((trueMs + skew) / 1000) * 1000, at: trueMs };
      const net = run.net ? { dateMs: run.net.dateMs, sinceMs: trueMs - run.net.at } : null;
      const page = pageOnce != null ? { P: pageOnce } : op.page && pageCache != null ? { P: pageCache } : null;
      pageOnce = null;
      const papers = papersOnce;
      papersOnce = null;
      const res = read({ ledger: files.ledger, self: files.self, page, papers },
        { wallMs: trueMs + offset, net, datePending: run.pending, curves, curvesSha,
          restore: papers ? { confirmOlderBorn: false } : undefined });
      run.pending = res.datePending ?? null;
      // a Date the code turns down (its time taken too long ago, or held as far ahead) is not applied: it neither
      // repairs nor bounds
      const dated = !!res.dateApplied;
      if (dated) netHi = Math.max(netHi, netOf(net));
      if (res.wrote) files = { ledger: res.files.ledger, self: res.files.self };
      if (res.wrote && dated) { damaged = false; snaps.push(clone(files)); }
      const shown = res.Pvis;
      trace.push([shown, res.P, res.Pmax, res.pending, res.diary.map(d => d.kind).join(',')]);
      const cap = realMax(Math.max(trueMs, netHi), seq.born, A0S);
      if (shown != null) {
        if (last != null && shown < last) violations.push({ at: trace.length - 1, why: 'server Pvis went down', from: last, to: shown });
        if (shown > cap + 1e-12) violations.push({ at: trace.length - 1, why: 'shown older than real age', shown, cap });
        last = shown;
        pageCache = pageCache == null ? shown : Math.max(pageCache, shown);
      }
      // what the server wrote: never below what it wrote before, never above real age
      if (res.wrote && files.ledger) {
        const w = files.ledger.hw.P;
        if (w < wroteHi) violations.push({ at: trace.length - 1, why: 'record written lower', from: wroteHi, to: w });
        if (w > cap + 1e-12) violations.push({ at: trace.length - 1, why: 'record written older than real age', w, cap });
        wroteHi = Math.max(wroteHi, w);
        // an aged amount never above 1.15 x its curve (a day of clock slack allowed)
        for (const [k, v] of Object.entries(files.ledger.aged || {})) {
          if (v > LIFE_MAX * amount(curves, k, cap + DAY_MS / YEAR_MS, A0S) + 1e-12) violations.push({ at: trace.length - 1, why: 'aged above its curve', k, v });
        }
      }
      // the closed-app runner reads the files the same way (no Date of its own, never writing) and holds its highest
      const rv = read({ ledger: files.ledger, self: files.self }, { wallMs: trueMs + offset, net: null, curves, curvesSha }).Pvis;
      if (rv != null) {
        if (rv > cap + 1e-12) violations.push({ at: trace.length - 1, why: 'runner read older than real age', rv, cap });
        runner = Math.max(runner ?? rv, rv);
      }
      if (pageCache != null && pageCache > cap + 1e-12) violations.push({ at: trace.length - 1, why: 'page older than real age' });
    }
  }
  return { trace, files, violations, trueMs, netHi, tampers };
}
