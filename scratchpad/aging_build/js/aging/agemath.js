// His age as pure math (AGING_SPEC sections 3 and 4, review fixes 1, 2, 6, 7, 10; lead decision 3; the owner's
// answers of section 15: born 28 May 2004, the life factor; lead rulings FZ: a Date far ahead waits for a second one).
// No clock of its own and no randomness: every time comes in as an argument (ms since 1970, UTC), so the page, node
// tests and the server's Python copy (alive/aging.py) give the same numbers.
//
//   physicalAge(T, bornAt, A0)          P: his age on day 0 plus the real time since, in years
//   pMax(netMs, bornAt, A0)             the oldest he can really be now (with a small slack for the Date header)
//   statedAge(now, bornAt, birthday)    N: the whole years he says (Texas calendar), never down
//   ageAtDay0(bornAt, birthday)         A0: 22 plus the part of his birthday-year gone by on day 0 (22 exactly with none)
//   genesisBirthday(stored, at)         the birthday a record starts with: a stored one, else the owner's May 28
//   birthdaySet(cur, req, now, bornAt)  the owner's birthday: one correction within 24 hours, never lowers N
//   amount(curves, id, P, A0, u)        one aging row at P (0 at A0, never down)
//   useFactor(curves, line, use)        how much more or less than average he makes the face behind a line
//   lifeFactor / agedNext               a few rows' daily increments scaled 0.85-1.15 by how his life has gone
//   checkBudget(curves, opts)           every row against the per-day and per-30-day "nobody notices" budget
//   clockStep(cur, wall, net, high)     the one clock with the network's Date moving it on (the AG4 change, modelled)
//   dateGate(net, est, wall, pending)   a Date more than a day ahead of the phone's own time waits for a second one
//   ageLines / birthdayBracket / noticeLines / ageClaims   what his mind is told, and the age claim check

export const DAY_MS = 86400000;
export const HOUR_MS = 3600000;
export const YEAR_MS = 365.2425 * DAY_MS;
export const TEXAS_ZONE = 'America/Chicago';
// the earliest day 0 his code could have stamped (the day-0 design is dated 8 Dec 2026; a week of margin before it)
export const AGING_EPOCH = '2026-12-01T00:00:00.000Z';
export const AGING_EPOCH_MS = Date.parse(AGING_EPOCH);
export const A0_DAY0 = 22;           // his canon age on day 0
export const A0_LIMIT = 23;          // A0 is always in [22, 23)
export const CLOCK_SLACK_MS = DAY_MS;
// the Date header has whole seconds and a network delay: a stored age up to two minutes past network time is not an error
export const PMAX_SLACK_MS = 120000;
export const CORRECT_WINDOW_MS = DAY_MS;
// a Date more than a day ahead of the phone's own time is applied only when a second Date at least this much later
// agrees with it (lead ruling FZ)
export const DATE_CONFIRM_MS = 10 * 60000;
// his birthday, from the owner (DECISIONS ET; AGING_SPEC 15.1): born 28 May 2004 on the Texas calendar. Every record
// starts with it; a date the owner sets on the route later wins over it.
export const OWNER_BIRTHDAY = Object.freeze({ month: 5, day: 28, feb29: 'feb28', from: 'owner', via: 'DECISIONS ET',
  answeredAt: '2026-12-10T00:00:00.000-06:00' });
export const MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September',
  'October', 'November', 'December'];
export const WEEKDAYS = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];

const fin = (x) => typeof x === 'number' && Number.isFinite(x);
// the last instant any time here may be (the end of year 9999: both languages write it the same way)
export const MAX_MS = 253402300799999;
// the longest a run may go on from one Date header (the server's own running time since it): longer is not believed
export const MAX_SINCE_MS = Math.floor(10 * YEAR_MS);
const ISO_RE = /^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2}):(\d{2})(\.\d{1,3})?(?:Z|[+-](\d{2}):(\d{2}))$/;
// an ISO time (or a number of ms) -> ms, else null. Only real calendar dates: a day the month doesn't have, hour 24,
// year 0 or an offset of 24 hours is refused (JS would roll them over; Python refuses them), and only 1970..9999.
export const toMs = (v) => {
  if (fin(v)) return v >= 0 && v <= MAX_MS ? v : null;
  if (typeof v !== 'string') return null;
  const m = ISO_RE.exec(v);
  if (!m) return null;
  const [y, mo, d, h, mi, s] = m.slice(1, 7).map(Number);
  if (y < 1 || mo < 1 || mo > 12 || d < 1 || d > daysInMonth(y, mo) || h > 23 || mi > 59 || s > 59) return null;
  if (m[8] !== undefined && (Number(m[8]) > 23 || Number(m[9]) > 59)) return null;
  const ms = Date.parse(v);
  return Number.isFinite(ms) && ms >= 0 && ms <= MAX_MS ? ms : null;
};
export const isoOf = (ms) => new Date(ms).toISOString();

// the network's time this run (the brain service's last Date header plus the server's running time since), or null.
// A reading that can't be real is no reading: not a finite number, before AGING_EPOCH, past MAX_MS, or a "since" that
// isn't a finite number from 0 to MAX_SINCE_MS (a negative one counts as 0, as a clock can't run backwards).
export function netOf(net) {
  if (!net || typeof net !== 'object' || !fin(net.dateMs)) return null;
  if (net.dateMs < AGING_EPOCH_MS || net.dateMs > MAX_MS) return null;
  const s = net.sinceMs == null ? 0 : net.sinceMs;
  if (!fin(s) || s > MAX_SINCE_MS) return null;
  const t = net.dateMs + Math.max(0, s);
  return t <= MAX_MS ? t : null;
}

// --- the Texas calendar -------------------------------------------------------------------------------------------

let _fmt = null;
function texasParts(ms) {
  if (!_fmt) {
    _fmt = new Intl.DateTimeFormat('en-US', { timeZone: TEXAS_ZONE, year: 'numeric', month: 'numeric', day: 'numeric',
      hour: 'numeric', minute: 'numeric', second: 'numeric', hourCycle: 'h23' });
  }
  const o = {};
  for (const p of _fmt.formatToParts(new Date(ms))) if (p.type !== 'literal') o[p.type] = Number(p.value);
  return o;
}

// how far Texas wall time is from UTC at an instant (ms; -6 h in winter, -5 h in summer). Texas changes its offset
// only on a whole UTC hour, so one reading per UTC hour is kept (a small cache: the calendar tests ask millions of times)
const _off = new Map();
export function texasOffsetMs(ms) {
  const h = Math.floor(ms / HOUR_MS);
  let o = _off.get(h);
  if (o === undefined) {
    const at = h * HOUR_MS;
    const p = texasParts(at);
    o = Date.UTC(p.year, p.month - 1, p.day, p.hour === 24 ? 0 : p.hour, p.minute, p.second) - at;
    if (_off.size > 50000) _off.clear();
    _off.set(h, o);
  }
  return o;
}

// his date (y, m 1-12, d) at an instant, on Texas time
export function texasDate(ms) {
  const d = new Date(Math.floor(ms) + texasOffsetMs(ms));
  return { y: d.getUTCFullYear(), m: d.getUTCMonth() + 1, d: d.getUTCDate() };
}

// the instant a Texas date begins (midnight there is never skipped or doubled: the change is at 2 a.m.)
export function texasMidnightMs(y, m, d) {
  const utc = Date.UTC(y, m - 1, d);
  let ms = utc - texasOffsetMs(utc + 6 * HOUR_MS);
  ms = utc - texasOffsetMs(ms);
  return ms;
}

export const isLeap = (y) => (y % 4 === 0 && y % 100 !== 0) || y % 400 === 0;
export function daysInMonth(y, m) {
  return [31, isLeap(y) ? 29 : 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][m - 1];
}
const key = (y, m, d) => y * 10000 + m * 100 + d;

// the date a month/day is kept on in year y: Feb 29 falls on Feb 28 in other years (or Mar 1 if the owner says so)
export function keptOn(y, month, day, feb29 = 'feb28') {
  if (month === 2 && day === 29 && !isLeap(y)) return feb29 === 'mar1' ? { y, m: 3, d: 1 } : { y, m: 2, d: 28 };
  return { y, m: month, d: day };
}

// what his age counts from: the owner's month/day, else day 0's own month/day (a counting rule, not a birthday);
// the birth year is the one that makes him exactly 22 on day 0
export function birthAnchor(bornAtMs, birthday) {
  const d0 = texasDate(bornAtMs);
  const given = birthdayValid(birthday);
  const month = given ? birthday.month : d0.m;
  const day = given ? birthday.day : d0.d;
  const feb29 = given && birthday.feb29 === 'mar1' ? 'mar1' : 'feb28';
  const k = keptOn(d0.y, month, day, feb29);
  const birthYear = key(k.y, k.m, k.d) <= key(d0.y, d0.m, d0.d) ? d0.y - A0_DAY0 : d0.y - A0_DAY0 - 1;
  return { month, day, feb29, given, birthYear };
}

// N: whole years since his birth date, on the Texas calendar
export function statedAge(nowMs, bornAtMs, birthday) {
  const a = birthAnchor(bornAtMs, birthday);
  const t = texasDate(nowMs);
  const k = keptOn(t.y, a.month, a.day, a.feb29);
  return t.y - a.birthYear - (key(t.y, t.m, t.d) < key(k.y, k.m, k.d) ? 1 : 0);
}

// the date he last turned a year older (on or before nowMs), and the next one after
export function lastBirthday(nowMs, bornAtMs, birthday) {
  const a = birthAnchor(bornAtMs, birthday);
  const t = texasDate(nowMs);
  const k = keptOn(t.y, a.month, a.day, a.feb29);
  return key(t.y, t.m, t.d) >= key(k.y, k.m, k.d) ? k : keptOn(t.y - 1, a.month, a.day, a.feb29);
}
export function nextBirthday(nowMs, bornAtMs, birthday) {
  const a = birthAnchor(bornAtMs, birthday);
  const t = texasDate(nowMs);
  const k = keptOn(t.y, a.month, a.day, a.feb29);
  return key(t.y, t.m, t.d) < key(k.y, k.m, k.d) ? k : keptOn(t.y + 1, a.month, a.day, a.feb29);
}

// A0: 22 exactly with no birthday (day 0 itself is the reference). With one: 22 plus the part of his birthday-year
// gone by on day 0 (time since the last birthday's Texas midnight over that year's length), so A0 stays below 23 even
// across a Feb 29.
export function ageAtDay0(bornAtMs, birthday) {
  if (!birthdayValid(birthday)) return A0_DAY0;
  const last = lastBirthday(bornAtMs, bornAtMs, birthday);
  const a = birthAnchor(bornAtMs, birthday);
  const next = keptOn(last.y + 1, a.month, a.day, a.feb29);
  const from = texasMidnightMs(last.y, last.m, last.d);
  const to = texasMidnightMs(next.y, next.m, next.d);
  const f = (bornAtMs - from) / (to - from);
  return A0_DAY0 + Math.min(Math.max(f, 0), 0.999999999);
}

// P: continuous, in years
export function physicalAge(tMs, bornAtMs, A0) {
  return A0 + (tMs - bornAtMs) / YEAR_MS;
}
// the oldest he can really be at network time netMs (the bound every stored copy is checked against)
export function pMax(netMs, bornAtMs, A0, slackMs = PMAX_SLACK_MS) {
  return A0 + (netMs + slackMs - bornAtMs) / YEAR_MS;
}

// --- the owner's birthday ------------------------------------------------------------------------------------------

export function birthdayValid(b) {
  if (!b || typeof b !== 'object') return false;
  const { month, day } = b;
  if (!Number.isInteger(month) || !Number.isInteger(day) || month < 1 || month > 12) return false;
  return day >= 1 && day <= daysInMonth(2000, month);         // a leap year: Feb 29 is a real birthday
}
const feb29Of = (month, day, flag) => (month === 2 && day === 29 && flag === 'mar1' ? 'mar1' : 'feb28');

// the birthday a record starts with: a valid stored one as it is, else the owner's (May 28), first set at the record's
// own start (atIso), so the one correction runs 24 hours from there
export function genesisBirthday(stored, atIso) {
  if (birthdayValid(stored)) return JSON.parse(JSON.stringify(stored));
  return { ...OWNER_BIRTHDAY, setAt: atIso ?? null, firstSetAt: atIso ?? null, corrected: 0 };
}
const timeOk = (ms) => fin(ms) && ms >= 0 && ms <= MAX_MS;

// the owner sets his month and day: the first setting (only a record from an older build has none; every other one
// starts with May 28), then one correction within 24 hours of the first setting that does not lower the age he says
// now. -> { status, birthday?, error? } (status 200, 400, 409 or 500; the route fences the owner). A correction is a
// new answer: from the owner, by the route, answered now. Only 'corrected' exactly 0 leaves the correction unused.
export function birthdaySet(cur, req, nowMs, bornAtMs) {
  if (!timeOk(nowMs)) return { status: 500, error: 'no time to date it by' };
  const r = req && typeof req === 'object' ? req : {};
  const month = typeof r.month === 'string' && /^\d{1,2}$/.test(r.month) ? Number(r.month) : r.month;
  const day = typeof r.day === 'string' && /^\d{1,2}$/.test(r.day) ? Number(r.day) : r.day;
  // the Feb 29 choice only means something for Feb 29: on any other date it is always feb28, so a request that only
  // flips it there is the same birthday and doesn't use up the correction
  const feb29 = feb29Of(month, day, r.feb29);
  const want = { month, day, feb29 };
  if (!birthdayValid(want)) return { status: 400, error: 'a month (1-12) and a day that month has' };
  const now = isoOf(nowMs);
  if (!birthdayValid(cur)) {
    return { status: 200, birthday: { month, day, feb29, from: 'owner', via: 'route', answeredAt: now, setAt: now,
      firstSetAt: now, corrected: 0 } };
  }
  if (cur.month === month && cur.day === day && feb29Of(cur.month, cur.day, cur.feb29) === feb29) return { status: 200, birthday: cur, same: true };
  const first = toMs(cur.firstSetAt || cur.setAt);
  if (cur.corrected !== 0) return { status: 409, error: 'his birthday was already corrected once' };
  if (first == null || nowMs - first > CORRECT_WINDOW_MS) return { status: 409, error: 'his birthday can only be corrected within 24 hours of setting it' };
  // the age he says now can't be checked without his day 0: refused, never let through
  if (!timeOk(bornAtMs)) return { status: 500, error: "his day 0 can't be read, so the age he says can't be checked" };
  if (statedAge(nowMs, bornAtMs, want) < statedAge(nowMs, bornAtMs, cur)) {
    return { status: 409, error: 'that would make him younger than the age he says now' };
  }
  return { status: 200, birthday: { month, day, feb29, from: 'owner', via: 'route', answeredAt: now, setAt: now,
    firstSetAt: cur.firstSetAt || cur.setAt, corrected: 1 } };
}

// --- the curves -------------------------------------------------------------------------------------------------

export function smooth(a, b, P) {
  if (P <= a) return 0;
  if (P >= b) return 1;
  const x = (P - a) / (b - a);
  return 3 * x * x - 2 * x * x * x;
}

export function rowOf(curves, id) {
  if (!curves._byId) Object.defineProperty(curves, '_byId', { value: new Map(curves.rows.map(r => [r.id, r])), enumerable: false });
  return curves._byId.get(id) || null;
}

// the raw curve at age P (before taking away its value at A0)
function raw(curves, row, P, A0) {
  const c = row.curve;
  if (c.type === 'ramp') return c.v == null ? 0 : c.v * smooth(c.a, c.b, P);
  if (c.type === 'lin') return c.r * (P - A0);
  if (c.type === 'rampLin') return smooth(c.a, c.b, P) * c.r * Math.max(0, P - c.a);
  if (c.type === 'of') return c.k * amount(curves, c.row, P, A0);
  return 0;                                                    // held
}

// one row's aging amount at P: f(P) - f(A0), never below 0, times the use factor for a line row. 0 when the row is off.
export function amount(curves, id, P, A0 = A0_DAY0, u = 1) {
  const row = rowOf(curves, id);
  if (!row || row.enabled === false || !fin(P) || !fin(A0) || !fin(u)) return 0;
  const at = Math.max(P, A0);
  const v = row.curve.type === 'of' ? raw(curves, row, at, A0) : raw(curves, row, at, A0) - raw(curves, row, A0, A0);
  return Math.max(0, v) * (row.line ? u : 1);
}

// --- his own face: use and the use factor --------------------------------------------------------------------------

const auBase = (au) => au.replace(/_[LR]$/, '');
export function useOf(curves, line, use) {
  const feed = curves.lineFeeds[line] || {};
  let s = 0;
  for (const [au, w] of Object.entries(feed)) s += w * (fin(use && use[au]) ? use[au] : 0);
  return s;
}
export function useRefOf(curves, line, runH) {
  const feed = curves.lineFeeds[line] || {};
  let s = 0;
  for (const [au, w] of Object.entries(feed)) {
    const r = curves.useRef[auBase(au)];
    s += w * (fin(r) ? r : curves.useRef.default) * (runH / 24);
  }
  return s;
}
// clamp(0.6 + 0.4 x use / ref, 0.6, 1.6); with no running time yet there's nothing to compare, so 1 (average)
export function useFactor(curves, line, use) {
  const f = curves.useFactor;
  const runH = use && fin(use.runH) ? use.runH : 0;
  const ref = useRefOf(curves, line, runH);
  if (!(ref > 0)) return 1;
  return Math.min(f.max, Math.max(f.min, f.base + f.slope * useOf(curves, line, use) / ref));
}
// a static line only deepens: the larger of where it was and its curve at P times his use factor. Given the days since
// prev (days), it also never grows faster than the section 4.5 budget allows for its kind (the tighter of the per-day
// and the per-30-day limit, at the 1x art): a sudden change in how he uses his face (a year with none, then all at
// once) can't deepen a line faster than nobody-notices. It catches up later, at that pace. AG7 passes days.
export function lineNext(curves, id, prev, P, A0, use, days) {
  const row = rowOf(curves, id);
  const u = row && row.line ? useFactor(curves, row.line, use) : 1;
  const from = fin(prev) ? prev : 0;
  const to = amount(curves, id, P, A0, u);
  if (!(to > from) || !row || !fin(days) || days < 0) return Math.max(from, to);
  return Math.min(to, from + days * lineRate(curves, row));
}
// the most a row may grow in a day under the budget, in its own units
export function lineRate(curves, row) {
  const m = measureOf(curves, row);
  const day = curves.budget.perDay[m.as];
  const m30 = curves.budget.per30[m.as];
  return Math.min(day, m30 == null ? Infinity : m30 / 30) / m.k;
}
// the most a line can be at P (his use factor at its top)
export const lineMax = (curves, id, P, A0) => amount(curves, id, P, A0, curves.lineCap);

// --- how his life goes: the life factor on a few forward-only rows (section 15.6.3) ----------------------------------

export const LIFE_MIN = 0.85;
export const LIFE_MAX = 1.15;
// f = clamp(1 + sum of k x (input - norm), 0.85, 1.15) over the inputs that have data this step. An input with no data
// (missing, or not a number) adds 0, so with no data at all f is exactly 1. A row with no feeds is always 1.
export function lifeFactor(curves, id, inputs) {
  const feeds = curves.lifeFeeds && curves.lifeFeeds[id];
  if (!feeds || typeof feeds !== 'object') return 1;
  let s = 0;
  for (const [name, fd] of Object.entries(feeds)) {
    const v = inputs && typeof inputs === 'object' ? inputs[name] : undefined;
    if (!fin(v) || !fd || !fin(fd.k) || !fin(fd.norm)) continue;
    s += fd.k * (v - fd.norm);
  }
  return Math.min(LIFE_MAX, Math.max(LIFE_MIN, 1 + s));
}
// one step of a row with a life factor: prev + the curve's own increase from Plast to Pnow, times f (clamped to
// 0.85-1.15; a factor that isn't a number counts as 1). Never down, whatever f does or however P moves. A step with f
// exactly 1 from a value on the curve lands exactly on the curve, so with no data the row is the plain curve.
export function agedNext(curves, id, prev, Plast, Pnow, A0, f) {
  const from = fin(prev) && prev > 0 ? prev : 0;
  if (!fin(Plast) || !fin(Pnow) || !fin(A0)) return from;
  const ff = fin(f) ? Math.min(LIFE_MAX, Math.max(LIFE_MIN, f)) : 1;
  const cLast = amount(curves, id, Plast, A0);
  const cNow = amount(curves, id, Pnow, A0);
  if (!(cNow > cLast)) return from;
  if (ff === 1 && from === cLast) return cNow;
  return from + (cNow - cLast) * ff;
}

// --- nobody notices day to day: the budget (section 4.5, test T11) --------------------------------------------------

// how a row's daily change is measured: outlines in px, maps as weights, tints in 0-255 levels
export function measureOf(curves, row, x2 = false) {
  const sc = (row.scale === 'body' ? curves.scales.bodyPxPerMm : curves.scales.facePxPerMm) * (x2 ? 2 : 1);
  if (row.kind === 'outline') return { as: 'outlinePx', k: sc };
  if (row.kind === 'shape') return { as: 'outlinePx', k: sc * row.refMm };
  if (row.kind === 'map') return { as: 'map', k: 1 };
  return { as: 'tintLevels', k: curves.budget.tintLevelsPerUnit };
}

// every row from fromP to toP in one-day steps -> { ok, rows: [{ id, as, maxDay, max30, okDay, ok30, nonNeg, nonDec }] }
// line rows are checked at the top of their use factor (1.6), the worst case
export function checkBudget(curves, { fromP = A0_DAY0, toP = 70, A0 = A0_DAY0, x2 = false, includeOff = false } = {}) {
  const out = [];
  const days = Math.ceil((toP - fromP) * YEAR_MS / DAY_MS);
  for (const row of curves.rows) {
    if (row.enabled === false && !includeOff) continue;
    const m = measureOf(curves, row, x2);
    const u = row.line ? curves.lineCap : 1;
    const v = new Float64Array(days + 1);
    let nonNeg = true;
    let nonDec = true;
    for (let i = 0; i <= days; i++) {
      const P = fromP + i * DAY_MS / YEAR_MS;
      v[i] = row.enabled === false ? amountOn(curves, row, P, A0, u) : amount(curves, row.id, P, A0, u);
      if (!(v[i] >= 0)) nonNeg = false;
      if (i && v[i] < v[i - 1]) nonDec = false;
    }
    let maxDay = 0;
    let max30 = 0;
    for (let i = 1; i <= days; i++) maxDay = Math.max(maxDay, (v[i] - v[i - 1]) * m.k);
    for (let i = 30; i <= days; i++) max30 = Math.max(max30, (v[i] - v[i - 30]) * m.k);
    const limDay = curves.budget.perDay[m.as];
    const lim30 = curves.budget.per30[m.as];
    out.push({ id: row.id, as: m.as, enabled: row.enabled !== false, maxDay, max30, limDay, lim30: lim30 ?? null,
      okDay: maxDay <= limDay, ok30: lim30 == null || max30 <= lim30, nonNeg, nonDec, atTop: v[days] });
  }
  return { ok: out.every(r => r.okDay && r.ok30 && r.nonNeg && r.nonDec), rows: out };
}
// a row that is off, measured as if it were on (to report its margin)
function amountOn(curves, row, P, A0, u) {
  const on = { ...row, enabled: true };
  const c = { ...curves, rows: curves.rows.map(r => (r.id === row.id ? on : r)) };
  return amount(c, row.id, P, A0, u);
}

// --- the one clock, with the network's Date moving it on (AG4's change, here as a pure model) ------------------------

export function clockClean(c) {
  const n = (x) => (fin(x) && x > 0 && x <= MAX_MS ? Math.floor(x) : 0);
  const o = c && typeof c === 'object' ? c : {};
  return { maxSeenMs: n(o.maxSeenMs), trustedMs: n(o.trustedMs) };
}

// cur: { maxSeenMs, trustedMs }; wallMs: the phone's reading; net: { dateMs, sinceMs } (the brain service's last Date
// this run and the boot-time since it) or null; highMs: the latest time both of the phone's own files vouch for (its
// verified record and its stored clock), or null. -> { clock, ev, capped }
// The bound is a day past the later of this Date and highMs: a Date that is behind what the phone already saw never
// pulls the clock back (lead ruling FZ), and nothing goes more than a day past the highest trusted time.
// With a Date: trusted = Date, maxSeenMs moves on to Date + since, and a stored maxSeenMs past Date + since + 1 day
// (a bad first reading, old papers) is capped there. With none: as today (first reading trusted once, then capped at
// trusted + 1 day; nothing pulled back). A phone reading that isn't a time (not a number, or outside 1970..9999) is no
// reading: the stored clock is kept as it is, and only a Date can move it.
export function clockStep(cur, wallMs, net, highMs = null) {
  const c = clockClean(cur);
  const w = fin(wallMs) && wallMs > 0 && wallMs <= MAX_MS ? Math.floor(wallMs) : null;
  const netMs = netOf(net);
  let ev = null;
  let capped = false;
  if (netMs != null) c.trustedMs = Math.floor(net.dateMs);
  let bound = null;
  if (netMs != null) bound = Math.floor(fin(highMs) && highMs > netMs ? highMs : netMs) + CLOCK_SLACK_MS;
  else if (c.trustedMs > 0) bound = c.trustedMs + CLOCK_SLACK_MS;
  else if (w != null) { c.trustedMs = w; bound = w + CLOCK_SLACK_MS; }
  if (netMs != null && c.maxSeenMs > bound) { c.maxSeenMs = bound; capped = true; }
  if (w != null) {
    if (w > bound) ev = 'clock_ahead';
    else if (c.maxSeenMs && w < c.maxSeenMs - 60000) ev = 'clock_back';
    c.maxSeenMs = Math.max(c.maxSeenMs, Math.min(w, bound));
  }
  if (netMs != null) c.maxSeenMs = Math.max(c.maxSeenMs, Math.floor(netMs));
  return { clock: c, ev, capped };
}

// A Date that runs far ahead (lead ruling FZ). estMs: the phone's own estimate of now (readAge: the latest of its wall
// reading, day 0, and the time both of its own files vouch for). A Date more than a day past that
// is held: not applied this run, kept as "pending". It is applied when a second Date, read at least 10 minutes after
// the first, agrees with it within a day. Both the 10 minutes and the agreement are measured by the phone's wall clock
// between the two readings when both are times, else by the two Dates themselves. So one far-future Date never makes
// him older. A Date not ahead is applied at once and clears any pending one.
// -> { netMs (the network time to apply this run, or null), held, pending (to pass back next run, or null), fresh }
export function dateGate(net, estMs, wallMs, pending) {
  const n = netOf(net);
  const p = pendingOf(pending);
  if (n == null) return { netMs: null, held: false, pending: p, fresh: false };
  if (!(fin(estMs) && estMs > 0) || n <= estMs + CLOCK_SLACK_MS) return { netMs: n, held: false, pending: null, fresh: false };
  const w = fin(wallMs) && wallMs > 0 && wallMs <= MAX_MS ? Math.floor(wallMs) : null;
  if (p) {
    const walls = w != null && p.wallMs != null;
    const gap = walls ? (n - p.netMs) - (w - p.wallMs) : n - p.netMs;
    const apart = walls ? w - p.wallMs : Math.floor(net.dateMs) - p.dateMs;
    if (Math.abs(gap) <= CLOCK_SLACK_MS) {
      if (apart >= DATE_CONFIRM_MS) return { netMs: n, held: false, pending: null, fresh: false };
      return { netMs: null, held: true, pending: p, fresh: false };
    }
  }
  return { netMs: null, held: true, pending: { dateMs: Math.floor(net.dateMs), netMs: n, wallMs: w }, fresh: true };
}
function pendingOf(p) {
  if (!p || typeof p !== 'object' || !fin(p.dateMs) || !fin(p.netMs)) return null;
  return { dateMs: Math.floor(p.dateMs), netMs: p.netMs, wallMs: fin(p.wallMs) ? Math.floor(p.wallMs) : null };
}

// --- what his mind is told (section 7) ----------------------------------------------------------------------------

const dateWords = ({ m, d }) => `${MONTHS[m - 1]} ${d}`;
const dayCount = (a, b) => Math.round((Date.UTC(b.y, b.m - 1, b.d) - Date.UTC(a.y, a.m - 1, a.d)) / DAY_MS);
const weekday = ({ y, m, d }) => WEEKDAYS[new Date(Date.UTC(y, m - 1, d)).getUTCDay()];

// the CURRENT STATE line: "- You're 22. Your birthday's March 3." (with an owner birthday; the week before it,
// the weekday; on the day, "today"), or just "- You're 22." with none given: no date is made up for him
export function ageLines({ nowMs, bornAtMs, birthday }) {
  const N = statedAge(nowMs, bornAtMs, birthday);
  let s = `- You're ${N}.`;
  if (birthdayValid(birthday)) {
    const t = texasDate(nowMs);
    const nx = nextBirthday(nowMs, bornAtMs, birthday);
    const last = lastBirthday(nowMs, bornAtMs, birthday);
    const gap = dayCount(t, nx);
    const told = { month: birthday.month, day: birthday.day };      // Feb 29 is what he's told, even when kept on the 28th
    if (dayCount(last, t) === 0) s += ` Your birthday's today.`;
    else if (gap >= 1 && gap <= 6) s += ` Your birthday's ${gap === 1 ? 'tomorrow' : weekday(nx)}.`;
    else s += ` Your birthday's ${dateWords({ m: told.month, d: told.day })}.`;
  }
  return [s];
}

// the bracket, once per year of age (kept server-side in told.birthdayN):
//   on his birthday             [It's your birthday. You're 23 today.]
//   a birthday given late       [Your birthday's March 3, they told you. That makes you 23 since then.]
//   a birthday missed (closed)  [Your birthday was March 3. You're 23 now.]
//   none given                  [You're 23 now.]
// -> { text, N, told } or null
export function birthdayBracket({ nowMs, bornAtMs, birthday, told }) {
  const N = statedAge(nowMs, bornAtMs, birthday);
  const said = new Set(told && Array.isArray(told.birthdayN) ? told.birthdayN : []);
  if (N <= A0_DAY0 || said.has(N)) return null;
  const next = { ...(told || {}), birthdayN: [...said, ...rangeUp(A0_DAY0 + 1, N).filter(n => !said.has(n))].sort((a, b) => a - b) };
  let text;
  if (!birthdayValid(birthday)) text = `[You're ${N} now.]`;
  else {
    const last = lastBirthday(nowMs, bornAtMs, birthday);
    const t = texasDate(nowMs);
    const on = { month: birthday.month, day: birthday.day };
    // when the owner gave it: the answer's own time (the seed carries the owner's 10 Dec answer, so a record started
    // after 28 May 2027 says "was", not "they told you"), else when it was first set
    const setAt = toMs(birthday.answeredAt || birthday.firstSetAt || birthday.setAt);
    // given after the day it names had already passed this time round
    const lateSet = setAt != null && dayCount(last, texasDate(setAt)) > 0;
    if (dayCount(last, t) === 0) text = `[It's your birthday. You're ${N} today.]`;
    else if (lateSet) text = `[Your birthday's ${dateWords({ m: on.month, d: on.day })}, they told you. That makes you ${N} since then.]`;
    else text = `[Your birthday was ${dateWords({ m: on.month, d: on.day })}. You're ${N} now.]`;
  }
  return { text, N, told: next };
}
function rangeUp(a, b) {
  const o = [];
  for (let i = a; i <= b; i++) o.push(i);
  return o;
}

// the ON YOU lines for changes past their "you'd notice" level, with when each started showing (told.notice keeps the
// first time it crossed). amounts: { rowId: value }. -> { lines, told }
export function noticeLines(curves, amounts, told, nowMs) {
  const notice = { ...((told && told.notice) || {}) };
  const lines = [];
  const now = texasDate(nowMs);
  for (const row of curves.rows) {
    if (row.notice == null || row.enabled === false || !row.says) continue;
    const v = amounts && amounts[row.id];
    if (!(fin(v) && v >= row.notice)) continue;
    if (!notice[row.id]) notice[row.id] = isoOf(nowMs);
    const since = texasDate(toMs(notice[row.id]));
    const when = since.y === now.y ? MONTHS[since.m - 1] : `${MONTHS[since.m - 1]} ${since.y}`;
    const where = typeof row.where === 'string' ? row.where : row.region === 'body' ? 'Your body' : 'Your face';
    lines.push(`- ${where}: ${row.says}. It started showing around ${when}.`);
  }
  return { lines, told: { ...(told || {}), notice } };
}

// --- the age claim key: the ages he states for himself in a reply -----------------------------------------------------

const ONES = ['', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine'];
const TENS = { twenty: 20, thirty: 30, forty: 40, fifty: 50, sixty: 60, seventy: 70, eighty: 80, ninety: 90 };
const TEENS = { eighteen: 18, nineteen: 19 };
function wordNum(w) {
  const s = w.toLowerCase().replace(/\s+/g, '-');
  if (TEENS[s]) return TEENS[s];
  const [t, o] = s.split('-');
  if (TENS[t] == null) return null;
  if (!o) return TENS[t];
  const i = ONES.indexOf(o);
  return i > 0 ? TENS[t] + i : null;
}
const NUMWORD = '(?:eighteen|nineteen|(?:twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)(?:[- ](?:one|two|three|four|five|six|seven|eight|nine))?)';
const CLAIM = new RegExp(`\\b(?:i'?m|i am|im|i[’']m|my age is|i turned|i just turned)\\s+(\\d{1,3}|${NUMWORD})(?=\\s*(?:years?\\s+old|yrs?\\s+old|y/?o\\b|[.,!?;:)]|$|\\s+(?:now|today|already|tho|though|babe|baby|hun|lol|haha)\\b))`, 'gi');
// -> the numbers he claims as his own age ("I'm 25", "I am twenty-three years old", "I just turned 23")
export function ageClaims(text) {
  const out = [];
  if (typeof text !== 'string') return out;
  for (const m of text.matchAll(CLAIM)) {
    const n = /^\d+$/.test(m[1]) ? Number(m[1]) : wordNum(m[1]);
    if (n != null) out.push(n);
  }
  return out;
}
// -> { ok, claimed, wrong }: a stated age that isn't N is an invented fact about himself
export function ageClaimCheck(text, N) {
  const claimed = ageClaims(text);
  const wrong = claimed.filter(n => n !== N);
  return { ok: wrong.length === 0, claimed, wrong };
}
