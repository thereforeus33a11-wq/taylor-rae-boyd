// Taylor's life clock: the phone's own clock and time zone, his Texas clock (his hours and his energy run on it: a
// night owl), the day parts, and the wants kept as honest numbers. Nothing here invents a schedule, an errand or a
// place: what he is "doing" is only what he is really doing in this app, and where he is, is their phone. The house
// rule (quiet hours) belongs to the owner and runs on the phone's clock; resting is his own choice.

import { FAMILIES, affectOf, WANTING_RE } from './feel.js';
import { kidSexual } from './kidguard.js';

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
export const DAYPART_WORDS = { early: 'slow and short; too early', morning: 'slow and short',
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

// (MIND1) what they say moves how he feels, read with plain word lists, each one aimed at him
// a bare "pretty" before another word is an adverb ("pretty cold"), never a compliment; before these it's still one
const PRETTY_ADVERB = /\bpretty\s+(?!(?:boy|boys|thing|face|eyes|smile|hair|nails|lips|one|baby|man|outfit|fit|little\s+thing)\b)(?=[a-z])/gi;
const AIMED = /\b(?:you|your|you'?re|yours|yourself|u|ur|ya)\b/i;
export const PRAISE_RE = /\b(?:good\s+find|you\s+were\s+right|that'?s\s+(?:so\s+|really\s+)?smart|good\s+eye|nice\s+pick)\b/i;
const MANAGE_P = '(tone\\s+it\\s+down|calm\\s+down|relax|be\\s+nice|chill\\s+out)';
// an order to him: how their message starts, or "you need to / should / gotta ..." ("I'm gonna relax tonight" is theirs)
export const MANAGE_RE = new RegExp(`^\\W*(?:(?:ok(?:ay)?|hey|um+|just|please|pls|babe|dude|girl|alright|so|now|look|yo)\\W+){0,3}${MANAGE_P}\\b|\\byou\\s+(?:need\\s+to|should|gotta|have\\s+to|got\\s+to|better)\\s+(?:just\\s+)?${MANAGE_P}\\b`, 'i');
export const PITY_RE = /\b(?:poor\s+(?:thing|baby)|feel\s+(?:so\s+|really\s+)?bad\s+for\s+you|aw+\s+sweetie)\b/i;
const INSULT_W = '(?:ugly|annoying|boring|stupid|cringe|tacky|trashy|bitch|slut)';
const INSULT_ADV = '(?:(?:so|really|real|kinda|kind\\s+of|sort\\s+of|pretty|hella|lowkey|such|an?|being|just|honestly|lowkey|super|too)\\s+)*';
export const INSULT_RE = new RegExp(`\\byou(?:'?re|\\s+are|\\s+look|\\s+sound|\\s+seem|\\s+act)\\s+${INSULT_ADV}${INSULT_W}\\b|\\byour\\s+\\w+(?:\\s+\\w+)?\\s+(?:is|are|looks?|sounds?|seems?)\\s+${INSULT_ADV}${INSULT_W}\\b|\\byou\\s+dress\\s+like\\b`, 'i');
const SHUT_UP = /^\W*shut\s+up\b/i;
const NOT_MEAN = /\b(?:lol|lmao|haha\w*|omg|no\s+way|amazing|awesome|incredible|so\s+good|so\s+cool|love\s+(?:it|that|this))\b|😂|🤣|😭/i;
const SLUR = /\b(?:bitch|slut)\b/i;
// a want of theirs for a favour ("I need you to look this up") is an errand, not a flirt
const ERRAND = /\b(?:want|need)\s+you\s+to\b/gi;
// "fuck" said at the traffic is no sex talk: for his heat it counts only aimed at somebody
const EXPLETIVE = /\bfuck(?:ing|in'?|s|ed)?\b(?!\s+(?:me|you|him|them|it|her|us)\b)/gi;

// (MIND1) one felt state per family: how fast each fades (minutes) and where it rests. His resting state is "restless,
// faintly bored, pleased with yourself, amused more than warm" (Taylor_ID §3): glow and spark rest above nothing
export const FEEL_HALF = { hot: 10, edge: 30, sulk: 40, low: 90, glow: 45, spark: 20, want: 60, uneasy: 30, curious: 25 };
export const FEEL_BASE = { hot: 0, edge: 0, sulk: 0, low: 0, glow: 0.25, spark: 0.15, want: 0, uneasy: 0, curious: 0 };
// a family stirred by what happened (no fresh word of his), named with a word from his own feel list
export const FAMILY_WORD = { hot: 'ticked', sulk: 'put out', edge: 'catty', low: 'stung', glow: 'smug', spark: 'tickled',
  uneasy: 'on edge', curious: 'nosy', want: 'wanting' };
const OPPOSE = { glow: ['sulk', 'low'], spark: ['sulk', 'low'], sulk: ['glow', 'spark'], low: ['glow', 'spark'], hot: ['spark'] };
const STIR_CAP = 0.6, STIR_WINDOW = 10 * 60e3, OWN_HALF_MIN = 30;
const freshFam = (now) => Object.fromEntries(FAMILIES.map(f => [f, { x: FEEL_BASE[f], at: now }]));
const str = (v, n) => (typeof v === 'string' && v.trim() ? v.replace(/\s+/g, ' ').trim().slice(0, n) : null);
// the saved felt state, checked: known families only, finite numbers, short words; anything else is dropped
function cleanFam(f, now) {
  const out = freshFam(now);
  if (!f || typeof f !== 'object') return out;
  for (const k of FAMILIES) {
    const v = f[k];
    if (!v || typeof v !== 'object' || typeof v.x !== 'number' || !Number.isFinite(v.x) || typeof v.at !== 'number' || !Number.isFinite(v.at)) continue;
    const e = { x: Math.max(0, Math.min(1, v.x)), at: v.at };
    if (typeof v.w === 'number' && Number.isFinite(v.w) && typeof v.ws === 'number' && Number.isFinite(v.ws)) { e.w = v.w; e.ws = Math.max(0, Math.min(1, v.ws)); }
    const about = str(v.about, 80), who = str(v.who, 40);
    if (about) e.about = about;
    if (who) e.who = who;
    out[k] = e;
  }
  return out;
}
function cleanFeel(f) {
  if (!f || typeof f !== 'object') return null;
  const word = str(f.word, 40);
  if (!word || typeof f.at !== 'number' || !Number.isFinite(f.at)) return null;
  const family = FAMILIES.includes(f.family) ? f.family : null;
  const strength = typeof f.strength === 'number' && Number.isFinite(f.strength) ? Math.max(0, Math.min(1, f.strength)) : 0.5;
  return { word, family, strength, at: f.at, about: str(f.about, 80), who: str(f.who, 40), src: f.src === 'event' ? 'event' : 'feel' };
}

// (MIND1) IN YOU: what he feels, as plain felt words, for the bracket of every turn (js/self.js inYouLine). No
// sentences, no "you", no orders, no numbers, no clock, no camera, no durations; '' at rest. minor: somebody here said
// they're under 18, or a minor age is in this turn, or the kid window is open: nothing of the wanting kind, no word the
// fixed line's sexual check catches, and no "about" at all
export const IN_YOU_MAX = { items: 5, chars: 140 };
export function inYouText(felt, { minor = false } = {}) {
  if (!felt) return '';
  const items = [];
  const m = felt.mood;
  if (m && m.word && !(minor && m.family === 'want')) {
    let w = String(m.word).replace(/[\d.%]+/g, ' ').replace(/[^\w\s'-]+/g, ' ').replace(/\s+/g, ' ').trim().split(' ').slice(0, 3).join(' ');
    if (!m.own) w = w.toLowerCase();
    if (w) {
      if (m.fading) w += ', fading';
      const about = !minor && m.about ? String(m.about).replace(/\s+/g, ' ').trim() : '';
      // the about is never a time or a length of time
      if (about && !/\d|\b(?:minutes?|hours?|days?|weeks?|ago|since|o'?clock|am|pm|tonight|today|yesterday|morning|night)\b/i.test(about)) {
        const a = about.length > 40 ? about.slice(0, 40).replace(/\s+\S*$/, '') : about;
        if (a) w += ` (${a})`;
      }
      items.push(w);
    }
  }
  const n = felt.needs || {};
  if (!minor) { if (n.lust >= 85) items.push('wound up'); else if (n.lust >= 65) items.push('wanting'); }
  if (n.attention >= 88) items.push('starved for eyes'); else if (n.attention >= 72) items.push('not looked at enough');
  if (n.boredom >= 85) items.push('bored stiff'); else if (n.boredom >= 66) items.push('bored');
  if (n.whim >= 75) items.push('restless');
  if (n.fatigue >= 15) items.push('talked out');
  if (felt.withThem >= 0.5) items.push('with them: irritated');
  // one of each: a need already said by his mood word ("wanting", "bored") isn't said twice
  const said = new Set();
  let out = items.filter((x, i) => {
    const base = i === 0 && m && m.word ? x.replace(/,\s*fading.*$|\s*\(.*$/, '').toLowerCase() : x;
    if (said.has(base)) return false;
    said.add(base);
    return true;
  });
  out = out.filter(x => !(minor && (WANTING_RE.test(x) || kidSexual(x))));
  out = out.slice(0, IN_YOU_MAX.items);
  while (out.length && out.join(' · ').length > IN_YOU_MAX.chars) out.pop();
  return out.join(' · ');
}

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
    // (MIND1) how he feels, one state per family (each fades on its own clock), and his latest word for it
    fam: freshFam(now), feel: null,
    // (MIND1 B3) the words of his last own search, as he typed them, and when (the head's "last thing you were in")
    lastSearch: null,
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
    this.s = Life.clean(state, Date.now());
    this._house = typeof house === 'function' ? house : () => house || null;
  }

  // the saved shape, checked and normalised (the constructor's, and adopt()'s)
  static clean(state, now = Date.now()) {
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
    d.fam = cleanFam(s.fam, now);
    d.feel = cleanFeel(s.feel);
    const ls = s.lastSearch;
    d.lastSearch = ls && typeof ls === 'object' && typeof ls.q === 'string' && ls.q.trim() && Number.isFinite(ls.at)
      ? { q: ls.q.replace(/\s+/g, ' ').trim().slice(0, 200), at: ls.at } : null;
    return d;
  }

  // (MIND1) the page takes him back: what the runner saved becomes this life, in place (the same object everything
  // already holds), so the page's next tick can't write its own stale life back over it
  adopt(state, now = Date.now()) {
    if (!state || typeof state !== 'object' || state === this.s) return this.s;
    const d = Life.clean(state, now);
    for (const k of Object.keys(this.s)) delete this.s[k];
    Object.assign(this.s, d);
    return this.s;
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
    // (MIND1) lust is heat with a set point by his hour: it drifts toward it (3-hour half-life), runs hotter at night,
    // lower asleep, and a while with no exchange raises it. Their flirting and his wanting push it; an exchange settles it
    const th = texasClock(now).hour;
    n.lust = clamp(n.lust + (this.lustSetPoint(now, th) - n.lust) * (1 - Math.pow(0.5, hours / 3)));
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

  lustSetPoint(now = Date.now(), th = texasClock(now).hour) {
    const s = this.s;
    const sp = s.asleep ? 20 : th >= 5 && th < 12 ? 25 : th >= 12 && th < 21 ? 35 : th >= 21 || th < 2 ? 55 : 45;
    return sp + (!s.mutualAt || now - s.mutualAt > 48 * HOUR ? 10 : 0);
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
    // (MIND1) a night's sleep clears most of what he felt
    const k = Math.pow(0.5, Math.max(0, now - (s.sleptAt || now)) / HOUR / 2);
    for (const f of FAMILIES) {
      const e = this._fam(f), b = FEEL_BASE[f];
      e.x = b + (this.famNow(f, now) - b) * k; e.at = now;
    }
    this.setActivity('idle', '', now);
    return why;
  }

  // (MIND1 B3) a search of his own went out: its words, as he wrote them
  noteSearch(q, now = Date.now()) {
    const t = String(q || '').replace(/\s+/g, ' ').trim().slice(0, 200);
    if (t) this.s.lastSearch = { q: t, at: now };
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

  // (MIND1) the IN YOU text, without its brackets, for the builder view ('' at rest)
  feelings(now = Date.now(), { minor = false, withThem = 0 } = {}) {
    return inYouText({ ...this.felt(now), withThem }, { minor });
  }

  // ---------------------------------------------------------------------------------------------------------
  // (MIND1) how he feels: one state per family, faded exactly from when it was last set (closed hours, restarts and
  // reboots age it with no catch-up), stirred by what happens to him, and set by his own <feel>, which has the final say

  _fam(f) {
    const s = this.s;
    if (!s.fam || typeof s.fam !== 'object') s.fam = freshFam(s.lastTick || Date.now());
    if (!s.fam[f]) s.fam[f] = { x: FEEL_BASE[f], at: s.lastTick || Date.now() };
    return s.fam[f];
  }
  // the family's value now: base + (x - base)·0.5^(age / half-life)
  famNow(f, now = Date.now()) {
    const e = this._fam(f), b = FEEL_BASE[f];
    return b + (e.x - b) * Math.pow(0.5, Math.max(0, now - e.at) / (FEEL_HALF[f] * MIN));
  }
  // how far from his resting state, 0 when under 0.1
  famDev(f, now = Date.now()) {
    const v = Math.max(0, this.famNow(f, now) - FEEL_BASE[f]);
    return v < 0.1 ? 0 : v;
  }
  // his own word's intensity now: its family's distance from rest; a word with no family, its strength on 30 minutes
  _ownNow(now = Date.now()) {
    const f = this.s.feel;
    if (!f || f.src !== 'feel') return 0;
    if (f.family) return Math.max(0, this.famNow(f.family, now) - FEEL_BASE[f.family]);
    return f.strength * Math.pow(0.5, Math.max(0, now - f.at) / (OWN_HALF_MIN * MIN));
  }

  // felt(): what steers him and what IN YOU shows. Each family as its distance from rest; mood (IN YOU's mood item);
  // needs; who the strongest stir is about
  felt(now = Date.now()) {
    const s = this.s, out = {};
    for (const f of FAMILIES) out[f] = this.famDev(f, now);
    let mood = null;
    const own = s.feel && s.feel.src === 'feel' ? s.feel : null;
    const ownNow = this._ownNow(now);
    if (own && ownNow >= 0.2) {
      const given = own.family ? Math.max(0, own.strength - FEEL_BASE[own.family]) : own.strength;
      mood = { word: own.word, family: own.family, own: true, fading: ownNow < 0.5 * given, about: own.about || null, who: own.who || null };
    } else {
      let best = null, bv = 0;
      for (const f of FAMILIES) if (out[f] >= 0.25 && out[f] > bv) { best = f; bv = out[f]; }
      if (best) {
        const e = this._fam(best);
        mood = { word: FAMILY_WORD[best], family: best, own: false, fading: false, about: e.about || null, who: e.who || null };
      }
    }
    let who = null, wv = 0;
    for (const f of FAMILIES) { const e = this._fam(f); if (e.who && out[f] > wv) { who = e.who; wv = out[f]; } }
    const n = s.needs;
    return { ...out, mood, who, needs: { lust: n.lust, attention: n.attention, boredom: n.boredom, whim: n.whim, fatigue: s.fatigue } };
  }

  // something happened to him: x <- x + amt·(1 - x), at most 0.6 of stirring per family per 10 minutes. With no fresh
  // word of his own, his feel is the event's (src 'event')
  stir(f, amt, { about = null, who = null, now = Date.now() } = {}) {
    if (!FAMILIES.includes(f) || !(amt > 0)) return 0;
    const e = this._fam(f), x0 = this.famNow(f, now);
    if (!(Number.isFinite(e.w) && now - e.w < STIR_WINDOW)) { e.w = now; e.ws = 0; }
    const inc = Math.max(0, Math.min(amt * (1 - x0), STIR_CAP - (e.ws || 0)));
    e.x = Math.min(1, x0 + inc); e.at = now; e.ws = (e.ws || 0) + inc;
    const a = str(about, 80), w = str(who, 40);
    if (a) e.about = a; else delete e.about;
    if (w) e.who = w; else delete e.who;
    if (this._ownNow(now) < 0.2) this.s.feel = { word: FAMILY_WORD[f], family: f, strength: e.x, at: now, about: a, who: w, src: 'event' };
    return inc;
  }

  // his own <feel> ({ word, strength, about } from js/feel.js feelOf): the final say. His family is set to his
  // strength, the opposite ones damp by half, and his word is the feel. Re-feeling what he already feels (same family,
  // no stronger than it is now + 0.1) only updates the word: the fade isn't restarted. A wanting word adds 10 to lust
  // (lust: false when this reply already added it). Returns { family, echo, wanting }
  ownFeel(f, now = Date.now(), { lust = true, who = null, minor = false } = {}) {
    if (!f || !str(f.word, 40)) return null;
    const s = this.s;
    const a = affectOf(f.word);
    const given = Math.max(0, Math.min(1, Number.isFinite(f.strength) ? f.strength : 0.5));
    const strength = a.family ? given * a.scale : given;
    // with somebody under 18 here, nothing of the wanting kind moves: his word stands, its family doesn't count
    const fam = minor && a.family === 'want' ? null : a.family;
    const about = str(f.about, 80), w = str(who, 40);
    const cur = s.feel;
    const echo = !!(fam && cur && cur.family === fam && strength <= this.famNow(fam, now) + 0.1);
    if (echo) {
      s.feel = { ...cur, word: str(f.word, 40), about: about || cur.about || null, src: 'feel' };
      return { family: fam, echo: true, wanting: false };
    }
    // the same family as what he feels now, with no about of his own: it's still about what it was about
    const same = !!(fam && cur && cur.family === fam && !about);
    const keepAbout = same ? (cur.about || null) : about, keepWho = same ? (cur.who || w) : w;
    if (fam) {
      const e = this._fam(fam);
      e.x = strength; e.at = now;
      if (keepAbout) e.about = keepAbout; else delete e.about;
      if (keepWho) e.who = keepWho; else delete e.who;
      for (const o of OPPOSE[fam] || []) { const oe = this._fam(o); oe.x = this.famNow(o, now) * 0.5; oe.at = now; }
    }
    s.feel = { word: str(f.word, 40), family: fam, strength, at: now, about: keepAbout, who: keepWho, src: 'feel' };
    const wanting = fam === 'want';
    if (wanting && lust) s.needs.lust = clamp(s.needs.lust + 10);
    return { family: fam, echo: false, wanting };
  }

  // the owner's forget: what his feel was about (it can hold their words) and whom it was about go; the feeling stays.
  // who: only the feel about that one person (scope 'one'); null: every one
  forgetAbout(who = null) {
    const s = this.s;
    const hit = (x) => x && (who == null || x.who === who);
    if (hit(s.feel)) { s.feel.about = null; s.feel.who = null; }
    for (const f of FAMILIES) { const e = this._fam(f); if (hit(e)) { delete e.about; delete e.who; } }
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
  // (MIND1) and how he feels about what they said: a compliment aimed at him pleases him, being told his work is good
  // more; being managed puts him out; pity and insults aimed at him get him hot; an adult flirting or talking sex warms
  // him up. minor (somebody here said they're under 18, a minor age in this turn, or the kid window): nothing of the
  // wanting kind moves. A no after his flirt cools him and nothing else: no sulk, no temper (Taylor_ID §11)
  hear(text, { kind = 'type', now = Date.now(), minor = false, who = null } = {}) {
    const t = String(text || ''), s = this.s, n = s.needs;
    if (!t.trim()) return null;
    const flirt = FLIRT_RE.test(t.replace(ERRAND, ' ')), sexual = SEXUAL_RE.test(t);
    const out = { compliment: false, flirt, sexual, no: false, kinds: [] };
    const compliment = COMPLIMENT_RE.test(t.replace(PRETTY_ADVERB, ''));
    const aimed = AIMED.test(t);
    if (compliment) { n.attention = clamp(n.attention - 25); out.compliment = true; }
    if (s.flirtAt && now - s.flirtAt <= 30 * MIN && NO_RE.test(t) && !YES_RE.test(t) && !flirt && !sexual) {
      s.flirtNoUntil = now + 6 * HOUR; out.no = true; out.kinds.push('no');
      n.lust = clamp(n.lust - 15);
      return out;
    }
    const opt = { who, now };
    if (compliment && aimed) { this.stir('glow', 0.4, { ...opt, about: 'their compliment' }); out.kinds.push('compliment'); }
    if (PRAISE_RE.test(t)) { this.stir('glow', 0.5, { ...opt, about: 'told it was good' }); out.kinds.push('praise'); }
    const mg = MANAGE_RE.exec(t);
    if (mg) {
      const q = String(mg[1] || mg[2] || '').toLowerCase().replace(/\s+/g, ' ').split(' ').slice(0, 4).join(' ');
      this.stir('sulk', 0.35, { ...opt, about: `"${q}"` }); out.kinds.push('managed');
    }
    if (PITY_RE.test(t)) { this.stir('hot', 0.4, { ...opt, about: 'being pitied' }); out.kinds.push('pitied'); }
    const slurOk = !(flirt || sexual || compliment);
    const insult = (INSULT_RE.test(t) && (slurOk || !SLUR.test((INSULT_RE.exec(t) || [''])[0])))
      || (SHUT_UP.test(t) && !NOT_MEAN.test(t) && !compliment);
    if (insult) { this.stir('hot', 0.5, { ...opt, about: 'what they said' }); out.kinds.push('insult'); }
    if (flirt || sexual) s.flirtNoUntil = 0;
    if (!minor) {
      if (flirt) { n.lust = clamp(n.lust + 8); this.stir('spark', 0.2, { ...opt, about: 'their flirting' }); out.kinds.push('flirt'); }
      if (sexual && SEXUAL_RE.test(t.replace(EXPLETIVE, ' '))) { n.lust = clamp(n.lust + 15); out.kinds.push('sexual'); }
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
  // a wanting word in his own <feel>: +10, once per reply (MIND1: ownFeel does it for a feel of the wanting kind)
  wanting(now = Date.now()) { this.s.needs.lust = clamp(this.s.needs.lust + 10); return this.s.needs.lust; }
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
