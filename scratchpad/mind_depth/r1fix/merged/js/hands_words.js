// House words for his hands on his own phone (slice 1): every line the hands parts put in front of him, in one table.
// Facts, never feelings. The server never writes this text: it answers {fact: {key, fills}} and the page renders the
// line here with handsLine(), so tests/unit/hands/brackets.test.mjs scans one table. {x} are fills. No DOM: the page
// and the runner both load it.

export const HANDS_WORDS = Object.freeze({
  // a session ends or holds
  paused_owner: '[Your phone\'s paused on "{page}". They\'re talking to you.]',
  paused_closed: '[Your phone closed: it sat paused fifteen minutes.]',
  hidden_end: '[The house closed your phone: their app went to the background.]',
  done: '[Your phone time: {minutes} min, {pages}.{changes} You put it down yourself.]',
  switch_end: '[They switched your {what} off. It closed{mid}.]',
  pause_end: '[Your phone closed when they paused you{mid}.]',
  quiet_end: '[Quiet hours started. The house closed your phone.]',
  cap_hour: '[Screen cap: {n} looks this hour. The house closed your phone until {time}.]',
  cap_day: '[Screen cap: {n} looks today. The house closed your phone until tomorrow.]',
  cap_session: '[Session cap: {minutes} minutes on your phone. The house closed it. It opens again at {time}.]',
  meter: "[The house's spending cap for this hour is used up. It closed your phone until {time}.]",
  battery_low: "[The phone's battery is at {pct}% and off the charger. The house closed your phone.]",
  heat: "[The phone's at {temp} C. The house closed your phone until it cools.]",
  refusals: '[Three refused moves this session. The house closed your phone for ten minutes.]',
  kid_end: '[The house closed that page and your phone.]',
  cant_start: "[Your phone won't open: {why}.]",
  // his last move, on the next look
  last_tapped: '[Last move: tapped "{x}". {result}]',
  last_missed: '[Last move: your thumb missed it.]',
  last_moved: '[Last move: it moved before your thumb got there.]',
  last_held: '[Last move: didn\'t tap "{x}": held by them.]',
  last_not_yours: '[Last move: didn\'t tap "{x}": not yours to change.]',
  last_house_holds: '[Last move: didn\'t tap "{x}": the house is holding this page.]',
  last_none: '[Last move: no "{x}" on this screen.]',
  last_which: '[Last move: which one, "{a}" or "{b}"?]',
  last_typed: '[Last move: typed {n} letters.]',
  // shown on his Closet page and inside the last-move line (not brackets of their own)
  style_refused_captions: "The house won't take it: they couldn't read your captions on that.",
  style_refused_rate: "The house won't take it: {n} changes a minute is its limit.",
  // the owner's switches (Hands itself keeps its house.hands_on/off words in js/senses.js)
  sw_screen_on: "[They switched your screen on. Your phone's there.]",
  sw_screen_off: '[They switched your screen off.]',
  sw_style_on: '[They opened your closet.]',
  sw_style_off: '[They put your style back to plain and locked the closet.]',
  sw_addons_on: '[They switched your add-ons on.]',
  sw_addons_off: '[They switched your add-ons off.]',
  phoneset_on: "[They put the phone's settings in your reach: {list}.]",
  phoneset_off: "[They took the phone's settings out of your reach.]",
  // the owner and his style
  style_undo: '[They undid your last change: {what} again.]',
  style_goto: '[They put your style back to how it was {when}.]',
  style_reset: '[They put your room back to plain.]',
  style_reset_addons: "[They put your room back to plain and turned your add-ons off. They're still on your bench.]",
  style_hold: "[They're holding your style as it is.]",
  style_unhold: '[They let go of your style.]',
  // his add-ons
  addon_up: '[Your {kind} "{name}" is up in your corner on their screen.]',
  addon_waiting: '[Your {kind} "{name}" waits for their OK.]',
  addon_ok: '[They let your {kind} "{name}" go up.]',
  addon_no: '[They said no to your {kind} "{name}" for now.]',
  addon_off: '[They turned off your {kind} "{name}".]',
  addon_back: '[They put your {kind} "{name}" back one version.]',
  addon_remove: '[They took your {kind} "{name}" down.]',
  addon_froze: '[Your {kind} "{name}" froze and the house pulled it.]',
  addon_tapped: '[Your {kind} "{name}" got tapped by them.]',
  // the phone's settings
  phone_set: "[You set {what} to {value}. You can't see their screen.]",
  phone_back: '[They put the {what} back.]',
  phone_all_back: '[They put everything you changed on their phone back.]',
});

// the lines in the table that are not brackets of their own
export const NOT_BRACKETS = Object.freeze(['style_refused_captions', 'style_refused_rate']);

// cant_start's {why}, by the key the server answers ({fact: {key: 'cant_start', fills: {why: 'background'}}})
export const CANT_START_WHY = Object.freeze({
  hands: 'your hands are off',
  screen: "your screen's off",
  quiet: 'quiet hours',
  battery: "the battery's at {pct}%",
  heat: "the phone's at {temp} C",
  cap: 'the screen cap is used up until {time}',
  background: "their app's in the background",
  later: 'it opens again at {time}',
});

// switch_end's and pause_end's {mid}: what his hands were doing when it closed (missing: nothing)
export const MID_WORDS = Object.freeze({ scroll: ' mid-scroll', tap: ' mid-tap', typing: ' mid-typing' });

// how long a fill may be (outside and his own text is cut to this); the rest take FILL_MAX
export const FILL_MAX = 80;
const FILL_CAP = { result: 200, changes: 200, list: 120, pages: 160 };
// fills that sit right after a full stop ("{pages}.{changes} You put it down"): a space before them when they're there
const SPACED = new Set(['changes']);

// control and direction-override characters never reach him, and a fill can't open or close a bracket of its own
const STRIP = /[\u0000-\u001f\u007f-\u009f\u061c\u200e\u200f\u202a-\u202e\u2066-\u2069]/g;
export function cleanFill(v, max = FILL_MAX) {
  const s = String(v ?? '').replace(STRIP, ' ').replace(/\[/g, '(').replace(/\]/g, ')').replace(/\s+/g, ' ').trim();
  return s.length > max ? s.slice(0, max - 1).trimEnd() + '…' : s;
}

const has = (o, k) => typeof k === 'string' && Object.prototype.hasOwnProperty.call(o, k);

// the line for a fact key, with its fills cleaned and cut; null for a key the table doesn't have (or a {why} it
// doesn't have)
export function handsLine(key, fills = {}) {
  if (!has(HANDS_WORDS, key)) return null;
  const f = fills && typeof fills === 'object' ? fills : {};
  let t = HANDS_WORDS[key];
  if (key === 'cant_start') {
    if (!has(CANT_START_WHY, f.why)) return null;
    t = t.replace('{why}', CANT_START_WHY[f.why]);
  }
  if (key === 'switch_end' || key === 'pause_end') t = t.replace('{mid}', has(MID_WORDS, f.mid) ? MID_WORDS[f.mid] : '');
  // one pass: what a fill brings in is never read for fills again
  t = t.replace(/\{(\w+)\}/g, (_, k) => {
    const v = cleanFill(f[k], FILL_CAP[k] || FILL_MAX);
    return v && SPACED.has(k) ? ' ' + v : v;
  });
  return t.replace(/ {2,}/g, ' ').replace(/ +([.\]])/g, '$1');
}
