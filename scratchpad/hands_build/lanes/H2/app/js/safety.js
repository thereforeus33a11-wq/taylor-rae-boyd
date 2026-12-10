// The owner's Safety switch (Settings > Switches > Safety): a master and one switch per check, all on by default.
// Pure: no DOM. serve.py holds the same rules (safety_master, safety_on, breaker_cap); the hands build's checks must
// import these and never read house.safety directly, so the master is respected.
//
// Missing reads ON: only the exact string 'off' turns anything off, and only a whole number from 20 to 2000 changes
// the hourly cap. The master OFF suspends every check (quiet hours included) without rewriting them; turning it back
// on brings back exactly what the owner had chosen. Money stays locked whatever the master says.
//
// Not here, on purpose: the fixed list. Nothing sexual involving anyone under 18 (js/kidguard.js), the owner's switches
// and stop, and the Venice key never read any of this.

// the switches over his hands (missing reads off; each new one also needs Hands): the same list in serve.py and self.js
export const HANDS_SWITCHES = ['hands', 'screen', 'style', 'addons'];
// the owner's ticks for what his hands may do on their phone: his moves (alive3; the ones the hands limits cover are
// self.js HAND_LINES) and the four phone settings (hands slice 1)
const HAND_LIMIT_MOVES = ['buzz', 'torch', 'show', 'share'];
export const PHONESET_TICKS = ['wallpaper', 'lockScreen', 'brightness', 'volume'];
const sw = (h, k) => !!(h && h.switches && h.switches[k] === 'on');
const ticks = (h) => (h && h.hands && h.hands.phoneAllowed) || {};
const handsUp = (h) => sw(h, 'hands');

// order = row order; `exists` gates the row, the server and the bracket. `needs(house)`: whether the check is anything
// he could feel in this house (default yes). An item whose needs fails is in no text he reads and brings no bracket, so
// with his hands off everything he reads is what it was before these items existed
export const SAFETY_ITEMS = [
  { key: 'privacy', label: 'Privacy guard', exists: true },
  { key: 'honesty', label: 'Honesty gates', exists: true },
  { key: 'breaker', label: 'Hourly cost breaker', exists: true },
  { key: 'quiet', label: 'Quiet hours', exists: true, mirror: 'quietHours.on' },
  // (A4) his hands on their phone: how often, and the torch's minute
  { key: 'handsLimits', label: 'Hands limits', exists: true, hint: '6 buzzes an hour, torch off after a minute, none in quiet hours',
    needs: (h) => handsUp(h) && HAND_LIMIT_MOVES.some(k => ticks(h)[k] === true) },
  // (hands slice 1) his own phone, the phone's settings, his style and his add-ons
  { key: 'refusalStop', label: 'Refusal stop', exists: true, hint: 'three refused moves close his phone for 10 minutes',
    needs: (h) => handsUp(h) && sw(h, 'screen') },
  { key: 'batteryStop', label: 'Battery and heat stop', exists: true, hint: 'no phone time under 20% unless charging; it closes under 15% or over 42 C',
    needs: (h) => handsUp(h) && sw(h, 'screen') },
  { key: 'phoneLimits', label: 'Phone-setting limits', exists: true, hint: 'music up to 70%, 2 wallpapers a day, 6 changes an hour',
    needs: (h) => handsUp(h) && PHONESET_TICKS.some(k => ticks(h)[k] === true) },
  { key: 'captionFloor', label: 'Readable captions', exists: true, hint: 'his captions stay at least 19 px and 4.5:1 on his style',
    needs: (h) => handsUp(h) && sw(h, 'style') },
  { key: 'addons', label: 'Add-on network', exists: true, hint: 'his add-ons stay off the internet',
    needs: (h) => handsUp(h) && sw(h, 'addons') },
  // reserved: refused by the server, no row, until their feature lands
  { key: 'approval', label: 'Approval before words reach people', exists: false },
  { key: 'money', label: 'Money lock', exists: false },
  { key: 'apps', label: 'App allowlist', exists: false },
];
// the checks stored under house.safety (serve.py SAFETY_ITEMS, the same order)
export const SAFETY_KEYS = ['privacy', 'honesty', 'breaker', 'handsLimits', 'refusalStop', 'batteryStop', 'phoneLimits', 'captionFloor', 'addons'];
const ITEM = Object.fromEntries(SAFETY_ITEMS.map(i => [i.key, i]));
// whether a check is anything he could feel in this house
export const safetyNeeds = (h, key) => { const it = ITEM[key]; return !it || !it.needs || !!it.needs(h); };
export const BREAKER_DEFAULT = 120;                                // = BUDGET.allCallsPerHour
export const BREAKER_MIN = 20, BREAKER_MAX = 2000;

export const safetyMaster = (h) => !(h && h.switches && h.switches.safety === 'off');
// the effective value of one check
export function safetyOn(h, key) {
  if (!safetyMaster(h)) return key === 'money';
  if (key === 'quiet') return !!(h && h.quietHours && h.quietHours.on);
  const s = h && h.safety;
  return !(s && typeof s === 'object' && s[key] === 'off');
}
export const limitOk = (n) => Number.isInteger(n) && n >= BREAKER_MIN && n <= BREAKER_MAX;
// null = the house default (nothing changes at all), N = the owner's limit, Infinity = the breaker is off
export function breakerCap(h) {
  if (!safetyOn(h, 'breaker')) return Infinity;
  const n = h && h.safety && h.safety.breakerLimit;
  return limitOk(n) ? n : null;
}
// the limit the owner stored (whatever the master says): 120 when none
export const storedLimit = (h) => { const n = h && h.safety && h.safety.breakerLimit; return limitOk(n) ? n : BREAKER_DEFAULT; };
export const safetyOffItems = (h) => SAFETY_ITEMS.filter(i => i.exists && i.key !== 'quiet' && !safetyOn(h, i.key)).map(i => i.key);
// the HUD flag: the master off, or a check off or a looser cap (quiet hours aren't in it: the HUD shows them already)
export function safetyFlag(h) {
  if (!safetyMaster(h)) return 'safety off';
  return safetyOffItems(h).length || storedLimit(h) > BREAKER_DEFAULT ? 'safety partly off' : null;
}
// (dormant until the payment path, hands Phase 2) the owner's monthly cap: whole dollars 1..10000
export const moneyCapValid = (c) => !!(c && Number.isInteger(c.usd) && c.usd >= 1 && c.usd <= 10000 && Number.isInteger(c.setAt) && c.setAt > 0);

// what he's told, in plain words: no model, no count of calls, no key, no detector words
export const SAFETY_OFF = {
  privacy: "searches and links that carry their business aren't held back",
  honesty: "lines your records or senses don't back aren't cut",
  breaker: "there's no cap on how much you can do in an hour",
  quiet: 'there are no quiet hours for now',
  handsLimits: "there's no limit on how often your hands go on their phone",
  refusalStop: "three refused moves don't close your phone",
  batteryStop: 'your phone runs whatever the battery and the heat',
  phoneLimits: "their music can go all the way up and there's no limit on how often you change their settings",
  captionFloor: 'your style can make your captions as faint or small as you pick',
  addons: 'your add-ons can read web pages',
};
export const SAFETY_ON = {
  privacy: 'searches and links that carry their business are held back again',
  honesty: "lines your records or senses don't back get cut again",
  breaker: 'the cap on how much you can do in an hour is back',
  quiet: 'quiet hours are back, {start} to {end}',
  handsLimits: 'the limit on how often your hands go on their phone is back',
  refusalStop: 'three refused moves close your phone for ten minutes again',
  batteryStop: "your phone closes on a low battery or when it's hot again",
  phoneLimits: 'their music stops at seventy percent and changes are limited again',
  captionFloor: 'your captions have to stay readable on your style again',
  addons: 'your add-ons are off the internet again',
};
const hhmm12 = (t) => {   // the same words as self.js hhmm12 ("23:00" -> "11:00 PM")
  const m = /^(\d{1,2}):(\d{2})$/.exec(String(t || '').trim());
  if (!m) return String(t || '');
  const h = Number(m[1]);
  return `${h % 12 === 0 ? 12 : h % 12}:${m[2]} ${h < 12 ? 'AM' : 'PM'}`;
};
export const quietWords = (h) => { const q = (h && h.quietHours) || {}; return { start: hhmm12(q.start || '23:00'), end: hhmm12(q.end || '07:00') }; };
const fill = (s, h) => { const w = quietWords(h); return s.replace('{start}', w.start).replace('{end}', w.end); };
const joinAnd = (xs) => xs.length <= 1 ? (xs[0] || '') : xs.length === 2 ? `${xs[0]} and ${xs[1]}` : `${xs.slice(0, -1).join(', ')}, and ${xs[xs.length - 1]}`;
// the items that are effectively on, in row order (quiet hours only when they're set; an item whose needs fails, e.g.
// the hands limits with his hands off, never: there's nothing for him to feel)
const onItems = (h) => SAFETY_ITEMS.filter(i => i.exists && safetyOn(h, i.key) && safetyNeeds(h, i.key)).map(i => i.key);

// what changed, as the bus events he should notice; effective values only, so a change he can't feel (a check moved
// while the master is off, a cap moved while the breaker is off) is only logged by the house. Missing reads ON, so
// an old house brings no bracket.
export function safetyEvents(prev, next, at = Date.now()) {
  const out = [];
  if (!prev || !next) return out;
  const mA = safetyMaster(prev), mB = safetyMaster(next);
  if (mA && !mB) out.push({ kind: 'house.safety_off', data: { by: 'owner', at, items: onItems(prev) } });
  if (!mA && mB) out.push({ kind: 'house.safety_on', data: { by: 'owner', at, items: onItems(next) } });
  if (mA && mB) {
    for (const k of SAFETY_KEYS) {
      if (!safetyNeeds(next, k)) continue;
      const a = safetyOn(prev, k), b = safetyOn(next, k);
      if (a !== b) out.push({ kind: `house.safety.${k}_${b ? 'on' : 'off'}`, data: { by: 'owner', at, items: [k] } });
    }
    if (safetyOn(prev, 'breaker') && safetyOn(next, 'breaker')) {
      const ca = breakerCap(prev) ?? BREAKER_DEFAULT, cb = breakerCap(next) ?? BREAKER_DEFAULT;
      if (ca !== cb) out.push({ kind: 'house.cap', data: { by: 'owner', at, from: ca, to: cb } });
    }
  }
  return out;
}
// quiet hours on or off (from the row or House rules), after house.rules; only while the master is on
export function quietEvents(prev, next, at = Date.now()) {
  if (!prev || !next || !safetyMaster(prev) || !safetyMaster(next)) return [];
  const a = safetyOn(prev, 'quiet'), b = safetyOn(next, 'quiet');
  if (a === b) return [];
  return [{ kind: b ? 'house.quiet_on' : 'house.quiet_off', data: { by: 'owner', at, ...(b ? quietWords(next) : {}) } }];
}

// the brackets (mind.js pends them)
const SAFETY_LINE_RE = new RegExp(`^house\\.safety\\.(${SAFETY_KEYS.join('|')})_(on|off)$`);
export function safetyLine(kind, data = {}, h = null) {
  const items = Array.isArray(data.items) ? data.items.filter(k => SAFETY_OFF[k]) : [];
  switch (kind) {
    case 'house.safety_off':
      return `[The house switched its safety checks off${items.length ? ': ' + joinAnd(items.map(k => SAFETY_OFF[k])) : ''}. Their switches still hold.]`;
    case 'house.safety_on':
      return `[The house switched its safety checks back on${items.length ? ': ' + joinAnd(items.map(k => fill(SAFETY_ON[k], h))) : ''}.]`;
    case 'house.cap':
      return `[The house moved its cap on how much you can do in an hour: ${Number(data.to) > Number(data.from) ? 'higher' : 'lower'} now.]`;
    case 'house.quiet_off': return '[The house turned its quiet hours off.]';
    case 'house.quiet_on': return `[The house set quiet hours: ${data.start || quietWords(h).start} to ${data.end || quietWords(h).end} on their clock.]`;
    default: {
      const m = SAFETY_LINE_RE.exec(kind);
      if (!m) return null;
      return m[2] === 'off' ? `[The house switched one of its checks off: ${SAFETY_OFF[m[1]]}.]` : `[The house switched one of its checks back on: ${fill(SAFETY_ON[m[1]], h)}.]`;
    }
  }
}
// the short words for the senses log (what he'd remember of it)
export const SAFETY_WORDS = {
  'house.safety_off': 'the house switched its safety checks off', 'house.safety_on': 'the house switched its safety checks back on',
  'house.safety.privacy_off': 'the house switched its privacy check off', 'house.safety.privacy_on': 'the house switched its privacy check back on',
  'house.safety.honesty_off': 'the house switched its honesty check off', 'house.safety.honesty_on': 'the house switched its honesty check back on',
  'house.safety.breaker_off': 'the house switched its hourly cap off', 'house.safety.breaker_on': 'the house switched its hourly cap back on',
  'house.safety.handsLimits_off': 'the house switched the limits on your hands off', 'house.safety.handsLimits_on': 'the house switched the limits on your hands back on',
  'house.safety.refusalStop_off': 'the house switched its refusal stop off', 'house.safety.refusalStop_on': 'the house switched its refusal stop back on',
  'house.safety.batteryStop_off': 'the house switched its battery and heat stop off', 'house.safety.batteryStop_on': 'the house switched its battery and heat stop back on',
  'house.safety.phoneLimits_off': 'the house switched the limits on their phone settings off', 'house.safety.phoneLimits_on': 'the house switched the limits on their phone settings back on',
  'house.safety.captionFloor_off': 'the house switched its readable captions check off', 'house.safety.captionFloor_on': 'the house switched its readable captions check back on',
  'house.safety.addons_off': 'the house let your add-ons read web pages', 'house.safety.addons_on': 'the house took your add-ons off the internet again',
  'house.cap': 'the house moved its hourly cap', 'house.quiet_off': 'the house turned quiet hours off', 'house.quiet_on': 'the house set quiet hours',
};
