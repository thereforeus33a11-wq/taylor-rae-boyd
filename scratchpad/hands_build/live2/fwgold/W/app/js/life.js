// Taylor's life clock: the phone's own clock and time zone, his Texas clock (his hours and his energy run on it: a
// night owl), the day parts, and the wants kept as honest numbers. Nothing here invents a schedule, an errand or a
// place: what he is "doing" is only what he is really doing in this app, and where he is, is their phone. The house
// rule (quiet hours) belongs to the owner and runs on the phone's clock; resting is his own choice.

const clamp = (n, a = 0, b = 100) => Math.max(a, Math.min(b, n));
const WD = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
const WDL = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
const MO = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
const MOL = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October',
  'November', 'December'];
const MIN = 60e3, HOUR = 3.6e6;
// his rest: at most an hour; a number over 120 is seconds (his <wait> runs in seconds)
export const REST_MAX_MIN = 60, REST_SECONDS_OVER = 120;

// The phone's own zone (whatever the phone is set to). Date's local getters use the same zone.
export function phoneZone() {
  try { return Intl.DateTimeFormat().resolvedOptions().timeZone || 'UTC'; } catch (e) { return 'UTC'; }
}

export function clock(now = Date.now()) {
  const d = new Date(now);
  const h = d.getHours(), m = d.getMinutes();
  const hour = h + m / 60 + d.getSeconds() / 3600;
  const h12 = h % 12 === 0 ? 12 : h % 12;
  const label = `${WD[d.getDay()]} ${MO[d.getMonth()]} ${d.getDate()} · ${h12}:${String(m).padStart(2, '0')} ${h < 12 ? 'AM' : 'PM'}`;
  return { hour, label, weekday: WDL[d.getDay()], date: `${MOL[d.getMonth()]} ${d.getDate()}`, tz: phoneZone(),
    daypart: daypart(hour), texas: texasClock(now) };
}

// the phone's zone as he reads it: "Central time", never the zone's id ("America/Chicago" reads as the city, and he'd
// go looking up its weather or file it as a person). Standard/daylight drop out; an unknown zone: "their own zone".
export function zoneLabel(tz, now = Date.now()) {
  const z = String(tz || '').trim();
  if (!z || /^(?:Etc\/)?(?:UTC|GMT|Universal|Zulu)$/i.test(z)) return 'UTC';
  try {
    const p = new Intl.DateTimeFormat('en-US', { timeZone: z, timeZoneName: 'long' }).formatToParts(new Date(now)).find(x => x.type === 'timeZoneName');
    const v = p ? String(p.value).trim() : '';
    if (/^Coordinated Universal Time$/i.test(v)) return 'UTC';
    if (v && !/\//.test(v)) {
      const t = v.replace(/\s+(?:Standard|Daylight|Summer)\s+Time$/i, ' time').replace(/\s+Time$/i, ' time');
      return /^GMT[+-]/.test(t) ? t.replace(/^GMT/, 'UTC') : t;
    }
  } catch (e) { /* an unknown zone */ }
  return 'their own zone';
}

// his clock: Texas time (America/Chicago), whatever zone the phone is in. On any error: the phone's clock.
export const TEXAS_ZONE = 'America/Chicago';
let _txFmt = null;
export function texasClock(now = Date.now()) {
  const fmt = (h, m) => `${h % 12 === 0 ? 12 : h % 12}:${String(m).padStart(2, '0')} ${h < 12 ? 'AM' : 'PM'}`;
  try {
    if (!_txFmt) _txFmt = new Intl.DateTimeFormat('en-US', { timeZone: TEXAS_ZONE, hour: 'numeric', minute: '2-digit', hourCycle: 'h23' });
    const parts = _txFmt.formatToParts(new Date(now));
    const h = Number(parts.find(p => p.type === 'hour').value) % 24, m = Number(parts.find(p => p.type === 'minute').value);
    if (!Number.isFinite(h) || !Number.isFinite(m)) throw new Error('no parts');
    const hour = h + m / 60;
    return { hour, time: fmt(h, m), daypart: daypart(hour), sameZone: phoneZone() === TEXAS_ZONE };
  } catch (e) {
    const d = new Date(now), h = d.getHours(), m = d.getMinutes();
    return { hour: h + m / 60, time: fmt(h, m), daypart: daypart(h + m / 60), sameZone: true };
  }
}

// early 05-08, morning 08-12, midday 12-17, evening 17-21, late 21-24, night 00-05
export function daypart(hour) {
  const x = ((hour % 24) + 24) % 24;
  if (x < 5) return 'night';
  if (x < 8) return 'early';
  if (x < 12) return 'morning';
  if (x < 17) return 'midday';
  if (x < 21) return 'evening';
  return 'late';
}

// his hours (Texas time): a night owl, slow in the morning and sharpest in the dead of night
export const DAYPART_WORDS = { early: 'slow and short; too early', morning: "slow and short; you'd rather not be spoken to",
  midday: 'coming around', evening: 'sharpening', late: 'sharp', night: 'at your sharpest: your hour' };

const CURVE = [[0, 85], [2, 90], [4, 70], [6, 35], [9, 25], [12, 35], [14, 50], [17, 65], [20, 78], [22, 85], [24, 85]];

export function energyFor(hour) {
  const x = ((hour % 24) + 24) % 24;
  for (let i = 1; i < CURVE.length; i++) {
    const [x1, y1] = CURVE[i];
    if (x <= x1) {
      const [x0, y0] = CURVE[i - 1];
      return y0 + (y1 - y0) * (x - x0) / (x1 - x0);
    }
  }
  return CURVE[CURVE.length - 1][1];
}

function hhmm(s) {
  const m = /^(\d{1,2}):(\d{2})$/.exec(String(s || '').trim());
  if (!m) return null;
  const h = Number(m[1]), mi = Number(m[2]);
  if (h > 23 || mi > 59) return null;
  return h * 60 + mi;
}

// The owner's quiet hours, on the phone's clock. Handles windows that wrap midnight (23:00 -> 07:00).
export function inQuietHours(house, now = Date.now()) {
  const q = house && house.quietHours;
  if (!q || !q.on) return false;
  if (house.switches && house.switches.safety === 'off') return false;   // the owner's Safety master off suspends them
  const a = hhmm(q.start), b = hhmm(q.end);
  if (a == null || b == null || a === b) return false;
  const d = new Date(now), m = d.getHours() * 60 + d.getMinutes();
  return a < b ? (m >= a && m < b) : (m >= a || m < b);
}

// (V11) plain word lists, no model calls
export const COMPLIMENT_RE = /\b(?:you(?:'re|\s+are)?\s+look(?:in'?|ing)?\s+(?:so\s+|real\s+|really\s+|hella\s+)?(?:good|hot|cute|fine|pretty|gorgeous|great|amazing|unreal)|gorgeous|stunning|pretty|fine\s+as\s+hell|cutie|love\s+(?:the|your|that)\s+(?:fringe|hair|nails|liner|eyeliner|wings?|fit|outfit|choker|boots|gloves|makeup|face)|you(?:'re|\s+are)\s+(?:so\s+|really\s+|real\s+)?(?:hot|cute|beautiful|gorgeous|sexy|pretty|fine|adorable))\b/i;
export const FLIRT_RE = /\b(?:kiss(?:es|ing)?|come\s+(?:here|over\s+here)|say\s+that\s+slower|want\s+you|need\s+you|miss(?:ed)?\s+you|thinking\s+(?:about|of)\s+you|flirt\w*|date\s+me|you(?:'re|\s+are)\s+(?:so\s+)?(?:hot|cute|sexy|fine|trouble)|babe|baby|handsome|sexy|tease|teasing|cuddle|make\s+out)\b|;\)|😘|😏|😉|🥵/i;
export const SEXUAL_RE = /\b(?:sex|sexy\s+time|fuck(?:s|ed|ing)?|horny|cock|dick|naked|nude|strip(?:ping)?|undress\w*|suck(?:ing)?|blow\s*job|cum(?:ming)?|turned\s+on|hard\s+for|wet\s+for|grind(?:ing)?|moan(?:ing)?|on\s+my\s+knees|in\s+bed\s+with|take\s+(?:it|them|these)\s+off|bend\s+(?:me|you)\s+over)\b/i;
export const NO_RE = /^\W*(?:no+|nah|nope|stop(?:\s+it)?|not\s+(?:tonight|now|in\s+the\s+mood|into\s+(?:that|it))|i'?m\s+not\s+(?:in\s+the\s+mood|into\s+(?:that|it)))\b/i;
const YES_RE = /\b(?:don'?t\s+stop|keep\s+going|(?<!\bno\s)(?<!\bany\s)more|yes)\b/i;

// the energy band as he reads it: how his head runs, never a body's day he doesn't have (no "sleepy", no "awake")
export const ENERGY_WORDS = { 'wide awake': 'sharp', fine: 'fine', low: 'low', sleepy: 'slow' };

export function defaultLife(now = Date.now()) {
  return {
    // competence: kept so saved life states load; nothing reads it any more
    // lust (V11): his wanting, 0-100; attention is his vanity hunger
    needs: { energy: Math.round(energyFor(texasClock(now).hour)), boredom: 30, attention: 40, competence: 40, whim: 35, lust: 35 },
    fatigue: 0,
    asleep: false, sleptAt: 0, wokenAt: 0, restUntil: 0,
    sleptQuiet: null,   // he dozed because of the owner's quiet hours (true) or chose a nap (false); null: an old save
    activity: 'idle', activityDetail: '', activityAt: now,
    lastTick: now, lastAddressed: 0, lastSelfStep: 0,
    lastEngaged: 0,   // last time something had his attention (talk, a result, his own step, a real activity)
    // (V11) the wanting kind: when he last flirted or got sexual out loud, when they last did, and a no from them
    flirtAt: 0, heSexualAt: 0, theySexualAt: 0, mutualAt: 0, flirtNoUntil: 0,
  };
}

const ACTIVITIES = ['idle', 'talking', 'searching', 'reading', 'writing', 'mirror', 'dozing', 'resting'];
const BUSY = new Set(['talking', 'searching', 'reading', 'writing', 'mirror']);
const num = (v, d) => (typeof v === 'number' && Number.isFinite(v) ? v : d);

export class Life {
  // state: the saved life object (store.data.life) or null. Only known keys are kept, so an old saved shape
  // (needs like hunger, places, schedules) never comes back.
  // house: () => house (the owner's rules); absent in unit tests = no quiet hours.
  constructor(state, { house } = {}) {
    const now = Date.now();
    const d = defaultLife(now), s = state && typeof state === 'object' ? state : {};
    const n = s.needs && typeof s.needs === 'object' ? s.needs : {};
    for (const k of Object.keys(d.needs)) d.needs[k] = clamp(num(n[k], d.needs[k]));
    for (const k of ['fatigue', 'sleptAt', 'wokenAt', 'restUntil', 'activityAt', 'lastTick', 'lastAddressed',
      'lastSelfStep', 'lastEngaged', 'flirtAt', 'heSexualAt', 'theySexualAt', 'mutualAt', 'flirtNoUntil']) d[k] = num(s[k], d[k]);
    d.fatigue = clamp(d.fatigue, 0, 20);
    d.asleep = !!s.asleep;
    d.sleptQuiet = typeof s.sleptQuiet === 'boolean' ? s.sleptQuiet : null;
    // a fresh page: whatever he was busy with is over; only sleep and his own rest carry across
    d.activity = d.asleep ? 'dozing' : d.restUntil > now ? 'resting' : 'idle';
    this.s = d;
    this._house = typeof house === 'function' ? house : () => house || null;
  }

  inQuietHours(now = Date.now()) { return inQuietHours(this._house(), now); }
  isResting(now = Date.now()) { return now < this.s.restUntil; }

  // Advance the numbers by real elapsed time (catch-up capped at 8 h). Called about once a second.
  tick(now = Date.now(), { lookedAt = false, talking = false } = {}) {
    const s = this.s, n = s.needs;
    const hours = Math.min(8, Math.max(0, now - s.lastTick) / HOUR);
    s.lastTick = now;
    if (talking) s.lastEngaged = now;
    const quiet = this.inQuietHours(now);
    // sleep: only inside the owner's quiet hours, once nobody has talked to him for 20 minutes
    if (s.asleep) {
      // why he dozed is kept from when he did: quiet hours the owner then switches off end that sleep too (read against
      // today's rules, a doze in quiet hours that are now off would pass for a nap he chose)
      const forQuiet = typeof s.sleptQuiet === 'boolean' ? s.sleptQuiet : this.inQuietHours(s.sleptAt);
      if (s.lastAddressed > s.sleptAt) this.wakeUp(now, 'addressed');      // safety net: talked to = awake
      else if (!quiet && forQuiet) this.wakeUp(now, 'quiet hours over');
      else if (!quiet) {
        // a nap he chose: up after 90 min once the clock is past the dead of night, or after 10 h regardless
        const slept = now - s.sleptAt;
        if ((slept >= 90 * MIN && energyFor(texasClock(now).hour) >= 45) || slept >= 10 * HOUR) this.wakeUp(now, 'slept enough');
      }
    } else if (quiet && !talking && now - s.lastAddressed > 20 * MIN) {
      this.sleep(now);
    }
    if (s.activity === 'resting' && !this.isResting(now)) this.setActivity('idle', '', now);
    // fatigue: +2 per 10 min of talk, recovers 10/h otherwise (faster asleep)
    s.fatigue = clamp(s.fatigue + (talking ? 12 : s.asleep ? -20 : -10) * hours, 0, 20);
    n.energy = clamp(energyFor(texasClock(now).hour) - s.fatigue);
    // lust rises 5 an hour, 8 an hour from 9 PM to 2 AM his time
    const th = texasClock(now).hour;
    n.lust = clamp(n.lust + (th >= 21 || th < 2 ? 8 : 5) * hours);
    if (s.asleep) {
      n.boredom = clamp(n.boredom - 5 * hours);
      return;
    }
    const idle = !talking && now - Math.max(s.lastEngaged, s.lastAddressed, s.lastSelfStep) > 10 * MIN;
    if (idle) n.boredom = clamp(n.boredom + 10 * hours);
    n.attention = clamp(n.attention + (lookedAt ? -30 : 6) * hours);
    n.competence = clamp(n.competence + 2 * hours);
    n.whim = clamp(n.whim + 4 * hours);
  }

  // a rest he chooses: MINUTES, 1 to 60. His <wait> runs in seconds, so a number over 120 is read as seconds ("rest 300"
  // is five minutes, not five hours): a rest never holds his own moments for longer than an hour
  rest(minutes, now = Date.now()) {
    let v = num(Number(minutes), 20);
    if (v > REST_SECONDS_OVER) v = v / 60;
    const m = clamp(Math.round(v), 1, REST_MAX_MIN);
    this.s.restUntil = now + m * MIN;
    this.setActivity('resting', '', now);
    return m;
  }

  // the owner's flip (Free will on) ends a rest he took under the old pace; true when there was one
  endRest(now = Date.now()) {
    const s = this.s;
    if (!(s.restUntil > now)) return false;
    s.restUntil = 0;
    if (s.activity === 'resting') this.setActivity('idle', '', now);
    return true;
  }

  sleep(now = Date.now()) {
    const s = this.s;
    s.asleep = true; s.sleptAt = now; s.restUntil = 0;
    s.sleptQuiet = !!this.inQuietHours(now);
    this.setActivity('dozing', '', now);
  }

  wakeUp(now = Date.now(), why = 'addressed') {
    const s = this.s;
    if (!s.asleep) return null;
    s.asleep = false; s.wokenAt = now;
    this.setActivity('idle', '', now);
    return why;
  }

  setActivity(kind, detail = '', now = Date.now()) {
    const s = this.s;
    s.activity = ACTIVITIES.includes(kind) ? kind : 'idle';
    s.activityDetail = String(detail || '').replace(/\s+/g, ' ').trim().slice(0, 80);
    s.activityAt = now;
    if (BUSY.has(s.activity)) s.lastEngaged = now;
  }

  activityText() {
    const s = this.s, d = s.activityDetail.length > 40 ? s.activityDetail.slice(0, 39).trimEnd() + '…' : s.activityDetail;
    switch (s.activity) {
      case 'talking': return 'talking with them';
      case 'searching': return d ? `looking up "${d}"` : 'looking something up';
      case 'reading': return d ? `reading "${d}"` : 'reading a page';
      case 'writing': return 'writing in your own books';
      case 'mirror': return 'looking at yourself';
      case 'dozing': return 'gone quiet';
      case 'resting': return 'lying low';
      default: return 'loafing';
    }
  }

  energyBand() {
    const e = this.s.needs.energy;
    return e >= 80 ? 'wide awake' : e >= 50 ? 'fine' : e >= 35 ? 'low' : 'sleepy';
  }

  feelings() {
    const n = this.s.needs, out = [];
    const band = this.energyBand();
    if (band !== 'fine') out.push(ENERGY_WORDS[band] || band);
    if (n.boredom > 65) out.push('bored');
    if (n.attention > 70) out.push('wanting eyes on you');
    if (n.whim > 70) out.push('restless for your own thing');
    return out.length ? out.join(', ') : 'fine';
  }

  // the head of every bracket he reads (V6): the clock and nothing else; '' when the owner turned his time sense off.
  // activityText() and feelings() are the builder view's
  context(now = Date.now()) {
    const h = this._house();
    if (h && h.senses && h.senses.time === 'off') return '';
    return clock(now).label;
  }

  // (V11) what they said, after the kid line passed it: a compliment feeds his vanity, flirting and sex move his wanting,
  // and a no right after his flirt ends it for 6 hours (review, M18: a refusal is how their message starts, never a
  // "don't stop" or a "keep going"). A later flirt from them clears it: they changed their mind, and that's theirs.
  hear(text, { kind = 'type', now = Date.now() } = {}) {
    const t = String(text || ''), s = this.s, n = s.needs;
    if (!t.trim()) return null;
    const flirt = FLIRT_RE.test(t), sexual = SEXUAL_RE.test(t);
    const out = { compliment: false, flirt, sexual, no: false };
    if (COMPLIMENT_RE.test(t)) { n.attention = clamp(n.attention - 25); out.compliment = true; }
    if (s.flirtAt && now - s.flirtAt <= 30 * MIN && NO_RE.test(t) && !YES_RE.test(t) && !flirt && !sexual) {
      s.flirtNoUntil = now + 6 * HOUR; out.no = true;
      return out;
    }
    if (flirt || sexual) {
      s.flirtNoUntil = 0;
      if (s.flirtAt && now - s.flirtAt <= HOUR) n.lust = clamp(n.lust - 10);   // they flirted back
    }
    if (sexual) {
      s.theySexualAt = now;
      if (s.heSexualAt && now - s.heSexualAt <= 30 * MIN) this._mutual(now);
    }
    return out;
  }
  // what he said out loud: his flirting and his sexual talk (so a no can land on it, and an exchange can settle him)
  heSaid(text, now = Date.now()) {
    const t = String(text || ''), s = this.s;
    if (FLIRT_RE.test(t) || SEXUAL_RE.test(t)) s.flirtAt = now;
    if (SEXUAL_RE.test(t)) {
      s.heSexualAt = now;
      if (s.theySexualAt && now - s.theySexualAt <= 30 * MIN) this._mutual(now);
    }
  }
  _mutual(now) {
    const s = this.s;
    if (s.mutualAt && now - s.mutualAt < 30 * MIN) return;
    s.mutualAt = now;
    s.needs.lust = clamp(s.needs.lust - 40);
  }
  // a wanting word in his own <feel> (M19): +15, once per feel
  wanting(now = Date.now()) { this.s.needs.lust = clamp(this.s.needs.lust + 15); return this.s.needs.lust; }
  // left hanging (unanswered at 2 or more): his vanity hunger goes up
  ignored(now = Date.now()) { this.s.needs.attention = clamp(this.s.needs.attention + 10); return this.s.needs.attention; }

  onHeard(now = Date.now()) {
    const s = this.s, n = s.needs;
    s.lastAddressed = now; s.lastEngaged = now;
    n.boredom = clamp(n.boredom - 15);
    n.attention = clamp(n.attention - 8);
  }

  onResult(now = Date.now()) {
    const s = this.s, n = s.needs;
    s.lastEngaged = now;
    n.boredom = clamp(n.boredom - 10);
    n.competence = clamp(n.competence - 5);
  }

  onSelfStep(kind, now = Date.now()) {
    const s = this.s, n = s.needs;
    s.lastSelfStep = now; s.lastEngaged = now;
    n.whim = clamp(n.whim - 30);
    n.boredom = clamp(n.boredom - 20);
    if (kind === 'quest' || kind === 'experiment') n.competence = clamp(n.competence - 25);
  }

  snapshot(now = Date.now()) {
    const n = this.s.needs;
    // daypart: his (Texas); phoneDaypart: theirs
    return { daypart: texasClock(now).daypart, phoneDaypart: daypart(clock(now).hour), energyBand: this.energyBand(), boredom: Math.round(n.boredom),
      attention: Math.round(n.attention), competence: Math.round(n.competence), whim: Math.round(n.whim), lust: Math.round(n.lust),
      asleep: this.s.asleep, quiet: this.inQuietHours(now) };
  }
}
