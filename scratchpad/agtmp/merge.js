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

