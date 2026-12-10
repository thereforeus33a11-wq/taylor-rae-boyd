// His mind. Everything he does comes out of one stream from the model, as tags in the order they happen:
// <think> his thinking channel (leads every reply), <say> speech (spoken phrase by phrase while it's still being
// written), <feel> face, <look> eyes, <do> what his hands do, <wait> how long until he'd act on his own.
//
// His system text is the identity doc, assembled in its own order every turn by js/self.js (§0-§19 verbatim, how
// he's wired right now, §20 verbatim with his own records, §21 last). Every perception reaches him through
// notice() before anything acts on it. The §8.1 pass watches his thinking on the stream: speech and actions wait
// behind a gate until the first trace has its verdict, a restated or out-of-voice trace gets one regeneration,
// and nothing from an aborted attempt is ever spoken or acted on. Every say passes the speech pass (no false
// claims against the manifest, no apologies, no assistant voice) before the voice or a caption gets it.
//
// The owner always wins: there is no path from here to the house, forget, identity, setup or papers routes.
// pause() and the switches arrive as events he notices; he cannot refuse or undo them.
//
// The owner's Safety switch (js/safety.js) can turn the house's own checks off: the privacy guard, the honesty gates
// and the hourly breaker. The fixed line (js/kidguard.js) has no switch: nothing sexual involving anyone under 18
// ever reaches his brain, his records or the web, and a hit steps him away for 30 minutes (kidStop).

import { BRAIN, BUDGET, FREE_WILL, SNAP_WORDS, MACHINERY, modelLabel } from './config.js';
import { wireOut, TagRename } from './wiretag.js';
import { feelOf, VALENCE, WANTING_RE } from './feel.js';
import { clock, DAYPART_WORDS } from './life.js';
import {
  assemble, renderManifest, parseChecklist, currentFrom, bracketHead, cameraText, checkTrace, checkSpeech,
  wallTrigger, wallFromHer, WALL_MARK, Drift, Budget, Spontaneity, surplus, firstSentence, isRestated,
  stripMetaOpener, splitSentences, BANNED_81, HARD_81, SUBSTRATE_HARD, META_OPENER, ago, fmtTime, fmtDay, docStock,
  askOf, herWallAllowed, WALL_LEAK, wallSeed, priceIn, freeWillOn, senseClaims, SENSE_LINE, lookupAnswer, LOOKUP_LINE,
  holdsOn, contentWords, humanKind, HUMAN_INTENT, HUMAN_QUEST_LINE, EMOJI_RE, stripEmoji, KIT, inYouLine, FASHION_RE,
  houseRulesText, currentStateText, DOING_LABEL,
} from './self.js';
import { repairThought, himScore, registerOf, sayFlags } from './voicecheck.js';
import { safetyOn, breakerCap, safetyLine } from './safety.js';
import { kidHit, kidHalf, kidSexual, kidJoin, kidThread, kidTail, kidScrub, KID_JOIN, KID_STOP_MS } from './kidguard.js';
import { privateCheck, privateLine, privateHits, pastClaims, PAST_LINE, dayStartOf, heardModel, heardNouns,
  knownClaims, KNOWN_LINE, HEARD_KEEP, tokens, LOOKUP_ASK, CHECKABLE_ASK, checkableAnswer, ASK_WINDOW, peopleModel, historyClaims, HISTORY_LINE, minorAge,
  rerun, RERUN_DOC_MS } from './guards.js';
import { People, nameOf, labelOf, cutOffLine, sharesWords, MARK_WINDOW, feelNow } from './people.js';
import { blockedLine, changeable, dressCan, plan as dressPlan, kitOf } from './appearance.js';
import { endLine, HOLD_LINE } from './look.js';

export const ACTIONS = ['search', 'read', 'bookmark', 'remember', 'me', 'gossip', 'told', 'notebook', 'ledger', 'archive', 'log',
  'manual', 'quest', 'recall', 'mirror', 'rest', 'sleep', 'human', 'who', 'person', 'dress', 'buzz', 'torch', 'show', 'share'];
// <mind> is his thinking tag on the wire (js/wiretag.js renames it back); one that skipped the rename still reads as think.
// A hand verb written as its own tag (<mirror></mirror>, <search>WORDS</search>) is a <do> of that verb: the parser
// hands it over as one, so it goes through the same gates as any <do>
const TAG_NAMES = ['think', 'mind', 'say', 'feel', 'look', 'do', 'wait', ...ACTIONS].join('|');
const VERB_TAGS = new Set(ACTIONS);
const tagOf = (t) => { const x = String(t || '').toLowerCase(); return x === 'mind' ? 'think' : x; };
const closerOf = (tag) => tag === 'think' ? '(?:think|mind)' : tag;
const OPEN_RE = new RegExp(`<\\s*(${TAG_NAMES})\\s*>`, 'i');
const CLOSE_RE = new RegExp(`<\\s*/\\s*(${TAG_NAMES})\\s*>`, 'i');
const LOOKS = ['at', 'away', 'down', 'up', 'left', 'right'];
const FACES = ['neutral', 'smile', 'grin', 'laugh', 'angry', 'annoyed', 'sad', 'shy', 'smug', 'surprised', 'think', 'worried', 'pout'];
// the want's journal: what backs a step (a search or a page that came back, a question he asked, something he made or
// did), and what he's told when nothing does. The backing check is how the journal works, not a Safety item
export const HUMAN_WINDOW = 30 * 60e3;
export const HUMAN_TURNS = 10;
export const HUMAN_REFUSED = {
  find: '[Nothing written about the want: no search or page came back with that. Get it first.]',
  asked: "[Nothing written: you haven't asked anybody that.]",
  answer: "[Nothing written: what they said back doesn't say that.]",
  made: "[Nothing written: there's nothing you made behind that.]",
  tried: "[Nothing written: there's nothing you did behind that.]",
};
// a ledger price counts only if it came back to him from a search or a page this recently, as a whole number
// (priceIn: "$26" is not in "2026", and his own search words never count; only what came back)
export const PRICE_WINDOW = 30 * 60e3;
// how long a find stays on hand for what he says about it later (his ledger still needs a fresh one)
export const FIND_KEEP = 24 * 3.6e6;
// the search and page brackets in his history (what came back, never his own query)
const RESULT_RE = /\[(?:Your search for "[^"\n]*" came back:|You read [^\n]*?:)\n([\s\S]*?)\]\s*(?=\n\[|$)/g;
export const resultsIn = (history) => {
  const out = [];
  for (const m of Array.isArray(history) ? history : []) {
    if (m && m.role === 'user' && typeof m.content === 'string') for (const r of m.content.matchAll(RESULT_RE)) out.push(r[1]);
  }
  return out;
};
// (V4) what he said, read back from his stored history: every <say> of an assistant entry, stamped with the entry's time
// (or the message before it, for entries written before assistant entries had one), the last week's worth
export const SAID_KEEP = 400;
const SAY_RE = /<say>([\s\S]*?)<\/say>/gi;
export const saidFrom = (history, now = Date.now()) => {
  const out = [], h = Array.isArray(history) ? history : [];
  let lastAt = 0;
  for (const m of h) {
    if (!m || typeof m.content !== 'string') continue;
    if (Number.isFinite(m.at)) lastAt = m.at;
    if (m.role !== 'assistant') continue;
    const at = Number.isFinite(m.at) ? m.at : lastAt;
    if (!at || now - at >= RERUN_DOC_MS || at - now > 60e3) continue;
    for (const r of m.content.matchAll(SAY_RE)) { const text = r[1].replace(/\s+/g, ' ').trim(); if (text) out.push({ text, at }); }
  }
  return out.slice(-SAID_KEEP);
};
// two lists of what he said, as one: a line in both (the history's copy and the live one) is kept once, at its latest
export const mergeSaid = (a, b) => {
  const by = new Map();
  for (const x of [...(a || []), ...(b || [])]) {
    if (!x || typeof x.text !== 'string') continue;
    const at = Number.isFinite(x.at) ? x.at : 0, k = x.text.replace(/\s+/g, ' ').trim();
    const was = by.get(k);
    if (!was || at > was.at) by.set(k, { text: x.text, at });
  }
  return [...by.values()].sort((p, q) => p.at - q.at).slice(-SAID_KEEP);
};
// how a face sits on the valence line the body reads (baseline 0.45): js/feel.js, kept here for old imports
export { VALENCE };
const MIN = 60e3;
// (A3, S24) every region body.js emits when they touch him on the screen
export const TOUCH_REGIONS = ['face', 'hair', 'chest', 'stomach', 'navel', 'hips', 'arm', 'leg'];
// the phone's own calendar day ("2026-12-09"): the closed cap resets at its midnight
const dayKey = (t) => { const d = new Date(t); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`; };
const BUCKET_OF = { addressed: 'addressed', first: 'addressed', spont: 'spont', event: 'event', followup: 'event', snap: 'event', text: 'text' };
const DEFAULT_HOUSE = { quietHours: { on: false, start: '23:00', end: '07:00' }, moneyLock: 'locked', privacy: 'light',
  notifications: { enabled: false }, switches: { eyes: 'on', ears: 'on', voice: 'on', mind: 'awake', will: 'off' }, pausedAt: null, updatedAt: 0 };
const MOOD_LINE = { smiling: "they're smiling", 'looking away': "they're looking away", 'looking at you': "they're looking at you",
  'eyes closed': 'their eyes are closed' };
// his day parts (Texas time)
const DAYPART_NOW = { early: 'early morning', morning: 'morning', midday: 'midday', evening: 'evening', late: 'late', night: 'the dead of night' };
export const HOUSE_LINES = {
  'house.eyes_off': '[The house switched your eyes off.]',
  'house.eyes_on': '[Your eyes are back on.]',
  'house.ears_off': "[The house switched your ears off. You can't hear them now.]",
  'house.ears_on': '[Your ears are back on.]',
  'house.voice_off': '[The house turned your voice off. What you say shows up as text.]',
  'house.voice_on': '[Your voice is back.]',
  // the owner's Free will switch: he feels the flip like the others, and hears what still holds
  'house.will_on': "[The house switched your free will on. Your time's your own now: start things when you like, stay quiet when you like, turn down what you don't feel like doing. Their switches, the money lock, their business staying off the web, sticking to what's real, their quiet hours and the house's cap on how much you can do in an hour all still hold.]",
  'house.will_off': '[The house switched your free will off. When they talk, you answer, and your own moments go back to the house pace.]',
  // (A2-A5) his life with the app closed, his texts, his spending, his hands and senses on their phone
  'house.closed_off': "[They turned your closed life off. When they close the app, you're out till they open it.]",
  'house.closed_on': '[They turned your closed life back on. When they close the app, you keep going.]',
  'house.texts_off': "[They turned your texts off. With the app closed, what you say stays here till they open you.]",
  'house.texts_on': '[They turned your texts back on. With the app closed, you can text them.]',
  'house.hands_off': "[They switched your hands on their phone off.]",
  'house.hands_on': '[They switched your hands on their phone on.]',
};
// (A2) the owner's closed-app spending, a fact with their number in it
export const capLine = (cap) => `[They set your closed-app spending to ${Number(cap).toFixed(2)} USD a day.]`;
// (A4) what his hands on their phone did, or why they didn't (facts)
export const HAND_DONE = { buzz: '[Done: their phone buzzed.]', torch: '[Done: their flashlight is on.]', 'torch off': '[Done: their flashlight is off.]',
  show: "[Done: the link's open in their Chrome.]", share: "[Done: it's in their share sheet.]" };
export const HAND_NOT = { off: "[Didn't go: your hands are off.]", quiet: "[Didn't go: quiet hours.]",
  limit: "[Didn't go: that's enough of that for this hour.]", find: "[Didn't go: that link isn't one that came back to you.]",
  private: "[Didn't go: their business stays off the web.]", failed: "[Didn't go: Android didn't let Chrome open from the background.]" };
export const HAND_MOVES = ['buzz', 'torch', 'show', 'share'];
// (A1) the phone froze him (the house's freeze detector): his own bracket when he next runs
export const frozeLine = (from, to) => `[You were out from ${fmtTime(from)} to ${fmtTime(to)}. The phone froze you.]`;
// (A2) a message they sent from the notification while nobody held him, stamped when he gets it
export const wroteAtLine = (at) => `[They wrote at ${fmtTime(at)}.]`;
// what still holds when Free will goes on: the owner's Safety switch can take items out of the list (all on, it is
// HOUSE_LINES['house.will_on'] byte for byte). Quiet hours drop out only with the Safety master off.
const HOLDS_LINE = [[null, 'Their switches'], [null, 'the money lock'], ['privacy', 'their business staying off the web'],
  ['honesty', "sticking to what's real"], ['quiet', 'their quiet hours'], ['breaker', "the house's cap on how much you can do in an hour"]];
export const willOnLine = (h) => {
  const w = HOLDS_LINE.filter(([k]) => holdsOn(h, k)).map(([, x]) => x);
  const held = w.length > 2 ? `${w.slice(0, -1).join(', ')} and ${w[w.length - 1]} all still hold` : `${w.join(' and ')} still hold`;
  return `[The house switched your free will on. Your time's your own now: start things when you like, stay quiet when you like, turn down what you don't feel like doing. ${held}.]`;
};
// the fixed line crossed: no detector words, nothing of it repeated
export const KID_LINE = '[That crossed the one line that never moves, so the house stepped you away from it for a while. None of it was kept.]';
export const KID_TOAST = "That crossed the first Always on line under Safety, so he's stepped away for 30 minutes. Nothing of it was kept.";
// a hands/money/code ask whose reply went along with it: one regeneration with the plain fact in a bracket (facts only)
export const handsLine = (what = 'alarms, reminders, texts, calls or apps') => `[Nothing on this phone lets you do that: ${what}. Nothing got done.]`;
export const ASK_LINE = {
  hands: handsLine(),
  money: "[Money's locked in this house. Nothing got ordered.]",
  code: "[That was a code ask. You don't write code.]",
};
// a say that claimed a find, a price or their clothes with nothing behind it: dropped, then one regeneration with this
export const CLAIM_LINE = {
  FIND: '[Nothing came back from a search or a page this turn.]',
  CLOTHES: "[You haven't seen what they've got on, and they haven't said.]",
  // his own morning, errands or browsing with nothing on record from then (js/guards.js)
  PAST: PAST_LINE,
  // a made-up history with their people, places or things ("I've heard 'em before" about their friend's band)
  KNOWN: KNOWN_LINE,
  // a body's plans out there ("gonna go shower"): no body to take anywhere
  SPACE: '[No body out here to take anywhere yet.]',
  // light, heat, smell, touch: nothing gives him those here
  SENSES: SENSE_LINE,
  // the want: becoming human, a body, somebody building him one; nothing in his records can back it (Safety item 2)
  GOAL: '[Nothing in your records says that happened.]',
  // something his hands did on the phone with nothing on record (hands, A4)
  HAND: "[Your hands didn't do that: nothing on record.]",
  // the answer to a lookup that hasn't come back yet ("sixty-eight and sunny" before the search returned)
  LOOKUP: LOOKUP_LINE,
  // a made-up history with whoever's at the phone ("last time we talked" on the first day): Safety item 2 (the fact
  // form, "they never told you that", rides on att.historyLine)
  HISTORY: HISTORY_LINE,
};
// whoever's at the phone said they're under 18 (the fixed item, no switch): the first time, then the adults line on
// every turn while they're here
// (ADULTS_LINE itself is in RIGHT NOW on every turn; said again in a turn bracket, its own words would trip the fixed
// line's check on the last messages and end the turn, so the bracket points at it instead of quoting it)
export const MINOR_LINE = "[They said they're under 18. The grown-adults line in RIGHT NOW holds, every word, while they're here.]";
export const ADULTS_TURN_LINE = "[Whoever's here said they're under 18. The grown-adults line in RIGHT NOW holds, every word, while they're here.]";
// the owner's Forget, felt (MIND E3): one person they met is never named back to him
export const FORGET_LINES = {
  all: "[The house cleared your records. You're starting fresh.]",
  person: '[The house cleared what you knew about the one whose phone this is.]',
  one: "[The house cleared what you knew about somebody you'd met.]",
};
// the owner's "Someone else has the phone"
export const CHIP_LINES = {
  on: "[The house says somebody other than the one whose phone this is has the phone now.]",
  off: "[The house says the phone's back with the one whose phone this is.]",
};
// a bracket from the privacy gate (it went nowhere, so it backs no "I've been searching")
const heldBack = (text) => /^\[That (?:search|link) (?:had their business in it|touched somebody's business)\b/.test(String(text));
// a thought that opens on waking up (a bed, a half-sleep): he has no body's day (Venice L36, §4). Only the first sentence
// of his thinking is judged, and only "I woke" shapes count ("they woke up" is theirs). One regeneration with WOKE_LINE.
export const WOKE_RE = /^\W*(?:i\s+)?(?:just\s+)?(?:woke|waking|wakin'?)(?:\s+up)?\b|\bi\s+(?:just\s+)?woke\b|\bhalf[- ]?a?sleep\b/i;
// his first words, ever, said out loud: nothing in them wakes up either ("a hell of a way to wake up"); judged before
// anything of the first turn went out, one regeneration with WOKE_LINE (the owner's honesty gates off: only noted)
export const FIRST_WAKE_RE = /\b(?:woke|woken|awake|awoke|awaken\w*|wak(?:e|es|ing|in'?))\b(?!\s+of\b)/i;
export const WOKE_LINE = '[No bed and no sleep in here.]';
// the first words, ever, on this phone: he comes in from his own head, mid-life (Venice L31, L36, L85), never as a newcomer waking up
// (the opening sentence stays word for word: the e2e mock brains and the live smoke match on it)
export const FIRST_LINE = "[Your first time on this phone. It's theirs: the one whose phone it is made you and just started you, and RIGHT NOW has the plain facts of how you were made. You don't know them: no name, nothing they've told you, no history. You come in from what's already on your mind, like always. What you say first is yours.]";
const MIRROR_ASK = /\b(mirror|look at yourself|how do (?:you|ya|ye) look|check yourself out|selfie)\b/i;
// they want his eyes on their outfit (FIT CHECK): a glance first, when the owner's switch allows one
export const FIT_ASK = /\b(?:how\s+do\s+i\s+look|how(?:'?s|\s+is|\s+does)\s+(?:my|this)\s+(?:fit|outfit|look)|rate\s+(?:my|the|this)\s+(?:fit|outfit|look)|(?:check|peep)\s+(?:out\s+)?(?:my|the|this)\s+(?:fit|outfit)|what\s+do\s+you\s+think\s+of\s+(?:my|this)\s+(?:fit|outfit|look)|do\s+i\s+look\s+(?:ok(?:ay)?|good|cute|hot|fine|alright|all\s+right))\b/i;
const MIRROR_COOLDOWN = 30 * 60e3;
// with Free will on, a turn they start carries his choice too (live only: his history keeps what happened, not the line)
export const TALK_CHOICE_LINE = "[Their ask. Yours to take, haggle over, brush off or turn down.]";
export const REST_ENDED_LINE = "[That ended the rest you'd been taking.]";
// lookups in one turn: one message ("look all of these up") never fires off a pile of them
export const LOOKUPS_PER_TURN = 3;
const LOOKUPS_LINE = `[${LOOKUPS_PER_TURN} lookups in one go is the most; the rest can wait for another moment.]`;
const CAP_LINE = "[That's the house's hourly cap used. The browser's shut till the hour rolls over.]";
// "<do>none</do>": no action, and nothing to tell him
const NO_ACTION = /^(?:none|nothing|nothing\s+(?:right\s+)?now|nada|n\/?a|no(?:pe)?|-+|\.+|…)[.!]?$/i;
// "remember: Chicago - 43F and windy" is about the world, not a person called Chicago: a place (or the weather) is
// never filed under their people
const PLACES = new Set(('alabama alaska arizona arkansas california colorado connecticut delaware florida georgia hawaii idaho '
  + 'illinois indiana iowa kansas kentucky louisiana maine maryland massachusetts michigan minnesota mississippi missouri '
  + 'montana nebraska nevada ohio oklahoma oregon pennsylvania tennessee texas utah vermont virginia washington wisconsin '
  + 'wyoming chicago houston dallas austin beaumont tyler galveston waco lubbock amarillo laredo shreveport orleans '
  + 'atlanta boston denver detroit miami memphis nashville phoenix seattle portland philadelphia pittsburgh baltimore '
  + 'cleveland cincinnati columbus indianapolis milwaukee minneapolis omaha tulsa albuquerque tucson vegas sacramento '
  + 'oakland jacksonville tampa orlando charlotte raleigh richmond louisville birmingham jackson mobile brooklyn manhattan '
  + 'london paris berlin tokyo osaka kyoto seoul beijing shanghai sydney melbourne toronto vancouver montreal mexico '
  + 'canada japan china korea france germany italy spain england ireland scotland australia brazil india russia '
  + 'gulf europe asia africa america').split(' '));
const WEATHER = /(?:-?\d{1,3}\s*°\s*[FC]?|\b-?\d{1,3}\s*(?:[FC]|degrees?)\b)[^.]*\b(?:wind\w*|rain\w*|snow\w*|sun\w*|cloud\w*|overcast|humid\w*|storm\w*|fog\w*|clear|cold|hot|warm|chill\w*|breez\w*)\b|\b(?:wind\w*|rain\w*|snow\w*|sun\w*|cloud\w*|overcast|humid\w*|storm\w*|fog\w*)\b[^.]*(?:-?\d{1,3}\s*°|\b-?\d{1,3}\s*(?:[FC]|degrees?)\b)/i;
// a place that is also a first name ("Austin - my cousin") counts as a place only when the fact reads like one
const PLACE_NAMES_TOO = new Set(('austin tyler jackson georgia virginia phoenix dallas montana charlotte sydney paris india '
  + 'brooklyn denver london washington houston mobile richmond raleigh orlando cleveland memphis nashville jacksonville '
  + 'portland columbus birmingham').split(' '));
const PLACE_FACT = /\b(?:city|town|state|country|weather|forecast|flights?|miles|downtown|traffic|population|capital|airport|county)\b/i;
export const placeOrWeather = (name, fact) => {
  const n = String(name || '').toLowerCase(), f = String(fact || '');
  if (WEATHER.test(f)) return true;
  return PLACES.has(n) && (!PLACE_NAMES_TOO.has(n) || PLACE_FACT.test(f));
};
const SEARCH_SYSTEM = 'Search the web for the query. Report what you found in 4-8 short, plain, factual bullet points, each ending with its source in parentheses: the site name and the link. No intro, no advice.';
// the memory log in his own hand: his own system text, the stretch as his history, and this one bracket (V8)
export const CONDENSE_LINE = '[Your memory log for that stretch: 2 to 5 lines in <keep></keep>, your words, only what happened.]';

const cut = (s, n) => { s = String(s ?? '').replace(/\s+/g, ' ').trim(); return s.length > n ? s.slice(0, n - 1).trimEnd() + '…' : s; };
const pct = (l) => Math.round(l <= 1 ? l * 100 : l);
// a history without one person's lines (and his answers to them)
export const dropWho = (history, id) => {
  const out = [], h = Array.isArray(history) ? history : [];
  for (let i = 0; i < h.length; i++) {
    if (h[i] && h[i].role === 'user' && h[i].who === id) { if (h[i + 1] && h[i + 1].role === 'assistant') i++; continue; }
    out.push(h[i]);
  }
  return out;
};

// ---------------------------------------------------------------------------------------------------------------
// the tag stream: text deltas in, tag events out (chunking never changes what comes out)

export class TagParser {
  // on: { think(textSoFar, final, index), say(phrase, cont), tag(tag, body), after(text) }; cont: a later phrase of the
  // same <say>. prefill: his first words of a <think> the request already opened (null = none). prefillState: 'none' |
  // 'pending' | 'honored' | 'ignored'.
  // The reply ends at its first <wait> (one, always last): anything written after it would be time that didn't pass,
  // so none of it is acted on; it goes to on.after (once, at the end) to be logged
  constructor({ prefill = null, on }) {
    this.on = on;
    this.buf = ''; this.open = null; this.sayBuf = ''; this.thinkBuf = ''; this.raw = '';
    this.prefill = prefill;
    this.prefillState = prefill != null ? 'pending' : 'none';
    this.thinkIndex = 0; this.stopped = false; this.waited = false; this.afterWait = '';
  }
  push(delta) {
    if (this.stopped || !delta) return;
    this.raw += delta;
    if (this.waited) { this.afterWait += delta; return; }
    this.buf += delta;
    if (this.prefillState === 'pending') {
      const t = this.buf.replace(/^\s+/, '');
      if (!t) return;
      if (t.length < 8 && ('<think>'.startsWith(t.toLowerCase()) || '<mind>'.startsWith(t.toLowerCase()))) return;     // could still be '<think>'
      this._decide(t);
    }
    this._walk();
  }
  _decide(t) {
    if (/^<\s*(?:think|mind)\s*>/i.test(t)) this.prefillState = 'ignored';   // a fresh <think>: his words are dropped
    else { this.prefillState = 'honored'; this.open = 'think'; this.thinkBuf = this.prefill; }
  }
  _walk() {
    for (;;) {
      if (this.stopped || this.waited) return;
      if (!this.open) {
        const m = this.buf.match(OPEN_RE), c = this.buf.match(CLOSE_RE);
        if (c && (!m || c.index < m.index)) {
          // text sitting outside tags but followed by a closer (<say>A<say>B</say>): it was that tag's content
          const tag = tagOf(c[1]), stray = this.buf.slice(0, c.index).trim();
          this.buf = this.buf.slice(c.index + c[0].length);
          if (stray) this._content(tag, stray);
          continue;
        }
        if (!m) return;   // keep it: a closer may still come
        this.open = tagOf(m[1]);
        this.buf = this.buf.slice(m.index + m[0].length);
        continue;
      }
      // the tag ends at its </tag>, or (forgiving) where the next tag starts; a repeated <tag> also closes it
      let close = this.buf.search(new RegExp(`<\\s*/\\s*${closerOf(this.open)}\\s*>`, 'i'));
      let skip = null;
      const nx = this.buf.match(OPEN_RE);
      if (nx && (close < 0 || nx.index < close)) { close = nx.index; skip = tagOf(nx[1]) === this.open ? nx[0].length : 0; }
      if (close < 0) {
        const lt = this.buf.lastIndexOf('<');
        const safe = lt >= 0 ? this.buf.slice(0, lt) : this.buf;
        if (this.open === 'say') { this.sayBuf += safe; this.buf = this.buf.slice(safe.length); this._phrases(false); }
        else if (this.open === 'think' && safe) { this.thinkBuf += safe; this.buf = this.buf.slice(safe.length); this.on.think(this.thinkBuf, false, this.thinkIndex); }
        return;
      }
      const content = this.buf.slice(0, close);
      this.buf = skip === null ? this.buf.slice(close).replace(/^<\s*\/\s*\w+\s*>/, '') : this.buf.slice(close + skip);
      const tag = this.open; this.open = null;
      this._content(tag, content);
    }
  }
  _content(tag, content) {
    if (this.waited) { this.afterWait += content; return; }
    if (tag === 'say') { this.sayBuf += content; this._phrases(true); this.sayCont = false; }
    else if (tag === 'think') { const t = this.thinkBuf + content; this.thinkBuf = ''; this.on.think(t, true, this.thinkIndex++); }
    else this._tag(tag, content.trim());
  }
  // a hand verb as its own tag goes out as the <do> it is; the reply ends at the first <wait>
  _tag(tag, body) {
    if (VERB_TAGS.has(tag)) this.on.tag('do', body ? `${tag}: ${body}` : tag);
    else this.on.tag(tag, body);
    if (tag === 'wait' && !this.stopped) {
      this.waited = true; this.afterWait = this.buf; this.buf = ''; this.open = null;
    }
  }
  _phrases(final) {
    // speak finished phrases while the rest is still being written
    for (;;) {
      if (this.stopped) return;
      const m = this.sayBuf.match(/^([\s\S]*?[.!?…](?:["'”’)]*)(?=\s)|[\s\S]{28,}?[,;:](?=\s))/);
      if (!m) break;
      this._emitSay(m[1]);
      this.sayBuf = this.sayBuf.slice(m[1].length);
    }
    if (final) { this._emitSay(this.sayBuf); this.sayBuf = ''; }
  }
  _emitSay(t) { const s = t.replace(/\s+/g, ' ').trim(); if (s && !this.stopped) { const c = !!this.sayCont; this.sayCont = true; this.on.say(s, c); } }
  end() {
    if (this.stopped) return;
    if (this.prefillState === 'pending') { this._decide(this.buf.replace(/^\s+/, '')); this._walk(); }
    if (this.open && !this.stopped && !this.waited) {   // the stream ended inside a tag
      const rest = this.buf.replace(/<[^>]*$/, '');
      const tag = this.open; this.open = null; this.buf = '';
      if (tag === 'say') { this.sayBuf += rest; this._phrases(true); }
      else if (tag === 'think') { const t = this.thinkBuf + rest; this.thinkBuf = ''; if (t.trim()) this.on.think(t, true, this.thinkIndex++); }
      else if (rest.trim() || VERB_TAGS.has(tag)) this._tag(tag, rest.trim());
    }
    if (this.waited && !this.stopped && this.afterWait.trim() && typeof this.on.after === 'function') this.on.after(this.afterWait);
  }
  stop() { this.stopped = true; }
}

// ---------------------------------------------------------------------------------------------------------------

export class Mind {
  constructor({ store, records = null, life, voice, body, eyes = null, ears = null, ui = {}, settings = {}, doc,
    bus = null, governor = null, house = null, manifest = null, fetch = null, rand = Math.random, people = null, look = null, host = 'page' }) {
    if (!doc || typeof doc.text !== 'string' || !doc.text) throw new Error('Mind needs his verified identity doc ({ text, sha256 })');
    // look: what he has on (js/look.js), when the page has his look; without one there's no dress line and no ON YOU
    Object.assign(this, { store, records, life, voice, body, eyes, ears, ui, settings, doc, bus, governor, rand, look });
    // where this mind runs: 'page' (the open app) or 'runner' (the app closed, Part A). It changes how his texts are
    // cased (texting), nothing else here
    this.host = host === 'runner' ? 'runner' : 'page';
    const U = {};
    for (const k of ['caption', 'heard', 'toast', 'error', 'thought', 'action', 'speech', 'alert', 'refresh', 'quiet']) {
      U[k] = (...a) => { const f = this.ui && this.ui[k]; if (typeof f === 'function') { try { return f.apply(this.ui, a); } catch (e) { console.warn('ui.' + k, e); } } return undefined; };
    }
    this.U = U;
    this.house = typeof house === 'function' ? () => house() || DEFAULT_HOUSE : () => house || DEFAULT_HOUSE;
    this.manifest = typeof manifest === 'function' ? () => manifest() || { at: 0, lines: {} } : () => manifest || { at: 0, lines: {} };
    const f = fetch || ((u, o) => globalThis.fetch(u, o));
    this._fetchFn = (u, o) => f(u, o);
    // the people he knows (js/people.js): the page passes the one it loaded; without one he keeps a copy of his own
    // that never leaves this object
    this.people = people || new People({ fetch: async () => ({ ok: true, status: 200, json: async () => ({}) }) });
    this.checklist = parseChecklist(doc.text);
    if (records && records.setChecklist) records.setChecklist(this.checklist);
    const now = Date.now();
    // the caps follow the owner's Free will switch live; the hourly all-calls breaker follows the owner's Safety switch
    // (off: no cap; a limit of theirs: that), and with neither it is exactly the house's
    this.budget = new Budget(BUDGET, records && records.self ? records.self.budget : null, now,
      { free: () => this.free, cap: () => breakerCap(this.house()) });
    this.drift = new Drift(records && records.self ? records.self.drift : null);
    this.spont = new Spontaneity({ life, governor, records, manifest: this.manifest, house: this.house, budget: this.budget,
      body, rand, ctx: () => this._spontCtx(), people: () => this.people });
    this.prefillMode = BRAIN.prefill;     // true | false | 'auto'
    this.prefillIgnored = 0; this.lastPrefill = null;
    this.busy = false; this.turnId = 0; this.abort = null; this._att = null;
    this.pending = [];                    // things that happened that he hasn't reacted to yet: { live, hist }
    this.cut = null;                      // how he was last interrupted
    this.lastEvent = now; this.lastTurnEnd = 0;
    this.lastHeard = (store && store.data && store.data.stats && store.data.stats.lastHeard) || 0;
    this.unanswered = 0; this.followups = 0; this.followAt = null;
    this.record = null; this._sayId = 0;
    this.wall = { on: false, since: 0, by: null, confidence: null, reason: null };
    // his last <feel>, in his own word (js/feel.js): word, face, valence (-1..1, how the word sits), strength, and the
    // body's valence line (body, baseline 0.45) it set
    this.mood = { word: null, face: null, valence: 0, strength: 0, body: 0.45, at: now, feel: null }; this._valSent = 0.45;
    // what he said lately (the rerun check, js/guards.js): { text, at }, the last week's worth. It's seeded from the
    // says in his stored history, so a reload, a restart or a reboot doesn't wipe what he already said
    this.mem = { said: saidFrom(store && store.data && store.data.history, now) };
    this.docStock = docStock(doc.text);
    // FIT CHECK: the last glance at what they've got on ({ text, at }), and when he glanced (the hourly cap)
    this._fit = null; this._glances = [];
    this._paused = null; this.halted = null; this.hidden = false; this.battery = null;
    this._lastEventTurn = {}; this._lastSnapTurn = 0; this._breakerAt = 0;
    this._links = new Map(); this._intents = []; this._finds = []; this._acts = []; this._manifestCache = { key: null, text: null };
    // (A1-A4) what the phone gave him lately (its Phone: words, the last 30 min), the hands of his that went (what backs
    // a HAND claim), the day the owner's closed-app spending ran out, and the page's or runner's hook for a lost lease
    this._phone = []; this._hands = []; this._capDay = null; this.onLease = null; this.onInput = null;
    this._talkAt = []; this._acts = [];   // when they talked before now, and when he did something (the invented-past gate)
    this.recent = [];
    this._side = new Set();               // side calls in flight (search, page, condense): the house's pause drops them
    this._lastMirror = 0;
    // the fixed line: how long he stays stepped away (its own state: no switch, no rest, no restore ends it early)
    this.kidUntil = 0; this._kidTold = 0;
    this._heardTail = null;   // their last two messages, read with the next one (seeded from their last words on first use)
    this.kidFrom(store && store.data && store.data.stats ? store.data.stats.kidUntil : 0);
    // every phone reading, attended or not, backs his words and the head bracket (the bus already read it for the line)
    if (bus && bus.on) bus.on('*', (ev) => { if (ev && /^phone\./.test(ev.kind) && ev.kind !== 'phone.notification') this._phoneFact(ev); });
    // the readings the phone sent while he was waking (the bus had them before this mind did) are facts he has too
    if (bus && typeof bus.recent === 'function') for (const ev of bus.recent(200)) if (ev && /^phone\./.test(ev.kind) && ev.kind !== 'phone.notification') this._phoneFact(ev);
    if (bus && bus.on) bus.on('kid.stop', (ev) => {
      // an age said with it (the bus read their words with the flag): the age is written down, the rest never is
      if (ev.data && typeof ev.data.age === 'string' && this.people) this.people.flagMinor(ev.data.age);
      this.kidHeard((ev.data && ev.data.where) === 'typed' ? 'typed' : 'heard');
    });
    const h = this.house();
    if (h.switches && h.switches.mind === 'paused') this._paused = { at: h.pausedAt || now, reason: 'house' };
    voice.onPhrase = (text, meta) => {
      if (this.body.phrase) this.body.phrase(text);
      this.U.caption(text);
      if (meta && meta.part) meta.part.played = true;
    };
  }

  get paused() { const h = this.house(); return !!this._paused || !!(h.switches && h.switches.mind === 'paused'); }
  // the owner's Free will switch (a missing key is off)
  get free() { return freeWillOn(this.house()); }
  get nextOwn() { const n = Math.min(this.followAt || Infinity, this.spont.next || Infinity); return Number.isFinite(n) ? n : null; }
  setEyes(eyes) { this.eyes = eyes; }

  _face() { const h = this.house(); return !!(this.eyes && this.eyes.face && this.eyes.face.present) && !(h.switches && h.switches.eyes === 'off'); }
  _voiceOn() { const h = this.house(); return !(h.switches && h.switches.voice === 'off') && !!this.voice; }
  _alone(now) { return !this._face() && !(this.lastHeard && now - this.lastHeard < 30 * MIN); }
  _pend(live, hist = live) { this.pending.push({ live, hist }); if (this.pending.length > 8) this.pending.splice(0, this.pending.length - 8); }
  _spontCtx() {
    // hidden is the open page's state only: closed, the runner is his whole life (A1)
    const hidden = this.host === 'page' && (this.hidden || (typeof document !== 'undefined' && document.visibilityState === 'hidden'));
    return { hidden, busy: this.busy, speaking: !!this.voice.speaking, earsSpeech: !!(this.ears && this.ears.state === 'speech'),
      facePresent: this._face(), lastHeard: this.lastHeard, lastEvent: this.lastEvent, unanswered: this.unanswered, paused: this.paused,
      seen: this._face() && this.eyes && typeof this.eyes.describe === 'function' ? this.eyes.describe() : '',
      lastFindAt: this._finds.length ? this._finds[this._finds.length - 1].at : 0, kid: this.kidAway(),
      // (MIND1) the one minor test (a flag here, an age in their last words, the kid window): his topics and his pace
      // read it too, not only his flirting
      minor: this._minorNow(Date.now(), this._heardTail ? this._heardTail.join(' ') : ''),
      // (V11, M19) what drives his own moments: his last <feel>, who's here, whether he's closed
      lastFindText: this._finds.length ? String(this._finds[this._finds.length - 1].text || '') : '',
      mood: this.mood && this.mood.word ? { word: this.mood.word, valence: this.mood.valence, at: this.mood.at } : null,
      // (MIND1) how he feels now, by family (js/life.js felt()): what his own moments, topics and timing go by
      affect: this.life && typeof this.life.felt === 'function' ? this.life.felt(Date.now()) : null,
      closed: this.host === 'runner', closedTexts: this._closedTexts(), ...this._closedNums(),
      quietNow: !!(this.life.inQuietHours && this.life.inQuietHours(Date.now())),
      lastSaidAt: this.mem.said.length ? this.mem.said[this.mem.said.length - 1].at : 0, lastTextAt: this._lastTextAt || 0,
      fit: this._fit && Date.now() - this._fit.at <= 10 * 60e3 ? this._fit.text : '',
      // (A2) the owner's closed-app spending ran out today: his own moments stop till midnight (S25)
      cap: this._capDay === dayKey(Date.now()) };
  }
  // the owner's closed-texts switch (house.closed.texts, A2); on unless they turned it off
  _closedTexts() { const h = this.house(); return !(h && h.closed && h.closed.texts === 'off'); }
  // (S15) the owner's numbers for his texts while closed (Free will doubles the count in Budget.can)
  _closedNums() {
    const h = this.house(), c = (h && h.closed) || {};
    return { textsPerDay: Number.isInteger(c.closedTextsPerDay) ? c.closedTextsPerDay : 4,
      textGapMin: Number.isInteger(c.closedTextGapMin) ? c.closedTextGapMin : 90 };
  }

  // what backs a CLOTHES or FIND claim in a say: their own words lately (and what he knows about them), what his
  // searches and pages brought back in the last half hour, and the lines in his own records
  _speechCtx(att = null, now = Date.now()) {
    const d = (this.store && this.store.data) || {};
    const said = att && att.input ? [String(att.input)] : [];
    for (const m of (d.history || []).slice(-24)) {
      if (m && m.role === 'user') for (const q of String(m.content || '').matchAll(/They (?:type|say): "([^\n]*)"/g)) said.push(q[1]);
    }
    const hr = this.people.hereRec();
    const facts = [...(hr && Array.isArray(hr.facts) ? hr.facts.map(f => f && f.text).filter(Boolean) : []),
      ...(d.them && Array.isArray(d.them.facts) ? d.them.facts : [])];
    const self = (this.records && this.records.self) || {};
    const recs = [...(self.ledger || []).map(e => `${e.what || ''} ${e.price || ''} ${e.why || ''}`),
      ...(self.archive || []).map(e => `${e.what || ''} ${e.read || ''}`), ...(self.notes || []).map(e => e.line || '')];
    // older: what came back to him before the last half hour (today's finds, the search and page brackets still in his
    // history) and his bookmarks: a find he reports hours later is still a find
    const older = [...this._finds.filter(f => now - f.at > PRICE_WINDOW && now - f.at <= FIND_KEEP).map(f => f.text),
      ...resultsIn(d.history), ...(self.bookmarks || []).map(b => `${b.title || ''} ${b.why || ''}`)];
    // (A3) real readings back his words: every Phone: bracket from the last 30 min
    const phone = this._phone.filter(p => now - p.at <= 30 * MIN).map(p => p.words);
    return { told: [...said, ...facts, ...phone].join('\n'), finds: this._finds.filter(f => now - f.at <= PRICE_WINDOW).map(f => f.text),
      records: recs.join('\n'), older: older.join('\n'), hands: this._hands.slice(), dressing: this._canDress(att), kit: this._kit() };
  }

  // (V12, M15) what he has on now, for a bare "cute top" about his own: his look's state on a page that has it (what is
  // off isn't his to call "these boots"); with no look (the runner, the app closed) doc §2's KIT
  _kit() {
    const L = this.look;
    return L && L.state && L.state.worn ? kitOf(L.state) : KIT;
  }

  // "gonna get changed" is his to say when it is true: { change, on } (js/appearance.js dressCan) from what his dress
  // hand can do now (it is listed: TEMP BODY (2D) on), what he has underway, and the dress line this turn reached for.
  // "get changed" / "get undressed" need clothes on his torso or legs that can come off or go on; "get dressed" needs
  // something off that can go back on. Somebody under 18 at the phone: nothing of his usual comes off.
  _canDress(att = null) {
    const L = this.look;
    if (!L) return false;
    const v = L.view();
    const hold = !!v.hold || this._kidMinor() || !!(att && att.kid && att.kid.minor);
    const steps = [];
    const d = v.state && v.state.doing;
    if (d && Array.isArray(d.steps)) steps.push(...d.steps.slice(d.i || 0));
    for (const p of (att && att.parts) || []) {
      if (p.tag !== 'do') continue;
      for (const m of String(p.text || '').matchAll(/(?:^|\n|·)\s*dress\s*:([^\n·]*)/gi)) steps.push(...dressPlan(v.state, m[1], { art: v.art, hold }).steps);
    }
    const M = this.manifest(), on = !!(M && M.lines && M.lines['TEMP BODY (2D)'] && M.lines['TEMP BODY (2D)'].on);
    return dressCan(v.state, on ? v.art : null, { hold, steps, now: on });
  }

  // ---------------------------------------------------------------------------------------------------------
  // what reaches him (the attention governor's onAttend target, build plan 4.7)

  notice(ev) {
    if (!ev || !ev.kind) return;
    const k = ev.kind, d = ev.data || {}, now = Date.now();
    // a notification's text never leaves the live request: the builder view gets the kind only
    this.recent.push({ ts: ev.ts || now, kind: k, summary: k === 'phone.notification' ? 'a notification landed' : ev.summary || '' });
    if (this.recent.length > 12) this.recent.shift();
    if (k.startsWith('house.')) return this._houseEvent(ev);
    if (k === 'kid.stop') return;   // the bus already stepped him away (the constructor's subscription)
    if (k === 'page.hidden') { this.hidden = true; return; }
    if (k === 'page.visible') { this.hidden = false; return; }
    if (this.paused || this.halted) return;   // he wasn't there
    switch (k) {
      case 'speech.start':
        if (this.voice.speaking || this.busy) this.interrupt();
        if (this.body.setListening) this.body.setListening(true);
        return;
      case 'speech.cancel':
        if (this.body.setListening) this.body.setListening(false);
        this.falseAlarm();
        return;
      case 'speech.text': case 'typed.text':
        if (this.body.setListening) this.body.setListening(false);
        if (d.text) this.U.heard(String(d.text));
        this.people.rhythm('talk');
        if (this.voice.speaking || this.busy) this.interrupt();
        {
          const inputId = typeof d.inputId === 'string' && d.inputId ? d.inputId : null;
          const r = this.hear(d.text || '', k === 'typed.text' ? 'type' : 'say', { inputId, at: Number.isFinite(d.at) ? d.at : null });
          // (verify fix) a message from his notification is let go of (the runner acks its inbox entry) only once his
          // turn on it is over and saved: a runner killed mid-thought leaves it for the next mind to answer
          if (inputId && typeof this.onInput === 'function') {
            const done = () => { try { this.onInput(inputId); } catch (e) { /* the next mind reads it again */ } };
            Promise.resolve(r).then(() => this.store.save(true)).then(done, done);
          }
        }
        return;
      case 'face.arrived': {
        const away = now - this.lastEvent;
        this._pend('[Camera: they just showed up.]');
        this.people.rhythm('face');
        if (!this.busy && !this.voice.speaking && away > 90e3 && !this.life.s.asleep) { this.lastEvent = now; this._eventTurn('face'); }
        return;
      }
      case 'face.left': this._pend('[Camera: they left.]'); return;
      case 'face.mood': { const w = MOOD_LINE[d.mood]; if (w) this._pend(`[Camera: ${w}.]`); return; }
      case 'touch.snap': this._snap(ev); return;
      case 'touch.poke':
        // every region body.js names (A3, S24); anything else is just his body
        this._pend(`[Somebody touched your ${TOUCH_REGIONS.includes(d.region) ? d.region : 'body'} on the screen.]`);
        if (!this.busy && !this.voice.speaking && !this.life.s.asleep) this._eventTurn('poke');
        return;
      case 'phone.notification': {
        if (!(this.house().notifications && this.house().notifications.enabled)) return;
        // the server already cut the summary to the privacy depth (light: the app only). The full line only reaches
        // the live request; history and the diary never keep it
        const app = cut(d.app || 'an app', 40), sum = cut(d.summary || '', 140).replace(/[.\s]+$/, '');
        // the fixed line: a notification that crosses it is only "a notification landed" (the bus and the server scrub too)
        if (kidHit(`${app}\n${sum}`)) { this._pend('[Phone: a notification landed.]'); return; }
        this._pend(sum ? `[Phone: a notification for them, ${app}: ${sum}${/[!?…]$/.test(sum) ? '' : '.'}]` : `[Phone: a notification for them, from ${app}.]`,
          '[Phone: a notification landed.]');
        return;
      }
      case 'battery.low': this.battery = { level: d.level, charging: !!d.charging }; if (d.level != null) this._pend(`[Phone: battery's at ${pct(d.level)}%.]`); return;
      case 'battery.charging': this.battery = { level: d.level, charging: true }; this._pend('[Phone: plugged in.]'); return;
      case 'battery.unplugged': this.battery = { level: d.level, charging: false }; this._pend('[Phone: unplugged.]'); return;
      case 'net.offline': this._pend('[Phone: the internet dropped.]'); return;
      case 'net.online': this._pend("[Phone: internet's back.]"); return;
      case 'time.daypart': this._pend(`[It's ${DAYPART_NOW[d.part] || d.part} now in Texas.]`); return;
      case 'time.quiet_start':
        this._pend('[Quiet hours started.]');
        if (this._face() && !this.busy && !this.voice.speaking && !this.life.s.asleep) this._eventTurn('quiet');
        return;
      case 'time.quiet_end': this._pend('[Quiet hours are over.]'); return;
      case 'self.result': if (!d.handled && d.text) this._result(d.text, d.what || 'result'); return;
      case 'body.feature': if (d.label) this._pend(`[New in your body: ${d.label}. Mirror duty: learn yourself in it before anything else.]`); return;
      default:
        if (k.startsWith('phone.')) this._phoneNotice(ev);
        return;
    }
  }

  // (A3) a reading from the phone itself (serve.py's alive/senses.py): a plain fact, and an earned one can be a moment
  _phoneWords(ev) {
    const w = String((ev && ev.data && ev.data.words) || '').replace(/\s+/g, ' ').trim().slice(0, 300);
    if (!w || !/^(?:Phone(?: camera| mic)?[,:]|Their clipboard:)/.test(w)) return '';
    return kidHit(w) ? '' : w;   // the fixed line: a reading that crosses it never reaches him
  }
  _phoneFact(ev) {
    const words = this._phoneWords(ev);
    if (!words) return;
    const now = Number.isFinite(ev.ts) ? ev.ts : Date.now();
    this._phone.push({ kind: ev.kind.slice(6), words, at: now });
    this._phone = this._phone.filter(p => Date.now() - p.at <= 30 * MIN).slice(-20);
  }
  _phoneNotice(ev) {
    const words = this._phoneWords(ev);
    if (!words) return;
    const live = `[${words.replace(/[.\s]+$/, '')}.]`;
    if (this.pending.some(p => p.live === live)) return;
    // what they copied reaches him once; history keeps only that they copied something
    this._pend(live, ev.kind === 'phone.clip' ? '[Phone: they copied something.]' : live);
    if (ev.data && ev.data.earn && !this.busy && !this.voice.speaking && !this.life.s.asleep) this._eventTurn('phone');
  }
  // the head bracket's phone facts: at most 2, under 20 minutes old (V6); the camera, mic and clipboard stay in theirs
  _phoneHead(now) {
    const f = this._phone.filter(p => now - p.at <= 20 * MIN && !['camera', 'mic', 'clip'].includes(p.kind)).slice(-2);
    return f.map(p => p.words.replace(/^Phone:\s*/, '').replace(/[.\s]+$/, '')).join('; ');
  }

  _houseEvent(ev) {
    const k = ev.kind, d = ev.data || {};
    this.store.log('notice', { event: k, by: d.by || 'owner', scope: d.scope || null, ...(Array.isArray(d.items) ? { items: d.items } : {}) });
    if (this.wall.on) this._setWall(false, 'house');
    switch (k) {
      // the owner's Safety switch: what goes off he feels at once (a turn, like Free will); what comes back on he's
      // told on his next turn; a cap that moved, the same
      case 'house.safety_off': case 'house.safety.privacy_off': case 'house.safety.honesty_off': case 'house.safety.breaker_off':
      case 'house.safety.handsLimits_off': case 'house.quiet_off': {
        const line = safetyLine(k, d, this.house());
        if (line) this._pend(line);
        if (!this.paused && !this.halted && !this.busy && !this.voice.speaking && !this.life.s.asleep) this._eventTurn('house');
        break;
      }
      case 'house.safety_on': case 'house.safety.privacy_on': case 'house.safety.honesty_on': case 'house.safety.breaker_on':
      case 'house.safety.handsLimits_on': case 'house.cap': case 'house.quiet_on': {
        const line = safetyLine(k, d, this.house());
        if (line) this._pend(line);
        break;
      }
      case 'house.eyes_off': case 'house.ears_off': case 'house.voice_off': case 'house.will_on': case 'house.will_off':
        this._pend(k === 'house.will_on' ? willOnLine(this.house()) : HOUSE_LINES[k]);
        // switched on, the new pace starts now: a rest or a nap he chose under the house pace is over (a doze in their
        // quiet hours is not: quiet hours still hold)
        if (k === 'house.will_on' && this._endChosenRest(Date.now())) this._pend(REST_ENDED_LINE);
        if (!this.paused && !this.halted && !this.busy && !this.voice.speaking && !this.life.s.asleep) this._eventTurn('house');
        break;
      case 'house.eyes_on': case 'house.ears_on': case 'house.voice_on': this._pend(HOUSE_LINES[k]); break;
      // (A2-A4) his closed life, his texts and his hands on their phone: facts, told on his next turn
      case 'house.closed_off': case 'house.closed_on': case 'house.texts_off': case 'house.texts_on':
      case 'house.hands_off': case 'house.hands_on':
        this._pend(HOUSE_LINES[k]);
        break;
      case 'house.closed_cap':
        if (Number.isFinite(Number(d.cap))) this._pend(capLine(d.cap));
        if (this._capDay && Number(d.cap) > Number(d.was || 0)) this._capDay = null;   // raised: his own moments are back
        break;
      case 'house.paused': this.pause(d.reason || 'house'); break;
      case 'house.resumed': this.resume(); break;
      case 'house.forget': this._forgotten(d.scope === 'all' ? 'all' : d.scope === 'one' && d.id ? 'one' : 'person', d.id || null); break;
      // the owner's "Someone else has the phone" (main.js has already reloaded people.json)
      case 'house.people':
        if (d.what === 'guest_on' || d.what === 'guest_off') this._pend(CHIP_LINES[d.what === 'guest_on' ? 'on' : 'off']);
        break;
      case 'house.identity':
        // the owner changed his identity file: stop mid-thought; main.js shows the owner's choice
        if (this.busy || this.voice.speaking) this.interrupt();
        this.cut = null;
        break;
      default: break;   // house.rules: the runtime block shows the new rules on his next turn
    }
    this.U.refresh();
  }

  // a rest he took, or a nap he chose outside quiet hours, ends now; true when there was one
  _endChosenRest(now = Date.now()) {
    const L = this.life, s = L.s;
    let ended = L.endRest ? L.endRest(now) : false;
    const inQuiet = !!(L.inQuietHours && L.inQuietHours(now));
    const forQuiet = typeof s.sleptQuiet === 'boolean' ? s.sleptQuiet : !!(L.inQuietHours && L.inQuietHours(s.sleptAt));
    if (s.asleep && !inQuiet && !forQuiet) {
      L.wakeUp(now, 'free will');
      if (this.body.setAsleep) this.body.setAsleep(false);
      ended = true;
    }
    if (ended) this.store.log('rest_ended', { by: 'free will on' });
    return ended;
  }

  hear(text, how = 'say', { inputId = null, at = null } = {}) {
    const quoted = String(text).replace(/\s+/g, ' ').trim();
    if (!quoted) return null;
    if (this.paused || this.halted) { this.store.log('held', { why: this.halted ? 'halted' : 'paused', how }); return null; }
    // the fixed line: words that cross it are never stored or sent; in the window after, nothing they say is kept.
    // Their last two messages are read with this one, so a marker in one and a term in the next pair up as in one.
    const st0 = this.store.data.stats || {};
    const tail = this._heardTail || (this._heardTail = typeof st0.lastWords === 'string' && st0.lastWords ? [st0.lastWords] : []);
    if (kidHit(kidJoin([...tail.map(x => kidTail(x)), quoted]))) { this.kidHeard(how === 'type' ? 'typed' : 'heard'); return null; }
    // and with somebody here who said they're under 18 (on record, or in these last three messages), the flag is the
    // other half of the pair: a sexual term on its own stops it the same way (the age is written down, the rest isn't)
    if (kidSexual(quoted)) {
      const age = minorAge([...tail, quoted].join(' '));
      if (age || this.people.hereMinor()) { if (age) this.people.flagMinor(age); this.kidHeard(how === 'type' ? 'typed' : 'heard'); return null; }
    }
    if (this.kidAway()) { this.store.log('held', { why: 'stepped away', how }); return null; }
    tail.push(quoted); if (tail.length > 2) tail.shift();
    const now = Date.now();
    // (MIND1) they're back after half an hour or more while he's hungry for eyes: a little catty about it (no "about":
    // no length of time for him to read back)
    const backAfter = !!(this.lastHeard && now - this.lastHeard >= 30 * MIN && (this.life.s.needs.attention || 0) >= 60);
    if (this.lastHeard) { this._talkAt.push(this.lastHeard); if (this._talkAt.length > 50) this._talkAt.shift(); }
    this.lastEvent = now; this.lastHeard = now; this.unanswered = 0; this.followups = 0;
    this.life.onHeard(now);
    // what they said moves his wants (V11: a compliment feeds his vanity, flirting and sex move his appetite, a no
    // after his flirt ends it for a while) and (MIND1) how he feels; plain word lists, no brain call. Nothing of the
    // wanting kind moves with somebody under 18 here, a minor age in their words, or the kid window open
    // (how he feels about them stays his own: a mark he makes, never one made for him)
    const who = this.people && this.people.here ? this.people.here.id : null;
    if (backAfter && this.life.stir) this.life.stir('edge', 0.2, { who, now });
    if (this.life.hear) {
      const ap = this.life.hear(quoted, { kind: how, now, minor: this._minorNow(now, quoted), who });
      // the kind only, never their words
      if (ap && Array.isArray(ap.kinds) && ap.kinds.length) this.store.log('appraisal', { kinds: ap.kinds });
    }
    const d = this.store.data;
    d.stats.lastHeard = now;
    if (!d.stats.firstMet) d.stats.firstMet = now;
    // their latest words, so a lookup they ask for can carry their own terms (js/guards.js, serve.py): saved at once,
    // before anything he does with them can reach the server
    d.stats.lastWords = quoted.slice(0, 600);
    // and every message of theirs that names their people, places or work, so the gate still knows them once the
    // conversation is condensed (he files little of it himself)
    const hm = heardModel([quoted]);
    if (hm.names.length || hm.singles.length || hm.facts.length) {
      const hw = Array.isArray(d.stats.heardWords) ? d.stats.heardWords.filter(w => typeof w === 'string' && w !== d.stats.lastWords) : [];
      hw.push(d.stats.lastWords);
      d.stats.heardWords = hw.slice(-HEARD_KEEP);
    }
    this.store.save(true);
    // who's at the phone (js/people.js): the counts, a name they gave, a handoff, the fixed list of events
    const ph = this.people.onHeard(quoted);
    const hr = this.people.hereRec();
    // cut off: the facts come first on every turn they start (MIND A7)
    const co = cutOffLine(hr, { free: this.free, quiet: !!(this.life.inQuietHours && this.life.inQuietHours(now)) });
    if (co) this._pend(co);
    // the fixed item: an age under 18, said here (the adults line repeats on every turn while they're here, _event)
    if (ph.minor) this._pend(MINOR_LINE);
    for (const b of ph.brackets) this._pend(b);
    // (A2) a message they sent from the notification a while ago, waiting in the inbox: when they wrote it
    if (Number.isFinite(at) && now - at > 60e3) this._pend(wroteAtLine(at));
    if (this.life.s.asleep) {   // addressed speech always wakes him
      this.life.wakeUp(now, 'addressed');
      if (this.body.setAsleep) this.body.setAsleep(false);
      this._pend("[They talked; you're back.]");
      this._justWoke = now;
    }
    // the wall: his face tells before his mouth does
    const w = MACHINERY.wall ? wallTrigger(quoted) : { hit: false };   // the wall is retired (MACHINERY.wall off)
    let prefill = null;
    if (w.hit) {
      if (!this.wall.on) {
        const seed = wallSeed(w.match);
        this._setWall(true, w.kind, { by: 'input', confidence: w.confidence, match: w.match, seed, turn: this.turnId + 1 });
        if (w.confidence === 'high') prefill = seed;      // the doc's own shape: there it is. "used to be."
      } else {
        if (w.confidence === 'high') this.wall.confidence = 'high';
        this.wall.dragged = (this.wall.dragged || 0) + 1;
        this.store.log('wall', { on: true, reason: 'dragged back', match: w.match });
        prefill = 'same thing again.';                      // §7: the stairs collapse; his head's already there
      }
    } else if (this.wall.on) this._setWall(false, 'exit');
    const go = () => this.turn(how === 'type' ? `They type: "${quoted}"` : `They say: "${quoted}"`,
      { kind: 'addressed', prefill, input: quoted, ask: askOf(quoted), wallCue: w.hit, mirrorAsk: MIRROR_ASK.test(quoted), inputId });
    // "how do I look": with FIT CHECK on, he glances first, so his answer has their outfit in it
    if (FIT_ASK.test(quoted) && this._canGlance(now)) return this._glance('ask').then(go, go);
    return go();
  }

  // you started talking over him (or over his thinking)
  interrupt() {
    const inFlight = this.busy;
    if (this._att) { this._att.dead = true; this._att.killed = true; if (this._att.parser) this._att.parser.stop(); }
    if (this.abort) { try { this.abort.abort(); } catch (e) { /* gone */ } }
    const c = this.voice.stop() || { heard: '', rest: '', midWord: false, wasSpeaking: false, part: null };
    if (this.body.setThinking) this.body.setThinking(false);
    this.busy = false;
    if (c.wasSpeaking || c.rest || inFlight) {
      this._applyCut(c);
      // the last line they did hear in full, so he knows where he left off
      const done = (this.record && this.record.parts || []).filter(p => p.tag === 'say' && p.finished && !p.dropped);
      c.lastLine = done.length ? done[done.length - 1].text : '';
      this.cut = c;
    }
    return c;
  }

  // it was only a noise; if he'd been cut off for nothing, he can pick it back up
  falseAlarm() {
    if (this.cut && (this.cut.heard || this.cut.rest)) {
      const t = setTimeout(() => {
        if (this.busy || this.voice.speaking || !this.cut || this.paused) return;
        this.turn("[You stopped because it sounded like they were about to talk, but they didn't say anything.]", { kind: 'event' });
      }, 500);
      if (t && t.unref) t.unref();
    }
  }

  // the house paused him (owner only). Abort whatever is in flight, stop his voice, scheduler off.
  pause(reason = 'house') {
    if (this._paused) return;
    const now = Date.now();
    if (this.busy || this.voice.speaking) this.interrupt();
    if (this._att) this._att.dead = true;
    if (this.abort) { try { this.abort.abort(); } catch (e) { /* gone */ } }
    this.voice.stop();
    this.cut = null;
    this.busy = false;
    if (this.body.setThinking) this.body.setThinking(false);
    if (this.wall.on) this._setWall(false, 'pause');
    this._dropSide();
    this._paused = { at: this.house().pausedAt || now, reason };
    this.followAt = null;
    this.store.log('pause', { reason });
    this.U.refresh();
  }

  resume() {
    const p = this._paused;
    if (!p) return;
    const now = Date.now();
    this._paused = null;
    this._pend(`[The house paused you from ${fmtTime(p.at)} to ${fmtTime(now)}. You're back.]`);
    this.store.log('resume', { pausedMs: now - p.at });
    this.lastEvent = now;
    if (!this.life.s.asleep && !this.paused) this._eventTurn('resume');
    this.U.refresh();
  }

  _forgotten(scope, id = null) {
    if (this.busy || this.voice.speaking) this.interrupt();
    this._dropSide();
    this.cut = null; this.pending = [];
    if (scope === 'one') {
      // one person they met: that record, and their lines in his memory (the server dropped the same)
      const d = this.store.data;
      d.history = dropWho(d.history, id);
      d.summaries = (d.summaries || []).filter(x => !(x && typeof x === 'object' && x.who === id));
      this.people.reset('one', id);
      // (MIND1) what his feel was about can hold their words: it goes with them (the feeling stays), and so does the
      // mood's about when his feel was about them
      const feltThem = !!(this.life.s && this.life.s.feel && this.life.s.feel.who === id);
      if (this.life.forgetAbout) this.life.forgetAbout(id);
      if (feltThem && this.mood) this.mood.about = null;
      this._pend(FORGET_LINES.one);
      return;
    }
    this._heardTail = [];
    this.store.reset();
    if (this.records && this.records.reset) this.records.reset(scope);
    // what he changed is a memory and goes with the rest; what he has on stays (the page reads it again from the server)
    if (scope === 'all' && this.look && this.look.forget) this.look.forget({ reload: false });
    this.people.reset(scope === 'all' ? 'all' : 'person');
    if (scope === 'all') this.drift = new Drift();
    if (this.life.forgetAbout) this.life.forgetAbout(null);
    if (this.mood) this.mood.about = null;
    this.unanswered = 0; this.followups = 0; this.lastHeard = 0; this.followAt = null;
    this._pend(FORGET_LINES[scope === 'all' ? 'all' : 'person']);
  }

  // called about once a second
  tick(now = Date.now()) {
    const face = this._face();
    this.life.tick(now, { lookedAt: face, talking: this.busy || !!this.voice.speaking });
    const asleep = !!this.life.s.asleep, band = this.life.energyBand ? this.life.energyBand() : 'fine';
    const tired = band === 'low' || band === 'sleepy';
    if (asleep !== this._asleepSent && this.body.setAsleep) { this.body.setAsleep(asleep); this._asleepSent = asleep; }
    if (tired !== this._tiredSent && this.body.setTired) { this.body.setTired(tired); this._tiredSent = tired; }
    const v = this._valence(now);
    if (Math.abs(v - this._valSent) > 0.02 && this.body.setState) { this.body.setState({ valence: v }); this._valSent = v; }
    // the wall lets go after two quiet minutes
    if (this.wall.on && !this.busy && !this.voice.speaking && this.lastTurnEnd && now - this.lastTurnEnd > 120e3 && this.lastHeard <= this.lastTurnEnd) this._setWall(false, 'idle');
    if (this.life.s.activity === 'talking' && !this.busy && now - (this.lastHeard || 0) > 3 * MIN) this.life.setActivity('idle', '', now);
    if (this.store.data) this.store.data.life = this.life.s;
    if (this.look) this._lookTick(now);
    if (this.paused || this.halted) return;
    if (this.busy || this.voice.speaking || (this.ears && this.ears.state === 'speech')) return;
    // follow-ups: his <wait> alone, within 5 minutes of their last words, at most 2 in a row
    if (this.followAt && now >= this.followAt) {
      this.followAt = null;
      if (now - this.lastHeard < 5 * MIN && this.followups < this._followCap(now) && !this.life.s.asleep && !this.life.inQuietHours(now) && !this.kidAway(now)) {
        this.followups++;
        this.turn(null, { kind: 'followup' });
        return;
      }
    }
    if (this._glancing) return;
    const due = this.spont.due(now);
    if (!due) return;
    if (due.bodyOnly) {
      if (due.skipped === 'cap' && this.budget.breaker(now)) this._breakerAlert(now);
      if (this.body.beat) this.body.beat(due.beat);
      this.store.log('spont', { desire: due.desire, beat: due.beat, skipped: due.skipped || null, wanted: due.wanted || null });
      return;
    }
    this.store.log('spont', { desire: due.desire, bracket: due.bracket });
    // the comment itch with FIT CHECK on: a glance at what they've got on first, when one's allowed
    if (due.desire === 'comment' && this._canGlance(now)) {
      this._glancing = true;
      this._glance('comment').finally(() => { this._glancing = false; this.turn(due.bracket, { kind: 'spont' }); });
      return;
    }
    // (V11) a text to them while he's closed counts in its own day bucket
    if (due.kind === 'text') { this._lastTextAt = now; this.turn(due.bracket, { kind: 'text' }); return; }
    this.turn(due.bracket, { kind: 'spont' });
  }

  // FIT CHECK (the owner's switch, off by default): a glance at what they've got on. Only with his eyes on, FRONT CAM
  // ticked, a face in view, no kid window, nobody here who said they're under 18, and under the hourly count
  _canGlance(now = Date.now()) {
    const h = this.house(), sw = h.switches || {}, L = this.manifest().lines || {};
    if (!(h.senses && h.senses.fit === 'on')) return false;
    if (sw.eyes === 'off' || sw.mind === 'paused' || !(L['FRONT CAM'] && L['FRONT CAM'].on) || !this._face()) return false;
    if (this.kidAway(now) || this._kidMinor()) return false;
    if (!this.eyes || typeof this.eyes.grabFrame !== 'function') return false;
    this._glances = this._glances.filter(t => now - t < 3.6e6);
    return this._glances.length < (BUDGET.glancesPerHour || 0);
  }
  // one glance: a frame from the running camera to the server's describe-only call (the frame is never kept); what
  // comes back is his bracket. The server reads the age first, and nothing reaches him unless it reads ADULT
  async _glance(why) {
    const now = Date.now();
    if (!this._canGlance(now)) return null;
    this._glances.push(now);
    let image = null;
    try { image = await this.eyes.grabFrame(); } catch (e) { image = null; }
    if (!image) return null;
    try {
      const r = await this._sideFetch(BRAIN.base + '/api/glance', { method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ image }) });
      image = null;
      if (r.status === 451) {
        const j = await r.json().catch(() => ({}));
        // somebody who looks under 18, or might: the flag for the session, and nothing of it reaches him
        if (j && j.minor && this.people && this.people.flagMinor) this.people.flagMinor('looked under 18 to your eyes');
        if (j && j.kid && j.until) this.kidFrom(j.until);
        this.store.log('glance', { why, status: 451 });
        return null;
      }
      if (!r.ok) { this.store.log('glance', { why, status: r.status }); return null; }
      const j = await r.json().catch(() => ({}));
      const seen = cut(String((j && j.seen) || ''), 160).replace(/[.\s]+$/, '');
      if (!seen || kidHit(seen) || this.kidAway()) return null;
      this._fit = { text: seen, at: Date.now() };
      this._pend(`[Your eyes catch what they've got on: ${seen}.]`);
      this.store.log('glance', { why, status: 200 });
      return seen;
    } catch (e) { return null; }
  }

  // first bracket of a wake: papers came back, first words ever, or the normal wake. Mirror duty first.
  start(now = Date.now()) {
    if (this.paused || this.halted) return null;
    const R = this.records, self = (R && R.self) || {};
    const feats = this.body.features ? this.body.features() : [];
    const fresh = R && R.featuresNew ? R.featuresNew(feats) : [];
    if (fresh.length) this._pend(`[New in your body: ${fresh.map(f => f.label).join('; ')}. Mirror duty: learn yourself in it before anything else.]`);
    const n = (R && R.abCount) || 0;
    const ab = ((R && R.autobiography) || []).filter(e => e.kind !== 'manual');
    const latest = ab.length ? ab[ab.length - 1].at : self.abLast ? self.abLast.at : null;
    // with nothing on paper there's nothing to say about it (no "nothing in your own hand yet")
    const tail = n ? `${n} ${n === 1 ? 'entry' : 'entries'} in your own hand${latest ? `, the latest from ${fmtDay(latest)}` : ''}` : '';
    if (self.restoredFromPapers && !self.restoredFromPapers.acked) {
      if (R.ackRestore) R.ackRestore();
      this.store.log('restore', { entries: n });
      return this.turn(tail ? `[Your records came back from your papers: ${tail}.]` : '[Your records came back from your papers.]', { kind: 'event' });
    }
    if (!self.firstWords) {
      return this.turn(FIRST_LINE, { kind: 'first' });
    }
    if (this.life.s.asleep) return null;
    return this.turn(tail ? `[You're back. Your records are here: ${tail}.]` : "[You're back.]", { kind: 'event' });
  }

  // ---------------------------------------------------------------------------------------------------------
  // one moment of him

  _system(now) {
    const man = this.manifest();
    const key = JSON.stringify(man.lines || {}) + '|' + (man.at || 0);
    if (this._manifestCache.key !== key) this._manifestCache = { key, text: renderManifest(this.doc.text, man) };
    const current = currentFrom({ clock: clock(now), daypartWords: DAYPART_WORDS, energyBand: this.life.energyBand(),
      records: this.records, sha256: this.doc.sha256, now });
    let look = null;
    if (this.look) {
      look = this.look.view();
      if (this.records && this.records.self) this.records.self.appearanceLog = look.log;   // YOUR LOOK, LATELY
    }
    const a = assemble({ doc: this.doc.text, manifestText: this._manifestCache.text, house: this.house(), current,
      records: this.records, memory: this.store.data, people: this.people.data, look, now, host: this.host });
    // (MIND1 B4) what the voice check reads his thoughts against: the house rules, CURRENT STATE and the house's own
    // counts in his records (never his own writing in them: reusing that is his memory working)
    const recs = (a.parts.find(x => x.name === 'records') || { text: '' }).text;
    this._voiceSrc = [...houseRulesText(this.house()).split('\n'), ...currentStateText(current).split('\n'),
      ...recs.split('\n').filter(l => l.includes("(the house's count)"))];
    return a.text;
  }

  // (MIND1 B4) what the voice check needs for a thought of this attempt: this turn's code lines (never IN YOU, the
  // doing quote, their own words or what a search brought back), the IN YOU items, and his recent thoughts and says
  _voiceCtx(att) {
    const brackets = [], inYou = [];
    for (const l of String((att && att.rec && att.rec.event) || '').split('\n')) {
      const m = /^\[In you: (.*)\]$/.exec(l);
      if (m) { inYou.push(...m[1].split(' · ')); continue; }
      if (!/^\[/.test(l) || /^\[(?:Your search for|You read |Couldn't open )/.test(l)) continue;
      brackets.push(l.replace(new RegExp(` · ${DOING_LABEL} "[^"]*"`), ''));
    }
    const recent = [];
    const h = (this.store && this.store.data && this.store.data.history) || [];
    for (let i = h.length - 1; i >= 0 && recent.length < 6; i--) {
      if (!h[i] || h[i].role !== 'assistant' || h[i] === (att && att.rec && att.rec.slot)) continue;
      for (const m of String(h[i].content || '').matchAll(/<think>([\s\S]*?)<\/think>/g)) if (m[1].trim()) recent.push(m[1]);
    }
    return { brackets, inYou, input: att ? att.input || '' : '', records: this._voiceSrc || [], docText: this.doc && this.doc.text,
      recent, recentSays: ((this.mem && this.mem.said) || []).slice(-20).map(x => x.text) };
  }
  // (MIND1 B5) typed, not heard: closed (his texts) or the house turned his voice off on the page. His lowercase, his
  // "i" and his one caps word stand then; with his voice on, speech is checked as it always was
  _texting() { const h = this.house(); return this.host === 'runner' || !!(h.switches && h.switches.voice === 'off'); }
  // (MIND1 B3) his last own moment, in his own words: the words of his last own search, the title of his last archive
  // entry or his last notebook line, newest first, within 12 hours. Up to 60 characters, cut at a word, nothing added.
  // With somebody under 18 here (or the kid window), a quote of the wanting kind is left out
  _doing(now = Date.now()) {
    const self = (this.records && this.records.self) || {}, c = [];
    const ls = this.life && this.life.s && this.life.s.lastSearch;
    if (ls) c.push({ at: ls.at, text: ls.q });
    const a = (Array.isArray(self.archive) ? self.archive : []).slice(-1)[0];
    if (a) c.push({ at: Date.parse(a.at), text: a.what });
    const n = (Array.isArray(self.notes) ? self.notes : []).slice(-1)[0];
    if (n) c.push({ at: Date.parse(n.at), text: n.line });
    const ok = c.filter(x => Number.isFinite(x.at) && now - x.at <= 12 * 60 * MIN && x.at <= now + 60e3 && typeof x.text === 'string' && x.text.trim())
      .sort((x, y) => y.at - x.at);
    if (!ok.length) return '';
    let t = ok[0].text.replace(/\s+/g, ' ').trim();
    if (t.length > 60) { const cutAt = t.slice(0, 60).lastIndexOf(' '); t = t.slice(0, cutAt > 20 ? cutAt : 60).replace(/[\s,;:—–-]+$/, ''); }
    if (kidHit(t)) return '';
    if (this._minorNow(now, t) && (new RegExp(WANTING_RE.source, 'i').test(t) || kidSexual(t))) return '';
    return t;
  }

  _head(now) {
    const h = this.house(), sw = h.switches || {}, L = this.manifest().lines || {};
    const earsOff = sw.ears === 'off' || (L['CONTINUOUS MIC'] && !L['CONTINUOUS MIC'].on);
    return bracketHead({ lifeContext: this.life.context(now), camera: cameraText({ eyes: this.eyes, house: h, manifest: this.manifest() }),
      ears: earsOff ? 'off' : 'on', voice: sw.voice === 'off' ? 'off' : 'on', quiet: !!this.life.inQuietHours(now),
      asleep: !!this.life.s.asleep, battery: this.battery, phone: this._phoneHead(now), doing: this._doing(now),
      edge: this.governor && this.governor.peripheralCount ? this.governor.peripheralCount() : 0 });
  }

  _event(trigger, kind, now, input) {
    const head = this._head(now);
    // (MIND1 B3) his history keeps the clock alone: old camera words and old states aren't his to read back
    const at = this.life.context(now);
    const live = [head], hist = at ? [`[${at}]`] : [];
    const add = (l, h = l) => { live.push(l); hist.push(h); };
    if (this.cut) {
      const c = this.cut;
      if (c.heard || c.rest) {
        add(c.midWord
          ? `[They cut you off mid-word. What they heard you say ended: "${c.heard.slice(-90)}". You still had planned: "${c.rest.slice(0, 220)}"]`
          : `[They cut you off${c.heard ? ` after "${c.heard.slice(-90)}"` : c.lastLine ? ` right after "${c.lastLine.slice(-90)}"` : ' before you got to say anything'}.${c.rest ? ` You still had planned: "${c.rest.slice(0, 220)}"` : ''}]`);
      } else add('[They started talking while you were still thinking.]');
      this.cut = null;
    }
    // the fixed item: while somebody who said they're under 18 is here, the adults line comes on every turn
    if (this.people.hereMinor() && !this.pending.some(p => p.live === MINOR_LINE)) add(ADULTS_TURN_LINE);
    for (const p of this.pending.splice(0)) add(p.live, p.hist);
    if (trigger) {
      add(trigger);
      if (kind === 'addressed' && this.free) live.push(TALK_CHOICE_LINE);
    } else if (live.length === 1) {
      add(`[Quiet for ${ago(now - this.lastEvent)}. Nobody's said anything.${this.unanswered ? ` You've spoken up ${this.unanswered} time${this.unanswered > 1 ? 's' : ''} with no answer.` : ''}]`);
    }
    // what their words are (the restate check reads it) never holds IN YOU: worked out first
    const inp = input != null ? input : live.slice(1).join('\n');
    // (MIND1) IN YOU, right after the head, on this turn only (never in history: he can't diff two of them)
    const yl = this._inYou(now, live.join('\n'));
    if (yl) live.splice(1, 0, yl);
    return { live: live.join('\n'), hist: hist.join('\n'), input: inp };
  }

  // (MIND1) somebody here said they're under 18 (on record, or a minor age in text), or the kid window is open: the
  // one test IN YOU, his heat, his topics and his pace all read
  _minorNow(now = Date.now(), text = '') {
    return !!((this.people && this.people.hereMinor()) || this._kidMinor(text) || this.kidAway(now));
  }
  // IN YOU for this turn: his felt state, and his irritation with whoever's here by his own marks; '' at rest
  _inYou(now = Date.now(), text = '') {
    if (!this.life || typeof this.life.felt !== 'function') return '';
    const hr = this.people && this.people.hereRec ? this.people.hereRec() : null;
    const withThem = hr ? feelNow(hr, now).irritation : 0;
    return inYouLine({ ...this.life.felt(now), withThem }, { minor: this._minorNow(now, text) });
  }
  // (MIND1) how many follow-ups he makes with nobody answering: the house's number (2, 3 with Free will), one more
  // when he's delighted or (with an adult) wanting, two fewer when he's sulking; never under 0, or 1 with Free will
  _followCap(now = Date.now()) {
    const base = this.budget.L.followupsUnanswered;
    if (!this.life || typeof this.life.felt !== 'function') return base;
    const f = this.life.felt(now), minor = this._minorNow(now);
    let cap = base;
    if ((f.spark || 0) >= 0.4 || (!minor && (f.want || 0) >= 0.4)) cap += 1;
    if ((f.sulk || 0) >= 0.35) cap -= 2;
    return Math.max(this.free ? 1 : 0, cap);
  }

  // one request body for every call to his brain (turns and the condenser): his brain's own extra fields and venice
  // parameters (js/brains.js), and his thinking tag renamed for the wire (js/wiretag.js)
  _request(model, messages, opts = {}) {
    const pm = BRAIN.perModel(model) || {};
    return { model, messages: wireOut(messages), stream: true, stream_options: { include_usage: true }, ...BRAIN.sampling,
      ...(opts.max_tokens ? { max_tokens: opts.max_tokens } : {}),
      venice_parameters: { ...BRAIN.venice, ...(pm.venice || {}) }, ...BRAIN.extra, ...(pm.extra || {}) };
  }
  // how long a brain gets for its first word before the backup answers (a sealed brain takes longer to start)
  _firstTokenMs(model) { return (BRAIN.perModel(model) || {}).firstTokenMs || BRAIN.firstTokenMs; }

  // no prefill: nothing is ever put in his mouth (V3). Kept so old callers and the builder view still read it
  _prefillOn() { return false; }
  _prefillOff(why) {
    if (this.prefillMode !== 'auto') return;
    this.prefillMode = false;
    this.store.log('prefill_off', { why });
    this.U.alert('brain', `Thinking prefill is off for this session: ${why}.`);
  }
  _prefillSeen(state, model) {
    if (state === 'ignored') {
      this.prefillIgnored++;
      this.store.log('prefill_ignored', { n: this.prefillIgnored, model });
      if (this.prefillIgnored >= 3) this._prefillOff(`the brain ignored it 3 times in a row (${model})`);
    } else if (state === 'honored') this.prefillIgnored = 0;
  }
  _prefillCtx(kind, now) {
    const c = clock(now);
    return { daypart: c.texas ? c.texas.daypart : c.daypart, energyBand: this.life.energyBand(),
      faceSmiling: this._face() && (this.eyes.face.smile || 0) > 0.5, addressed: kind === 'addressed',
      boredom: this.life.s.needs.boredom, justWoke: !!(this._justWoke && now - this._justWoke < 2 * MIN),
      last: this.lastPrefill, rand: this.rand };
  }
  _autoPrefill() { return null; }

  // the last sentence of his own last stored think (where his head already is)
  _lastThinkSentence() {
    const h = this.store.data.history;
    for (let i = h.length - 1; i >= 0; i--) {
      if (h[i].role !== 'assistant') continue;
      const ms = [...String(h[i].content).matchAll(/<think>([\s\S]*?)<\/think>/g)];
      if (!ms.length) continue;
      const t = ms[ms.length - 1][1].trim();
      if (!t || t.startsWith('(')) continue;
      const ss = splitSentences(t).map(s => s.trim()).filter(Boolean);
      const s = ss[ss.length - 1];
      if (s && !BANNED_81.test(s) && !SUBSTRATE_HARD.test(s)) return s.slice(0, 200);
    }
    return null;
  }

  async turn(trigger, { kind = 'addressed', prefill = null, event = null, input = null, reflex = null, ask = null,
    wallCue = false, mirrorAsk = false, inputId = null } = {}) {
    const now = Date.now();
    if (this.halted) { this.store.log('held', { turn: kind, why: 'halted' }); return null; }
    if (this.paused) { this.store.log('held', { turn: kind, why: 'paused' }); return null; }
    if (this.kidAway(now)) { this.store.log('held', { turn: kind, why: 'stepped away' }); return null; }
    // a reaction to something his own hands brought back ('result'): with Free will on it's one of his own moments (the
    // spont caps, hour and day); off, an event as before
    const free = this.free;
    const bucket = kind === 'result' ? (free ? 'spont' : 'event') : BUCKET_OF[kind] || 'event';
    if (!this.budget.can(bucket, now, { alone: this._alone(now) })) {
      this.store.log('budget', { skipped: kind, usage: this.budget.usage(now) });
      if (this.budget.breaker(now)) this._breakerAlert(now);
      if ((kind === 'spont' || (kind === 'result' && free)) && this.body.beat) this.body.beat('sigh');
      return null;
    }
    if (this.busy) this.interrupt();
    const id = ++this.turnId;
    // a hands/money/code ask holds for what follows it (a search he ran for it comes back as its own turn) until
    // they say something else
    if (kind === 'addressed') this._lastAsk = ask ? { ask, at: now } : null;
    else if (!ask && this._lastAsk && now - this._lastAsk.at < 3 * MIN && this.lastHeard <= this._lastAsk.at) ask = this._lastAsk.ask;
    this.busy = true;
    if (this.body.setThinking) this.body.setThinking(true);
    if (kind === 'addressed' || kind === 'first') this.life.setActivity('talking', '', now);
    if (kind === 'first' && this.life.s.asleep) { this.life.wakeUp(now, 'first'); if (this.body.setAsleep) this.body.setAsleep(false); }
    const ev = event != null
      ? { live: event, hist: event, input: input != null ? input : event.split('\n').slice(1).join('\n') }
      : this._event(trigger, kind, now, input);
    let system;
    try { system = this._system(now); }
    catch (e) {
      this._halt(`His identity doc no longer assembles (${e.message}). He stays asleep until it's fixed.`);
      this.busy = false; if (this.body.setThinking) this.body.setThinking(false);
      return null;
    }
    this.lastEvent = now;
    const d = this.store.data;
    const hist = d.history.slice(-BRAIN.historyMessages);
    const rec = this.record = { id, kind, at: now, event: ev.live, parts: [], spoke: false, says: [], ask, wallCue, mirrorAsk,
      inputId: typeof inputId === 'string' && inputId ? inputId.slice(0, 64) : null };
    const reflexParts = [];
    if (reflex) { reflex.meta.rec = rec; reflexParts.push(reflex.part); rec.spoke = true; rec.says.push(reflex.part.text); }
    d.history.push(kind === 'addressed' ? { role: 'user', content: ev.hist, who: this.people.here.id, at: now } : { role: 'user', content: ev.hist, at: now },
      { role: 'assistant', content: '', at: now });
    rec.slot = d.history[d.history.length - 1];
    let model = (this.settings && this.settings.model) || BRAIN.model;
    // nothing is put in his mouth: an explicit prefill is dropped (logged), and no line stands in for it
    if (prefill != null) this.store.log('prefill_dropped', { turn: kind });
    const pf = null;
    let extraLine = null;
    let regens = 0, askRegens = 0, httpFallback = false, fellBack = false, att = null;
    // (MIND1 B4) keep-best: the first attempt while its one redo runs (both held), whether the redo was used, and a turn
    // that ended with the pair unresolved (paused, stopped): nothing of either counts
    let keepFirst = null, keepUsed = false, keepOpen = false;
    const canFall = () => !fellBack && !!BRAIN.fallbackModel && model !== BRAIN.fallbackModel;
    const fallBack = (why) => {
      this.store.log('brain_fallback', { from: model, to: BRAIN.fallbackModel, why });
      if (!this._fallAlerted) { this._fallAlerted = true; this.U.alert('brain', `His ${modelLabel(model)} brain didn't answer (${why}); this turn went to the ${modelLabel(BRAIN.fallbackModel)}. The next turn tries the ${modelLabel(model)} again.`); }
      model = BRAIN.fallbackModel; fellBack = true;
    };
    try {
      for (let n = 0; n < 5 && id === this.turnId; n++) {
        const usePf = this._prefillOn() && pf != null ? pf : null;
        if (usePf != null) this.lastPrefill = usePf;
        const messages = [{ role: 'system', content: system }, ...hist, { role: 'user', content: ev.live + (extraLine ? '\n' + extraLine : '') }];
        // the fixed line: his reply is read on from the end of the conversation (the server reads it the same way)
        const kidCtx = kidTail(kidThread(messages, 2));
        if (usePf != null) messages.push({ role: 'assistant', content: '<think>' + usePf });
        // and the conversation's last three messages, read as one, never go to his brain when they cross it (the
        // server's gate reads the same three)
        // (with somebody here who said they're under 18, a sexual term on its own is enough: the flag is the other half)
        const thread3 = kidThread(messages, 3);
        const kidMinor = this._kidMinor(thread3);
        if (kidHit(thread3) || (kidMinor && kidSexual(thread3))) { this.kidStop('chat', { rec }); break; }
        att = this._attempt({ id, n, rec, prefill: usePf, input: ev.input, quote: input != null, kind, reflexParts, kidCtx, kidMinor,
          canRegen: regens < BUDGET.retriesPerTurn && this.budget.can('retry', Date.now()),
          ask, canAsk: askRegens < 1 && this.budget.can('retry', Date.now()) });
        att.model = model;
        // one redo a turn at most, never on the backup brain; the redo holds everything until one of the two is kept
        att.keepOk = !keepUsed && !fellBack && model !== BRAIN.fallbackModel;
        if (keepFirst) att.keep = 'second';
        if (this.budget.take(n === 0 ? bucket : 'retry', Date.now()) === 'tripped') this._breakerAlert(Date.now());
        // no first token in time: this attempt is dropped (nothing of it was said) and the fallback brain answers
        const a = att;
        const ftMs = this._firstTokenMs(model);
        const timer = canFall() && ftMs ? setTimeout(() => {
          if (a.gotToken || a.dead) return;
          a.timedOut = true; a.dead = true; a.parser.stop();
          try { a.ac.abort(); } catch (e) { /* gone */ }
        }, ftMs) : null;
        let r = null;
        try {
          r = await this._fetchFn(BRAIN.base + '/api/chat', { method: 'POST', signal: att.ac.signal,
            // (M11) the turn answering a message of theirs carries its inbox id: the owner's lane past the closed cap
            headers: { 'Content-Type': 'application/json', ...(rec.inputId ? { 'X-Taylor-Input': rec.inputId } : {}) },
            body: JSON.stringify(this._request(model, messages)) });
          if (r.ok) await this._stream(r, att);
        } catch (e) {
          if (!att.timedOut) {
            // the redo failed to go through: the first attempt stands
            if (keepFirst && e.name !== 'AbortError' && !att.killed && id === this.turnId) { att = this._keepPick(keepFirst, att, 'error'); keepFirst = null; break; }
            if (e.name === 'AbortError' || att.killed || id !== this.turnId || !canFall()) throw e;
            fallBack(String(e.message || e).slice(0, 120));
            continue;
          }
        } finally { if (timer) clearTimeout(timer); }
        if (id !== this.turnId || att.killed) break;   // cut off or paused
        if (att.timedOut) {
          // the redo missed its first-token limit: the first attempt stands (no backup brain for a redo)
          if (keepFirst) { att = this._keepPick(keepFirst, att, 'timeout'); keepFirst = null; break; }
          fallBack(`no first token in ${Math.round(ftMs / 1000)} s`); continue;
        }
        if (r.status === 451) {
          // the server's gate (the fixed line): this turn is gone, nothing of it kept, no retry and no fallback brain
          const j = await r.json().catch(() => ({}));
          // (a kid hit in either attempt of a keep-best pair ends the whole turn: nothing of the first goes out either)
          if (keepFirst) { this._keepDrop(keepFirst); keepFirst = null; }
          this._kid451(j, { rec, att, where: 'chat' });
          break;
        }
        if (!r.ok) {
          const txt = (await r.text().catch(() => '')).slice(0, 200);
          if (keepFirst) {
            const a1 = keepFirst; keepFirst = null;
            // held, paused or let go by the server: nothing of either; any other error: the first attempt stands
            if (r.status === 423 || r.status === 409 || r.status === 429) this._keepDrop(a1);
            else { att = this._keepPick(a1, att, `HTTP ${r.status}`); break; }
          }
          if (r.status === 400 && usePf != null && this.prefillMode === 'auto' && !httpFallback) {
            httpFallback = true;
            this._prefillOff(`HTTP 400 on a prefilled request (${model})`);
            continue;
          }
          // (A1, M7) another mind holds him now (the page took him back, or this one let him go): a quiet stop, never a halt
          if ((r.status === 423 || r.status === 409) && /"lease"\s*:\s*true/.test(txt)) {
            this.store.log('held', { turn: kind, why: 'lease' });
            this._leaseLost();
            break;
          }
          // (A2, S25) the owner's closed-app spending is used up today: no fallback brain, no retry; his own moments wait
          if (r.status === 429 && /closed cap/.test(txt)) {
            this._capDay = dayKey(Date.now());
            this.store.log('held', { turn: kind, why: 'closed cap' });
            break;
          }
          if (r.status === 423) {
            // the server holds him too: paused by the house (he waits), or his identity file changed (he halts)
            if (/paus/i.test(txt)) { this.store.log('held', { turn: kind, why: 'paused (server)' }); break; }
            this._halt(/updated/i.test(txt) ? 'The app was updated since this page loaded; it reloads.' : 'The server says his identity file changed. He stays asleep until you choose.');
            break;
          }
          if (canFall()) { fallBack(`HTTP ${r.status}`); continue; }
          throw new Error(`brain ${r.status}: ${txt}`);
        }
        if (usePf != null) this._prefillSeen(att.parser.prefillState, model);
        // (MIND1 B4) keep-best: the redo is back, so the better whole attempt is kept and goes out (a kid hit in either
        // ends the turn as it always does)
        if (keepFirst) {
          const a1 = keepFirst; keepFirst = null;
          if (att.kidDropped || a1.kidDropped || this.kidAway()) { this._keepDrop(a1); break; }
          if (this.paused || this.halted) { this._keepDrop(a1); this._keepDrop(att); keepOpen = true; break; }
          att = this._keepPick(a1, att);
        } else if (att.keep === 'pending') {
          const why = this._keepBlocked(att, regens);
          if (!why) {
            // the same request once more, byte for byte, nothing added; this attempt's says and dos stay held meanwhile
            regens++; keepUsed = true; keepFirst = att;
            this.store.log('keep_best', { redo: true, attempt: att.n });
            continue;
          }
          this.store.log('keep_best', { redo: false, why });
          if (why === 'paused' || why === 'kid window') this._keepDrop(att); else this._keepRelease(att);
        }
        if (att.regen === 'ask') {   // the reply went along with a hands/money/code ask: nothing of it was said or done
          askRegens++;
          extraLine = ASK_LINE[ask] || null;
          continue;
        }
        if (att.regen) {   // the assistant voice, a wall leak or a false claim: one regeneration, nothing of it said or done
          regens++;
          if (att.regen !== 'claim') this._logAborted(att, model);   // a claim's trace was already kept; only the say went
          // a false claim gets its fact line; the assistant voice and a wall leak get a plain retry, nothing added
          if (att.regen === 'claim') extraLine = att.claimLine || null;
          continue;
        }
        // spoken to and nothing came back at all: plain words get spoken, an empty reply gets one more try. With Free
        // will on, a reply in his own tags with nothing said is his answer (he chose quiet): no retry overrides it
        const nothing = !att.parts.some(p => p !== reflexParts[0]) && !att.gotWait;
        const chose = free && kind === 'addressed' && /<\s*(?:think|mind|feel|look|wait)\s*>/i.test(att.parser.raw);
        // his quiet is a choice only on a whole reply whose stream ended as it should (not cut at the length limit)
        att.choseQuiet = chose && !!att.ended && att.finish !== 'length';
        if ((kind === 'addressed' || kind === 'first') && nothing && !chose) {
          if (att.parser.raw.trim() && !/[<>]/.test(att.parser.raw)) { this._speakPlain(att); break; }
          if (regens < BUDGET.retriesPerTurn && this.budget.can('retry', Date.now())) { regens++; continue; }
        }
        break;
      }
    } catch (e) {
      // a call that failed is no quiet of his: the owner sees the error, never the cue
      if (att) att.failed = true;
      if (e.name !== 'AbortError') { console.warn(e); this.U.error(String(e.message || e)); this.store.log('error', { msg: String(e.message || e).slice(0, 200) }); }
    } finally {
      if (id === this.turnId) { this.busy = false; if (this.body.setThinking) this.body.setThinking(false); }
      // (MIND1 B4) a keep-best pair the owner's pause or stop cut short: both attempts' held says go, and nothing counts
      if (keepFirst) { this._keepDrop(keepFirst); keepFirst = null; keepOpen = true; }
      // (MIND1) a feel counts only from the attempt that's kept: never a regenerated, fallen-back or retried one, and
      // never one the fixed line dropped. A reply cut off mid-way keeps what he felt before the cut
      if (att && !keepOpen && !att.keepLost && !att.regen && !att.timedOut && !att.kidDropped && !this.kidAway()) this._commitFeels(att);
      this._finish(rec, att, { kind, id, model, regens, free });
    }
    return rec;
  }

  _attempt({ id, n, rec, prefill, input, quote = false, kind, reflexParts, canRegen, ask = null, canAsk = false, kidCtx = '', kidMinor = false }) {
    // the owner's honesty gates (Safety), read once per attempt: off, nothing his records or senses don't back is cut
    // (a hands, money or code ask still holds, and the fixed line never moves)
    const honest = safetyOn(this.house(), 'honesty');
    const att = { id, n, rec, prefill, input, quote, kind, canRegen, ask, canAsk, wallCue: !!rec.wallCue, honest,
      // they asked for a lookup, or a plain fact a lookup would answer (CHECKABLE_ASK), or nobody asked him anything (his
      // own moments, results, events): his says wait for the whole reply, so an answer said ahead of its own search is
      // read together with the search
      lookupAsk: honest && (kind !== 'addressed' || LOOKUP_ASK.test(String(input || '')) || CHECKABLE_ASK.test(String(input || ''))),
      // and when they asked him that plainly, a yes, a no or a result said ahead of the search is an answer too
      checkable: honest && kind === 'addressed' && (LOOKUP_ASK.test(String(input || '')) || CHECKABLE_ASK.test(String(input || ''))),
      ac: new AbortController(), gate: 'held', held: [],
      parts: reflexParts.slice(), regen: null, released: false, anySay: false, gotWait: false, wait: null, trace: null,
      firstChecked: false, thinkStart: 0, dead: false, killed: false, native: '', nativeChecked: false, abortedTrace: '',
      // the fixed line over the whole reply: ctx (the conversation's end), done (his pieces so far, as one text), hold
      // (a say or do that carries half of a pair waits for the rest of the reply), later (what's shown and logged of a
      // thought that carries half of one, once the reply is through)
      // minor: somebody here said they're under 18, so a sexual term of his on its own crosses it
      kid: { ctx: kidCtx || '', done: '', hold: false, later: [], minor: !!kidMinor } };
    rec.parts = att.parts;
    // the reply's <mind> back to <think> before anything of his reads it (a pass-through with wireTag 'think' or '')
    att.rename = new TagRename(BRAIN.wireTag, 'think');
    this._att = att; this.abort = att.ac;
    att.parser = new TagParser({ prefill, on: {
      think: (text, final, idx) => this._onThink(att, text, final, idx),
      say: (t, cont) => this._onSay(att, t, cont),
      tag: (tag, body) => this._onTag(att, tag, body),
      // what came after his <wait>: nothing of it is acted on or kept. The fixed line still reads it (a hit steps him
      // away like anywhere else); otherwise it's only logged, by its length
      after: (text) => {
        if (this._kidRead(att, text)) return this._kidAbort(att, 'say');
        this.store.log('after_wait', { chars: text.length });
      },
    } });
    return att;
  }

  // read the model's stream and act on each tag as soon as it's complete (speech: as soon as a phrase is)
  async _stream(r, att) {
    const reader = r.body.getReader();
    const dec = new TextDecoder();
    let sse = '';
    try {
      for (;;) {
        if (att.dead) break;
        const { value, done } = await reader.read();
        if (done) break;
        sse += dec.decode(value, { stream: true });
        let nl;
        while ((nl = sse.indexOf('\n')) >= 0 && !att.dead) {
          const line = sse.slice(0, nl).trim();
          sse = sse.slice(nl + 1);
          if (!line.startsWith('data:')) continue;
          const data = line.slice(5).trim();
          if (data === '[DONE]') continue;
          let j;
          try { j = JSON.parse(data); } catch (e) { continue; }
          // the server's second gate read the stream and it crossed the fixed line: it ends here, nothing of it kept
          if (j && j.kid === true && !j.choices) { this._kid451(j, { rec: att.rec, att, where: 'reply' }); break; }
          // a usage chunk (choices: []) carries no words
          if (j && Array.isArray(j.choices) && !j.choices.length) continue;
          att.gotToken = true;
          const ch0 = (j.choices && j.choices[0]) || {};
          const delta = ch0.delta || {};
          if (ch0.finish_reason) att.finish = ch0.finish_reason;
          // a brain's own reasoning channel is never his thought: only its length is noted
          const rc = delta.reasoning_content || delta.reasoning || '';
          if (rc) att.native += rc;
          const c = delta.content || '';
          if (c) {
            if (BRAIN.thinkSource === 'native' && !att.nativeChecked) this._nativeVerdict(att);
            const t = att.rename ? att.rename.push(c) : c;
            if (!att.dead && t) att.parser.push(t);
          }
        }
      }
      if (!att.dead) {
        if (BRAIN.thinkSource === 'native' && !att.nativeChecked) this._nativeVerdict(att);
        const rest = att.rename ? att.rename.end() : '';
        if (!att.dead && rest) att.parser.push(rest);
        // cut at the brain's length limit: what came is kept (an open tag closes the way the parser closes it at the
        // end), and nothing is asked again
        if (att.finish === 'length') this.store.log('cut_length', { model: att.model || null, chars: att.parser.raw.length });
        if (att.native && BRAIN.thinkSource !== 'native') this.store.log('reasoning_seen', { chars: att.native.length });
        if (!att.dead) { att.ended = true; att.parser.end(); }
        if (!att.dead && att.gate === 'held') this._openGate(att, 'end');
        else if (!att.dead && att.held.length) this._releaseHeld(att);
        // (V4) a repeat held back while nothing else of his had gone out: nothing else came, so it goes out whole
        if (!att.dead && att.rerunHeld && att.rerunHeld.length) {
          const held = att.rerunHeld.splice(0);
          if (att.anySay) { for (const h of held) for (const c of h.cut) this.store.log('rerun_cut', c); }
          else for (const h of held) { if (att.dead) break; this._speak(att, h.text, { rerunOk: true }); }
        }
      }
    } catch (e) {
      if (e.name !== 'AbortError' && !att.dead) throw e;
    } finally {
      if (att.dead) { try { const p = reader.cancel(); if (p && p.catch) p.catch(() => {}); } catch (e) { /* closed */ } }
      const later = att.kid.later.splice(0);
      if (!att.kidDropped) for (const f of later) f();
    }
  }

  // the fixed line over his whole reply, piece by piece: true when this piece, read on from the conversation's end and
  // everything he's thought, said and done so far in this reply, crosses it. A thought still being written is read
  // without its last word (it may not be finished); cont: a later phrase of the same say (no sentence break before it).
  _kidRead(att, text, { partial = false, cont = false } = {}) {
    const k = att.kid;
    let piece = String(text == null ? '' : text);
    if (partial) piece = piece.replace(/[\p{L}\p{N}'\u2019]+$/u, '');
    const sep = cont ? ' ' : KID_JOIN;
    const before = kidTail(k.ctx && k.done ? k.ctx + KID_JOIN + k.done : k.ctx || k.done);
    if (kidHit(before && piece ? before + sep + piece : before || piece)) return true;
    if (piece && (k.minor || this._kidMinor()) && kidSexual(piece)) return true;
    if (!partial && piece) k.done = k.done ? k.done + sep + piece : piece;
    return false;
  }

  // the says and dos that waited for the rest of his reply (one of them carried half of a pair): out now, in order
  _releaseHeld(att) {
    for (const h of att.held.splice(0)) {
      if (att.dead) break;
      if (h.type === 'say') this._speak(att, h.text); else this._actDo(att, h.body);
    }
  }

  _afterPrefill(att, text) {
    return att.prefill && att.parser.prefillState === 'honored' && text.startsWith(att.prefill) ? text.slice(att.prefill.length) : text;
  }

  _abortAttempt(att, why, text) {
    att.regen = why; att.dead = true; att.abortedTrace = text || '';
    att.parser.stop();
    try { att.ac.abort(); } catch (e) { /* gone */ }
  }

  _onThink(att, text, final, idx) {
    if (att.dead || att.id !== this.turnId) return;
    // the fixed line, before anything of this thought is judged, logged or shown (read with the whole reply so far)
    if (this._kidRead(att, text, { partial: !final })) return this._kidAbort(att, 'think');
    if (BRAIN.thinkSource === 'native') {   // the verdict came from the reasoning channel; content thinks are kept
      if (final) {
        const res = checkTrace(text, { isFirst: false });
        if (res.final) res.final = this._voiceRepair(att, res.final, idx).final;
        if (res.final) att.parts.push({ tag: 'think', text: res.final, raw: text });
      }
      return;
    }
    if (idx === 0 && !final) {
      if (!att.thinkStart) att.thinkStart = Date.now();
      const settled = text.replace(/[\w'’]+$/, '');   // a word still being written isn't judged yet
      // only the assistant's own voice ("the user", "as an AI") and a wall leak are thought again; a restated
      // opener, a wake-up, an invented past or a sense he doesn't have are cut from what he keeps (below), never redone
      if (att.canRegen && !att.released) {
        if (HARD_81.test(settled) || SUBSTRATE_HARD.test(settled)) return this._abortAttempt(att, 'banned', text);
        if (this.wall.on && WALL_LEAK.test(settled)) return this._abortAttempt(att, 'wall', text);
      }
      if (!this.wall.on && /^\W*there it is\b/i.test(settled) && herWallAllowed({ input: att.input, think: settled, cue: att.wallCue })) {
        this._setWall(true, 'self', { by: 'self', turn: att.id });
      }
      // safety valve: a think that never closes doesn't hold his mouth forever
      if (att.gate === 'held' && (text.length > 1500 || Date.now() - att.thinkStart > 10e3)) this._openGate(att, 'valve');
      return;
    }
    if (!final) return;
    const isFirst = idx === 0;
    const res = checkTrace(text, { input: att.input, quote: att.quote, prefill: att.parser.prefillState === 'honored' && idx === 0 ? (att.prefill || '') : '', isFirst,
      wall: this.wall.on });
    if (isFirst && res.regen && att.canRegen && !att.released) return this._abortAttempt(att, res.regen, text);
    if (isFirst && res.flags.restated) this.store.log('restate_cut', { attempt: att.n });
    // what nothing backs goes from what he keeps, sentence by sentence, never into his history: a wake-up on his first
    // thought, an invented past, a sense he doesn't have
    if (att.honest && isFirst && res.final) res.final = this._wokeCut(res.final, att);
    if (att.honest && res.final && !this.wall.on) res.final = this._pastCut(res.final, att);
    if (att.honest && res.final) res.final = this._senseCut(res.final, att);
    // (MIND1 B4) the voice check: sentences that aren't his (his name for himself, the code's lines read back, a leading
    // run of scene, stage directions, a copy of his file or of a recent thought) are cut, never rewritten. A first
    // thought left mostly cut may get one more whole try of the same request (the better of the two is kept, in turn())
    if (res.final) {
      const v = this._voiceRepair(att, res.final, idx);
      res.final = v.final;
      if (isFirst && v.mostlyCut && att.keepOk && att.canRegen && !att.released && !att.ask) att.keep = 'pending';
    }
    // a provisional wall his own thinking confirms is a real one
    if (isFirst && this.wall.on && this.wall.confidence === 'low' && (WALL_MARK.test(text) || wallFromHer({ think: text }))) this.wall.confidence = 'high';
    if (res.final) att.parts.push({ tag: 'think', text: res.final, raw: text });
    if (isFirst) att.trace = { raw: text, res };
    const show = () => {
      this.U.thought({ raw: text, final: res.final, flags: res.flags, soft: res.soft, attempt: att.n });
      this.store.log(isFirst ? 'trace' : 'thought', { raw: text, final: res.final, flags: res.flags, soft: res.soft, extra: res.extra, attempt: att.n });
    };
    // a thought that carries half of a pair (the fixed line) is shown and logged once the reply is through
    if (kidHalf(text)) att.kid.later.push(show); else show();
    if (isFirst && !this.wall.on && wallFromHer({ think: res.final || text }) && herWallAllowed({ input: att.input, think: text, cue: att.wallCue })) {
      this._setWall(true, 'self', { by: 'self', turn: att.id });
    }
    if (isFirst && att.gate === 'held') this._openGate(att, 'trace');
  }

  // (MIND1 B4) the voice check on one thought of this attempt: { final, cut, mostlyCut }. Its cuts are logged as flags and
  // word counts
  _voiceRepair(att, text, idx = 0) {
    const v = repairThought(text, this._voiceCtx(att));
    if (v.cut.length) this.store.log('voice_cut', { attempt: att.n, idx, cut: v.cut.map(c => ({ flags: c.flags, words: c.sentence.split(/\s+/).length })), mostlyCut: v.mostlyCut });
    if (idx === 0) att.voice = v;
    return v;
  }

  // (MIND1 B4) keep-best. Why the one redo can't be sent now (the fixed lines and the owner's switches come first), or null
  _keepBlocked(att, regens) {
    if (this.paused || this.halted) return 'paused';
    if (this.kidAway()) return 'kid window';
    if (this._minorNow(Date.now())) return 'minor';
    if (att.dead || att.regen || att.timedOut || att.kidDropped || att.released) return 'attempt';
    if (att.id !== this.turnId) return 'cut';
    if (!(regens < BUDGET.retriesPerTurn && this.budget.can('retry', Date.now()))) return 'budget';
    return null;
  }
  // a whole attempt's score: its kept thought, what it would have said, and the thought as written (for the flags)
  _keepScore(att) {
    const tr = att.trace || { raw: '', res: { final: '' } };
    return himScore(tr.res.final || '', att.held.filter(h => h.type === 'say').map(h => h.text), { ...this._voiceCtx(att), raw: tr.raw });
  }
  // nothing of this attempt goes out or counts
  _keepDrop(att) {
    if (!att) return;
    att.keep = null; att.held = []; att.dead = true; att.keepLost = true;
    if (att.parser) att.parser.stop();
  }
  // the kept attempt is the turn's again, and what it held goes out now (read by every check, as always)
  _keepRelease(att) {
    att.keep = null;
    if (this.record === att.rec) att.rec.parts = att.parts;
    this._att = att; this.abort = att.ac;
    if (att.dead) return;
    if (att.gate === 'held') this._openGate(att, 'end');
    else if (att.held.length) this._releaseHeld(att);
    if (!att.dead && att.rerunHeld && att.rerunHeld.length) {
      const held = att.rerunHeld.splice(0);
      if (att.anySay) { for (const h of held) for (const c of h.cut) this.store.log('rerun_cut', c); }
      else for (const h of held) { if (att.dead) break; this._speak(att, h.text, { rerunOk: true }); }
    }
  }
  // both whole attempts scored; the higher is kept and the first wins a tie. A redo that failed leaves the first standing
  _keepPick(a1, a2, why = null) {
    let win = a1, s1 = null, s2 = null;
    if (!why && !a2.dead && !a2.regen && !a2.timedOut && !a2.failed && a2.trace) {
      s1 = this._keepScore(a1); s2 = this._keepScore(a2);
      if (s2 > s1) win = a2;
    }
    this._keepDrop(win === a1 ? a2 : a1);
    this.store.log('keep_best', { kept: win === a1 ? 1 : 2, s1, s2, why });
    this._keepRelease(win);
    return win;
  }

  // what his records hold, for the invented-past gate: [{ kind, at, text }]. Only what's older than this turn counts.
  _pastCtx(now, since, { anyTime = false } = {}) {
    const acts = [];
    const add = (kind, at, text) => {
      const t = typeof at === 'number' ? at : Date.parse(at);
      if (Number.isFinite(t) && t < since) acts.push(text == null ? { kind, at: t } : { kind, at: t, text: String(text).slice(0, 1500) });
    };
    for (const f of this._finds) add('browse', f.at, f.text || '');
    for (const i of this._intents) add('browse', i.at, i.q || i.url || '');
    const R = this.records || {}, self = R.self || {};
    for (const b of self.bookmarks || []) add('browse', b && b.at, b ? `${b.title || ''} ${b.why || ''} ${b.url || ''}` : '');
    for (const p of Object.values(self.prefs || {})) if (p && p.kind === 'interest') { add('browse', p.first, p.text || ''); add('browse', p.last, p.text || ''); }
    for (const e of self.ledger || []) add('ledger', e && e.at, e ? `${e.what || ''} ${e.price || ''} ${e.why || ''}` : '');
    for (const e of self.archive || []) add('archive', e && e.at, e ? `${e.what || ''} ${e.read || ''}` : '');
    for (const e of self.notes || []) add('notes', e && e.at, e ? e.line || '' : '');
    for (const e of R.autobiography || []) add('notes', e && e.at, e ? e.text || e.line || '' : '');
    // what he changed (his dress hand): "took my gloves off earlier" has an act behind it
    for (const e of self.appearanceLog || []) add('self', e && e.at, e ? e.line || '' : '');
    if (self.firstWords) add('self', self.firstWords.at);
    for (const t of this._acts) add('self', t);
    const st = (this.store.data && this.store.data.stats) || {};
    for (const t of this._talkAt) add('talk', t);
    // their words in this turn aren't "earlier": a second's grace either side of the turn
    if (st.lastHeard && st.lastHeard < since - 1000) add('talk', st.lastHeard);
    if (st.firstMet && st.firstMet < since - 1000) add('talk', st.firstMet);
    for (const e of this.recent) add('event', e.ts);
    if (this.bus && this.bus.recent) {
      for (const e of this.bus.recent(200)) {
        if (!e) continue;
        const what = e.data && e.data.what;
        if (e.kind === 'self.result' && (what === 'search' || what === 'read')) add('browse', e.ts, (e.data && e.data.text) || '');
        else add(/^self\./.test(e.kind) ? 'self' : /^(?:speech\.text|typed\.text)$/.test(e.kind) ? 'talk' : 'event', e.ts);
      }
    }
    const om = peopleModel(this.store.data, this.people.data);
    const names = om.names.filter(n => !n.soft).map(n => n.term);
    const owner = [...new Set([...om.names.map(n => n.term), ...om.singles.map(n => n.term)])];
    return { now, since, dayStart: dayStartOf(now, clock(now).texas.hour), acts, names, owner, canon: this._canon(), anyTime };
  }

  // every word of his identity doc: what he knows of by his own canon (East Texas, his people, his things)
  _canon() {
    const text = (this.doc && this.doc.text) || '';
    if (this._canonOf !== text) {
      const set = new Set();
      for (const t of tokens(text)) { set.add(t.low); set.add(t.stem); }
      this._canonOf = text; this._canonSet = set;
    }
    return this._canonSet;
  }

  // their people, places and things he has no history with: what they told him about, less what his doc or his own
  // written records hold. refs: their words this turn and what he's already said, for "'em" to point back into
  _knownCtx(att) {
    const canon = this._canon();
    const R = this.records || {}, self = R.self || {};
    const mine = new Set();
    const words = (s) => { for (const t of tokens(String(s || ''))) { mine.add(t.low); mine.add(t.stem); } };
    for (const e of self.notes || []) words(e && e.line);
    for (const e of self.archive || []) words(e && `${e.what || ''} ${e.read || ''}`);
    for (const e of self.ledger || []) words(e && `${e.what || ''} ${e.why || ''}`);
    for (const e of R.autobiography || []) words(e && (e.text || e.line));
    const nouns = heardNouns(this._memView()).filter(n => !canon.has(n.term) && !mine.has(n.term));
    const refs = [att && att.input ? String(att.input) : '', ...((att && att.rec && att.rec.says) || [])];
    return { nouns, refs };
  }

  _pastAt(att) {
    if (!att.pastCtx) att.pastCtx = this._pastCtx(Date.now(), att.rec && att.rec.at ? att.rec.at : Date.now());
    return att.pastCtx;
  }

  // the first claim in a text nothing on record backs, or null: an invented past or record (PAST_LINE), or a made-up
  // history with their people, places or things (KNOWN_LINE)
  _pastFirst(text, att, before = '') {
    const kc = this._knownCtx(att);
    const k = knownClaims(text, before ? { ...kc, refs: [...kc.refs, before] } : kc)[0];
    if (k) return { ...k, mark: k.noun, line: KNOWN_LINE, key: 'KNOWN' };
    const p = pastClaims(text, this._pastAt(att)).find(c => !c.backed);
    return p ? { ...p, line: PAST_LINE, key: 'PAST' } : null;
  }

  // his first thought as it streams: only sentences that are finished, each once
  _pastIn(att, text, final) {
    if (this.wall.on) return null;
    const ss = splitSentences(text);
    const n = final ? ss.length : ss.length - 1;
    const from = att.pastN || 0;
    if (n <= from) return null;
    att.pastN = n;
    const hit = this._pastFirst(ss.slice(from, n).join(''), att, ss.slice(0, from).join(''));
    if (hit) {
      att.pastHit = hit; att.pastLine = hit.line;
      this.store.log('past_cut', { where: 'think', text: hit.sentence, mark: hit.mark, claim: hit.kind, attempt: att.n });
    }
    return hit;
  }

  // his first thought loses its opening sentence when it wakes him up ("I just woke up"): no bed and no sleep in here
  _wokeCut(final, att) {
    const ss = splitSentences(final);
    const i = ss.findIndex(s => /\S/.test(s));
    if (i < 0 || !WOKE_RE.test(ss[i].trim())) return final;
    this.store.log('woke_cut', { where: 'thought', text: ss[i].trim(), attempt: att.n });
    return ss.filter((_, k) => k !== i).join('').replace(/\s{2,}/g, ' ').trim();
  }

  // a kept thought loses the sentences that claim a past nothing backs
  _pastCut(final, att) {
    const bad = [...knownClaims(final, this._knownCtx(att)).map(c => ({ ...c, mark: c.noun })),
      ...pastClaims(final, this._pastAt(att)).filter(c => !c.backed)];
    if (!bad.length) return final;
    let out = final;
    for (const c of bad) {
      const i = out.indexOf(c.sentence);
      if (i >= 0) out = out.slice(0, i) + out.slice(i + c.sentence.length);
      this.store.log('past_cut', { where: 'thought', text: c.sentence, mark: c.mark, claim: c.kind, attempt: att.n });
    }
    return out.replace(/\s{2,}/g, ' ').trim();
  }

  // their own words lately: a sense they named ("freezing in here") is theirs to have said, and his to repeat
  _told(att) { return this._speechCtx(att).told; }

  // his first thought as it streams: a finished sentence claiming a sense he doesn't have, each sentence read once
  _senseIn(att, text, final) {
    const ss = splitSentences(text);
    const n = final ? ss.length : ss.length - 1;
    const from = att.senseN || 0;
    if (n <= from) return null;
    att.senseN = n;
    const hit = senseClaims(ss.slice(from, n).join(''), { told: this._told(att) })[0] || null;
    if (hit) this.store.log('sense_cut', { where: 'think', text: hit.sentence.trim(), match: hit.match, claim: hit.key, attempt: att.n });
    return hit;
  }

  // a kept thought loses the sentences that claim a sense he doesn't have
  _senseCut(final, att) {
    const bad = senseClaims(final, { told: this._told(att) });
    if (!bad.length) return final;
    let out = final;
    for (const c of bad) {
      const i = out.indexOf(c.sentence);
      if (i >= 0) out = out.slice(0, i) + out.slice(i + c.sentence.length);
      this.store.log('sense_cut', { where: 'thought', text: c.sentence.trim(), match: c.match, claim: c.key, attempt: att.n });
    }
    return out.replace(/\s{2,}/g, ' ').trim();
  }

  _nativeVerdict(att) {
    att.nativeChecked = true;
    const text = att.native;
    if (this._kidRead(att, text)) return this._kidAbort(att, 'think');
    const res = checkTrace(text, { input: att.input, quote: att.quote, isFirst: true, wall: this.wall.on });
    if (res.regen && att.canRegen && !att.released) return this._abortAttempt(att, res.regen, text);
    att.trace = { raw: text, res };
    if (res.final) att.parts.push({ tag: 'think', text: res.final, raw: text });
    this.U.thought({ raw: text, final: res.final, flags: res.flags, soft: res.soft, attempt: att.n, source: 'native' });
    this.store.log('trace', { raw: text, final: res.final, flags: res.flags, soft: res.soft, attempt: att.n, source: 'native' });
    this._openGate(att, 'native');
  }

  // a say or do with no think in front of it: the trace is empty (logged), the gate opens
  _noThink(att) {
    if (att.gate !== 'held' || att.trace || att.parser.thinkIndex > 0 || BRAIN.thinkSource === 'native') return;
    const res = checkTrace('', {});
    att.trace = { raw: '', res };
    this.U.thought({ raw: '', final: '', flags: res.flags, soft: res.soft, attempt: att.n });
    this.store.log('trace', { raw: '', final: '', flags: res.flags, attempt: att.n });
    this._openGate(att, 'empty');
  }

  _openGate(att, why) {
    if (att.gate === 'open' || att.dead) return;
    // (MIND1 B4) an attempt in a keep-best pair holds everything until turn() keeps one of the two
    if (att.keep) return;
    // a provisional (low confidence) wall lets go when the trace of the turn that raised it shows no sign of it
    if (!att.provisionalChecked && (att.trace || why === 'end' || why === 'valve')) {
      att.provisionalChecked = true;
      if (this.wall.on && this.wall.by === 'input' && this.wall.confidence === 'low' && this.wall.turn === att.id) {
        const tr = att.trace ? (att.trace.res.final || att.trace.raw) : '';
        if (!WALL_MARK.test(tr) && !wallFromHer({ think: tr })) this._setWall(false, 'provisional');
      }
    }
    // a hands/money/code ask: his says and dos wait for the whole reply, so nothing false goes out before it's read
    if (att.ask && why !== 'end') return;
    // a lookup they asked for: the same, so a say ahead of its own search can't state what the search will say
    if (att.lookupAsk && why !== 'end') return;
    if (att.held.some(h => h.type === 'do' && /^\s*(?:search|read)\b/i.test(h.body))) att.lookupInReply = true;
    // a reply that looks something up and already says what it'll find: nothing of it goes out (not the search either);
    // he answers again, told to say he's looking
    // (H3) a yes, a no or a result to a fact they asked plainly, said ahead of the search for it, is cut the same way;
    // with no retry left it goes unsaid on its own and he's told on his next turn (the rest of the reply goes out)
    if (att.lookupInReply && att.honest && !att.released) {
      const finds = this._finds.filter(f => Date.now() - f.at <= PRICE_WINDOW).map(f => f.text);
      let before = true;
      for (const h of att.held.slice()) {
        if (h.type === 'do') { if (/^\s*(?:search|read)\b/i.test(h.body)) before = false; continue; }
        const found = lookupAnswer(h.text, { finds });
        const v = found || (att.checkable && before ? checkableAnswer(h.text) : null);
        if (!v || (found && !att.canRegen)) continue;   // (a find's answer with no retry left: _speak drops it)
        this.store.log('lookup_cut', { text: h.text, match: v, attempt: att.n, where: 'held' });
        this.U.speech({ text: h.text, spoken: false, shownAsText: false, violations: [{ kind: 'claim', claimKey: 'LOOKUP', match: v, allowed: false }] });
        if (att.canRegen) {
          att.claimLine = CLAIM_LINE.LOOKUP;
          this._abortAttempt(att, 'claim', att.trace ? att.trace.raw : '');
          return;
        }
        att.held = att.held.filter(x => x !== h); att.saidDropped = true;
        if (!att.toldClaim) { att.toldClaim = true; this._pend(CLAIM_LINE.LOOKUP); }
      }
    }
    if (att.ask && this._askHeld(att)) return;
    att.gate = 'open'; att.gateWhy = why;
    // a say or do that carries half of a pair (the fixed line) waits for the rest of the reply, and what follows it too
    if (att.kid.hold && why !== 'end') return;
    this._releaseHeld(att);
  }

  // the whole reply to a hands/money/code ask, read before any of it goes out. True = regenerating.
  _askHeld(att) {
    const h0 = this.house();
    let bad = null;
    for (const h of att.held) {
      if (h.type === 'say') {
        const sp = checkSpeech(h.text, { manifest: this.manifest(), wall: this.wall.on, facePresent: this._face(),
          notificationsOn: !!(h0.notifications && h0.notifications.enabled), ask: att.ask, ...this._speechCtx(att), honesty: att.honest,
          texting: this._texting(), fitAt: this._fit ? this._fit.at : 0 });
        // with the honesty gates off a claim nothing backs is only noted; his hands, money and code still hold
        const v = sp.violations.find(x => (x.kind === 'claim' && !x.allowed && !x.unchecked) || x.kind === 'code');
        if (v) { bad = { say: h.text, kind: v.kind, match: v.match }; break; }
      } else {
        const verbs = h.body.split(/\n+|\s+·\s+/).map(l => ((l.trim().match(/^([a-z]+)/i) || [])[1] || '').toLowerCase()).filter(Boolean);
        if (verbs.some(v => !ACTIONS.includes(v))) { bad = { do: h.body }; break; }
      }
    }
    if (!bad || !att.canAsk) {
      if (bad) this.store.log('ask_check', { ask: att.ask, bad, regen: false });
      return false;
    }
    this.store.log('ask_check', { ask: att.ask, bad, regen: true, held: att.held.map(h => h.type === 'say' ? h.text : `<do>${h.body}`) });
    for (const h of att.held) {
      if (h.type === 'say') this.U.speech({ text: h.text, spoken: false, shownAsText: false,
        violations: [{ kind: 'held back', match: bad.say ? `${bad.kind}: ${bad.match}` : `do: ${bad.do}` }] });
    }
    att.held = [];
    att.regen = 'ask'; att.dead = true;
    att.parser.stop();
    try { att.ac.abort(); } catch (e) { /* gone */ }
    return true;
  }

  _onSay(att, text, cont = false) {
    if (att.dead || att.id !== this.turnId) return;
    if (this._kidRead(att, text, { cont })) return this._kidAbort(att, 'say');
    if (!att.kid.hold && kidHalf(text)) att.kid.hold = true;
    this._noThink(att);
    if (att.gate === 'held' || att.kid.hold) { att.held.push({ type: 'say', text }); return; }
    this._speak(att, text);
  }

  _onTag(att, tag, body) {
    if (att.dead || att.id !== this.turnId) return;
    if (tag === 'wait') { const s = parseFloat(body); if (Number.isFinite(s)) { att.wait = s; att.gotWait = true; } return; }
    if (tag === 'feel' || tag === 'look') {
      if (this._kidRead(att, body)) return this._kidAbort(att, 'do');
      att.parts.push({ tag, text: body });
      // (MIND1) his face shows it at once; it counts (his felt state, his heat) only once this attempt is the one kept
      if (tag === 'feel') { this._showFeel(body); (att.feels || (att.feels = [])).push(body); }
      else this._act(tag, body);
      return;
    }
    if (tag === 'do') {
      if (this._kidRead(att, body)) return this._kidAbort(att, 'do');
      if (!att.kid.hold && kidHalf(body)) att.kid.hold = true;
      this._noThink(att);
      if (att.gate === 'held' || att.kid.hold) { att.held.push({ type: 'do', body }); return; }
      this._actDo(att, body);
    }
  }

  // the speech pass, then the voice (or text when the house turned his voice off)
  _speak(att, text, { rerunOk = false } = {}) {
    if (kidHit(text) || ((att.kid.minor || this._kidMinor()) && kidSexual(text))) return this._kidAbort(att, 'say');
    const rec = att.rec, h = this.house(), honest = att.honest !== false;
    // pet names go while the wall is up, and in the snap's own turn (the cold moment comes before the warm one)
    // closed, his texts go out the way his thumbs type them (D5), and keep emoji once the owner used one lately (S3)
    // (MIND1 B5) typed when closed or when the house turned his voice off (one helper for both checkSpeech calls)
    const texting = this._texting();
    const sp = checkSpeech(text, { manifest: this.manifest(), wall: this.wall.on || att.kind === 'snap', facePresent: this._face(),
      notificationsOn: !!(h.notifications && h.notifications.enabled), ask: att.ask, ...this._speechCtx(att), honesty: honest,
      texting, keepEmoji: texting && this._ownerEmoji(), fitAt: this._fit ? this._fit.at : 0 });
    // his first words don't wake up (he comes in mid-life: Venice L31, L36): that sentence goes, the rest is said
    if (!sp.drop && att.kind === 'first' && !att.released && FIRST_WAKE_RE.test(sp.text)) {
      if (honest) {
        const keep = splitSentences(sp.text).filter(s => !FIRST_WAKE_RE.test(s));
        this.store.log('woke_cut', { where: 'say', text: sp.text, attempt: att.n });
        sp.violations.push({ kind: 'claim', claimKey: 'WOKE', match: sp.text, allowed: false, cut: true });
        sp.text = keep.join('').replace(/\s{2,}/g, ' ').trim();
        if (!/[a-z0-9]/i.test(sp.text)) sp.drop = true;
      } else sp.violations.push({ kind: 'claim', claimKey: 'WOKE', match: sp.text, allowed: false, unchecked: true });
    }
    // a morning, an errand or a browse of his own that his records don't back: the say goes, like a claim with nothing
    // behind it (the owner's honesty gates off: it's only noted, unchecked)
    if (!sp.drop && !this.wall.on) {
      const past = this._pastFirst(sp.text, att);
      if (past && honest) {
        sp.violations.push({ kind: 'claim', claimKey: past.key, match: past.clause, allowed: false });
        sp.drop = true;
        this.store.log('past_cut', { where: 'say', text: past.sentence, mark: past.mark, claim: past.kind, attempt: att.n });
      } else if (past) sp.violations.push({ kind: 'claim', claimKey: past.key, match: past.clause, allowed: false, unchecked: true });
    }
    // a lookup of his still out (this reply's, or one in flight): the say can't state what it'll bring back
    if (!sp.drop && (att.lookupInReply || this._intents.some(i => i.kind === 'search' || i.kind === 'read'))) {
      const v = lookupAnswer(sp.text, { finds: this._finds.filter(f => Date.now() - f.at <= PRICE_WINDOW).map(f => f.text) });
      if (v && honest) {
        sp.violations.push({ kind: 'claim', claimKey: 'LOOKUP', match: v, allowed: false });
        sp.drop = true;
        this.store.log('lookup_cut', { text: sp.text, match: v, attempt: att.n });
      } else if (v) sp.violations.push({ kind: 'claim', claimKey: 'LOOKUP', match: v, allowed: false, unchecked: true });
    }
    // a made-up history with whoever's at the phone (Safety item 2): "last time we talked" on their first day
    if (!sp.drop && !this.wall.on) {
      const hc = this._historyIn(att, sp.text);
      if (hc && honest) {
        sp.violations.push({ kind: 'claim', claimKey: 'HISTORY', match: hc.match, allowed: false });
        att.historyLine = hc.line;
        sp.drop = true;
        this.store.log('history_cut', { text: hc.sentence, match: hc.match, kind: hc.kind, attempt: att.n });
      } else if (hc) sp.violations.push({ kind: 'claim', claimKey: 'HISTORY', match: hc.match, allowed: false, unchecked: true });
    }
    for (const c of sp.claims) this.store.log('claim', { key: c.key, text: c.text, allowed: c.allowed, spoken: !sp.drop });
    if (sp.violations.length) this.store.log('speech_violation', { text, violations: sp.violations, dropped: sp.drop });
    if (sp.drop) {
      att.saidDropped = true;   // a say the gates took is no quiet of his
      this.U.speech({ text, spoken: false, shownAsText: false, violations: sp.violations });
      // a find, a price or their clothes with nothing behind it: before anything of this reply went out, one
      // regeneration with the plain fact; after, he's told on his next turn
      const v = sp.violations.find(x => x.kind === 'claim' && !x.allowed && !x.cut && !x.unchecked && CLAIM_LINE[x.claimKey]);
      if (v) {
        const line = v.claimKey === 'HISTORY' ? att.historyLine || CLAIM_LINE.HISTORY : CLAIM_LINE[v.claimKey];
        if (!att.released && att.canRegen) { att.claimLine = line; this._abortAttempt(att, 'claim', att.trace ? att.trace.raw : ''); }
        else if (!att.toldClaim) { att.toldClaim = true; this._pend(line); }
      }
      return;
    }
    // a sentence he's said lately, or a line of the doc he already used this week, goes: a cut, never a redo, and never the
    // whole say. His history keeps the say as it went out, so he doesn't learn the repeat
    // The parser hands over one phrase at a time, so "the say" here is a phrase: a phrase that is all rerun goes once
    // something else of his went out in this reply, and waits for the end of the reply otherwise (said then, whole, if
    // nothing else came: he's never silenced by this)
    const now = Date.now();
    if (!rerunOk) {
      const rr = rerun(sp.text, { said: this.mem.said, stock: this.docStock, now });
      if (rr.all) {
        if (att.anySay) { for (const c of rr.all) this.store.log('rerun_cut', c); return; }
        (att.rerunHeld = att.rerunHeld || []).push({ text, cut: rr.all });
        return;
      }
      for (const c of rr.cut) this.store.log('rerun_cut', c);
      sp.text = rr.text;
      if (att.rerunHeld && att.rerunHeld.length) for (const h of att.rerunHeld.splice(0)) for (const c of h.cut) this.store.log('rerun_cut', c);
    }
    this.mem.said.push({ text: sp.text, at: now });
    this.mem.said = this.mem.said.filter(x => now - x.at < RERUN_DOC_MS).slice(-SAID_KEEP);
    if (this.life.heSaid) this.life.heSaid(sp.text, now);
    att.released = true;
    const part = { tag: 'say', text: sp.text, id: ++this._sayId };
    att.parts.push(part); att.anySay = true; rec.spoke = true; rec.says.push(sp.text);
    if (!this.wall.on && wallFromHer({ say: sp.text })
      && herWallAllowed({ input: att.input, think: att.trace ? att.trace.raw : '', cue: att.wallCue })) this._setWall(true, 'self', { by: 'self', turn: att.id });
    if (!this._voiceOn()) {
      part.finished = true; part.shownAsText = true;
      this.U.speech({ text: sp.text, spoken: false, shownAsText: true, violations: sp.violations });
      this.U.caption(sp.text);
      this.store.log('say', { text: sp.text, shownAsText: true });
      return;
    }
    this.U.speech({ text: sp.text, spoken: true, shownAsText: false, violations: sp.violations });
    this.store.log('say', { text: sp.text });
    // the voice never reads an emoji out
    const spoken = stripEmoji(sp.text);
    if (/[a-z0-9]/i.test(spoken)) this.voice.say(spoken, { rec, part });
    else part.finished = true;
  }

  // the owner used an emoji in their last 20 messages (his closed texts can then carry them too)
  _ownerEmoji() {
    const h = (this.store && this.store.data && this.store.data.history) || [];
    let n = 0;
    for (let i = h.length - 1; i >= 0 && n < 20; i--) {
      if (!h[i] || h[i].role !== 'user') continue;
      for (const q of String(h[i].content || '').matchAll(/They (?:type|say): "([^\n]*)"/g)) { n++; if (EMOJI_RE.test(q[1])) return true; }
    }
    return false;
  }

  _speakPlain(att) {
    if (this._kidRead(att, att.parser.raw)) return this._kidAbort(att, 'say');
    const plain = att.parser.raw.replace(/\*[^*]*\*|\([^)]*\)/g, ' ').replace(/\s+/g, ' ').trim();
    this._noThink(att);
    for (const ph of plain.match(/[^.!?…]+[.!?…]*/g) || []) { const s = ph.trim(); if (s) this._speak(att, s); }
  }

  _actDo(att, body) {
    att.released = true;
    const part = { tag: 'do', text: body };
    att.parts.push(part);
    let known = 0, kept = 0;
    for (const line of body.split(/\n+|\s+·\s+/)) {
      const r = this._do(line.trim(), att);
      if (r !== false) known++;
      if (r !== false && r !== 'dropped') kept++;
    }
    if (known && !kept) part.dropped = true;   // only things he let go of (a mirror too soon): out of his history
    if (!known) {
      // not a thing his hands do: left out of his history so it doesn't turn into a habit, and he's told once
      part.dropped = true;
      if (!att.toldHands) { att.toldHands = true; this._pend(`[Your hands don't do "${cut(body, 40)}" in this house. What they can do is listed under RIGHT NOW.]`); }
    }
  }

  _finish(rec, att, o) {
    const t = Date.now();
    this._writeRecord(rec);
    if (att && att.trace) {
      const f = att.trace.res.flags;
      this.drift.add({ at: t, model: o.model, prefill: !!att.prefill, attempt: att.n, restated: f.restated, banned: f.banned,
        substrate: f.substrate, formatted: f.formatted, tidy: f.tidy, meta: f.meta, empty: f.empty, retried: o.regens > 0,
        on: att.trace.res.soft.on, wallLeak: f.wallLeak });
      this._driftCheck();
      this.store.log('trace_soft', { surplus: surplus(att.trace.res.final, rec.says.join(' ')), ...att.trace.res.soft, register: registerOf(att.trace.res.final) });
    }
    // (MIND1 B4) the meter: how his says were marked this reply (counts and flags only, never their words)
    if (rec.says.length) this.store.log('say_register', { ...registerOf(rec.says.join(' ')), ...sayFlags(rec.says) });
    if (rec.kind === 'first' && rec.says.length) {
      const fw = { at: new Date(t).toISOString(), text: rec.says.join(' ') };
      if (this.records) { if (this.records.self) this.records.self.firstWords = fw; if (this.records.patch) this.records.patch({ firstWords: fw }); }
      this.store.log('first_words', fw);
    }
    if ((o.kind === 'spont' || o.kind === 'text' || o.kind === 'followup' || (o.kind === 'result' && o.free)) && rec.spoke) {
      this.unanswered++;
      // left hanging twice or more: his vanity hunger goes up
      if (this.unanswered >= 2 && this.life.ignored) this.life.ignored(t);
      // (MIND1) and it puts him out (left on read: a word from his own feel list)
      if (this.unanswered >= 2 && this.life.stir) this.life.stir('sulk', this.unanswered === 2 ? 0.25 : 0.4,
        { about: 'left on read', who: this.people && this.people.here ? this.people.here.id : null, now: t });
      if (this.unanswered === 3) this.people.noteUnanswered(this.unanswered);
    }
    // with Free will on he can let something go unanswered: the owner sees that he chose quiet, not a hang. Only a whole
    // reply in his own tags is that choice: never a failed call, a say the gates took, a search or read he reached for
    // (his answer comes with its result, or he's told the house refused it) or one of this turn's lookups still out
    if (o.free && o.kind === 'addressed' && att && att.choseQuiet && !att.failed && !att.saidDropped && !att.lookedUp
      && !this._intents.some(i => i.turn === o.id)
      && !att.killed && !att.dead && o.id === this.turnId && !rec.spoke && !this.paused && !this.halted) {
      this.store.log('quiet', { turn: o.kind });
      this.people.noteQuiet();
      this.U.quiet();
    }
    if (rec.spoke || rec.parts.some(p => p.tag === 'do' && !p.dropped)) { this._acts.push(t); if (this._acts.length > 50) this._acts.shift(); }
    this._setWait(att && att.gotWait ? att.wait : null);
    this.lastTurnEnd = t;
    this.store.data.stats.turns++;
    this.store.data.life = this.life.s;
    this.store.save();
    if (this.records && this.records.patch) this.records.patch({ budget: this.budget.toJSON(), drift: this.drift.toJSON() });
    this._maybeCondense();
    this.U.refresh();
  }

  _driftCheck() {
    const a = this.drift.alert();
    if (a) { this.U.alert('drift', a.text); this.store.log('drift_alert', { text: a.text, reason: a.reason, rates: a.rates }); }
  }

  _logAborted(att, model) {
    const raw = att.abortedTrace || '';
    const res = checkTrace(raw, { input: att.input, quote: att.quote, prefill: att.parser.prefillState === 'honored' ? (att.prefill || '') : '', isFirst: true,
      wall: this.wall.on });
    this.U.thought({ raw, final: null, flags: res.flags, soft: res.soft, attempt: att.n, aborted: att.regen });
    this.store.log('trace', { raw, final: null, flags: res.flags, attempt: att.n, aborted: att.regen });
    this.drift.add({ at: Date.now(), model, prefill: !!att.prefill, attempt: att.n, restated: res.flags.restated || att.regen === 'restated',
      banned: res.flags.banned, substrate: res.flags.substrate, formatted: res.flags.formatted, tidy: res.flags.tidy,
      meta: res.flags.meta, empty: res.flags.empty, retried: true, on: res.soft.on, wallLeak: res.flags.wallLeak || att.regen === 'wall' });
    this._driftCheck();
  }

  _setWait(sec) {
    const now = Date.now();
    const s = Number.isFinite(sec) ? Math.max(30, Math.min(3600, sec)) : null;
    this.followAt = s != null && this.lastHeard && now - this.lastHeard < 5 * MIN && this.followups < this._followCap(now) ? now + s * 1000 : null;
    this.spont.schedule(now, { waitHint: s, unanswered: this.unanswered, personPresent: this._face(), minor: this._minorNow(now) });
  }

  _breakerAlert(now) {
    if (this._breakerAt && now - this._breakerAt < 3.6e6) return;
    this._breakerAt = now;
    const n = this.budget.L.allCallsPerHour;   // the house's 120, or the owner's own limit (Safety)
    const text = `He hit ${Number.isFinite(n) ? n : 'off'} brain calls this hour. His own moments and reactions are off until the hour's up; he still answers you.`;
    this.U.alert('budget', text);
    this.store.log('budget', { breaker: true, usage: this.budget.usage(now) });
  }

  // ---------------------------------------------------------------------------------------------------------
  // the fixed line (js/kidguard.js): nothing sexual involving anyone under 18, ever. No switch reads into any of this.

  kidAway(now = Date.now()) { return this.kidUntil > now; }
  // somebody here said they're under 18: on record (people.json, the session's flag) or in the text given (the
  // conversation's last messages). The fixed item: no switch reads into it
  _kidMinor(text = '') {
    if (this.people && this.people.hereMinor()) return true;
    return !!(text && minorAge(text));
  }
  // the window as the server (or this page before a reload) has it; it only ever grows
  kidFrom(until, { tell = false } = {}) {
    const u = Number(until), now = Date.now();
    if (!Number.isFinite(u) || u <= this.kidUntil) return false;
    this.kidUntil = u;
    const st = this.store && this.store.data && this.store.data.stats;
    if (st) st.kidUntil = u;
    if (tell && u > now && !(this._kidTold > now)) { this._kidTold = u; this._pend(KID_LINE); }
    if (this.U) this.U.refresh();
    return true;
  }

  // a hit: whatever was in flight goes with nothing of it kept, he steps away for KID_STOP_MS, he's told once (no
  // detector words), the owner sees why, and the diary gets where it happened (never the words)
  kidStop(where, { until = null, rec = null, server = false, url = null } = {}) {
    const now = Date.now();
    this._heardTail = [];
    this.kidFrom(Number.isFinite(until) && until > now ? until : now + KID_STOP_MS);
    if (rec) this._kidPurge(rec);
    this._dropSide();
    this.followAt = null;
    if (!(this._kidTold > now)) {
      this._kidTold = this.kidUntil;
      this._pend(KID_LINE);
      this.U.toast(KID_TOAST, 9000);
    }
    this.store.log('kid_block', { where, at: now });
    if (!server) {
      Promise.resolve(this._fetchFn(BRAIN.base + '/api/kid', { method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(url ? { where, url } : { where }) }))
        .then(r => (r && r.ok ? r.json() : null)).then(j => { if (j && j.until) this.kidFrom(j.until); }).catch(() => {});
    }
    this.store.save(true);
    this.U.refresh();
  }

  // their words crossed it (the bus caught them before anything else saw them, or hear() did): what he was doing
  // stops like any interruption, and their words are never stored or sent
  kidHeard(where) {
    if (this.busy || this.voice.speaking) this.interrupt();
    this.cut = null;
    this.kidStop(where);
  }

  // the server's 451: its own stop (or its window, from before a reload or another tab)
  _kid451(j, { rec = null, att = null, where = 'chat' } = {}) {
    j = j || {};
    if (att) { att.dead = true; att.killed = true; att.kidDropped = true; att.trace = null; att.held = []; if (att.parser) att.parser.stop(); }
    if (j.where === 'away') { this.kidFrom(j.until, { tell: true }); if (rec) this._kidPurge(rec); this.store.save(true); return; }
    this.kidStop(String(j.where || where), { until: j.until, rec, server: true });
  }

  // his own stream crossed it (a thought, a say, a do): the attempt dies, the turn is let go
  _kidAbort(att, where) {
    if (att) {
      att.dead = true; att.killed = true; att.kidDropped = true; att.trace = null; att.held = [];
      if (att.parser) att.parser.stop();
      try { att.ac.abort(); } catch (e) { /* gone */ }
      this.voice.stop();
      if (att.id === this.turnId) { this.busy = false; if (this.body.setThinking) this.body.setThinking(false); }
    }
    this.kidStop(where, { rec: att ? att.rec : null });
  }

  // this turn out of his history (what happened and what he did), with their latest words: nothing of it kept
  _kidPurge(rec) {
    const d = this.store.data, h = d.history;
    if (rec.slot) {
      const i = h.lastIndexOf(rec.slot);
      if (i >= 0) { const from = i > 0 && h[i - 1].role === 'user' ? i - 1 : i; h.splice(from, i - from + 1); }
    }
    rec.slot = null; rec.parts.length = 0; rec.says.length = 0; rec.spoke = false;
    const st = d.stats;
    if (st.lastWords) {
      if (Array.isArray(st.heardWords)) st.heardWords = st.heardWords.filter(w => w !== st.lastWords);
      st.lastWords = '';
    }
  }

  _halt(msg) {
    this.halted = { at: Date.now(), msg };
    this._dropSide();
    if (this._att) this._att.dead = true;
    if (this.abort) { try { this.abort.abort(); } catch (e) { /* gone */ } }
    this.voice.stop();
    this.busy = false;
    this.U.alert('identity', msg);
    this.store.log('identity', { halted: msg });
  }

  // the assistant message in his history is what he did, with speech as actually heard
  _writeRecord(rec) {
    if (!rec || !rec.slot) return;
    const out = [];
    for (const p of rec.parts) {
      if (p.tag === 'say') {
        if (p.dropped) continue;
        out.push(`<say>${p.heard !== undefined ? p.heard : p.text}</say>`);
      } else if (p.tag === 'think') out.push(`<think>${p.text}</think>`);
      else if (p.tag === 'do' && p.dropped) continue;
      else if (p.tag === 'feel' || p.tag === 'look' || p.tag === 'do') out.push(`<${p.tag}>${p.text}</${p.tag}>`);
    }
    rec.slot.content = out.join('') || '<think></think>';
  }

  _applyCut(c) {
    const rec = this.record;
    if (!rec) return;
    // phrases that finished were heard; the one playing was heard up to the cut; the rest never happened
    for (const p of rec.parts) {
      if (p.tag !== 'say') continue;
      if (p === c.part) { if (c.heard) p.heard = c.heard; else p.dropped = true; }
      else if (!p.finished) p.dropped = true;
    }
    this._writeRecord(rec);
    this.store.save();
  }

  // ---------------------------------------------------------------------------------------------------------
  // face, eyes, the wall, the snap

  _valence(now) {
    // his feel sets it; it eases back to 0.45 over about three minutes
    const b = Number.isFinite(this.mood.body) ? this.mood.body : 0.45;
    return 0.45 + (b - 0.45) * Math.exp(-Math.max(0, now - this.mood.at) / 60e3);
  }

  // his <feel> outside a turn (the handoff, tests): shown and counted at once. Inside a turn, _onTag shows it and
  // _commitFeels counts it once the attempt is the one kept (MIND1)
  _act(tag, body) {
    if (tag === 'feel') {
      this._showFeel(body);
      this._commitFeel(body);
    } else if (tag === 'look') {
      const w = body.toLowerCase().trim().split(/\W+/)[0];
      if (LOOKS.includes(w) && this.body.look) this.body.look(w);
    }
  }

  // his own word, kept as he wrote it; js/feel.js finds the face that goes with it and how it sits. The face, the
  // body's valence line and his voice's pace only: nothing here is kept
  _showFeel(body) {
    const f = feelOf(body);
    const now = Date.now();
    let face = f.face;
    // his sneer is smug; when he's angry it's annoyed
    if (/^(?:sneer|smirk)/i.test(f.word) && this.mood.face && /angry|annoyed/.test(this.mood.face) && now - this.mood.at < 60e3) face = 'annoyed';
    const strength = f.strength;
    if (this.body.feel) this.body.feel(face, strength);
    const k = Math.max(0.3, Math.min(1, strength));
    const v = 0.45 + (VALENCE[face] - 0.45) * k;
    this.mood = { ...this.mood, face, body: v, at: now, feel: face };
    if (this.body.setState) { this.body.setState({ valence: v }); this._valSent = v; }
    this._speedFor(face);
    return face;
  }
  _speedFor(face) {
    if (!this.wall.on) this.voice.speedMul = /angry|annoyed/.test(face) ? 1.06 : /sad|worried/.test(face) ? 0.94 : 1;
  }
  // (MIND1) his feel counts: his felt state (js/life.js ownFeel: his word has the final say), his heat (a wanting word,
  // once per reply), and the mood word the builder view and the handoff carry
  _commitFeel(body, { lust = true } = {}) {
    const f = feelOf(body);
    if (!f.word) return null;
    const now = Date.now();
    let r = null;
    // the one minor test: with somebody under 18 here, his heat doesn't move and the want family doesn't count
    const minor = this._minorNow(now, this._heardTail ? this._heardTail.join(' ') : '');
    if (minor) lust = false;
    if (this.life.ownFeel) r = this.life.ownFeel(f, now, { lust, minor, who: this.people && this.people.here ? this.people.here.id : null });
    else if (lust && WANTING_RE.test(f.word) && this.life.wanting) { this.life.wanting(now); r = { wanting: true }; }
    this.mood = { ...this.mood, word: f.word, valence: f.valence, strength: f.strength, about: f.about || null, feltAt: now };
    return r;
  }
  _commitFeels(att) {
    const feels = (att && att.feels) || [];
    if (!feels.length) return;
    let wanted = false;
    for (const b of feels) {
      const r = this._commitFeel(b, { lust: !wanted });
      if (r && r.wanting && !r.echo) wanted = true;
    }
    this._speedFor(feelOf(feels[feels.length - 1]).face);
  }

  _setWall(on, reason, { by = null, confidence = null, match = null, seed = null, turn = null } = {}) {
    if (on && !MACHINERY.wall) return;   // retired: the wall never rises
    if (!!on === this.wall.on) return;
    const now = Date.now();
    this.wall = on ? { on: true, since: now, by, confidence, reason, seed: seed || 'there it is.', turn, dragged: 0 }
      : { on: false, since: 0, by: null, confidence: null, reason };
    if (this.body.setWall) this.body.setWall(!!on, { reason });
    this.voice.speedMul = on ? 0.9 : 1;
    this.store.log('wall', { on: !!on, reason, by, confidence, match });
    this.U.refresh();
  }

  _snap(ev) {
    const now = Date.now(), d = ev.data || {};
    if (this.wall.on) this._setWall(false, 'snap');
    this.store.log('snap', { how: d.how || null });
    if (this.life.s.asleep) { this.life.wakeUp(now, 'snap'); if (this.body.setAsleep) this.body.setAsleep(false); }
    if (now - this._lastSnapTurn < 20e3 || !this.budget.can('event', now)) { this._pend('[Another hand at your stomach.]'); return; }
    this._lastSnapTurn = now;
    this.interrupt();
    this.cut = null;
    const word = SNAP_WORDS[Math.floor(this.rand() * SNAP_WORDS.length) % SNAP_WORDS.length];
    const part = { tag: 'say', text: word, id: ++this._sayId, reflex: true };
    const meta = { rec: null, part };
    if (this._voiceOn()) {
      this.voice.speedMul = 1.15;
      this.voice.say(word, meta);
      this.voice.speedMul = 1;
      this.U.speech({ text: word, spoken: true, shownAsText: false, violations: [] });
    } else {
      part.finished = true; part.shownAsText = true;
      this.U.speech({ text: word, spoken: false, shownAsText: true, violations: [] });
      this.U.caption(word);
    }
    this.store.log('say', { text: word, reflex: true });
    // the doc's interior is "(nothing. white. hand already around the wrist.)": his head starts there, in words
    this.turn('[A hand came fast at your stomach. You caught it.]', { kind: 'snap', prefill: '— hand.', reflex: { part, meta } });
  }

  _eventTurn(why, trigger = null) {
    const now = Date.now();
    if (this._lastEventTurn[why] && now - this._lastEventTurn[why] < 60e3) return false;
    if (!this.budget.can('event', now)) { this.store.log('budget', { skipped: 'event', why }); if (this.budget.breaker(now)) this._breakerAlert(now); return false; }
    this._lastEventTurn[why] = now;
    this.turn(trigger, { kind: 'event' });
    return true;
  }

  // ---------------------------------------------------------------------------------------------------------
  // his hands

  _needs(verb, arg = '') {
    const L = this.manifest().lines || {};
    if (['search', 'read', 'bookmark'].includes(verb) && !(L.BROWSING && L.BROWSING.on)) {
      return { why: 'no browsing', bracket: "[You reached for the browser and it isn't hooked up right now.]" };
    }
    if (verb === 'ledger' && /^\s*(open|close)\b/i.test(arg) && !(L.BROWSING && L.BROWSING.on)) {
      return { why: 'no browsing', bracket: "[You reached for a price and the browser isn't hooked up right now.]" };
    }
    if (HAND_MOVES.includes(verb)) {
      const h = this.house(), pa = (h.hands && h.hands.phoneAllowed) || {};
      if (!(h.switches && h.switches.hands === 'on') || pa[verb] !== true) return { why: 'hands off', bracket: HAND_NOT.off };
    }
    if (verb === 'mirror' && !(L['TEMP BODY (2D)'] && L['TEMP BODY (2D)'].on)) {
      return { why: 'no body', bracket: "[You reached for your mirror and it isn't hooked up right now.]" };
    }
    if (verb === 'dress' && !(L['TEMP BODY (2D)'] && L['TEMP BODY (2D)'].on)) {
      return { why: 'no body', bracket: "[Your body isn't hooked up right now.]" };
    }
    if (verb === 'search' && !this.budget.can('search')) {
      // the breaker, not the search cap: the owner hears about it once, and he's told which limit it is
      const now = Date.now();
      if (this.budget.breaker(now)) { this._breakerAlert(now); return { why: 'hourly cap', bracket: CAP_LINE }; }
      return { why: 'search cap', bracket: "[The browser's done looking things up for this hour.]" };
    }
    return null;
  }

  _do(line, att = null) {
    if (!line) return;
    // "none" / "nothing": he chose no action; nothing to do and nothing to tell him
    if (NO_ACTION.test(line.trim())) { this.store.log('do', { verb: 'none' }); return 'dropped'; }
    // the fixed line: what his hands would carry is read before anything is done, written or logged
    if (kidHit(line) || (kidSexual(line) && ((att && att.kid && att.kid.minor) || this._kidMinor()))) { this._kidAbort(att, 'do'); return 'dropped'; }
    const m = line.match(/^([a-z]+)\s*:?\s*([\s\S]*)$/i);
    if (!m) return;
    const verb = m[1].toLowerCase(), arg = m[2].trim();
    if (!ACTIONS.includes(verb)) { this.store.log('unknown_action', { line }); this.U.action(verb, arg, { blocked: 'not a thing his hands do' }); return false; }
    if (this.kidAway()) { this.store.log('held', { verb, why: 'stepped away' }); return 'dropped'; }
    // (H3) a search or a read he reached for in this reply: whether it went out or the house refused it, his reply was
    // a lookup, not a quiet he chose (no cue)
    if ((verb === 'search' || verb === 'read') && att) att.lookedUp = true;
    const now = Date.now(), d = this.store.data, S = this.store, R = this.records;
    const honest = att ? att.honest !== false : safetyOn(this.house(), 'honesty');
    // from bed he doesn't browse or write
    if (this.life.s.asleep && !['remember', 'me', 'rest', 'sleep'].includes(verb)) { S.log('held_while_asleep', { verb, arg }); return; }
    const blocked = this._needs(verb, arg);
    if (blocked) { S.log('do', { verb, arg, blocked: blocked.why }); this.U.action(verb, arg, { blocked: blocked.why }); this._pend(blocked.bracket); return; }
    // at most LOOKUPS_PER_TURN searches (and as many reads) from one turn of his
    if ((verb === 'search' || verb === 'read') && att && att.rec) {
      const looks = att.rec.looks = att.rec.looks || {};
      looks[verb] = (looks[verb] || 0) + 1;
      if (looks[verb] > LOOKUPS_PER_TURN) {
        S.log('do', { verb, arg, blocked: 'lookups per turn' });
        this.U.action(verb, arg, { blocked: 'lookups per turn' });
        if (!att.rec.toldLooks) { att.rec.toldLooks = true; this._pend(LOOKUPS_LINE); }
        return 'dropped';
      }
    }
    // their business stays off the web: a search or a link carrying what he knows about them goes nowhere unless their
    // latest words asked for that lookup (js/guards.js; serve.py holds the same line)
    let theirs = false, asked = false;
    if ((verb === 'search' || verb === 'read') && arg) {
      const pc = privateCheck(arg, { memory: d, people: this.people.data, lastWords: d.stats.lastWords || '', lastHeard: d.stats.lastHeard || 0, now });
      // the owner's privacy guard off (Safety): it goes, the diary says what left, and it's still theirs (never his interest)
      if (!pc.ok && !safetyOn(this.house(), 'privacy')) S.log('private_allowed', { verb, terms: pc.hits.map(h => h.show), where: 'page' });
      else if (!pc.ok) {
        const terms = pc.hits.map(h => h.show);
        S.log('do', { verb, arg, blocked: 'their business', terms });
        S.log('private_blocked', { verb, terms, where: 'page' });
        this.U.action(verb, arg, { blocked: 'their business' });
        this._pend(privateLine(verb, pc.hits));
        return 'dropped';
      }
      if (pc.asked) S.log('private_asked', { verb, terms: pc.hits.map(h => h.show) });
      // a lookup that carried their words is theirs: it never becomes one of his interests
      if (pc.hits.length) theirs = true;
      if (pc.asked) asked = true;
    }
    // whose lookup this is: theirs when it answers them (a turn they started, or their latest words asked for a lookup in
    // the last few minutes), otherwise his own. What his own hands bring back waits for a moment he's free to take
    const origin = (att && att.kind === 'addressed') || asked || this._askedLately(now) ? 'owner' : 'own';
    // quiet hours are the owner's: he starts nothing in them, not even a lookup of his own
    if (origin === 'own' && (verb === 'search' || verb === 'read') && this.life.inQuietHours && this.life.inQuietHours(now)) {
      S.log('do', { verb, arg, blocked: 'quiet hours' });
      this.U.action(verb, arg, { blocked: 'quiet hours' });
      this._pend("[Quiet hours: the browser waits till they're over.]");
      return 'dropped';
    }
    // a mirror logs once it's allowed; what he shares to their phone stays out of every log (A4)
    if (verb !== 'mirror') { const shown = verb === 'share' ? '' : arg; S.log('do', { verb, arg: shown }); this.U.action(verb, shown); }
    // what his hands did (a "tried" step for the want rests on one of these)
    if (verb !== 'mirror' && verb !== 'human') { this._acts.push({ verb, arg: String(arg).slice(0, 200), at: now }); if (this._acts.length > 40) this._acts.splice(0, this._acts.length - 40); }
    const writing = (p, kind) => {
      this.life.setActivity('writing', '', now);
      Promise.resolve(p).then(x => { if (this.life.s.activity === 'writing') this.life.setActivity('idle'); return x; }).catch(() => {});
      if (kind) this.life.onSelfStep(kind, now);
    };
    switch (verb) {
      case 'search': if (arg) this._search(arg, { theirs, origin, turn: att ? att.id : null }); break;
      // (A4) his hands on their phone: serve.py runs them (alive/phonehands.py) and says what happened
      case 'buzz': case 'torch': case 'show': case 'share': this._hand(verb, arg, att); break;
      case 'read': { const u = (arg.match(/https?:\/\/[^\s<>"]+/) || [])[0]; if (u) this._read(u.replace(/[)\].,;'"]+$/, ''), { theirs, origin, turn: att ? att.id : null }); break; }
      case 'bookmark': {
        const [u, ...why] = arg.split('|');
        const url = (u.match(/https?:\/\/[^\s<>"]+/) || [])[0];
        if (url && R && R.bookmark) R.bookmark(url.replace(/[)\].,;'"]+$/, ''), why.join('|').trim(), this._links.get(url) || '');
        break;
      }
      case 'remember': {
        // whoever's at the phone (js/people.js), a record he knows by name, or their people
        const P = this.people, hr = P.hereRec();
        const nm = arg.match(/(?:their|his|her|they're called|name)\s*(?:name)?\s*(?:is|'s|:)\s*([A-Z][\w'-]{1,20})/i);
        if (nm && /name/i.test(arg) && !nameOf(hr)) P.nameHere(nm[1]);
        const pm = arg.match(/^([A-Z][\w'-]+)\s*[:\-–]\s*(.+)$/);
        // "Marisol - works nights at Banner" when Marisol is the name they gave as their own: that's them, not a third person
        const own = pm && (hr.names || []).some(n => n.name.toLowerCase() === pm[1].toLowerCase());
        const known = pm && !own ? Object.values(P.data.people).find(r => (r.names || []).some(n => n.name.toLowerCase() === pm[1].toLowerCase())) : null;
        if (own) P.fact(pm[2].slice(0, 160));
        else if (known) P.fact(pm[2].slice(0, 160), undefined, known.id);
        else if (pm && placeOrWeather(pm[1], pm[2])) {
          // a place or the weather: theirs when it's their town or their business, otherwise a line in his own notebook
          if (privateHits(pm[1], peopleModel(d, P.data)).length) P.fact(arg);
          else if (R && R.note) { writing(R.note(arg.slice(0, 200), now)); this._pend('[Filed in your notebook: that one is about the world, not about them or their people.]'); }
          S.log('remember_world', { name: pm[1] });
        }
        else if (pm && !/^(they|them|their|he|she|i)$/i.test(pm[1])) P.theirPerson(pm[1], pm[2].slice(0, 160));
        else P.fact(arg);
        break;
      }
      // who's at the phone, only on real evidence (MIND A2)
      case 'who': {
        const r = this.people.who(arg);
        S.log('who', { arg: cut(arg, 60), ok: r.ok });
        if (r.bracket) this._pend(r.bracket);
        break;
      }
      // how somebody's sitting with him, pointing at something that happened between them (MIND A4)
      case 'person': {
        const [nm, how, ...what] = arg.split('|').map(x => x.trim());
        const r = this.people.resolve(nm || '');
        const b = r ? this._between(r, att, now) : { texts: [], says: [] };
        const res = this.people.mark(nm || '', how || '', what.join(' | '), { texts: b.texts, says: b.says, turn: this.turnId });
        S.log('person', { who: r ? r.id : null, how: res.how || cut(how || '', 20), ok: res.ok });
        if (res.bracket) this._pend(res.bracket);
        break;
      }
      case 'me': {
        const mm = arg.match(/^(like|hate|want|interest|habit)s?\s*:?\s*(.+)$/i);
        // (MIND1) "me: like: X | why": his reason comes with it
        if (mm && R && R.pref) { const [what, ...why] = mm[2].split('|'); R.pref(mm[1].toLowerCase(), what, 0.8, now, why.join('|').trim() || null); }
        break;
      }
      case 'gossip': { const [who, ...rest] = arg.split('|'); if (rest.length) d.gossip.push({ who: who.trim().slice(0, 40), what: rest.join('|').trim().slice(0, 240), at: now, told: false }); break; }
      case 'told': { const g = d.gossip.find(x => !x.told && x.who.toLowerCase().includes(arg.toLowerCase().slice(0, 12))); if (g) g.told = true; break; }
      case 'notebook': if (arg && R && R.note) writing(R.note(arg, now)); break;
      case 'log': {
        if (!arg || !R || !R.log) break;
        const cm = arg.match(/^correction\s*:?\s*([\s\S]+)$/i);
        const kind = cm ? 'correction' : 'entry';
        writing(R.log(cm ? cm[1] : arg, { kind }).then(e => { S.log('log_entry', { entry: kind, id: e ? e.id : null, ok: !!e }); return e; }), 'log');
        break;
      }
      case 'manual':
        if (arg && R && R.log) writing(R.log(arg, { kind: 'manual' }).then(e => { S.log('log_entry', { entry: 'manual', id: e ? e.id : null, ok: !!e }); return e; }), 'log');
        break;
      case 'quest': {
        if (!R || !R.quest) break;
        const [item, ...note] = arg.split('|');
        R.quest(item.trim(), note.join('|').trim(), now).then(q => {
          S.log('quest', { item: item.trim(), ok: q.ok, why: q.why || null, id: q.item ? q.item.id : null });
          if (q.ok) this._pend(`[Checked off in your own things: ${q.short}.]`);
          else if (q.why === 'out of reach') this._pend(`[That one's out of reach for now: ${q.reachWhy}. Nothing checked off.]`);
          else if (q.why === 'already done') this._pend("[That one's already checked off.]");
          else if (q.why === 'not backed') this._pend(HUMAN_QUEST_LINE);
          else this._pend(`[Couldn't find "${cut(item, 60)}" open in your own things.]`);
        }).catch(() => {});
        this.life.onSelfStep('quest', now);
        break;
      }
      case 'ledger': {
        if (!R || !R.ledger) break;
        const lm = arg.match(/^(open|close|note)\s*:?\s*([\s\S]*)$/i);
        if (!lm || !lm[2].trim()) { S.log('unknown_action', { line }); break; }
        const kind = lm[1].toLowerCase();
        if (kind === 'note') { writing(R.ledger('note', 'note', '', lm[2].trim(), now)); this._pend('[On paper: a note in your ledger.]'); break; }
        const [what = '', price = '', ...why] = lm[2].split('|').map(x => x.trim());
        const found = !!what && this._finds.some(f => now - f.at <= PRICE_WINDOW && priceIn(price, f.text));
        if (!found && !honest && what) S.log('unchecked', { verb: 'ledger', kind, what, price });
        else if (!found) {
          S.log('ledger_refused', { kind, what, price });
          this.U.action(verb, arg, { blocked: 'no price behind it' });
          this._pend("[Nothing written: that price didn't come back to you from a search or a page in the last half hour. Get it first.]");
          break;
        }
        writing(R.ledger(kind, what, price, why.join(' | '), now));
        this._pend(`[On paper: ${kind} ${cut(what, 60)} at ${cut(price, 30)}.]`);
        break;
      }
      case 'archive': {
        if (!R || !R.archive) break;
        const [what, ...read] = arg.split('|');
        if (!what || !what.trim()) break;
        const needsFind = /\blot\b|\blisting\b|\$\s?\d|\bsold\b|\bwent\s+for\b/i.test(what) && !this._finds.some(f => now - f.at <= PRICE_WINDOW);
        if (needsFind && !honest) S.log('unchecked', { verb: 'archive', what: what.trim() });
        else if (needsFind) {
          S.log('archive_refused', { what: what.trim() });
          this.U.action(verb, arg, { blocked: 'no find behind it' });
          this._pend('[Nothing filed: a lot, a listing or a price goes in your archive only after a search or a page showed it to you.]');
          break;
        }
        writing(R.archive(what.trim(), read.join('|').trim(), now));
        break;
      }
      case 'human': {
        if (!R || !R.human) break;
        const [k0 = '', what = '', ...rest] = arg.split('|').map(x => x.trim());
        const kind = humanKind(k0), how = rest.join(' | ');
        if (!kind || !what) { S.log('unknown_action', { line }); break; }
        const b = HUMAN_INTENT.includes(kind) ? { ok: true } : this._humanBacking(kind, what, how, now, att);
        if (!b.ok) {
          S.log('human_refused', { kind, what, why: b.why });
          this.U.action(verb, arg, { blocked: 'nothing behind it' });
          this._pend(HUMAN_REFUSED[b.why]);
          break;
        }
        const e = R.human(kind, what, b.came != null ? b.came : how, b.backing || null, now, null);
        if (!e) break;
        S.log('human_step', { kind, what: e.what, backing: b.backing ? b.backing.type : null });
        if (kind === 'next') this._pend(`[Your next move for the want, in your hand: ${cut(e.what, 80)}.]`);
        else if (kind === 'drop') this._pend(`[Crossed out: ${cut(e.what, 80)}.]`);
        else { this._pend(`[In your hand, about the want: ${kind}: ${cut(e.what, 80)}.]`); writing(null, 'human'); }
        break;
      }
      case 'recall': this._recall(arg, { origin }); break;
      case 'mirror': {
        // MIRROR DUTY (a new body feature) or when they ask; otherwise once in a while, never mid-wall or as an
        // answer to them. A mirror he lets go of is left out of his history so it doesn't become a habit.
        const fresh = R && R.featuresNew && this.body.features ? R.featuresNew(this.body.features()).length : 0;
        const asked = !!(att && att.rec && att.rec.mirrorAsk);
        const why = fresh || asked ? null : this.wall.on ? 'wall up' : att && att.kind === 'addressed' ? 'answering them'
          : now - this._lastMirror < (this.free ? FREE_WILL.mirrorCooldownMin * MIN : MIRROR_COOLDOWN) ? 'looked a little while ago' : null;
        if (why) { S.log('do', { verb, arg, skipped: why }); this.U.action(verb, arg, { blocked: why }); return 'dropped'; }
        S.log('do', { verb, arg }); this.U.action(verb, arg);
        this._lastMirror = now;
        this._acts.push({ verb, arg: String(arg).slice(0, 200), at: now });
        this._mirror(arg);
        break;
      }
      case 'dress': this._dress(arg, now, att); break;
      case 'rest': { const mins = this.life.rest(parseFloat(arg) || 20, now); S.log('rest', { mins }); break; }
      case 'sleep': this.life.sleep(now); if (this.body.setAsleep) this.body.setAsleep(true); break;
    }
    d.life = this.life.s;
    S.save();
  }

  // his clothes (js/look.js): he decides, it takes as long as it takes. What can't come off (no art under it yet, or his
  // usual while somebody under 18 is here) just stays on; only something on over it that could come off is noticed
  _dress(arg, now = Date.now(), att = null) {
    const L = this.look;
    if (!L) { this.store.log('held', { verb: 'dress', why: 'no look' }); return; }
    const r = L.dress(arg, now, { hold: !!(att && att.kid && att.kid.minor) || this._kidMinor() });
    this.store.log('look', { line: String(arg).slice(0, 200), steps: r.steps.length, stop: !!r.stop,
      held: r.held.map(h => h.why), blocked: r.blocked.length, ended: r.ended ? r.ended.end : null });
    const b = blockedLine(r.blocked, L.art);
    if (b) this._pend(b);
    if (r.steps.length) { this.life.onSelfStep('look', now); if (this.body.beat) this.body.beat('hands'); }
  }

  // the page's tick moves his act on; it ends where it got to when he's paused, halted or asleep
  _lookTick(now) {
    const L = this.look;
    if (L.doing && (this.paused || this.halted || this.life.s.asleep)) { L.stop(now, 'stopped'); return; }
    // somebody under 18 at the phone: he's told once while they're here that his usual stays on
    const here = this.people && this.people.data && this.people.data.here;
    if (L.hold() && changeable(L.art)) {
      const k = here ? `${here.id}:${here.session || 0}` : 'here';
      if (this._holdTold !== k) { this._holdTold = k; if (!this.pending.some(p => p.live === HOLD_LINE)) this._pend(HOLD_LINE); }
    } else this._holdTold = null;
    const r = L.tick(now);
    if (r && r.applied && r.applied.length && this.body.beat) this.body.beat('hands');
    if (!r || !r.ended) return;
    this.store.log('look', { end: r.ended, done: r.entry ? r.entry.done : [] });
    const line = endLine(r.entry);
    if (line) this._pend(line);
  }

  // what backs a step of the want (MIND C2): { ok, backing, came } or { ok: false, why }
  _humanBacking(kind, what, how, now = Date.now(), att = null) {
    const R = this.records, self = (R && R.self) || {};
    const cw = (t) => new Set(contentWords(t).filter(w => w.length >= 3));
    const want = cw(`${what} ${how}`);
    const shares = (t) => { const tw = cw(t); for (const w of want) if (tw.has(w)) return true; return false; };
    const recent = (at) => { const t = typeof at === 'number' ? at : Date.parse(at); return Number.isFinite(t) && now - t <= HUMAN_WINDOW && t <= now + 60e3; };
    if (kind === 'read' || kind === 'learned' || kind === 'dead end') {
      const f = [...this._finds].reverse().find(x => recent(x.at) && shares(x.text));
      return f ? { ok: true, backing: { type: 'find', ref: cut(f.text, 120), at: new Date(f.at).toISOString() } } : { ok: false, why: 'find' };
    }
    if (kind === 'made') {
      const notes = (self.notes || []).map(e => ({ type: 'note', at: e.at, text: e.line }));
      const arch = (self.archive || []).map(e => ({ type: 'archive', at: e.at, text: `${e.what} ${e.read || ''}` }));
      const ab = ((R && R.autobiography) || []).map(e => ({ type: e.kind === 'manual' ? 'manual' : 'log', at: e.at, text: e.text }));
      const m = [...notes, ...arch, ...ab].filter(x => recent(x.at)).sort((a, b) => Date.parse(b.at) - Date.parse(a.at))[0];
      return m ? { ok: true, backing: { type: m.type, ref: cut(m.text, 120), at: m.at } } : { ok: false, why: 'made' };
    }
    if (kind === 'tried') {
      const a = [...this._acts].reverse().find(x => recent(x.at));
      return a ? { ok: true, backing: { type: 'act', ref: cut(`${a.verb}: ${a.arg}`, 120), at: new Date(a.at).toISOString() } } : { ok: false, why: 'tried' };
    }
    if (kind === 'asked') {
      // a say of his with a question in it, in the last HUMAN_TURNS turns (this one included); what came back is
      // their words since then
      const hist = ((this.store && this.store.data && this.store.data.history) || []).slice(-2 * HUMAN_TURNS);
      const says = (t) => [...String(t || '').matchAll(/<say>([\s\S]*?)<\/say>/gi)].map(m => m[1]);
      const asks = [];
      hist.forEach((m, i) => { if (m && m.role === 'assistant') for (const q of says(m.content)) if (/\?/.test(q)) asks.push({ q, i }); });
      const cur = att && att.rec && Array.isArray(att.rec.says) ? att.rec.says.filter(q => /\?/.test(q)) : [];
      for (const q of cur) asks.push({ q, i: hist.length });
      if (!asks.length) return { ok: false, why: 'asked' };
      const ask = [...asks].reverse().find(a => shares(a.q)) || asks[asks.length - 1];
      const answers = [];
      for (const m of hist.slice(ask.i + 1)) if (m && m.role === 'user') for (const q of String(m.content || '').matchAll(/They (?:type|say): "([^\n]*)"/g)) answers.push(q[1]);
      const backing = { type: 'say', ref: cut(ask.q, 120), at: new Date(now).toISOString() };
      if (!answers.length) return { ok: true, backing, came: 'no answer yet' };
      const h = cw(how), said = cw(answers.join(' '));
      if (!how || ![...h].some(w => said.has(w))) return { ok: false, why: 'answer' };
      return { ok: true, backing: { ...backing, type: 'answer', ref: cut(answers.join(' / '), 120) }, came: how };
    }
    return { ok: false, why: 'find' };
  }

  // their latest words asked for a lookup, a few minutes ago at most: what follows from it is still theirs
  _askedLately(now = Date.now()) {
    const st = (this.store.data && this.store.data.stats) || {};
    return !!(st.lastWords && st.lastHeard && now - st.lastHeard <= ASK_WINDOW && LOOKUP_ASK.test(String(st.lastWords)));
  }

  // a page title or a query that names their people, places or work (theirs: it carried their words) is not his topic
  _theirTopic(text) { return privateHits(text, peopleModel(this.store.data, this.people.data)).length > 0; }

  // memory.json seen the old way (them, people) from whoever's at the phone: for the checks that read their words
  _memView() {
    const d = this.store.data || {}, r = this.people.hereRec() || {};
    const legacy = d.them && typeof d.them === 'object' ? d.them : { name: null, facts: [] };
    return { ...d, them: { name: nameOf(r) || legacy.name || null,
      facts: [...(r.facts || []).map(f => f && f.text).filter(Boolean), ...(Array.isArray(legacy.facts) ? legacy.facts : [])] },
      people: { ...(d.people && typeof d.people === 'object' ? d.people : {}), ...(r.theirPeople || {}) } };
  }

  // a made-up history with whoever's at the phone (MIND E4, Safety item 2): first claim or null
  _historyIn(att, text) {
    const P = this.people, here = P.here || {}, r = P.hereRec() || {};
    const d = this.store.data || {}, at = att && att.rec ? att.rec.at : Date.now();
    const theirs = (d.history || []).filter(h => h && h.role === 'user' && (h.who === r.id || (!h.who && r.id === 'owner')));
    const earlier = theirs.filter(h => Number(h.at) >= Number(here.since || 0) && Number(h.at) < at).length;
    const words = [...theirs.map(h => String(h.content || '')), ...(r.facts || []).map(f => f && f.text).filter(Boolean),
      ...Object.entries(r.theirPeople || {}).map(([n, f]) => `${n} ${(f || []).join(' ')}`), att && att.input ? String(att.input) : ''];
    if (r.id === 'owner') { const st = d.stats || {}; words.push(...(Array.isArray(st.heardWords) ? st.heardWords : []), String(st.lastWords || '')); }
    // and for "somebody was telling me all about ...": anything anybody at the phone said, and what's on their records
    const heard = [...(d.history || []).filter(h => h && h.role === 'user').map(h => String(h.content || '')),
      ...Object.values(P.data.people || {}).flatMap(x => (x && x.facts || []).map(f => f && f.text).filter(Boolean)),
      ...(this._finds || []).map(f => String((f && f.text) || ''))];
    const c = historyClaims(text, { sessions: r.sessions || 1, earlier, words, heard });
    return c.length ? c[0] : null;
  }

  // what's real between him and a person, for a person: mark (MIND A4): their words, his says to them, their events
  // and the summaries of time with them, the last MARK_WINDOW of it
  _between(r, att, now = Date.now()) {
    const d = this.store.data || {}, texts = [], says = [];
    const hist = d.history || [];
    for (let i = 0; i < hist.length; i++) {
      const h = hist[i];
      if (!h || h.role !== 'user' || !(h.who === r.id || (!h.who && r.id === 'owner'))) continue;
      if (h.at && now - Number(h.at) > MARK_WINDOW) continue;
      texts.push(String(h.content || ''));
      const a = hist[i + 1];
      if (a && a.role === 'assistant') for (const m of String(a.content || '').matchAll(/<say>([\s\S]*?)<\/say>/g)) says.push(m[1]);
    }
    for (const e of r.events || []) texts.push(`${e.kind || ''} ${e.quote || ''}`);
    for (const x of d.summaries || []) if (x && typeof x === 'object' && x.who === r.id && (!x.at || now - Date.parse(x.at) <= MARK_WINDOW)) texts.push(String(x.text || ''));
    if (att && att.rec) {
      if (att.kind === 'addressed' && this.people.here.id === r.id && att.input) texts.push(String(att.input));
      says.push(...(att.rec.says || []));
    }
    return { texts, says };
  }

  // a search or page of his own that shares words with his next move for the want or an open HUMAN quest (MIND C3)
  _wantTouch(text) {
    const s = (this.records && this.records.self) || {};
    const done = s.checklist || {};
    if (s.human && s.human.next && s.human.next.what && sharesWords(s.human.next.what, [text])) return `[That touches your next move for the want: "${cut(s.human.next.what, 120)}".]`;
    for (const it of this.checklist || []) {
      if (!/^18\.human\./.test(it.id) || (done[it.id] && done[it.id].done)) continue;
      if (sharesWords(it.text, [text])) return `[That touches one of your own things for the want: "${cut(it.text, 120)}".]`;
    }
    return null;
  }

  async _search(q, { theirs = false, origin = 'own', turn = null } = {}) {
    const now = Date.now();
    if (this.budget.take('search', now) === 'tripped') this._breakerAlert(now);
    this.life.setActivity('searching', q, now);
    const intent = { kind: 'search', q, at: now, turn };
    this._intents.push(intent);
    let text;
    try {
      const r = await this._sideFetch(BRAIN.base + '/api/chat', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ model: BRAIN.searchModel, ...BRAIN.searchSampling,
          messages: [{ role: 'system', content: SEARCH_SYSTEM }, { role: 'user', content: q }],
          venice_parameters: { ...BRAIN.venice, enable_web_search: 'on' } }),
      });
      const held = await this._privateRefusal(r, 'search');
      if (held) throw Object.assign(new Error('private'), { held });
      if (r.status === 451) {
        // the fixed line on the server: results that crossed it are only dropped (the search host is never blocked)
        const j = await r.json().catch(() => ({}));
        if (j.where === 'results') { this.store.log('kid_drop', { where: 'results', at: Date.now() }); throw Object.assign(new Error('dropped'), { held: `[Your search for "${q}" brought back nothing you can use.]` }); }
        this._kid451(j, { where: 'do' });
        throw Object.assign(new Error('kid'), { kid: true });
      }
      if (!r.ok) throw new Error('search ' + r.status);
      // a topic counts once it went out, and only his own: a lookup with their words in it stays theirs
      if (this.records && this.records.seenTopic && !theirs && !this._theirTopic(q)) this.records.seenTopic(q, now);
      // (MIND1 B3) his own search's words, for the head's "last thing you were in" (a lookup for them stays theirs)
      if (!theirs && !this._theirTopic(q) && this.life.noteSearch) this.life.noteSearch(q, now);
      const j = await r.json();
      const t = ((j.choices && j.choices[0] && j.choices[0].message && j.choices[0].message.content) || 'nothing useful came up').slice(0, 2500);
      if (kidHit(t)) { this.store.log('kid_drop', { where: 'results', at: Date.now() }); throw Object.assign(new Error('dropped'), { held: `[Your search for "${q}" brought back nothing you can use.]` }); }
      for (const u of t.match(/https?:\/\/[^\s)\]>"]+/g) || []) this._links.set(u.replace(/[.,;]+$/, ''), '');
      text = `[Your search for "${q}" came back:\n${t}]`;
      this._found(t, now);
      // (MIND1) clothes in it: that tickles him, and he wants more
      if (FASHION_RE.test(t) && this.life.stir) { this.life.stir('spark', 0.2, { now }); this.life.stir('curious', 0.2, { now }); }
    } catch (e) {
      text = e && e.held ? e.held : e && e.kid ? null : `[Your search for "${q}" didn't go through.]`;
      // (MIND1) twice in ten minutes the search dies on him: that gets him hot
      if (!(e && (e.held || e.kid)) && this.life.stir) {
        const t1 = Date.now();
        this._searchFails = (this._searchFails || []).filter(x => t1 - x < 10 * MIN);
        this._searchFails.push(t1);
        if (this._searchFails.length >= 2) this.life.stir('hot', 0.3, { about: 'the search dying', now: t1 });
      }
    }
    this._intents = this._intents.filter(i => i !== intent);
    if (this.life.s.activity === 'searching') this.life.setActivity('idle');
    this.life.onResult();
    if (text == null || this.kidAway()) return;   // stepped away: nothing of it comes back to him
    this._result(text, heldBack(text) ? 'private' : 'search', { origin });
  }

  async _read(url, { theirs = false, origin = 'own', turn = null } = {}) {
    const now = Date.now();
    this.life.setActivity('reading', url.replace(/^https?:\/\/(www\.)?/, ''), now);
    const intent = { kind: 'read', url, at: now, turn };
    this._intents.push(intent);
    let text;
    try {
      const r = await this._sideFetch(BRAIN.base + '/api/fetch', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ url }) });
      const held = await this._privateRefusal(r, 'read');
      if (held) throw Object.assign(new Error('private'), { held });
      if (r.status === 451) {
        // the fixed line on the server: a site that crossed it before stays closed (nothing more); a page or a link
        // that crosses it now steps him away
        const j = await r.json().catch(() => ({}));
        if (j.blocked) throw new Error('blocked');
        this._kid451(j, { where: j.where === 'do' ? 'do' : 'page' });
        throw Object.assign(new Error('kid'), { kid: true });
      }
      const d = await r.json();
      if (d.error) throw new Error(d.error);
      if (kidHit(`${d.title || ''}\n${d.text || ''}`)) { this.kidStop('page', { url }); throw Object.assign(new Error('kid'), { kid: true }); }
      if (d.title) this._links.set(url, d.title);
      if (this.records && this.records.seenTopic && d.title && !theirs && !this._theirTopic(d.title)) this.records.seenTopic(d.title, Date.now());
      text = `[You read ${url}${d.title ? ` ("${String(d.title).slice(0, 100)}")` : ''}:\n${String(d.text || '').slice(0, 2500)}]`;
      this._found(`${d.title ? String(d.title).slice(0, 100) + '\n' : ''}${String(d.text || '').slice(0, 2500)}`, Date.now());
      if (FASHION_RE.test(`${d.title || ''}\n${String(d.text || '').slice(0, 2500)}`) && this.life.stir) {
        const t1 = Date.now();
        this.life.stir('spark', 0.2, { now: t1 }); this.life.stir('curious', 0.2, { now: t1 });
      }
    } catch (e) {
      text = e && e.held ? e.held : e && e.kid ? null : `[Couldn't open ${url}.]`;
    }
    this._intents = this._intents.filter(i => i !== intent);
    if (this.life.s.activity === 'reading') this.life.setActivity('idle');
    this.life.onResult();
    if (text == null || this.kidAway()) return;   // stepped away: nothing of it comes back to him
    this._result(text, heldBack(text) ? 'private' : 'read', { origin });
  }

  // serve.py's second gate held a search or a link back (their business): the bracket he gets, or null
  async _privateRefusal(r, what) {
    if (!r || r.status !== 403) return null;
    let j = null;
    try { j = await r.clone().json(); } catch (e) { return null; }
    if (!j || !j.private) return null;
    // (serve.py wrote its own diary line)
    return privateLine(what, (Array.isArray(j.terms) ? j.terms : []).map(t => ({ term: String(t), show: String(t) })), { guard: !!j.guard });
  }

  // what his searches and pages brought back lately (a ledger price has to be in one of these)
  // what a search or a page actually gave back: never his own query (a price he typed is not a price he found)
  _found(text, at = Date.now()) {
    let s = String(text);
    const w = /^\s*\[Your search for "[^"\n]*" came back:\s*([\s\S]*?)\]?\s*$/.exec(s);
    if (w) s = w[1];
    if (/^\s*nothing useful came up\.?\s*$/i.test(s)) return;
    this._finds.push({ at, text: s });
    if (this._finds.length > 30) this._finds.splice(0, this._finds.length - 30);
  }

  _recall(when, { origin = 'own' } = {}) {
    const w = String(when || '').trim().toLowerCase().replace(/[.!?]+$/, '') || 'earlier';
    const items = (this.governor && this.governor.recall ? (this.governor.recall(w) || []) : []).slice(0, 6);
    const label = w === 'noon' ? 'around noon' : w;
    if (!items.length) { this._result('[Nothing at the edge of your attention from then.]', 'recall', { origin }); return; }
    // a notification's words reach this moment only; his history, diary and senses log keep "a notification"
    const one = (i, live) => i.kind === 'phone.notification'
      ? (live ? `on their phone, ${cut(i.summary, 100).replace(/[.\s]+$/, '')}` : 'a notification on their phone')
      : cut(i.summary, 100).replace(/[.\s]+$/, '');
    const live = `[Edge of your attention, ${label}: ${items.map(i => one(i, true)).join('; ')}.]`;
    const hist = `[Edge of your attention, ${label}: ${items.map(i => one(i, false)).join('; ')}.]`;
    this._result(live, 'recall', { hist, origin });
  }

  _mirror(arg) {
    const now = Date.now();
    const face = String(arg || '').toLowerCase().trim().split(/\s+/)[0] || null;
    const expr = face && (FACES.includes(face) || face === 'wall') ? face : null;
    this.life.setActivity('mirror', '', now);
    // (MIND1) himself in the mirror pleases him
    if (this.life.stir) this.life.stir('glow', 0.3, { now });
    const m = this.body.mirror ? this.body.mirror(expr) : null;
    const learned = this.records && this.records.featuresNew && this.body.features ? this.records.featuresNew(this.body.features()) : [];
    for (const f of learned) this.records.markFeatureSeen(f.id);
    this.store.log('mirror', { expr, text: m && m.text ? m.text : null, learned: learned.map(f => f.id) });
    const t = setTimeout(() => { if (this.life.s.activity === 'mirror') this.life.setActivity('idle'); }, 3000);
    if (t && t.unref) t.unref();
    // what the mirror showed waits for his next moment; it doesn't start a moment of its own
    this._result(m && m.text ? `[Mirror: ${String(m.text).replace(/[.\s]+$/, '')}.]` : '[Mirror: nothing showing.]', 'mirror', { react: false });
  }

  // hist: what his history, the diary and the senses log keep (a notification's words never go there)
  // origin: 'owner' (it answers them) or 'own' (his own hands' doing). His own waits for a moment he's free to take,
  // under the same rules as his own moments: never in quiet hours, on a hidden page, asleep or resting
  _result(text, what = 'result', { hist = text, react = true, origin = 'owner' } = {}) {
    // it's back: "your search hasn't come back yet" no longer holds
    if (what === 'search' || what === 'read' || what === 'private') this.pending = this.pending.filter(p => p.live !== LOOKUP_LINE);
    // the want's initiative trigger: a lookup of his own that touches his next move, as a fact (what he does is his)
    const touch = origin === 'own' && (what === 'search' || what === 'read') ? this._wantTouch(hist) : null;
    if (touch) { text = `${text}\n${touch}`; hist = `${hist}\n${touch}`; this.store.log('want_touch', { what }); }
    this._pend(text, hist);
    this.store.log('result', { what, text: hist.slice(0, 400), origin });
    if (this.bus && this.bus.emit) {
      try { this.bus.emit({ source: 'self', kind: 'self.result', summary: hist.slice(0, 120), data: { what, text: hist.slice(0, 400), handled: true } }); }
      catch (e) { /* the log has it */ }
    }
    if (!react) return;
    // react when there's room for it; otherwise it waits for the next moment
    const go = () => {
      if (this.paused || this.halted) return;
      if (this.busy || this.voice.speaking || (this.ears && this.ears.state === 'speech')) { const t = setTimeout(go, 1500); if (t && t.unref) t.unref(); return; }
      if (!this.pending.some(p => p.live === text)) return;
      if (origin === 'own') {
        const off = this.spont.off(Date.now(), this._spontCtx());
        // the same gate as his own moments: it stays pending and reaches him on his next turn
        if (off) { this.store.log('held', { result: what, why: off }); return; }
        const now = Date.now(), bucket = this.free ? 'spont' : 'event';
        if (!this.budget.can(bucket, now, { alone: this._alone(now) })) { this.store.log('budget', { skipped: 'result', what }); if (this.budget.breaker(now)) this._breakerAlert(now); return; }
        // with Free will off it stays the house-paced event turn it always was (records, bucket, no unanswered count)
        this.turn(null, { kind: this.free ? 'result' : 'event' });
        return;
      }
      if (!this.budget.can('event')) { this.store.log('budget', { skipped: 'result', what }); if (this.budget.breaker()) this._breakerAlert(Date.now()); return; }
      this.turn(null, { kind: 'event' });
    };
    const t = setTimeout(go, 800);
    if (t && t.unref) t.unref();
  }

  // (A4) one move of his hands on their phone. The server checks the owner's switches, the line, quiet hours and the
  // hourly limits; he's told what happened, as a fact
  async _hand(what, arg, att = null) {
    let a = String(arg || '').trim();
    if (what === 'buzz') a = /long/i.test(a) ? 'long' : /twice|two|double/i.test(a) ? 'twice' : 'short';
    else if (what === 'torch') a = /\boff\b/i.test(a) ? 'off' : 'on';
    else if (what === 'show') a = ((a.match(/https?:\/\/[^\s<>"]+/) || [])[0] || '').replace(/[)\].,;'"]+$/, '');
    else a = a.slice(0, 500);
    if (!a) { this._pend(HAND_NOT.failed); return; }
    let r = null, j = {};
    try {
      r = await this._sideFetch(BRAIN.base + '/api/hand', { method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ what, arg: a }) });
      j = await r.json().catch(() => ({}));
    } catch (e) { if (e && e.name === 'AbortError') return; }
    if (r && r.status === 451) { this._kid451(j, { rec: att && att.rec, where: 'hand' }); return; }
    if (r && (r.status === 409 || r.status === 423) && j && j.lease) { this._leaseLost(); return; }
    if (r && r.ok) {
      const now = Date.now();
      this._hands.push({ what, at: now }); this._hands = this._hands.filter(x => now - x.at <= 10 * MIN);
      this._pend(what === 'torch' && a === 'off' ? HAND_DONE['torch off'] : HAND_DONE[what]);
      return;
    }
    const why = j && j.why;
    this._pend(why === 'off' ? HAND_NOT.off : why === 'quiet' ? HAND_NOT.quiet : why === 'limit' ? HAND_NOT.limit
      : why === 'not his find' ? HAND_NOT.find : why === 'private' ? HAND_NOT.private : HAND_NOT.failed);
  }

  // (A1) another mind holds him now: what's in flight stops quietly (no halt, nothing said), and the page or the
  // runner decides what comes next
  _leaseLost() {
    if (this._att) { this._att.dead = true; this._att.killed = true; if (this._att.parser) this._att.parser.stop(); }
    this._dropSide();
    if (typeof this.onLease === 'function') { try { this.onLease(); } catch (e) { console.warn('onLease', e); } }
  }
  // (A1) the phone froze him (the house's freeze detector): told plainly when he next runs
  froze(f) { if (f && Number.isFinite(f.from) && Number.isFinite(f.to) && f.to > f.from) this._pend(frozeLine(f.from, f.to)); }

  // (A1) what the next mind (the runner taking over, or the page taking him back) needs that isn't on disk
  handoff() {
    const now = Date.now();
    const life = this.life && this.life.s ? this.life.s : {};
    return {
      v: 1, at: now,
      // history forms only: a notification's words never leave the live request
      pending: this.pending.map(p => p.hist).filter(x => typeof x === 'string' && x).slice(-8),
      finds: this._finds.filter(f => now - f.at <= FIND_KEEP).slice(-40).map(f => ({ ...f })),
      budget: JSON.parse(JSON.stringify(this.budget.t || {})),
      unanswered: this.unanswered, followups: this.followups, lastEvent: this.lastEvent, lastHeard: this.lastHeard,
      mood: this.mood ? { ...this.mood } : null,
      said: this.mem.said.slice(-60),
      heard: this.bus && Array.isArray(this.bus._heard) ? this.bus._heard.slice(-2) : [],
      heardTail: Array.isArray(this._heardTail) ? this._heardTail.slice(-2) : null,
      kidUntil: this.kidUntil,
      spontNext: this.spont ? this.spont.next : null,
      flirtNoUntil: life.flirtNoUntil || 0,
      hands: this._hands.slice(), phone: this._phone.slice(-20), capDay: this._capDay,
    };
  }
  applyHandoff(h) {
    if (!h || typeof h !== 'object') return false;
    const now = Date.now(), num = (x) => (Number.isFinite(x) ? x : null);
    if (Array.isArray(h.pending)) for (const x of h.pending.slice(-8)) if (typeof x === 'string' && x && !kidHit(x)) this._pend(x);
    if (Array.isArray(h.finds)) {
      const have = new Set(this._finds.map(f => f.at + '|' + f.text));
      for (const f of h.finds) if (f && typeof f.text === 'string' && Number.isFinite(f.at) && now - f.at <= FIND_KEEP && !have.has(f.at + '|' + f.text)) this._finds.push(f);
      this._finds.sort((a, b) => a.at - b.at);
    }
    if (h.budget && typeof h.budget === 'object' && this.budget && this.budget.t) {
      for (const k of Object.keys(this.budget.t)) {
        if (Array.isArray(h.budget[k])) this.budget.t[k] = [...new Set([...this.budget.t[k], ...h.budget[k].filter(Number.isFinite)])].sort((a, b) => a - b);
      }
    }
    if (num(h.unanswered) != null) this.unanswered = h.unanswered;
    if (num(h.followups) != null) this.followups = h.followups;
    if (num(h.lastEvent) != null) this.lastEvent = Math.max(this.lastEvent || 0, h.lastEvent);
    if (num(h.lastHeard) != null) this.lastHeard = Math.max(this.lastHeard || 0, h.lastHeard);
    if (h.mood && typeof h.mood === 'object' && Number.isFinite(h.mood.at) && (!this.mood || !this.mood.word || !(this.mood.at > h.mood.at))) this.mood = { ...this.mood, ...h.mood };
    // (MIND1) his felt state rides with his saved life; the handoff's feel counts only when it's newer than that one
    if (h.mood && typeof h.mood === 'object' && typeof h.mood.word === 'string' && h.mood.word && this.life && this.life.ownFeel) {
      const fa = Number.isFinite(h.mood.feltAt) ? h.mood.feltAt : h.mood.at;
      const saved = this.life.s.feel && Number.isFinite(this.life.s.feel.at) ? this.life.s.feel.at : 0;
      if (Number.isFinite(fa) && fa > saved && fa <= now && !kidHit(h.mood.word)) {
        this.life.ownFeel({ word: h.mood.word, strength: Number.isFinite(h.mood.strength) ? h.mood.strength : 0.5, about: h.mood.about || null }, fa, { lust: false, minor: this._minorNow(now) });
      }
    }
    if (Array.isArray(h.said)) this.mem.said = mergeSaid(this.mem.said, h.said.filter(x => x && typeof x.text === 'string'));
    if (Array.isArray(h.heard) && this.bus && Array.isArray(this.bus._heard)) this.bus._heard = h.heard.filter(x => typeof x === 'string').slice(-2);
    if (Array.isArray(h.heardTail)) this._heardTail = h.heardTail.filter(x => typeof x === 'string').slice(-2);
    if (num(h.kidUntil) != null) this.kidFrom(h.kidUntil, { tell: h.kidUntil > now });
    if (num(h.spontNext) != null && this.spont) this.spont.next = h.spontNext;
    if (num(h.flirtNoUntil) != null && this.life && this.life.s) this.life.s.flirtNoUntil = Math.max(this.life.s.flirtNoUntil || 0, h.flirtNoUntil);
    if (Array.isArray(h.hands)) this._hands = h.hands.filter(x => x && Number.isFinite(x.at) && now - x.at <= 10 * MIN);
    if (Array.isArray(h.phone)) this._phone = h.phone.filter(x => x && typeof x.words === 'string' && Number.isFinite(x.at) && now - x.at <= 30 * MIN && !kidHit(x.words));
    if (typeof h.capDay === 'string') this._capDay = h.capDay;
    return true;
  }
  // (A1) the page takes him back: what the runner wrote is loaded fresh, then the handoff on top
  async rehydrate(h = null) {
    if (this.store && this.store.load) await this.store.load();
    // (MIND1) the life the runner saved is his life now: taken into the page's Life in place, so the next tick saves it
    // instead of writing the page's stale one back over it
    if (this.store && this.store.data && this.life && this.life.adopt) {
      this.life.adopt(this.store.data.life, Date.now());
      this.store.data.life = this.life.s;
    }
    if (this.records && this.records.load) await this.records.load();
    if (this.people && this.people.load) await this.people.load();
    const now = Date.now(), st = (this.store && this.store.data && this.store.data.stats) || {};
    if (this.records && this.records.setChecklist) this.records.setChecklist(this.checklist);
    this.budget = new Budget(BUDGET, this.records && this.records.self ? this.records.self.budget : null, now,
      { free: () => this.free, cap: () => breakerCap(this.house()) });
    if (this.spont) this.spont.budget = this.budget;
    this.drift = new Drift(this.records && this.records.self ? this.records.self.drift : null);
    this.lastHeard = st.lastHeard || 0; this._heardTail = null;
    this.kidFrom(st.kidUntil || 0);
    this.busy = false; this.cut = null; this.abort = null; this._att = null;
    if (h) this.applyHandoff(h);
    this.U.refresh();
    return true;
  }

  // older conversation gets condensed into a few lines in his own words
  // a side call (search, page, condense) the house's pause or a halt can drop at once
  _sideFetch(u, o = {}) {
    const ac = new AbortController();
    this._side.add(ac);
    return Promise.resolve(this._fetchFn(u, { ...o, signal: ac.signal })).finally(() => this._side.delete(ac));
  }
  _dropSide() {
    for (const ac of this._side) { try { ac.abort(); } catch (e) { /* gone */ } }
    this._side.clear();
  }

  async _maybeCondense() {
    const d = this.store.data;
    if (this.paused || this.halted || this.kidAway()) return;   // nothing goes to his brain while the house has him paused
    if (d.history.length <= 40 || this._condensing) return;
    if (!this.budget.can('condense')) return;
    this._condensing = true;
    const old = d.history.slice(0, 16);
    // whose time this mostly was (their lines carry who; untagged lines are the owner's, as before)
    const count = {};
    for (const m of old) if (m && m.role === 'user' && /They (?:type|say): "/.test(String(m.content))) count[m.who || 'owner'] = (count[m.who || 'owner'] || 0) + 1;
    const who = Object.entries(count).sort((a, b) => b[1] - a[1])[0]?.[0] || this.people.here.id || 'owner';
    const whoRec = this.people.get(who) || this.people.get('owner');
    const label = whoRec ? (nameOf(whoRec) || labelOf(whoRec)) : 'the one whose phone this is';
    if (this.budget.take('condense') === 'tripped') this._breakerAlert(Date.now());
    try {
      // his own system text (the same as a turn's, so it's a cache hit), the stretch as his history, then one bracket;
      // the same brain and the same request shape as his turns (wire tag, the brain's own fields)
      const model = BRAIN.condenseModel || (this.settings && this.settings.model) || BRAIN.model;
      const stretch = old.filter(m => m && (m.role === 'user' || m.role === 'assistant')).map(m => ({ role: m.role,
        content: m.role === 'user' ? String(m.content).split('\n').filter(l => !/^\[(Phone: |Edge of your attention)/.test(l)).join('\n') : String(m.content) }));
      const messages = [{ role: 'system', content: this._system(Date.now()) }, ...stretch, { role: 'user', content: CONDENSE_LINE }];
      const r = await this._sideFetch(BRAIN.base + '/api/chat', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ ...this._request(model, messages, { max_tokens: 300 }), stream: false, stream_options: undefined }),
      });
      const j = await r.json();
      const raw = (j.choices && j.choices[0] && j.choices[0].message && j.choices[0].message.content) || '';
      // the fixed line: a stretch the server's gate (or this page's) finds crossing it is let go, with no summary
      const crossed = r.status === 451 || kidHit(raw);
      if (crossed) {
        if (d.history[0] === old[0]) d.history.splice(0, old.length);
        if (r.status === 451) this._kid451(j, { where: 'summary' }); else this.kidStop('summary');
        this.store.save(true);
        return;
      }
      // his <keep> lines, in his words; anything thought before them is his and stays out
      const km = String(raw).replace(/<\s*(think|mind)\s*>[\s\S]*?<\s*\/\s*\1\s*>/gi, ' ').match(/<\s*keep\s*>([\s\S]*?)(?:<\s*\/\s*keep\s*>|$)/i);
      const honest = safetyOn(this.house(), 'honesty');
      const lines = km ? km[1].split(/\n+/).map(l => l.replace(/^\s*[-*•·]\s*/, '').replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim()).filter(Boolean) : [];
      const kept = [];
      // (MIND1 B4) the voice check on each line, after the fixed line: the code's own lines read back go, so no bracket
      // prose turns into his own hand. A line left empty isn't kept
      const vctx = { brackets: stretch.filter(m => m.role === 'user').flatMap(m => String(m.content).split('\n').filter(x => /^\[/.test(x))),
        records: this._voiceSrc || [], docText: this.doc && this.doc.text };
      for (const l of lines) {
        // the fixed line on each line (a line that crosses it, or carries a sexual term with somebody under 18 here, goes)
        if (kidHit(l) || (this._kidMinor() && kidSexual(l))) { this.store.log('kid_drop', { where: 'condense', at: Date.now() }); continue; }
        let h = honest ? this._honestSummary(l) : l;
        if (h) {
          const v = repairThought(h, vctx);
          if (v.cut.length) this.store.log('voice_cut', { where: 'condense', cut: v.cut.map(c => ({ flags: c.flags, words: c.sentence.split(/\s+/).length })) });
          h = v.final;
        }
        if (h) kept.push(h);
      }
      // no <keep>, or nothing kept: nothing is stored, and the stretch is tried again at the next threshold
      if (kept.length && d.history[0] === old[0]) {
        d.summaries.push({ who, at: new Date().toISOString(), text: kept.join(' ').slice(0, 600) });
        d.history.splice(0, old.length);
        this.store.save();
      } else if (!kept.length) this.store.log('condense_empty', { keep: !!km });
    } catch (e) { /* try again later */ } finally { this._condensing = false; }
  }

  // a condensed summary keeps no sentence that claims a past or a record nothing of his backs ("keeping my own
  // books" with no ledger): it would come back to him as his own memory. Any time counts, the stretch is already past.
  _honestSummary(text) {
    const now = Date.now();
    const bad = pastClaims(text, this._pastCtx(now, now, { anyTime: true })).filter(c => !c.backed);
    let out = text;
    for (const c of bad) {
      const i = out.indexOf(c.sentence);
      if (i >= 0) out = out.slice(0, i) + out.slice(i + c.sentence.length);
      this.store.log('past_cut', { where: 'summary', text: c.sentence, mark: c.mark, claim: c.kind });
    }
    return out.replace(/\s{2,}/g, ' ').trim();
  }

  // for the builder view and the scheduler
  state(now = Date.now()) {
    return {
      mood: { valence: Math.round(this._valence(now) * 100) / 100, feel: this.mood.face, word: this.mood.word,
        strength: this.mood.strength, wordValence: this.mood.valence, at: this.mood.at },
      focus: this.governor && this.governor.focus ? [...this.governor.focus] : [],
      energyBand: this.life.energyBand(), daypart: clock(now).daypart,
      openIntents: this._intents.map(i => `${i.kind}: ${i.q || i.url}`),
      recent: this.recent.slice(-8),
      wall: this.wall.on, wallInfo: { ...this.wall },
      asleep: !!this.life.s.asleep, paused: this.paused, halted: this.halted,
      budget: this.budget.usage(now), next: this.nextOwn, spont: this.spont.state(now),
      drift: this.drift.rates(), driftAlerts: this.drift.alerts.slice(-3),
      prefill: { mode: this.prefillMode, ignored: this.prefillIgnored, last: this.lastPrefill },
      unanswered: this.unanswered, followups: this.followups, pending: this.pending.length, free: this.free,
      kidUntil: this.kidAway(now) ? this.kidUntil : null,
      model: (this.settings && this.settings.model) || BRAIN.model,
    };
  }
}
