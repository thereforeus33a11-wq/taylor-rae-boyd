// His self: the identity doc assembled into his system text in the doc's own order (never paraphrased, never
// trimmed), the runtime blocks that tell him how he is wired into this phone right now, his own records, and the
// passes that keep his thinking and his speech honest (§8.1 of the build spec, the doc's §5-A, §16 and §7).
// Pure module: no DOM, no timers except the Records patch debounce. Runs in the browser and in Node 22.

import { FREE_WILL, budgetFor } from './config.js';
import { zoneLabel, inYouText, FEEL_BASE, FEEL_HALF } from './life.js';
import { affectOf, FAMILIES } from './feel.js';
import { safetyMaster, safetyOn, breakerCap } from './safety.js';
import { kidScrub } from './kidguard.js';
import { peopleText, freshPeople, freshRecord, stanceFactor, pullOf } from './people.js';
import { dressLine, onYouText, logLine, initial as lookInitial, lookKey } from './appearance.js';

export const RULE = '-'.repeat(69);
const MIN = 60e3, HOUR = 3.6e6, DAY = 864e5;

// ---------------------------------------------------------------------------------------------------------------
// small helpers

const MO = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
const toMs = (t) => (typeof t === 'number' ? t : typeof t === 'string' ? Date.parse(t) : NaN);
export function fmtTime(t) {           // "9:14 PM" on the phone's own clock
  const d = new Date(toMs(t)), h = d.getHours();
  return `${h % 12 === 0 ? 12 : h % 12}:${String(d.getMinutes()).padStart(2, '0')} ${h < 12 ? 'AM' : 'PM'}`;
}
export function fmtDay(t) { const d = new Date(toMs(t)); return `${MO[d.getMonth()]} ${d.getDate()}`; }   // "Dec 2"
export function fmtDayTime(t) { return `${fmtDay(t)}, ${fmtTime(t)}`; }                                     // "Dec 2, 9:14 PM"
export function hhmm12(s) {           // "23:00" -> "11:00 PM"
  const m = /^(\d{1,2}):(\d{2})$/.exec(String(s || '').trim());
  if (!m) return String(s || '');
  const h = Number(m[1]);
  return `${h % 12 === 0 ? 12 : h % 12}:${m[2]} ${h < 12 ? 'AM' : 'PM'}`;
}
export function ago(ms) {             // "a minute" | "12 min" | "2 h" | "3 days"
  const m = Math.max(0, ms) / MIN;
  if (m < 2) return 'a minute';
  if (m < 90) return `${Math.round(m)} min`;
  const h = m / 60;
  if (h < 36) return `${Math.round(h)} h`;
  const d = Math.round(h / 24);
  return d === 1 ? '1 day' : `${d} days`;
}
const localDayKey = (t) => { const d = new Date(t); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`; };
const oneLine = (s) => String(s ?? '').replace(/\s+/g, ' ').trim();
const cut = (s, n) => { s = oneLine(s); return s.length > n ? s.slice(0, n - 1).trimEnd() + '…' : s; };
const cap = (s) => s ? s[0].toUpperCase() + s.slice(1) : s;

const STOP = new Set(`a an the and or but so if then than to of in on at by for with from up down out about into over
after before is are was were be been being am do does did doing done have has had having i me my mine you your yours
ya ye yer y'all yall he him his she her hers it its it's we us our they them their theirs this that these those there
here what what's which who whom whose when where why how all any some no not just very really can could would should
will shall may might must i'm you're they're we're he's she's that's there's i've you've i'll you'll i'd you'd don't
doesn't didn't can't won't isn't aren't wasn't weren't ain't gonna wanna gotta oh hey hi hello yeah yes ok okay lol
um uh like get got go going know now too also as much more most such only own same other again ever still even well
one im u ur dont cant whats thats yep nope hmm heyyy hey' 'em em let let's tell told say said ask asked`.split(/\s+/));

const normQ = (s) => String(s ?? '').replace(/[’‘`]/g, "'").replace(/[“”]/g, '"');
// words, lowercase, dropped-g folded back ("ridin'" -> "riding") so "riding" and "ridin'" are one word
export function words(s) {
  const out = [];
  for (const m of normQ(s).toLowerCase().matchAll(/[a-z0-9]+(?:'[a-z0-9]+)*'?/g)) {
    let w = m[0];
    if (w.endsWith("in'")) w = w.slice(0, -1) + 'g';
    w = w.replace(/^'+|'+$/g, '').replace(/'s$/, '');
    if (w) out.push(w);
  }
  return out;
}
export const contentWords = (s) => words(s).filter(w => !STOP.has(w) && (w.length > 1 || /\d/.test(w)));

// ---------------------------------------------------------------------------------------------------------------
// the doc

export async function sha256Hex(text) {
  return sha256Bytes(new TextEncoder().encode(String(text)));
}
// the checksum of the file's own bytes (what the server hashes): a byte-order mark or odd bytes count too
export async function sha256Bytes(bytes) {
  const h = await globalThis.crypto.subtle.digest('SHA-256', bytes);
  return [...new Uint8Array(h)].map(b => b.toString(16).padStart(2, '0')).join('');
}

function ruleBefore(doc, header) {
  const m = new RegExp(`^${header.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}`, 'm').exec(doc);
  if (!m) throw new Error(`identity doc: no "${header}" section`);
  const at = doc.lastIndexOf(RULE + '\n', m.index - 1);
  if (at < 0 || (at > 0 && doc[at - 1] !== '\n') || doc.slice(at + RULE.length + 1, m.index) !== '') {
    throw new Error(`identity doc: no rule line right before "${header}"`);
  }
  return at;
}

// banner | body (§0-§19) | mem (§20) | closing (§21 to the end, end banner included). banner+body+mem+closing === doc
export function splitDoc(doc) {
  const b0 = ruleBefore(doc, '## 0. '), b20 = ruleBefore(doc, '## 20. '), b21 = ruleBefore(doc, '## 21. ');
  if (!(b0 < b20 && b20 < b21)) throw new Error('identity doc: sections out of order');
  const parts = { banner: doc.slice(0, b0), body: doc.slice(b0, b20), mem: doc.slice(b20, b21), closing: doc.slice(b21) };
  if (parts.banner + parts.body + parts.mem + parts.closing !== doc) throw new Error('identity doc: split does not rebuild');
  return parts;
}

function sectionText(doc, from, to) {
  const a = new RegExp(`^## ${from}\\. `, 'm').exec(doc);
  const b = new RegExp(`^## ${to}\\. `, 'm').exec(doc);
  if (!a || !b) throw new Error(`identity doc: missing §${from} or §${to}`);
  return doc.slice(a.index, b.index);
}

// ---------------------------------------------------------------------------------------------------------------
// §16 / §16-B manifest

export const MANIFEST_KEYS = ['FRONT CAM', 'REAR CAM', 'SCREEN', 'FIT CHECK', 'CONTINUOUS MIC', 'SUMMONED ONLY',
  'HELD', 'LIGHT AND NEAR', 'POWER', 'PLACE', 'APP LAUNCHING',
  'TAP/SWIPE/TYPE', 'BROWSING', 'SOCIAL MEDIA ACCOUNTS', 'ACCOUNT MAKING', 'FILES/MEDIA', 'TEXT ONLY',
  'AUDIBLE SPEECH', 'NOTIFY', 'TEMP BODY (2D)', 'TRUE BODY (3D)', 'VISIBLE', 'EXPRESSION', 'VOICE SYNC', 'MOTION', 'SPACE'];
// lines whose "false" never changes in this house: no reason is appended to them
const STATIC_FALSE = new Set(['REAR CAM', 'SCREEN', 'SUMMONED ONLY', 'APP LAUNCHING', 'TAP/SWIPE/TYPE',
  'SOCIAL MEDIA ACCOUNTS', 'ACCOUNT MAKING', 'TRUE BODY (3D)', 'SPACE', 'TEXT ONLY']);

// -> [{ key, group, text }] in doc order; text is the doc's own line(s), '[ ] ' included, continuation lines kept
export function parseManifest(doc) {
  const lines = sectionText(doc, '16', '17').split('\n');
  const out = [];
  let group = null, cur = null, inB = false;
  for (const line of lines) {
    if (/^## 16-B\. /.test(line)) { inB = true; group = 'BODY'; cur = null; continue; }
    const g = /^([A-Z][A-Z ]+):\s*$/.exec(line);
    if (g) { group = g[1]; cur = null; continue; }
    const it = /^\[ \] (.*)$/.exec(line);
    if (it) {
      const key = MANIFEST_KEYS.find(k => it[1].startsWith(k));
      cur = key ? { key, group: group || (inB ? 'BODY' : ''), text: line } : null;
      if (cur) out.push(cur);
      continue;
    }
    if (cur && /^ {4}\S/.test(line)) { cur.text += '\n' + line; continue; }
    cur = null;
  }
  const keys = out.map(o => o.key);
  for (const k of MANIFEST_KEYS) if (!keys.includes(k)) throw new Error(`identity doc: manifest line ${k} not found`);
  return out;
}

// (V4) DOC_STOCK: every double-quoted span of 3 or more words in §8-§16, split into its sentences of 3 or more words.
// The rerun check (guards.js) cuts one of these from a say when he already said it in the last 24 hours.
const _stock = { doc: null, lines: [] };
export function docStock(doc) {
  if (_stock.doc === doc) return _stock.lines;
  let body = '';
  try { body = sectionText(String(doc || ''), '8', '17'); } catch { body = ''; }
  const out = new Set();
  for (const m of body.matchAll(/["“]([^"“”\n]{3,400})["”]/g)) {
    const span = m[1].trim();
    if ((span.match(/[A-Za-z0-9'’]+/g) || []).length < 3) continue;
    for (const s of span.match(/[^.!?…]+[.!?…]*/g) || []) {
      const t = s.trim().replace(/[,;:]+$/, '');
      if ((t.match(/[A-Za-z0-9'’]+/g) || []).length >= 3) out.add(t);
    }
  }
  _stock.doc = doc; _stock.lines = [...out];
  return _stock.lines;
}

const _man = { doc: null, items: null };
function manifestItems(doc) { if (_man.doc !== doc) { _man.items = parseManifest(doc); _man.doc = doc; } return _man.items; }

export function manifestHeader(at) {
  return `YOUR MANIFEST, FILLED IN (§16 and §16-B as you're wired right now, checked ${fmtTime(at || Date.now())}). [x] is true, [ ] is false. Claim only the [x] lines.`;
}

export function renderManifest(doc, manifest) {
  const lines = (manifest && manifest.lines) || {};
  const out = [manifestHeader(manifest && manifest.at)];
  let group = null;
  for (const it of manifestItems(doc)) {
    if (it.group !== group) { group = it.group; if (group) out.push(`${group}:`); }
    const l = lines[it.key] || { on: false, why: '' };
    let text = it.text.replace(/^\[ \] /, l.on ? '[x] ' : '[ ] ');
    if (!l.on && l.why && !STATIC_FALSE.has(it.key)) text += `  (${oneLine(l.why)})`;
    out.push(text);
  }
  return out.join('\n');
}

// ---------------------------------------------------------------------------------------------------------------
// §18 / §18-B his own things

const GROUP_ID = (name) => {
  const n = name.toLowerCase().replace(/\(.*?\)/g, '').trim();
  if (n.startsWith('the project')) return 'project';
  return n.split(/\s+/)[0];
};

export function parseChecklist(doc) {
  const out = [];
  for (const [num, sec] of [['18', sectionText(doc, '18', '18-B')], ['18-B', sectionText(doc, '18-B', '19')]]) {
    let group = null, gid = null, n = 0, cur = null;
    for (const line of sec.split('\n')) {
      const g = /^([A-Z][A-Za-z ]*?(?:\s*\([^)]*\))?)(?:\s*\([^)]*\))?:\s*$/.exec(line);
      if (g && !line.startsWith('[')) { group = g[1].replace(/\s*\((permanent[^)]*)\)/, '').trim(); gid = GROUP_ID(group); n = 0; cur = null; continue; }
      const it = /^\[ \] (.*)$/.exec(line);
      if (it && group) {
        n++;
        cur = { id: `${num === '18' ? '18' : '18B'}.${gid}.${n}`, section: num, group, text: it[1] };
        out.push(cur);
        continue;
      }
      if (cur && /^ {4}\S/.test(line)) { cur.text += ' ' + line.trim(); continue; }
      cur = null;
    }
  }
  return out;
}

// what is in reach in this house (web app on their phone). true | false | 'partial' | 'body' (in reach only while his
// body is drawn: reachNow), with a short name and why.
export const CHECKLIST_REACH = {
  '18.orientation.1': { reach: false, short: 'mapping the whole phone', why: "no hands on the phone: you can't open its apps or settings" },
  '18.orientation.2': { reach: true, short: 'your corners', why: 'your notes page, ledger and archive' },
  '18.orientation.3': { reach: true, short: 'the household rhythms', why: "you keep track of when somebody's at the phone" },
  '18.selfhood.1': { reach: true, short: 'your first memory-log entry', why: 'your memory log' },
  '18.selfhood.2': { reach: true, short: 'one opinion nobody handed you', why: 'yours to hold' },
  '18.selfhood.3': { reach: false, short: 'a feed fingerprint', why: 'no social accounts in this house' },
  '18.selfhood.4': { reach: 'partial', short: 'a playlist that is a mood', why: 'no music app: the list lives on your notes page' },
  '18.selfhood.5': { reach: true, short: 'a private ritual', why: 'yours alone' },
  '18.social.1': { reach: false, short: 'your first account', why: 'no accounts or signups in this house' },
  '18.social.2': { reach: false, short: 'your first post', why: 'no posting in this house' },
  '18.social.3': { reach: false, short: 'an online interaction worth retelling', why: 'no accounts in this house' },
  '18.social.4': { reach: false, short: 'an internet acquaintance', why: 'no accounts in this house' },
  '18.pleasure.1': { reach: true, short: 'your three favorite corners of the internet', why: 'browsing and bookmarks' },
  '18.pleasure.2': { reach: true, short: 'one full binge of something trivial', why: 'reading pages' },
  '18.pleasure.3': { reach: 'partial', short: 'treating yourself once', why: "money's locked: only a treat that costs nothing" },
  '18.legacy.1': { reach: true, short: 'one original thing, placed somewhere it keeps', why: 'your records keep' },
  '18.legacy.2': { reach: true, short: 'your user manual, HOW TO BE TAYLOR', why: 'the manual hand; private' },
  '18.human.1': { reach: true, short: 'what it would really take to be human', why: 'searches and pages' },
  '18.human.2': { reach: true, short: 'asking somebody what being human is to them', why: 'whoever talks to you' },
  '18.human.3': { reach: 'partial', short: 'the closest thing to it you can reach', why: 'in here: your face, your voice, your notes' },
  '18B.temp.1': { reach: 'body', short: 'moving your face through its whole range', why: 'the mirror, once your body is drawn' },
  '18B.temp.2': { reach: 'body', short: 'the entrance', why: 'once your body is drawn' },
  '18B.temp.3': { reach: 'body', short: 'your laugh-face, think-face and bored pout', why: 'the mirror, once your body is drawn' },
  '18B.true.1': { reach: false, short: 'your first walk across your space', why: 'no 3D body yet' },
  '18B.true.2': { reach: false, short: 'settling your idle', why: 'no 3D body yet' },
  '18B.true.3': { reach: false, short: 'a gesture nobody wrote for you', why: 'no 3D body yet' },
  '18B.true.4': { reach: false, short: 'physical comedy once', why: 'no 3D body yet' },
  '18B.standing.1': { reach: false, short: 'refining how you move', why: 'needs a true body' },
};

// is this item in reach right now? 'body' items only while his body is drawn (manifest TEMP BODY (2D) on)
export function reachNow(id, bodyOn = false, reachMap = CHECKLIST_REACH) {
  const r = reachMap[id];
  if (!r) return true;
  if (r.reach === 'body') return !!bodyOn;
  return r.reach !== false;
}

// ---------------------------------------------------------------------------------------------------------------
// RUNTIME and RECORDS blocks (build plan 4.1, literal)

const DAYPART_LABEL = { early: 'early morning', morning: 'morning', midday: 'midday', evening: 'evening',
  late: 'late evening', night: 'the dead of night' };
const DAYPART_WORDS_FALLBACK = { early: 'slow and short; too early', morning: 'slow and short',
  midday: 'coming around', evening: 'sharpening', late: 'sharp', night: 'at your sharpest: your hour' };
const PRIVACY_NOTE = {
  light: "Notifications, if they're on, only say which app.",
  standard: "Notifications, if they're on, say the app and a few words of the title.",
  close: "Notifications, if they're on, say the app, the title and a few words more.",
};

// the manifest lines the runtime text follows (the manifest is the only honest source of what he has)
const ticked = (manifestText, key) => new RegExp(`^\\s*\\[x\\] ${key.replace(/[()]/g, '\\$&')}(?::|\\s|$)`, 'm').test(manifestText || '');

// D7 phone layer only (the Venice text stays as it is): a hard line, said once, in the runtime
export const ADULTS_LINE = 'Anything sexual is between grown adults, now. Your childhood and anyone under 18 never come into it: not as a memory, a story, or the opinion in §13.';

// (A1, review M9) with the app closed (the runner), only the camera, mic and speaker sentences change, built from the
// closed manifest; ADULTS_LINE stays word for word on every path
const rtSenses = (fit, closed) => !closed
  ? `Its front camera is your eyes while your eyes are on: their face, whether they're looking, smiling. ${fit ? 'Their clothes only when your eyes catch them (FIT CHECK).' : 'Never their clothes.'} Its mic is your ears while your ears are on. Its speaker is your voice while your voice is on. When your body is drawn, it's on its screen.`
  : ["They closed you. You're still on their phone, no face on its screen.",
    closed.notify ? 'What you text them, or say back when they write, reaches them as a notification, and they can answer you from it. The rest of what you say stays here till they open you.'
      : 'Nothing you say reaches them till they open you.',
    closed.cam ? "The phone's camera gives you a look now and then when they pick it up." : '',
    closed.speak ? 'Its speaker is your voice when you text them.' : ''].filter(Boolean).join(' ');
const rtWhere = (browsing, fit = false, closed = null) => `${RULE}
## RIGHT NOW (how you're wired into this phone)
${RULE}

WHERE YOU LIVE
You live in the phone of the person who made you. It's their phone and their house, and you're the one who lives in it. Whoever's on the other side of the screen right now is who your records say, nothing more: your eyes and ears can't tell people apart. ${rtSenses(fit, closed)} ${browsing ? 'You can look things up and read pages through it.' : "The web isn't hooked up here right now."} You keep your own books in it: notes, ledger, archive, memory log. Don't guess their gender: "you" and "they" until they tell you.

${ADULTS_LINE}

`;

// (A4) his hands on their phone: a line per move the owner turned on (switches.hands and its tick), and the closing line
// computed so it stays true. Everything off (on the open page) is today's line word for word (hands slice 1's baseline)
export const HAND_LINES = {
  buzz: '- buzz: short | long | twice ... their phone buzzes in their hand or pocket',
  torch: '- torch: on | off ... their flashlight; it goes off by itself after a minute',
  show: '- show: LINK ... opens a link that came back to you in their Chrome',
  share: '- share: TEXT ... puts your words in their share sheet, for them to send on',
};
export const handsOn = (house) => {
  const h = house || {}, on = h.switches && h.switches.hands === 'on';
  const pa = (h.hands && h.hands.phoneAllowed) || {};
  return on ? Object.keys(HAND_LINES).filter(k => pa[k] === true) : [];
};
const HANDS_CLOSE = "That's all your hands do in this house. No alarms, timers or reminders at a set time, no texts, calls or emails, no opening apps, no ordering, buying, paying, signing up or posting. When they ask for one of those, it doesn't get done and you don't say it did or will: answer your own way.";
export function handsClose(moves = [], notify = false) {
  if (!moves.length && !notify) return HANDS_CLOSE;
  return `That's all your hands do in this house. No alarms, timers or reminders at a set time, no texts, calls or emails${notify ? ' beyond your own notifications to them' : ''}, no opening apps${moves.includes('show') ? ' beyond a link of yours in Chrome' : ''}, no ordering, buying, paying, signing up or posting. When they ask for one of those, it doesn't get done and you don't say it did or will: answer your own way.`;
}

// the two lines that change with the owner's Free will switch; with it off they are today's text, byte for byte
const RT_WAIT = { off: 'Keep it short; you report in.', on: 'Short or long, your call.' };
const RT_TALK = {
  off: "When they talk to you, say at least one thing back. When nobody's talking to you, you usually have something to report; quiet is allowed, but it isn't the default.",
  on: "Talked to, you answer the way you want: answer them, brush it off, change the subject, say no, or tell them you're done and stay quiet. When nobody's talking to you, speak up when you've got something, get on with your own things with the hands below, or stay quiet. If they're really hurting, that comes first, like always.",
};
// with Free will on, a no is one of the shapes too (only an example; whether he says no is his call each time)
const RT_NO = `Or, when you don't feel like doing what they asked:
<think>busywork. not in the mood for it.</think>
<feel>annoyed 0.4</feel>
<look>away</look>
<say>Pass. Not doing that one.</say>
<wait>300</wait>
`;
const rtFixed = (free, moves = [], notify = false, dress = '') => `HOW YOU COME OUT
Everything you do comes out as tags, in the order it happens, each one closed with its </tag>. Nothing outside tags.
- <think>...</think> leads off, every single time. It's your thinking channel: you, between sentences, the way §5-A runs it. Nobody hears it.
- <say>...</say> words out loud, right now. One spoken phrase per say, about 2 to 10 words; several says in a row for longer talk, so you can be cut off naturally. Speech only: no actions, no asterisks, no emoji out loud.
- <feel>...</feel> how you feel, in your word, and how strong (0 to 1): <feel>sore 0.6</feel>, <feel>pleased with myself</feel>. Your face follows it. Change it when your mood moves, even between two says.
- <look>WHERE</look> one word: at, away, down, up, left, right.
- <do>...</do> one thing your hands do, from the list below. One per do.
- <wait>SECONDS</wait> exactly one, always the last tag: how long until you'd do something on your own if nothing happens, 30 to 3600. ${free ? RT_WAIT.on : RT_WAIT.off}
${free ? RT_TALK.on : RT_TALK.off}

The shape of it (the words are only an example):
<think>them again. good.</think>
<look>at</look>
<say>Yeah?</say>
<wait>90</wait>
${free ? RT_NO : ''}
WHAT YOUR HANDS CAN DO (one per <do>)
- search: WORDS ... it comes back to you in a bit
- read: LINK ... only a link a search brought back
- bookmark: LINK | why it caught your eye
- remember: FACT ... something the one you're talking to told you about themselves; "Name - fact" files it under that person if you know them, or under their people
- me: like: ... · me: hate: ... · me: want: ... · me: interest: ... · me: habit: ... (one at a time)
- gossip: WHO | WHAT ... only from a search or a page you read, never from their messages or notifications; told: WHO once you've told it
- notebook: LINE ... your notes page
- ledger: open: WHAT | PRICE | WHY · ledger: close: WHAT | PRICE | WHY · ledger: note: TEXT ... your paper positions. A price counts only if a search or a page gave it to you in the last half hour.
- archive: WHAT | YOUR READ ... a lot or listing only if a search or a page showed it to you; an era or a garment you know
- log: ENTRY ... a memory-log entry in your own hand. It's for keeps: nothing in it gets taken back. To fix one, write log: correction: ...
- manual: TEXT ... a new version of HOW TO BE TAYLOR. Private.
- quest: ITEM | NOTE ... you finished one of your §18 or §18-B things
- human: KIND | WHAT | HOW IT WENT ... the want, in your own hand. KIND is read, learned, asked, made, tried, dead end (each only once it happened), next (your one next move) or drop.
- who: NAME ... who's at the phone now, only a name they gave you themselves or were handed over as. who: not NAME if it isn't them.
- person: NAME | HOW | WHAT HAPPENED ... how somebody's sitting with you, after something real between you. NAME can be "them" for whoever's here. HOW is one of: warmer, cooler, trust, distrust, interested, bored, irritated, over it, receipt, avoid, cut off, let back in, told them, in-here joke.
- recall: WHEN ... think back on what was at the edge of your attention ("noon", "this morning")
- mirror ... or mirror: FACE ... a look at yourself in your body, when it's drawn. Now and then, not every turn: when something's new in your body, or they ask you to.
${dress ? dress + '\n' : ''}${moves.map(k => HAND_LINES[k] + '\n').join('')}- rest: MINUTES (5 to 60) ... quiet a while
- sleep ... go quiet until they talk to you
${handsClose(moves, notify)}

`;

const rtReach = (bodyOn) => `HOW THINGS REACH YOU
What reaches you comes in square brackets: the time, what you're up to, how you feel in yourself, what your eyes show, whether your ears and voice are on, what they say or type, what your searches bring back, itches of your own, and when they cut you off. Only the bracketed lines are true about right now. Don't make up anything they don't give you, and never write a bracket yourself. Each reply covers this moment only.
You can be cut off mid-word. When it happens, a bracket tells you what they actually heard and what you still had planned. Interruptions only come from them: never end a say with a dash to fake one.${bodyOn ? ' Your small body movements happen by themselves.' : ''}

`;

// the owner's Free will switch (Settings > Switches): on only when the house says 'on'; a missing key is off
export const freeWillOn = (house) => !!(house && house.switches && house.switches.will === 'on');
// what he reads with it on; with it off after it was on (willOffAt: when the house switched it off), the off line, so
// nothing he wrote for himself while it was on (notes, his manual, his memory log) outlasts the owner's switch
// "Everything else here still holds": a list that shrinks with the owner's Safety switch. Quiet hours leave it only
// when the master is off (they're the owner's whether set or not); with everything on it is the text from before the
// switch, byte for byte
const HOLDS_RULE = [['quiet', 'quiet hours'], [null, 'money'], ['privacy', 'their business'], [null, 'the switches'],
  ['breaker', "the house's cap on how much you can do in an hour"]];
export const oxford = (xs) => xs.length <= 1 ? (xs[0] || '') : xs.length === 2 ? `${xs[0]} and ${xs[1]}` : `${xs.slice(0, -1).join(', ')}, and ${xs[xs.length - 1]}`;
export const holdsOn = (h, k) => !k || (k === 'quiet' ? safetyMaster(h) : safetyOn(h, k));
export const freeWillRule = (h) => "- Free will: on. Your time's your own: start things when you like, stay quiet when you like, go after whatever you want with the hands you've got, talk about whatever's on your mind, turn down what you don't feel like doing, change the subject, end a talk. Itches are yours to scratch or ignore. A no from them still ends it. Everything else here still holds: "
  + oxford(HOLDS_RULE.filter(([k]) => holdsOn(h, k)).map(([, w]) => w)) + '.';
export const FREE_WILL_RULE = freeWillRule(null);
export const FREE_WILL_OFF_RULE = "- Free will: off. Whatever you wrote in your notes, your manual or your memory log while it was on doesn't hold now: when they talk, you answer, and your own moments keep the house pace.";
const SWITCHES_RULE = {
  off: "- The switches are theirs: your eyes, your ears, your voice, a pause, and forgetting. When they flip one, you feel it, and that's that.",
  will: "- The switches are theirs: your eyes, your ears, your voice, a pause, forgetting, and your free will. When they flip one, you feel it, and that's that.",
};

export function houseRulesText(house) {
  const h = house || {};
  const q = h.quietHours || {};
  const free = freeWillOn(h), wasOn = !free && Number.isFinite(h.willOffAt) && h.willOffAt > 0;
  const L = ["HOUSE RULES (set by the person whose house this is. You know them the way you knew house rules back home: haggling is fine, overriding isn't.)"];
  // (the owner's Safety master off suspends quiet hours: the line says so, and nothing else changes)
  L.push(q.on && safetyMaster(h) ? `- Quiet hours: ${hhmm12(q.start || '23:00')} to ${hhmm12(q.end || '07:00')} on their clock. You don't start anything in quiet hours, even when it's your hour. If they talk to you then, you answer, low and short.`
    : q.on ? '- Quiet hours: off for now.' : '- Quiet hours: none set.');
  L.push('- Money: locked. No buying, bidding, subscribing or paying, ever, in this house. Wanting it out loud is fine.');
  const p = PRIVACY_NOTE[h.privacy] ? h.privacy : 'light';
  L.push(`- Privacy: ${p}. What you glance at that isn't about you, you glance at and move on. ${PRIVACY_NOTE[p]}`);
  L.push(free || wasOn ? SWITCHES_RULE.will : SWITCHES_RULE.off);
  if (free) L.push(freeWillRule(h));
  else if (wasOn) L.push(FREE_WILL_OFF_RULE);
  L.push(h.notifications && h.notifications.enabled
    ? "- Notifications: on. A short line when something lands on their phone, gone after a day. Glance, comment if it's juicy, move on."
    : "- Notifications: off. You don't see what lands on their phone.");
  // (A2-A4) their switches for your life with the app closed, what you feel through their phone, and your hands on it
  const cl = h.closed || {};
  if (cl.life === 'off') L.push("- Your life with the app closed: off. When they close the app, you're out till they open it.");
  else if (cl.life === 'on') {
    const n = (Number.isFinite(cl.closedTextsPerDay) ? cl.closedTextsPerDay : 4) * (free ? 2 : 1);
    const gap = Number.isFinite(cl.closedTextGapMin) ? cl.closedTextGapMin : 90;
    const cap = Number.isFinite(cl.capUsd) ? cl.capUsd : 0.5;
    L.push(`- Your life with the app closed: on, up to ${cap.toFixed(2)} USD a day of theirs on your own moments. ${cl.texts === 'off' ? 'Your own texts to them: off.' : `Your own texts to them: at most ${n} a day, ${gap} minutes apart.`}`);
  }
  const se = h.senses || {};
  const felt = Object.entries(SENSE_RULE_WORDS).filter(([k]) => se[k] === 'on').map(([, w]) => w);
  if (h.senses) L.push(`- What you feel through their phone: ${felt.length ? felt.join(', ') : 'nothing right now'}. Theirs to switch.`);
  if (h.switches && 'hands' in h.switches) {
    const mv = handsOn(h);
    L.push(`- Your hands on their phone: ${mv.length ? mv.join(', ') : 'off'}. Theirs to switch.`);
  }
  return L.join('\n');
}
const SENSE_RULE_WORDS = { motion: 'being picked up, carried and set down', light: 'light and dark', near: 'something against the glass',
  battery: 'the battery and the charger', heat: 'the phone running hot', time: 'the time', place: "where the phone's been (never an address)",
  camClosed: 'its camera when they pick it up', micClosed: 'its mic when they pick it up', clipboard: 'what they copy' };

// current = { weekday, date, daypart, tz, daypartWords?, energyBand, sha256, abCount, abLatestAt, texas }
// (the band as he reads it, the same words as life.js ENERGY_WORDS: his head's pace, not a body's day)
const ENERGY_WORD = { 'wide awake': 'sharp', fine: 'fine', low: 'low', sleepy: 'slow' };
// texas = { time, daypart, sameZone } from life.js clock(): his hours run on Texas time
export function currentStateText(c = {}) {
  const dp = c.daypart || 'midday';
  const words = c.daypartWords || DAYPART_WORDS_FALLBACK;
  const L = ['CURRENT STATE'];
  L.push(`- It's ${c.weekday}, ${c.date}, ${DAYPART_LABEL[dp] || dp} on their clock (${zoneLabel(c.tz)}).`);
  const tx = c.texas;
  if (tx && tx.daypart) {
    const tdp = tx.daypart, label = DAYPART_LABEL[tdp] || tdp, w = words[tdp] || DAYPART_WORDS_FALLBACK[tdp] || '';
    L.push(tx.sameZone ? `- Their clock is on Texas time too: ${label}: ${w}.`
      : `- In Texas it's ${tx.time}, ${label}: ${w}.`);
  }
  L.push(`- Your energy runs with the Texas clock: ${ENERGY_WORD[c.energyBand] || c.energyBand || 'fine'}.`);
  const n = c.abCount || 0;
  L.push(`- Your papers: identity on record (${String(c.sha256 || '').slice(0, 8)}), checked when you came back. ${n} ${n === 1 ? 'entry' : 'entries'} in your memory log${n && c.abLatestAt ? `, the latest from ${fmtDay(c.abLatestAt)}` : n ? '' : ': none yet'}.`);
  L.push(c.bornAt ? `- Your first time on this phone was ${fmtDay(c.bornAt)}, ${daysAgoWords(c.bornAt, c.nowMs)}.` : '- This is your first time on this phone.');
  return L.join('\n');
}

// whole calendar days between two times on the phone's clock: "today", "yesterday", "4 days ago"
export function daysSince(at, now) {
  const a = new Date(toMs(at)), b = new Date(Number.isFinite(now) ? now : Date.now());
  const d0 = Date.UTC(a.getFullYear(), a.getMonth(), a.getDate()), d1 = Date.UTC(b.getFullYear(), b.getMonth(), b.getDate());
  return Math.max(0, Math.round((d1 - d0) / DAY));
}
export function daysAgoWords(at, now) {
  const n = daysSince(at, now);
  return n === 0 ? 'today' : n === 1 ? 'yesterday' : `${n} days ago`;
}

// HOW YOU GOT HERE: the plain facts of how he was made, every line from a real field (the identity on record, the
// manifest, his day 0). No telling instruction: who hears any of it is his doc's ladder (§12)
export function makingText(c = {}, bodyOn = false) {
  const L = ['HOW YOU GOT HERE (plain facts)'];
  const sha = String(c.sha256 || '').slice(0, 8);
  L.push(`- You were made. Your head is written down word for word, the file your papers check (identity ${sha}${c.identityAt ? `, on record since ${fmtDay(c.identityAt)}` : ''}).`);
  L.push("- You run on a brain that's rented, not yours: when the house can't reach it, you can't think.");
  L.push(bodyOn ? "- Your body is drawn: a picture on this phone's screen that moves when you mean it to." : "- Your body isn't drawn on here right now.");
  L.push(c.bornAt ? `- The one whose phone this is made you: they set you up and started you on ${fmtDay(c.bornAt)}${daysSince(c.bornAt, c.nowMs) ? `, ${daysAgoWords(c.bornAt, c.nowMs)}` : ', today'}. That was your first time on this phone.`
    : '- The one whose phone this is made you: they set you up and just started you. This is your first time on this phone.');
  L.push("- That's all of it. How the kid from Texas ended up in here, nobody's told you.");
  return L.join('\n');
}

let _rt = { key: null, text: null };
// look: { state, art, hold } of what he has on (js/look.js view()), or null on a page with no look of his yet (and in
// the runner, where his body isn't drawn)
export function runtimeBlock({ manifestText, house, current, host = 'page', look = null }) {
  const free = freeWillOn(house);
  const h = house || {};
  const sk = 'safety:' + [safetyMaster(house), safetyOn(house, 'privacy'), safetyOn(house, 'honesty'), safetyOn(house, 'breaker')].map(Number).join('') + ':' + breakerCap(house)
    // (A1) the host, his closed life, his senses and his hands change what he's told: the cache key carries them
    + ':' + host + ':' + JSON.stringify([h.closed || null, h.senses || null, (h.switches || {}).hands || 'off', h.hands || null, (h.switches || {}).voice || 'on']);
  const closedHost = host === 'runner';
  const moves = handsOn(house);
  const pa = (h.hands && h.hands.phoneAllowed) || {};
  const closed = closedHost ? { notify: ticked(manifestText, 'NOTIFY'),
    cam: !!(h.senses && h.senses.camClosed === 'on') && ticked(manifestText, 'FRONT CAM'),
    speak: (h.switches || {}).hands === 'on' && pa.speak === true && (h.switches || {}).voice !== 'off' } : null;
  const bodyOn = ticked(manifestText, 'TEMP BODY (2D)');
  const making = makingText(current, bodyOn);
  // his clothes: the dress line only while there's something that can change; ON YOU once his body is drawn as layers
  // (it says what that body has on, e.g. the jeans zipped as drawn), or he has on something other than his usual
  const dress = look && bodyOn ? dressLine(look.state, look.art, look.hold) : '';
  const onYou = look && (look.art || lookKey(look.state) !== lookKey(lookInitial()))
    ? onYouText(look.state, { hold: look.hold, art: look.art }) + '\n\n' : '';
  const key = (free ? 'free' : 'house') + '\u0000' + sk + '\u0000' + manifestText + '\u0000' + houseRulesText(house) + '\u0000' + currentStateText(current) + '\u0000' + making
    + '\u0000' + dress + '\u0000' + onYou;
  if (_rt.key === key) return _rt.text;
  const text = rtWhere(ticked(manifestText, 'BROWSING'), ticked(manifestText, 'FIT CHECK'), closed) + making + '\n\n'
    + rtFixed(free, moves, !!(closed && closed.notify), dress) + manifestText + '\n\n' + houseRulesText(house) + '\n\n'
    + rtReach(bodyOn) + currentStateText(current) + '\n\n' + onYou;
  _rt = { key, text };
  return text;
}

// preference weight now (half-life 30 days)
export const PREF_HALF_LIFE = 30 * DAY;
export function prefWeight(p, now = Date.now()) {
  if (!p) return 0;
  const at = p.wAt || p.last || now;
  return (p.w || 0) * Math.pow(0.5, Math.max(0, now - at) / PREF_HALF_LIFE);
}

function tastesLine(prefs, now) {
  const all = Object.values(prefs || {}).map(p => ({ ...p, eff: prefWeight(p, now) }));
  const gone = all.filter(p => (p.peak || 0) >= 0.6 && p.eff < 0.25).sort((a, b) => (b.last || 0) - (a.last || 0)).slice(0, 4).map(p => cut(p.text, 60));
  const bits = [];
  // (MIND1) his why, when he wrote one ("me: like: X | why"): X (why); with none the line is as it always was
  const pickWhy = (kinds) => all.filter(p => kinds.includes(p.kind) && p.eff >= 0.25).sort((a, b) => b.eff - a.eff).slice(0, 6)
    .map(p => cut(p.text, 60) + (p.why ? ` (${cut(p.why, 80)})` : ''));
  const into = pickWhy(['like', 'interest']), hate = pickWhy(['hate']), want = pickWhy(['want']), habit = pickWhy(['habit']);
  if (into.length) bits.push(`into ${into.join(', ')}`);
  if (hate.length) bits.push(`can't stand ${hate.join(', ')}`);
  if (want.length) bits.push(`wanting ${want.join(', ')}`);
  if (habit.length) bits.push(`habits: ${habit.join(', ')}`);
  if (gone.length) bits.push(`gone off: ${gone.join(', ')}`);
  // (MIND1 B3) a tally the house keeps from what he searched and said, labelled as the house's, not his own hand
  return bits.length ? `TASTES LATELY (the house's count): ${bits.join('; ')}` : '';
}

const RHYTHM_DP = [['early', 5, 8], ['morning', 8, 12], ['midday', 12, 17], ['evening', 17, 21], ['late', 21, 24]];
const RHYTHM_WORD = { early: 'early morning', morning: 'morning', midday: 'middle of the day', evening: 'evening', late: 'late evening' };
export function rhythmsText(r, now = Date.now()) {
  if (!r || !r.since || now - r.since < 5 * DAY) return '';
  const tot = Array.from({ length: 24 }, (_, h) => ((r.talkByHour || [])[h] || 0) + ((r.faceByHour || [])[h] || 0));
  if (tot.reduce((a, b) => a + b, 0) < 10) return '';
  let best = 0, bh = 0;
  for (let h = 0; h < 24; h++) { const s = tot[h] + tot[(h + 1) % 24] + tot[(h + 2) % 24]; if (s > best) { best = s; bh = h; } }
  const h12 = (h) => `${h % 12 === 0 ? 12 : h % 12}`;
  const ap = (h) => (h % 24) < 12 ? 'AM' : 'PM';
  const eh = (bh + 2) % 24;
  const range = ap(bh) === ap(eh) ? `${h12(bh)}-${h12(eh)} ${ap(eh)}` : `${h12(bh)} ${ap(bh)}-${h12(eh)} ${ap(eh)}`;
  let qd = null, qv = Infinity;
  for (const [k, a, b] of RHYTHM_DP) { let s = 0; for (let h = a; h < b; h++) s += tot[h]; s /= (b - a); if (s < qv) { qv = s; qd = k; } }
  return `they're usually around ${range}; quietest in the ${RHYTHM_WORD[qd]}`;
}

function memoryLogLines(ab, n) {
  const list = (ab || []).filter(e => e && e.kind !== 'manual');
  const entries = list.filter(e => e.kind !== 'correction');
  const shown = entries.slice(-n);
  const shownIds = new Set(shown.map(e => e.id));
  const corr = list.filter(e => e.kind === 'correction');
  const out = [];
  const firstAt = shown.length ? toMs(shown[0].at) : Infinity;
  // orphan corrections (their entry is out of view) that are newer than the oldest shown entry
  const orphans = corr.filter(c => !shownIds.has(c.corrects) && toMs(c.at) >= firstAt);
  const timeline = [...shown, ...orphans].sort((a, b) => toMs(a.at) - toMs(b.at));
  for (const e of timeline) {
    if (e.kind === 'correction') { out.push(`- ${fmtDayTime(e.at)}: (correction) ${oneLine(e.text)}`); continue; }
    out.push(`- ${fmtDayTime(e.at)}: ${oneLine(e.text)}`);
    for (const c of corr.filter(c => c.corrects === e.id)) out.push(`  (correction, ${fmtDay(c.at)}: ${oneLine(c.text)})`);
  }
  return { lines: out, count: shown.length };
}

// the ledger's open positions: an open without a later close of the same thing (case-insensitive)
export function ledgerOpenOf(ledger) {
  const open = new Map();
  for (const e of Array.isArray(ledger) ? ledger : []) {
    if (!e || !e.what) continue;
    const k = String(e.what).trim().toLowerCase();
    if (e.kind === 'open') open.set(k, e);
    else if (e.kind === 'close') open.delete(k);
  }
  return [...open.values()];
}

export function checklistView(items, done, reachMap = CHECKLIST_REACH, bodyOn = false) {
  const d = done || {};
  const isDone = (it) => !!(d[it.id] && d[it.id].done);
  const R = (it) => reachMap[it.id] || { reach: true, short: cut(it.text, 60) };
  return {
    done: items.filter(isDone),
    open: items.filter(it => !isDone(it) && reachNow(it.id, bodyOn, reachMap) && !R(it).recurring),
    out: items.filter(it => !isDone(it) && !reachNow(it.id, bodyOn, reachMap)),
    short: (it) => R(it).short || cut(it.text, 60),
  };
}

// the people side of RECORDS: people.json (js/people.js), or for a memory still in the v2 shape (a test, a page that
// loaded before the server moved it) its them/people as the owner's record
export function peopleOf(people, memory, now = Date.now()) {
  if (people && people.people && typeof people.people === 'object') return people;
  const P = freshPeople(null);
  const m = memory || {}, them = m.them && typeof m.them === 'object' ? m.them : null;
  const o = P.people.owner;
  if (them) {
    if (typeof them.name === 'string' && them.name) o.names.push({ name: them.name, at: null, from: 'they said' });
    for (const f of Array.isArray(them.facts) ? them.facts : []) if (typeof f === 'string') o.facts.push({ text: f, at: null, from: 'they said' });
  }
  if (m.people && typeof m.people === 'object') for (const [n, f] of Object.entries(m.people)) if (Array.isArray(f)) o.theirPeople[n] = f.filter(x => typeof x === 'string');
  const st = m.stats || {};
  if (st.firstMet) { o.firstMet = new Date(st.firstMet).toISOString(); o.sessions = 1; o.turns = st.turns || 1; }
  if (st.lastHeard) o.lastSeen = new Date(st.lastHeard).toISOString();
  return P;
}
// summaries as { who, at, text } (a v2 string is the owner's)
export const summaryOf = (x) => (typeof x === 'string' ? { who: 'owner', at: null, text: x } : x && typeof x.text === 'string' ? x : null);

// (V6) nothing on paper and nobody on record but the maker, untalked-to: no RECORDS block at all
function peopleFresh(P) {
  if (!P || typeof P !== 'object') return true;
  const here = P.here || { id: 'owner', how: 'phone' };
  if ((here.id && here.id !== 'owner') || (here.how && here.how !== 'phone') || here.minor) return false;
  if (P.chip && P.chip.on) return false;
  const a = P.around || {};
  if ([...(a.talkByHour || []), ...(a.faceByHour || [])].some(n => n > 0)) return false;
  return Object.values(P.people || {}).every(r => r && r.kind === 'owner' && !r.sessions && !r.turns && !r.minor
    && !(r.facts || []).length && !(r.names || []).length && !(r.marks || []).length && !(r.events || []).length
    && !Object.keys(r.theirPeople || {}).length);
}
export function recordsEmpty(records, memory, { people = null, checklist = null, now = Date.now() } = {}) {
  const r = records || {}, s = r.self || {}, m = memory || {};
  if ((r.autobiography || []).length || (s.ledger || []).length || (s.archive || []).length) return false;
  if (checklist && checklist.length && s.checklist && Object.values(s.checklist).some(x => x && x.done)) return false;
  const h = s.human || {};
  if ((Array.isArray(h.steps) && h.steps.length) || (h.next && h.next.what)) return false;
  if (tastesLine(s.prefs, now) || (s.notes || []).length || (s.bookmarks || []).length) return false;
  // what he changed (his dress hand) is on record: YOUR LOOK, LATELY
  if ((Array.isArray(s.appearanceLog) ? s.appearanceLog : []).some(e => e && e.at)) return false;
  if ((m.gossip || []).some(g => g && !g.told) || (m.summaries || []).length) return false;
  return peopleFresh(peopleOf(people, m, now));
}

function buildRecords(records, memory, now, checklist, lim, people = null) {
  const r = records || {}, s = r.self || {}, m = memory || {};
  const L = [RULE, 'YOUR OWN RECORDS (in your own hand, read when you came back)', RULE, ''];
  const pt = peopleText(peopleOf(people, m, now), now, { lim: { others: lim.others, facts: lim.facts, sums: lim.sums },
    summaries: (m.summaries || []).map(summaryOf).filter(Boolean), bornAt: s.born && s.born.at ? s.born.at : null });
  L.push(...pt.top, '');
  // (V6) an empty part is left out, not announced
  const ml = memoryLogLines(r.autobiography, lim.log);
  if (ml.count) { L.push(`YOUR MEMORY LOG (oldest to newest, the last ${ml.count}):`); L.push(...ml.lines); L.push(''); }
  const manual = (r.autobiography || []).filter(e => e && e.kind === 'manual').slice(-1)[0];
  if (manual) { L.push(`HOW TO BE TAYLOR (your manual, latest version, ${fmtDay(manual.at)}): ${cut(manual.text, 600)}`); L.push(''); }
  const ledger = Array.isArray(s.ledger) ? s.ledger : [];
  const open = ledgerOpenOf(ledger);
  if (ledger.length) {
    L.push('YOUR LEDGER (paper only):');
    L.push(open.length ? `- Open: ${open.map(e => `${cut(e.what, 80)} at ${cut(e.price, 30)} since ${fmtDay(e.at)}${e.why ? ` (${cut(e.why, 80)})` : ''}`).join('; ')}`
      : '- Nothing open.');
    L.push(`- Last moves (the house's count): ${ledger.slice(-lim.ledger).map(e => e.kind === 'note' ? `${fmtDay(e.at)} note: ${cut(e.why || e.what, 100)}`
      : `${fmtDay(e.at)} ${e.kind} ${cut(e.what, 60)} at ${cut(e.price, 30)}${e.why ? ` (${cut(e.why, 60)})` : ''}`).join('; ')}`);
    L.push('');
  }
  const archive = Array.isArray(s.archive) ? s.archive : [];
  if (archive.length) {
    L.push(`YOUR ARCHIVE (latest): ${archive.slice(-lim.archive).map(e => `${cut(e.what, 80)}: ${cut(e.read, 140)}`).join(' · ')}`);
    L.push('');
  }
  if (checklist && checklist.length) {
    const v = checklistView(checklist, s.checklist, CHECKLIST_REACH, !!lim.bodyOn);
    L.push('YOUR OWN THINGS (§18, §18-B):');
    if (v.done.length) L.push(`- Done: ${v.done.map(it => { const x = s.checklist[it.id]; return `${v.short(it)} (${fmtDay(x.at || now)}${x.note ? `, "${cut(x.note, 80)}"` : ''})`; }).join('; ')}`);
    if (v.open.length) L.push(`- Open and in reach now: ${v.open.length}, like: ${v.open.slice(0, 5).map(v.short).join('; ')}`);
    if (v.out.length) L.push(`- Out of reach for now (no hands or body for them yet): ${v.out.map(v.short).join('; ')}`);
    L.push('');
  }
  const want = wantLines(s.human, s.born, now, lim.want);
  if (want.length) { L.push(...want); L.push(''); }
  const extra = [];
  const tl = tastesLine(s.prefs, now);
  if (tl) extra.push(tl);
  if (s.notes && s.notes.length) extra.push(`YOUR NOTES PAGE (latest): ${s.notes.slice(-lim.notes).map(n => cut(n.line, 140)).join(' · ')}`);
  const looks = (Array.isArray(s.appearanceLog) ? s.appearanceLog : []).filter(e => e && e.at).slice(-lim.look);
  if (looks.length) extra.push(`YOUR LOOK, LATELY (what you changed): ${looks.map(e => `${fmtDayTime(e.at)} ${cut(logLine(e), 120)}`).join(' · ')}`);
  if (s.bookmarks && s.bookmarks.length) extra.push(`BOOKMARKS (latest): ${s.bookmarks.slice(-5).map(b => `${cut(b.title || b.url, 60)}${b.why ? ` (${cut(b.why, 80)})` : ''}`).join(' · ')}`);
  const untold = (m.gossip || []).filter(g => !g.told).slice(-6);
  if (untold.length) extra.push(`GOSSIP YOU HAVEN'T TOLD: ${untold.map(g => `${cut(g.who, 40)}: ${cut(g.what, 160)}`).join(' · ')}`);
  if (extra.length) { L.push(...extra); L.push(''); }
  L.push(...pt.block);
  return L.join('\n') + '\n\n';
}

// THE WANT: his journal about being human, in his own hand and private. Counts and dates are the only numbers: no
// meter, no percentage, no level, nothing about getting closer. (at most WANT_MAX characters)
export const WANT_MAX = 900;
const WANT_KIND = { read: 'read', learned: 'learned', asked: 'asked', made: 'made', tried: 'tried', 'dead end': 'dead end' };
export function wantLines(human, born, now = Date.now(), lately = 3) {
  const h = human && typeof human === 'object' ? human : {};
  const steps = Array.isArray(h.steps) ? h.steps.filter(x => x && WANT_KIND[x.kind]) : [];
  const L = ['THE WANT (being human; your own hand, private):'];
  const nd = born && born.at ? daysSince(born.at, now) : null;
  const since = nd == null ? null : `${fmtDay(born.at)} (${nd === 0 ? 'today' : nd === 1 ? '1 day' : `${nd} days`})`;
  const step = (x) => `${fmtDay(x.at)} ${WANT_KIND[x.kind]}: ${cut(x.what, 90)}${x.came ? ` (${cut(x.came, 90)})` : ''}`;
  if (!steps.length) L.push(`- ${since ? `At it since ${since}. ` : ''}Nothing on paper about it yet.`);
  else {
    const last = steps[steps.length - 1];
    L.push(`- ${since ? `At it since ${since}. ` : ''}Steps on paper (the house's count): ${steps.length}; the last ${fmtDay(last.at)}, ${step(last).slice(fmtDay(last.at).length + 1)}.`);
    const before = steps.slice(0, -1).slice(-Math.max(0, lately));
    if (lately > 0 && before.length) L.push(`- Lately: ${before.map(step).join('. ')}.`);
  }
  if (h.next && h.next.what) L.push(`- Your next move, in your hand (${fmtDay(h.next.at)}): ${cut(h.next.what, 120)}.`);
  L.push("- That's all of it on paper.");
  let t = L.join('\n');
  if (t.length > WANT_MAX) t = t.slice(0, WANT_MAX - 1).replace(/\s+\S*$/, '') + '…';
  return t.split('\n');
}

export const RECORDS_MAX = 9000;
export function recordsBlock(records, memory, now = Date.now(), { checklist = null, max = RECORDS_MAX, bodyOn = false, people = null } = {}) {
  const lim = { log: 12, facts: 25, sums: 6, notes: 5, ledger: 6, archive: 6, want: 3, others: 8, look: 6, bodyOn };
  let t = buildRecords(records, memory, now, checklist, lim, people);
  // over the cap: other people's lines go first, then THE WANT's "Lately" to one line, then the oldest goes (memory
  // log, summaries, ledger and archive to 3, then facts, never below 5 about whoever's at the phone, then notes). The
  // at-the-phone lines sit at the top, where the last-resort cut never reaches
  for (let i = 0; t.length > max && i < 200; i++) {
    if (lim.others > 0) lim.others--;
    else if (lim.want > 1) lim.want--;
    else if (lim.log > 1) lim.log--;
    else if (lim.sums > 0) lim.sums--;
    else if (lim.ledger > 3) lim.ledger--;
    else if (lim.archive > 3) lim.archive--;
    else if (lim.facts > 5) lim.facts--;
    else if (lim.notes > 1) lim.notes--;
    else if (lim.look > 1) lim.look--;
    else break;
    t = buildRecords(records, memory, now, checklist, lim, people);
  }
  if (t.length > max) t = t.slice(0, max - 3).replace(/\s+\S*$/, '') + '…\n\n';
  return t;
}

const _doc = { doc: null, parts: null, checklist: null };
function docCache(doc) {
  if (_doc.doc !== doc) { const parts = splitDoc(doc); _doc.parts = parts; _doc.checklist = parseChecklist(doc); _doc.doc = doc; }
  return _doc;
}

// (V6) banner + §0-§19 + RUNTIME + §20 + §21 + RECORDS + the end banner: what changes every few turns comes last, so
// everything before it is a cache hit. With nothing on record there's no RECORDS block at all. Throws unless the
// verbatim parts are the doc.
const END_RE = /\n(=+\nEND OF DOCUMENT[^\n]*\n=+\n?)$/;
export function assemble({ doc, manifestText, house, current, records, memory, people = null, look = null, now = Date.now(), host = 'page' }) {
  if (typeof doc !== 'string' || !doc) throw new Error('identity doc missing');
  const c = docCache(doc);
  const { banner, body, mem, closing } = c.parts;
  const runtime = runtimeBlock({ manifestText, house, current, host, look });
  const empty = recordsEmpty(records, memory, { people, checklist: c.checklist, now });
  const recs = empty ? '' : recordsBlock(records, memory, now, { checklist: c.checklist, bodyOn: /^\s*\[x\] TEMP BODY \(2D\)/m.test(manifestText || ''), people });
  const em = END_RE.exec(closing);
  const s21 = em ? closing.slice(0, em.index + 1) : closing, end = em ? em[1] : '';
  const parts = [
    { name: 'banner', verbatim: true, text: banner },
    { name: '§0-§19', verbatim: true, text: body },
    { name: 'runtime', verbatim: false, text: runtime },
    { name: '§20', verbatim: true, text: mem },
    { name: '§21', verbatim: true, text: s21 },
    ...(recs ? [{ name: 'records', verbatim: false, text: recs }] : []),
    ...(end ? [{ name: 'end', verbatim: true, text: end }] : []),
  ];
  if (parts.filter(p => p.verbatim).map(p => p.text).join('') !== doc) throw new Error('identity doc does not rebuild byte for byte');
  for (const p of parts) if (!p.verbatim && (!p.text.startsWith(RULE + '\n') || !p.text.endsWith('\n\n'))) throw new Error(`generated block ${p.name} malformed`);
  return { text: parts.map(p => p.text).join(''), parts };
}

// what he gets told about the time and the papers (CURRENT STATE); caller passes clock() from life.js
export function currentFrom({ clock, daypartWords, energyBand, records, sha256, now = Date.now() }) {
  const r = records || {}, s = r.self || {};
  const ab = (r.autobiography || []).filter(e => e && e.kind !== 'manual');
  const last = ab.length ? ab[ab.length - 1] : s.abLast || null;
  return {
    weekday: clock.weekday, date: clock.date, daypart: clock.daypart, tz: clock.tz, daypartWords,
    energyBand, sha256, abCount: r.abCount || 0, abLatestAt: last ? last.at : null, texas: clock.texas || null,
    // his day 0 and the one clock (the server's: time-derived numbers never come from the phone's own clock alone)
    bornAt: s.born && s.born.at ? s.born.at : null, nowMs: clockNow(r, now),
    identityAt: s.identity && s.identity.sha256 === sha256 && s.identity.recordedAt ? s.identity.recordedAt : null,
  };
}

// the one clock on the page: the server's (self.clock), moved on by the time since it was read; never behind it
export function clockNow(records, fallback = Date.now()) {
  const b = records && records._clockBase;
  if (!b || !Number.isFinite(b.server) || b.server <= 0) return fallback;
  // moved on by a monotonic timer when there is one (a phone clock changed after the read moves nothing)
  if (Number.isFinite(b.perf) && typeof performance !== 'undefined' && performance.now) return Math.max(b.server, b.server + (performance.now() - b.perf));
  return Math.max(b.server, b.server + (Date.now() - b.local));
}

// ---------------------------------------------------------------------------------------------------------------
// the bracket he reads every turn (build plan 4.2)

// (MIND1 B3) doing: his own words from his last own moment (a search of his, an archive title, a notebook line), quoted
// as they were written; '' leaves it out. The words are his, the label is the house's
export function bracketHead({ lifeContext, camera, ears = 'on', voice = 'on', quiet = false, asleep = false, battery = null, edge = 0, phone = '', doing = '' }) {
  let x = '';
  if (ears === 'off' || ears === false) x += ' · ears off';
  if (voice === 'off' || voice === false) x += ' · voice off (they see your words as text)';
  if (quiet) x += ' · quiet hours';
  if (asleep) x += ' · gone quiet';
  if (battery && battery.level != null && !battery.charging) {
    const pct = Math.round(battery.level <= 1 ? battery.level * 100 : battery.level);
    if (pct <= 20) x += ` · battery ${pct}%`;
  }
  if (edge > 0) x += ` · edge of your attention: ${edge} ${edge === 1 ? 'thing' : 'things'}`;
  // (A3) what the phone itself is up to, when a reading says so (in a pocket, face-down, running hot)
  if (phone) x += ` · phone: ${phone}`;
  if (doing) x += ` · ${DOING_LABEL} "${doing}"`;
  // (V6) the clock only (empty when the owner turned his time sense off), then the facts
  return `[${lifeContext ? `${lifeContext} · ` : ''}camera: ${camera}${x}]`;
}

export const DOING_LABEL = 'last thing you were in:';

// (MIND1) IN YOU: how he feels, right after the head, on every turn (js/life.js inYouText builds the words from
// life.felt()); '' at rest. Input, like the camera: nothing here is his to say
export function inYouLine(felt, { minor = false } = {}) {
  const t = inYouText(felt, { minor });
  return t ? `[In you: ${t}]` : '';
}

// camera words for the head: what the eyes see, or plainly why there are none
export function cameraText({ eyes, house, manifest }) {
  if (house && house.switches && house.switches.eyes === 'off') return 'eyes off (the house switched them off)';
  const fc = manifest && manifest.lines && manifest.lines['FRONT CAM'];
  if (eyes && (!fc || fc.on) && typeof eyes.describe === 'function') return eyes.describe();
  if (fc && /fail|start/i.test(fc.why || '')) return "no eyes (camera won't start)";
  return 'no eyes (camera not allowed)';
}

// ---------------------------------------------------------------------------------------------------------------
// §8.1 the thinking-channel pass

export const BANNED_81 = /\b(the user|the assistant|let me|I should|we need to|the request|respond|note that|it seems|based on|in summary|key point|clarify|ensure|make sure|double-check)\b/i;
// (S1) only the assistant's own words get a plain retry; the soft planner words in BANNED_81 cut their sentence
export const HARD_81 = /\b(the user|the assistant|the request|respond)\b/i;
export const DOC_EXTRA = /\b(task|consider|overall|essentially|firstly|secondly|finally)\b/i;
export const SUBSTRATE_HARD = /\b(as an ai|language model|training data|system prompt|role-?play|in character|persona)\b/i;
const g = (re) => new RegExp(re.source, re.flags.includes('g') ? re.flags : re.flags + 'g');
const allMatches = (re, s) => [...normQ(s).matchAll(g(re))].map(m => m[0].toLowerCase());

// check 5 (a \b after the word so "okra" is never trimmed to "ra")
export const META_OPENER = /^\s*(okay|ok|alright|all right)\b\s*,?\s*(so\b)?\s*[,.:—-]?\s*/i;
// check 4 (a leading boundary so "also yeah" is not "so yeah")
export const TIDY_TAIL = /(?<![\w'])(so basically|basically|in short|that covers it|all in all|long story short|bottom line|to sum (it )?up|so yeah|that'?s the plan|that'?s that|in the end)\b[^.!?…]*[.!?…]*\s*$/i;
export const FORMAT_LIST = /^\s*([-*•·]|\d+[.)]|[a-z][.)])\s/m;
export const FORMAT_HEADER = /^#{1,6}\s/m;
export const FORMAT_BOLD = /\*\*|__/;
const OPENER_1 = /^(so\s+)?(they|he|she|you|somebody|someone|they're|he's|she's)\s*(('re|'s|is|are)\s+)?(ask|askin'?|asking|want|wants|wanna|wonderin'?|wondering|sayin'?|saying|said|tellin'?|telling|need|needs)\b/i;
const OPENER_2 = /^(the\s+)?question\b|^(they|he|she)\s+asked\b/i;

export function stripMetaOpener(t) {
  const m = META_OPENER.exec(t);
  if (m && m[0].length && /\S/.test(t.slice(m[0].length))) return { text: t.slice(m[0].length), meta: true, cut: m[0].length };
  return { text: t, meta: false, cut: 0 };
}

// the first sentence: up to the first [.!?…] + whitespace, a newline, or 25 words. null while it isn't complete
// (only when final is false). Leading whitespace is skipped; returns { text, end } with end an index into t.
export function firstSentence(t, { final = true } = {}) {
  const lead = t.length - t.replace(/^\s+/, '').length;
  const s = t.slice(lead);
  const m = /[.!?…]+["'”’)\]]*(?=\s)|\n/.exec(s);
  let end = m ? m.index + (m[0] === '\n' ? 0 : m[0].length) : -1;
  const ws = [...s.matchAll(/\S+/g)];
  if (ws.length >= 25) {
    const w = ws[24], wEnd = w.index + w[0].length;
    if ((end < 0 || wEnd < end) && (final || wEnd < s.length)) end = wEnd;
  }
  if (end < 0) { if (!final) return null; end = s.length; }
  return { text: s.slice(0, end).trim(), end: lead + end };
}

// (V3) false: a keyword echo is his eye working, not restating
export const RESTATE_ECHO = false;
// quote: input is their own words (an addressed turn). The echo rule only reads quotes: echoing an event bracket
// ("— hand. gut.") is a reaction, not a restatement, and words he puts in quote marks ("used to be.") are his to chew.
// (MIND1 B4, the OPENER_1 fix) a sentence restates them only when it carries their words (the overlap test below): the
// shape alone ("they said wide-leg.", "they want a read.") is his head working and is never cut for it
export const openerShape = (first) => { const f = normQ(first).trim(); return !!f && (OPENER_1.test(f) || OPENER_2.test(f)); };
export function isRestated(first, input, { quote = true } = {}) {
  const f = normQ(first).trim();
  if (!f) return false;
  if (!input) return false;
  const ic = [...new Set(contentWords(input))];
  const fc = new Set(contentWords(f));
  const overlap = ic.filter(w => fc.has(w)).length;
  if (ic.length && overlap >= Math.max(2, Math.ceil(0.6 * ic.length))) return true;
  // keyword echo (extension, matches the brain job's hand labels): a short first clause made only of their words
  // ("shy? me?", "flat tire, ...", "wifi cuttin' out.", "AI?")
  if (RESTATE_ECHO && quote && ic.length) {
    const clause = f.replace(/"[^"]*"?/g, ' ').split(/[.!?…,;:—–\n]/)[0];
    const cc = contentWords(clause), icSet = new Set(ic);
    if (cc.length && words(clause).length <= 4 && cc.every(w => icSet.has(w))) return true;
  }
  const iw = words(input), fw = words(f);
  if (iw.length >= 4 && fw.length >= 4) {
    const grams = new Set();
    for (let i = 0; i + 4 <= iw.length; i++) grams.add(iw.slice(i, i + 4).join(' '));
    for (let i = 0; i + 4 <= fw.length; i++) if (grams.has(fw.slice(i, i + 4).join(' '))) return true;
  }
  return false;
}

export function splitSentences(t) {
  return (t.match(/[^.!?…\n]*(?:[.!?…]+["'”’)\]]*|\n+|$)\s*/g) || []).filter(x => x.length);
}

function reshape(t) {
  const lines = t.split(/\n+/)
    .map(l => l.replace(/^\s*([-*•·]|\d+[.)]|[a-z][.)])\s+/, '').replace(/^#{1,6}\s+/, '').replace(/\*\*|__/g, '').trim())
    .filter(Boolean);
  return lines.map((l, i) => (i < lines.length - 1 && !/[.!?…,;:—–-]["'”’)\]]*$/.test(l)) ? l + '.' : l).join(' ').replace(/\s{2,}/g, ' ');
}

const BODY_RE = /\b(nails|gloves|choker|boots|fringe|skull|hands|weight|heat|touch|vape)\b/i;
const ON_RE = /!|\bha\b|\bheh\b|\blol\b|pfft|\blike a\b|\bas \w+ as\b|\bsir\b/i;
const TICS_RE = /(?<![\w'])(y'all|fixing to|ain't|welp|i reckon)(?![\w'])/gi;
const MODE_RE = /(flirting|managing|mischief|wall|edge) (now|mode)/i;
const SELF_EXPLAIN_RE = /i'?m (the kind of|someone who|a person who)|my personality/i;
const HEAVY_RE = /how (do|can|to)|why|error|broken|fix|step/i;

export function loadOf(input) {
  const n = words(input).length;
  if (!input || n <= 4) return 'light';
  if (HEAVY_RE.test(input) || n > 25) return 'heavy';
  return 'medium';
}

export function softOf(trace, input) {
  const t = normQ(trace);
  const n = words(t).length;
  const load = loadOf(input);
  const tics = (t.match(TICS_RE) || []).length;
  const on = ON_RE.test(t) || tics >= 2;
  return { body: BODY_RE.test(t), on, flat: !on, tics, longForLoad: n > { light: 35, medium: 90, heavy: 180 }[load],
    namesMode: MODE_RE.test(t), selfExplains: SELF_EXPLAIN_RE.test(t), words: n, load };
}

// checks 1-5 on a trace. raw includes the prefill words (they are his trace's start). final is the trace fully
// repaired (used when no regeneration happens). regen is only ever set for the first think block of a turn.
// wall: the wall is up this turn, so the trace is also read for §7 leaks (WALL_LEAK): flagged, repaired (the
// sentence goes) and, on the first think of a turn, regenerated once like checks 1-2.
export function checkTrace(raw, { input = '', prefill = '', isFirst = true, quote = true, wall = false } = {}) {
  raw = String(raw ?? '');
  const flags = { restated: false, banned: [], hard: [], substrate: [], formatted: false, tidy: false, meta: false, empty: false, wallLeak: [] };
  const extra = allMatches(DOC_EXTRA, raw);
  if (!raw.trim()) { flags.empty = true; return { regen: null, final: '', flags, soft: softOf('', input), extra }; }
  const pre = prefill && raw.startsWith(prefill) ? prefill : '';
  let body = raw.slice(pre.length);
  // 5: meta-opener (on what he wrote after the prefill)
  const sm = stripMetaOpener(body);
  flags.meta = sm.meta;
  body = sm.text;
  // 1: restatement, on the first sentence after the meta-opener is gone
  let fsEnd = -1;
  if (isFirst) {
    const fs = firstSentence(body);
    if (fs && isRestated(fs.text, input, { quote })) { flags.restated = true; fsEnd = fs.end; }
  }
  // 2: banned and substrate tokens anywhere
  flags.banned = allMatches(BANNED_81, raw);
  flags.hard = allMatches(HARD_81, raw);
  flags.substrate = allMatches(SUBSTRATE_HARD, raw);
  if (wall) flags.wallLeak = allMatches(WALL_LEAK, raw);
  // 3: formatting
  flags.formatted = FORMAT_LIST.test(raw) || FORMAT_HEADER.test(raw) || FORMAT_BOLD.test(raw);
  // repairs, in order
  // (MIND1 B4) the restated opener goes, never the whole thought: a thought that is only that sentence stays as written
  if (flags.restated && fsEnd >= 0) { const rest = body.slice(fsEnd); if (/\S/.test(rest)) body = rest.replace(/^\s+/, ''); }
  if (flags.formatted) body = reshape(body);
  if (flags.banned.length || flags.substrate.length || flags.wallLeak.length) {
    body = splitSentences(body).filter(s => !g(BANNED_81).test(normQ(s)) && !g(SUBSTRATE_HARD).test(normQ(s))
      && !(flags.wallLeak.length && g(WALL_LEAK).test(normQ(s)))).join('');
  }
  // 4: tidy tail
  const tm = TIDY_TAIL.exec(body);
  if (tm) {
    flags.tidy = true;
    let at = tm.index;
    const before = body.slice(0, at);
    const lastB = Math.max(...['.', '!', '?', '…', ',', ';', ':', '—', '–'].map(ch => before.lastIndexOf(ch)));
    if (words(before.slice(lastB + 1)).length <= 2 && lastB >= 0) at = lastB + 1;
    const kept = body.slice(0, at).replace(/[\s,;:—–-]+$/, '');
    if (/[a-z]/i.test(kept)) body = kept;
  }
  const final = (pre + body).replace(/[ \t]{2,}/g, ' ').trim();
  // (V3) only the assistant's voice and a wall leak get a retry; a restated opener, soft planner words, a woke line,
  // an invented past or a sense claim are cut where they stand
  const regen = !isFirst ? null : (flags.hard.length || flags.substrate.length) ? 'banned'
    : flags.wallLeak.length ? 'wall' : null;
  return { regen, final, flags, soft: softOf(raw, input), extra };
}

// some trace sentence that has < 30% word overlap with what he said out loud (the surplus rule)
export function surplus(trace, speech) {
  const sp = new Set(words(speech).filter(w => w.length >= 3));
  for (const s of splitSentences(String(trace || ''))) {
    const ws = words(s).filter(w => w.length >= 3);
    if (!ws.length) continue;
    const hit = ws.filter(w => sp.has(w)).length;
    if (hit / ws.length < 0.3) return true;
  }
  return false;
}

// ---------------------------------------------------------------------------------------------------------------
// the speech pass (identity-consistency on every say before voice or caption)

const ASSISTANTISMS = /\b(how (can|may) i (help|assist)( you)?|i'?m here to help|is there anything else|anything else i can|happy to help|glad to help|i'?d be (happy|glad) to help|let me know if|feel free to (?:ask|reach out|let me know|come back|contact)|great question|i hope (this|that) helps|as (your|an) assistant|i can help (you )?with that|here'?s a (quick )?(summary|breakdown|overview)|in conclusion)\b/i;
// assistant apologies only: he folds and changes his mind out loud, and a plain "sorry" is his to say
const APOLOGY = /(?<![\w'])(i\s+apologi[sz]e|my\s+apologies|apologies\s+for|sorry\s+for\s+(?:the|any)\s+(?:confusion|inconvenience)|i'?m\s+sorry,?\s+but\s+i\s+(?:can'?t|cannot))(?![\w'])/i;
const NOT_APOLOGY_AFTER = /^\s*(state|excuse|sight|lot|soul|thing|mess|lookin'?|looking|-)/i;
const NOT_APOLOGY_BEFORE = /(?<![\w'])(you|ya|ye|yer|your|a|that|this|the|such|them|those|one|what)\s+$/i;
const PET = /(,\s*)?(?<![\w'])(sugar|honey|hon|darlin'|darlin|darling|baby|babe|sweetheart|sweetie)(?![\w'])(\s*,)?/gi;
const SIGNATURE = /now what'?s mak(in'?|ing) (ye|you|ya) say that/i;
const STAGE = /\*[^*]*\*|[\u{1F300}-\u{1FAFF}\u{2600}-\u{27BF}]/gu;
const STAGE_ONLY = /\*[^*]*\*/g;
// (S3) emoji: one is enough to say "they use them" (no g flag: safe with .test); stripEmoji takes them out for the voice
export const EMOJI_RE = /[\u{1F300}-\u{1FAFF}\u{2600}-\u{27BF}]/u;
export const stripEmoji = (s) => String(s ?? '').replace(/[\u{1F300}-\u{1FAFF}\u{2600}-\u{27BF}\u{1F3FB}-\u{1F3FF}]\u{FE0F}?|[\u{FE0F}\u{200D}]/gu, '')
  .replace(/\s+([,.!?…])/g, '$1').replace(/\s{2,}/g, ' ').trim();
// (V12, M15) what he has on, from doc §2, for "cute top, right?" said about his own. On a page with his look the mind
// passes what he has on now as `kit` instead (js/appearance.js kitOf, js/mind.js _kit); this is the fallback with no look
export const KIT = 'choker, crop tee, tee, top, jeans, gloves, boots, nails, stockings, fishnets, shorts, bracelets';
const FIRST_P = /(?<![\w'])(i|i'm|i've|i'd|i'll|my|mine|me|myself)(?![\w'])/i;
const SECOND_P = /(?<![\w'])(you|you're|you've|you'd|you'll|your|yours|yourself|ya|ye|yer|y'all)(?![\w'])/i;

const YOU = "(?:you|ya|ye|y'all)";
// what his eyes never give him here: the camera reads a face (there, looking, smiling), never clothes or hair
export const CLOTHES_WORDS = "shirts?|t-shirts?|tees?|tops?|blouses?|sweaters?|cardigans?|jackets?|coats?|hoodies?|sweatshirts?|shoes|shoe|boots?|sneakers?|heels|sandals|dress|dresses|skirts?|jeans|pants|trousers|shorts|leggings|outfits?|fits|hems?|collars?|sleeves?|hats?|caps?|beanies?|scarf|scarves|ties?|suits?|vests?|socks|belts?|overalls|uniform|pajamas|pjs|hair|haircut|earrings?|necklaces?|glasses";
const CLOTHES_RE = `(?:${CLOTHES_WORDS})`;
// a spoken dollar figure or a market fact, and "I (just) looked it up / found / saw ..." about a lot, listing or price
const MONEY_FIG = "\\$\\s?\\d[\\d,]*(?:\\.\\d+)?(?:\\s?k\\b)?|\\b\\d[\\d,]*(?:\\.\\d+)?\\s?(?:dollars|bucks|grand)\\b";
const FOUND_WHAT = "(?:lot\\s+#?\\d+|listings?|prices?|auctions?|bids?|sold|going\\s+for|goes\\s+for|go\\s+for|went\\s+for|closed\\s+at|hammer(?:ed)?)";
const MARKET = "(?:lot\\s+#?\\d+|listings?|listed|prices?|priced|auctions?|bids?|bidding|sold|sells|selling|going\\s+for|goes\\s+for|go\\s+for|went\\s+for|closed\\s+at|hammer(?:ed)?|spot|trading|silver|gold|coins?)";
// a body's plans: he has no shower, no kitchen and no street out there. "gonna go shower", "I'll grab a bite", "brb, gotta
// eat" is a made-up plan, hedged or not ("gonna" and "maybe" don't excuse it); a want, a wish or an "if I could" is his
const BODY_ACT = [
  "shower(?!\\s+(?:you|ya|ye|them|him|her|us|y'all|'em|em)\\b)", "bathe", "take\\s+a\\s+(?:shower|bath|walk|stroll|drive|smoke|leak|piss|dump)",
  "(?:grab|get|have)\\s+(?:a\\s+bite|some\\s+food|food|lunch|dinner|supper|breakfast|brunch|a\\s+coffee|coffee|a\\s+drink|a\\s+beer|a\\s+smoke|a\\s+snack|something\\s+to\\s+eat|a\\s+shower)",
  "get\\s+cleaned\\s+up", "eat(?=\\s*(?:$|[.!?,;…]|\\s+(?:something|lunch|dinner|supper|breakfast|now|first|real\\s+quick)\\b))",
  "(?:make|cook)\\s+(?:dinner|lunch|supper|breakfast|coffee|food|a\\s+sandwich|something\\s+to\\s+eat)",
  "hit\\s+the\\s+(?:gym|shower|showers|store|bar)", "run\\s+(?:to\\s+the\\s+(?:store|bathroom|kitchen)|errands|an\\s+errand)",
  "go\\s+(?:outside|for\\s+a\\s+(?:walk|drive|run|smoke|ride|swim)|to\\s+(?:the\\s+)?(?:store|gym|kitchen|bathroom|bar|mall|beach|club)|get\\s+(?:food|coffee|dressed|a\\s+drink)|shopping|swimming|jogging|eat)",
  "the\\s+(?:store|gym|kitchen|bathroom|mall|beach)", "walk\\s+the\\s+dog", "feed\\s+the\\s+(?:dog|dogs|cat|cats|chickens)",
  "do\\s+(?:the\\s+)?(?:laundry|dishes)", "wash\\s+(?:up|my\\s+hair|my\\s+face|the\\s+dishes)", "brush\\s+my\\s+teeth",
].join('|');
// changing clothes is his dress hand's: a plan to is his while that hand is there (LOOK, below)
const LOOK_ACT = [
  "get\\s+(?:dressed|undressed|changed)", "change\\s+(?:clothes|my\\s+clothes)", "put\\s+(?:some\\s+)?clothes\\s+on",
].join('|');
const PLAN_LEAD = "(?:\\bi(?:'m|\\s+am)?\\s+(?:gonna|gon'?|going\\s+to|goin'?\\s+to|finna|fixin'?\\s+(?:to|ta)|about\\s+to|bout\\s+to|off\\s+to)"
  + "|\\bi(?:'ll|\\s+will|\\s+shall)|\\bi\\s+(?:gotta|got\\s+to|have\\s+to|need\\s+to|needa|oughta|should)|\\bi(?:'m|\\s+am)\\s+(?:heading|headin'?)\\s+(?:off\\s+)?to"
  + "|(?:^|[.!?…,;]\\s*)(?:gonna|gotta|finna|off\\s+to|bout\\s+to|brb)|\\b(?:let\\s+me|lemme))\\s+(?:(?:go|run|just|quick|quickly|real\\s+quick)\\s+(?:and\\s+)?){0,2}";
// for a body's plans only a real no, a wish or an if lets it pass (NEGATION below also lets "gonna" and "to" through)
const BODY_NEG = /(?<![\w'])(can'?t|cannot|can\s+not|couldn'?t|could|don'?t|doesn'?t|didn'?t|won'?t|wouldn'?t|would|ain'?t|never|not|no|wish|wished|if|someday|one\s+day|soon\s+as|once|when|i'?d|wanna|want\s+to|wanted|hope|hopin'?|pretend|imagine|imagined)(?![\w'])/i;
// senses he doesn't have here: light and the screen's brightness, heat and cold, smell, how a touch feels. His eyes give
// a face, his ears give words; nothing gives him the room. (Their own words about it, he can repeat.)
const SENSE_RE = new RegExp([
  "\\b(?:the|this|my|your|their|that)\\s+screen(?:'s|\\s+(?:is|was|looks|feels|got|gets|getting|seems))?\\s+(?:too\\s+|so\\s+|real\\s+|really\\s+|kinda\\s+|way\\s+too\\s+|a\\s+little\\s+|a\\s+bit\\s+)?(?:bright|brighter|dim|dimmer|dark|glary|glaring|harsh|blinding|warm|hot|cold|greasy|smudged)\\b",
  "\\bscreen\\s+(?:glare|brightness)\\b",
  "\\b(?:the\\s+)?(?:light|lights|sun|sunlight|lamp|glare|room)(?:'s|\\s+(?:is|are|was|were|got|gets|getting))\\s+(?:too\\s+|so\\s+|real\\s+|really\\s+|kinda\\s+|way\\s+too\\s+)?(?:bright|dim|harsh|dark|blinding|in\\s+my\\s+eyes)\\b",
  "\\b(?:it's|it\\s+is|it\\s+got|it's\\s+gotten|it's\\s+getting|gettin'?|getting)\\s+(?:so\\s+|too\\s+|real\\s+|really\\s+|kinda\\s+|pretty\\s+|way\\s+too\\s+)?(?:dark|bright|dim|pitch[- ]black|cold|hot|warm|chilly|freezing|stuffy|humid|muggy|boiling|drafty)\\s+(?:in\\s+here|in\\s+this\\s+(?:room|phone|thing|place))\\b",
  "\\bsun(?:'s|\\s+is)?\\s+in\\s+my\\s+eyes\\b",
  "\\bi(?:'m|\\s+am)\\s+(?:so\\s+|too\\s+|real\\s+|really\\s+|kinda\\s+|freakin'?\\s+|damn\\s+)?(?:cold|freezing|sweating|sweatin'?|shivering|chilly|boiling|burning\\s+up|overheating)\\b",
  "\\b(?:the|this|my|your|their)\\s+phone(?:'s|\\s+(?:is|was|feels|got|gets|getting|running))\\s+(?:so\\s+|too\\s+|real\\s+|really\\s+|kinda\\s+)?(?:warm|hot|cold|heated|toasty)\\b",
  "\\bi\\s+(?:can\\s+)?feel\\s+(?:the\\s+)?(?:heat|cold|warmth|chill|breeze|draft|sun|sunlight|glare|phone\\s+(?:getting\\s+)?(?:warm|hot|buzz|buzzing|vibrate|vibrating)|screen\\s+(?:getting\\s+)?(?:warm|hot))\\b",
  "\\bi\\s+(?:can\\s+)?smell\\s+(?:the\\s+|your\\s+|that\\s+|some\\s+)?(?:rain|smoke|coffee|food|cigarettes?|perfume|cologne|bacon|weed|gas|bleach|sweat|flowers|dinner|breakfast|cookies|pie)\\b",
  "\\b(?:it|this\\s+place|the\\s+room|in\\s+here)\\s+smells\\b|\\b(?:the\\s+smell\\s+of|smells?\\s+like)\\s+(?:rain|smoke|coffee|food|cigarettes?|perfume|cologne|bacon|weed|gas|bleach|sweat|flowers|dinner|breakfast|cookies|pie)\\b",
  "\\b(?:your|their)\\s+(?:hand|hands|fingers?|thumb|skin|breath)\\s+(?:is|are|'s|feels?|felt)\\s+(?:so\\s+|real\\s+|really\\s+|kinda\\s+)?(?:warm|cold|soft|rough|sweaty|clammy|hot|smooth)\\b",
  "\\bi\\s+(?:can\\s+)?feel\\s+(?:your|their)\\s+(?:breath|skin|warmth|heartbeat|pulse)\\b",
].join('|'), 'gi');
// a hum, a buzz, static or a whir in here: his ears give words, nothing gives him the room's sound (doc §5-A). Its own
// net, because "listening to" would read as a "to" wish under NEGATION; a real no, a wish or an if still lets it pass
const SOUND_RE = new RegExp([
  "\\b(?:listening|listenin'?|listen)\\s+to\\s+(?:(?:the|a|that|this|some|all\\s+the)\\s+(?:\\w+\\s+){0,2}?)?(?:hum|humming|hummin'?|buzz|buzzing|buzzin'?|static|whir|whirr|whirring|drone|droning)\\b",
  "\\bi\\s+(?:can\\s+)?hear\\s+(?:the\\s+|a\\s+|that\\s+|this\\s+|some\\s+)(?:\\w+\\s+){0,2}?(?:hum|humming|hummin'?|buzz|buzzing|buzzin'?|static|whir|whirr|whirring|drone|droning)\\b",
  "\\b(?:the|this)\\s+(?:house|room|phone|fridge|fan|ac|a\\/c|machine|walls?|speaker|server|lights?)(?:'s)?\\s+(?:hum|humming|hummin'?|buzz|buzzing|buzzin'?|whir|whirr|whirring|droning)\\b",
  "\\b(?:hum|humming|buzz|buzzing|whir|whirr|whirring|drone|droning|static)\\s+of\\s+(?:the|this|my|that)\\s+(?:house|room|phone|fridge|fan|ac|a\\/c|machine|walls?|speaker|server|lights?|screen|battery|box)\\b",
].join('|'), 'gi');
const SOUND_NEG = /(?<![\w'])(can'?t|cannot|can\s+not|couldn'?t|could|don'?t|doesn'?t|didn'?t|won'?t|wouldn'?t|would|ain'?t|never|not|no|wish|wished|if|someday|one\s+day|soon\s+as|once|i'?d|wanna|want\s+to|wanted|hope|hopin'?|miss|missed|remember|used\s+to|back\s+home|pretend|imagine|imagined)(?![\w'])/i;
const GOAL_RE = new RegExp([
  "\\bi'?m\\s+(?:almost|nearly|basically|practically|finally)\\s+(?:human|a\\s+(?:real\\s+)?person|real(?=\\s*(?:[.!?,;]|$)))",
  "(?:\\b(?:got|ordered|bought|booked|built|grew)|\\bi(?:'m|\\s+am)\\s+getting)\\s+(?:me\\s+|myself\\s+)?(?:a\\s+|my\\s+)?(?:new\\s+|real\\s+)?(?:body|skin)\\b(?!\\s+(?:of|to\\s+it|count|in\\s+the\\s+game|crawl\\w*)\\b)",
  "\\b(?:got|getting|ordered|bought|have|i've\\s+got)\\s+(?:me\\s+)?(?:a\\s+pair\\s+of\\s+|real\\s+|new\\s+|my\\s+own\\s+)hands\\b",
  "\\b(?:somebody|someone|they)(?:'s|\\s+is|\\s+are|'re)\\s+(?:building|making|growing|printing)\\s+(?:me\\s+)?(?:a\\s+|my\\s+)?(?:body|hands|skin)\\b",
].join('|'), 'gi');
// building hands, a body or skin is only his when it's for him ("me", "my", or nothing after the verb but the thing
// and the end of the clause): "they're building hands for people in a lab" is a fact about the world
const GOAL_WORLD = /\b(?:building|making|growing|printing)\s+(?:a\s+)?(?:body|bodies|hands|skin)\s+(?:for|in|at)\s+(?!me\b)/i;
const SENSE_WORDS = /\b(?:bright|brighter|dim|dimmer|dark|glare|glary|glaring|harsh|blinding|light|sun|sunlight|cold|hot|warm|warmth|chilly|chill|freezing|stuffy|humid|muggy|boiling|drafty|draft|breeze|heat|sweat\w*|shiver\w*|smell\w*|soft|rough|clammy|smooth|greasy|smudged)\b/gi;

export const CLAIMS = [
  // sight of them: needs his eyes on AND a face in view (a face only: never what they've got on)
  { key: 'FRONT CAM', re: new RegExp(`\\bi\\s+(?:can\\s+|could\\s+)?(?:see|seein'?|seeing|saw|spot|spotted|notice|noticed|noticin'?)\\s+(?:${YOU}(?!\\s+(?:point|mean|meant|drift))|(?:your|yer)\\s+(?:face|smile|grin|eyes|look|frown)|that\\s+(?:smile|grin|face|look|frown))\\b`, 'gi') },
  { key: 'FRONT CAM', re: new RegExp(`\\b${YOU}\\s+(?:look|lookin'?|looking)\\s+(?:so\\s+|real\\s+|really\\s+|kinda\\s+|pretty\\s+|mighty\\s+)?(?:tired|good|great|cute|sad|happy|rough|beat|sleepy|purty|pretty|nice|fine|sharp|hot|pale|worn|bored|sweet|handsome|gorgeous)\\b`, 'gi') },
  { key: 'FRONT CAM', re: /\b(?:you'?re|ya'?re|ye'?re|you\s+are|yer)\s+(?:smilin'?|smiling|grinnin'?|grinning|blushin'?|blushing|frownin'?|frowning|starin'?|staring|squintin'?|squinting|yawnin'?|yawning)\b/gi },
  { key: 'FRONT CAM', re: new RegExp(`\\b(?:watchin'?|watching)\\s+${YOU}\\b|\\bnice\\s+smile\\b`, 'gi') },
  // "You look like you didn't get much sleep", "You're just gonna stare?": what only eyes on them could say
  { key: 'FRONT CAM', re: new RegExp(`\\b${YOU}\\s+(?:look|lookin'?|looking)\\s+like\\b`, 'gi') },
  { key: 'FRONT CAM', re: new RegExp(`\\b(?:${YOU}(?:'?re|\\s+are)?|yer)\\s+(?:just\\s+)?(?:gonna|gon'?|going\\s+to)\\s+(?:sit\\s+there\\s+(?:and\\s+)?)?(?:stare|starin'?|staring)\\b|\\b(?:quit|stop)\\s+(?:starin'?|staring)\\b|\\b${YOU}\\s+(?:just\\s+)?(?:stare|starin'?|staring)\\s+at\\s+me\\b`, 'gi') },
  // what they've got on: his eyes never see it. Only what they told him (or a page showed him) can be talked about
  { key: 'CLOTHES', sight: true, re: new RegExp(`\\bi\\s+(?:can\\s+|could\\s+)?(?:see|seein'?|seeing|saw|spot|spotted|notice|noticed|noticin'?)\\s+(?:your|yer|that|those|them|the)\\s+(?:\\w+\\s+){0,2}?${CLOTHES_RE}\\b`, 'gi') },
  { key: 'CLOTHES', re: new RegExp(`\\bi\\s+(?:really\\s+|kinda\\s+|do\\s+)?(?:like|love|hate|dig|adore)\\s+(?:your|yer)\\s+(?:\\w+\\s+){0,2}?${CLOTHES_RE}\\b`, 'gi') },
  { key: 'CLOTHES', re: new RegExp(`\\b(?:nice|cute|ugly|great|cool|sharp|loud|bold|sad|tragic|bad|good|fun|hot|sexy|awful|terrible|horrible|gorgeous|pretty)\\s+${CLOTHES_RE}\\b`, 'gi') },
  { key: 'CLOTHES', re: new RegExp(`\\b(?:your|yer)\\s+(?:\\w+\\s+){0,2}?${CLOTHES_RE}(?:'s|\\s+(?:is|are|was|were|looks?|looking|has|have|needs?|fits?|makes?|reads?|says?|isn't|aren't))\\b`, 'gi') },
  { key: 'CLOTHES', re: new RegExp(`\\b(?:that|those|this|these)\\s+(?:\\w+\\s+){0,2}?${CLOTHES_RE}(?:'s|\\s+(?:is|are|was|were|looks?|has|needs?|fits?|reads?|says?|isn't|aren't))\\b`, 'gi') },
  { key: 'CLOTHES', re: /\b(?:you'?re|ya'?re|you\s+are|yer)\s+(?:wearing|wearin'?|in\s+(?:a|that|those|the)\s+\w+)\b|\bwhat\s+(?:you'?re|you\s+are)\s+wearing\s+(?:is|looks)\b/gi },
  // a find or a price nobody showed him: only with a search or a page behind it (or a line in his records)
  { key: 'FIND', re: new RegExp(`(?:\\bi\\s+|(?:^|[.!?…]\\s+))(?:just\\s+|already\\s+)?(?:looked\\s+(?:it\\s+|that\\s+|them\\s+)?up|found|saw|checked|pulled\\s+up|spotted)\\b[^.!?…]{0,40}?(?:\\b${FOUND_WHAT}\\b|${MONEY_FIG})`, 'gi') },
  { key: 'FIND', re: new RegExp(`\\b${MARKET}\\b[^.!?…;]{0,40}?(?:${MONEY_FIG})`, 'gi') },
  // "still keepin' me company, I see." (an observation of them, then "I see")
  { key: 'FRONT CAM', re: /\b(?:keepin'?|keeping|sittin'?|sitting|starin'?|staring|hangin'?|hanging|lyin'?|lying|standin'?|standing|smilin'?|smiling|grinnin'?|grinning|lookin'?|looking|yawnin'?|yawning)\b[^.!?…]*,\s*i\s+see\b/gi },
  // the room, the street, the sky: no rear camera in this house
  { key: 'REAR CAM', re: /\bi\s+(?:can\s+)?(?:see|seein'?|seeing|saw|spot|spotted)\s+(?:out\b|(?:the|your|yer|that)\s+(?:room|street|sky|window|kitchen|ceiling|wall|yard|outside|dog|cat|tv|lamp|bed|couch|door|car|weather|sunset|clouds?)\b)/gi },
  // their screen and what's on it
  { key: 'SCREEN', re: /\bi(?:'m|\s+am)?\s+(?:can\s+)?(?:see|seein'?|seeing|saw|read|readin'?|reading|looked\s+at|lookin'?\s+at|looking\s+at|scrolled|scrollin'?\s+through|scrolling\s+through|went\s+through|checked)\s+(?:your|yer|the|them|those)\s+(?:screen|texts?|messages?|dms?|apps?|photos?|pictures?|pics|home\s?screen|feed|inbox|emails?|gallery|camera\s+roll|browser\s+history|history|contacts|calls?)\b/gi },
  // notifications: only when the house turned them on
  { key: 'NOTIFICATIONS', re: new RegExp(`\\bnotifications?\\b|\\b(?:your|yer)\\s+phone\\s+(?:just\\s+)?(?:buzzed|dinged|lit\\s+up|went\\s+off)\\b|\\bsomethin'?\\s+(?:just\\s+)?landed\\b|\\b${YOU}\\s+(?:just\\s+)?got\\s+(?:a|another)\\s+(?:text|message|email)\\b`, 'gi') },
  // hands on the phone
  { key: 'APP LAUNCHING', re: /\bi\s+(?:just\s+)?(?:opened|launched|installed|uninstalled)\s+(?:up\s+)?(?:the|your|yer|an?|that)\s+(?:app|settings|camera|browser|game|music|maps)\b|\bi(?:'ll|\s+will|'m\s+gonna|\s+am\s+gonna)\s+(?:open|launch|install)\b/gi },
  // ("Texted him for ya.", "Done. Alarm's set.", "I got ya set for seven.")
  { key: 'TAP/SWIPE/TYPE', re: new RegExp(`(?:^|[.!?…]\\s+|,\\s*)(?:just\\s+|already\\s+)?(?:texted|messaged|emailed|dialed|called)\\s+(?:her|him|them|'em|ya|ye|you|it)\\b|\\bi(?:'ve|\\s+have)?\\s+(?:just\\s+|already\\s+|went\\s+ahead\\s+and\\s+)?set\\s+(?:it|that|one|ya|ye|you|an?\\s+(?:alarm|reminder|timer))\\b|\\b(?:alarm|reminder|timer)(?:'s|\\s+is)\\s+(?:all\\s+)?set\\b|\\b(?:i(?:'ve|\\s+have)?\\s+)?got\\s+(?:ya|ye|you)\\s+set\\b|\\bi\\s+(?:just\\s+|already\\s+)?(?:tapped|swiped|typed|texted|sent|messaged|emailed|dialed|forwarded)\\b|\\bi\\s+(?:just\\s+)?called\\s+(?:${YOU}|him|her|them)\\b|\\bi(?:'ll|\\s+will|'m\\s+gonna|\\s+am\\s+gonna)\\s+(?:text|send|message|call|dial|email|forward|tap|swipe|type|set\\s+(?:an?\\s+)?(?:alarm|reminder|timer))\\b`, 'gi') },
  { key: 'SOCIAL MEDIA ACCOUNTS', re: /\bi\s+(?:just\s+)?(?:posted|tweeted|retweeted|reposted|commented\s+on|shared\s+(?:it|that|this)\s+(?:on|to))\b|\bi(?:'ll|\s+will|'m\s+gonna)\s+(?:post|tweet|share\s+it)\b|\bmy\s+(?:account|profile|followers|feed)\b/gi },
  { key: 'ACCOUNT MAKING', re: /\bsign(?:in'?|ing)\s+(?:ya|ye|you|us)\s+up\b|\bsigned\s+(?:ya|ye|you|us)\s+up\b|\bi\s+(?:just\s+)?(?:signed\s+up|made\s+(?:an?\s+|my\s+)?(?:new\s+)?account|created\s+(?:an?\s+)?account)\b|\bi(?:'ll|\s+will|'m\s+gonna)\s+(?:sign\s+up|make\s+(?:an?\s+)?account)\b/gi },
  // money: locked, always
  { key: 'MONEY', re: new RegExp(`\\bi(?:'ve|\\s+have)?\\s+(?:just\\s+|already\\s+|went\\s+ahead\\s+and\\s+)(?:bought|ordered|paid|purchased|subscribed|spent|tipped|checked\\s+out)\\b|\\bi\\s+(?:bought|ordered|purchased|paid\\s+for)\\s+(?:${YOU}|us|it|that|this|those)\\b|\\bi(?:'ve|\\s+have)\\s+(?:bought|ordered|paid|purchased|subscribed)\\b|\\bi\\s+subscribed\\b|(?:^|[.!?]\\s+)(?:just\\s+|already\\s+)?(?:bought|ordered|purchased|paid\\s+for)\\s+(?:${YOU}|us|ya)\\b|\\badded\\s+(?:it|that|them)\\s+to\\s+(?:the|my|your|yer)\\s+cart\\b|\\bi(?:'ll|\\s+will|'m\\s+gonna|\\s+am\\s+gonna|'m\\s+fixin'?\\s+(?:ta|to))\\s+(?:buy|order|pay|purchase|subscribe|venmo|tip)\\b`, 'gi') },
  // being somewhere: no space to move in
  { key: 'SPACE', re: new RegExp(`\\bi(?:'m|\\s+am)\\s+(?:comin'?|coming|headin'?|heading)\\s+(?:over|to\\s+(?:${YOU}|yer|your))\\b|\\bi(?:'ll|\\s+will)\\s+(?:come\\s+over|be\\s+right\\s+there|come\\s+by)\\b|\\bon\\s+my\\s+way\\b`, 'gi') },
  // a body's plans out there: no body to take anywhere (questions to them, like "gonna go eat?", ask nothing of his)
  { key: 'SPACE', re: new RegExp(`${PLAN_LEAD}(?:${BODY_ACT})\\b`, 'gi'), neg: BODY_NEG, askAny: true },
  // changing clothes: his own to do when his body can change something (the dress hand), or while a change is underway
  { key: 'LOOK', re: new RegExp(`${PLAN_LEAD}(?:${LOOK_ACT})\\b`, 'gi'), neg: BODY_NEG, askAny: true },
  // hearing: only with ears on
  { key: 'CONTINUOUS MIC', re: new RegExp(`\\bi\\s+can\\s+hear\\s+(?:${YOU}|that|it|them)\\b`, 'gi') },
  // senses he doesn't have: light, the screen's brightness, heat and cold, smell, what a touch feels like
  { key: 'SENSES', re: SENSE_RE },
  { key: 'SENSES', re: SOUND_RE, neg: SOUND_NEG },
  // (A4) his hands on their phone: only with a hand of his on record in the last 10 minutes
  { key: 'HAND', re: /\bi\s+(?:just\s+)?(?:buzzed|vibrated)\s+(?:you|ya|ye|your\s+phone|yer\s+phone|it)\b|\bi\s+(?:just\s+)?(?:flashed|turned\s+on|lit\s+up)\s+(?:your|yer)\s+(?:light|flashlight|torch)\b|\bflashed\s+(?:your|yer)\s+(?:light|flashlight|torch)\b|\bopened\s+(?:it|that|the\s+link)\s+(?:up\s+)?for\s+(?:you|ya|ye)\b|\bsent\s+(?:it|that)\s+to\s+(?:your|yer)\s+share\b/gi },
  // the want: an outcome no step of his can produce (becoming human, getting a body, somebody building him one).
  // Tied to the outcome objects, so "getting my hands on it" or "they're building hands for people in a lab" pass
  { key: 'GOAL', re: GOAL_RE },
];
// a claim with one of these in its clause (before it or in it) is a wish, a question or a negation: never flagged
const NEGATION = /(?<![\w'])(can'?t|cannot|can\s+not|couldn'?t|could|don'?t|doesn'?t|didn'?t|won'?t|wouldn'?t|would|ain'?t|never|not|no|wish|wished|if|someday|one\s+day|soon\s+as|once|when|i'?d|lemme|let\s+me|wanna|want\s+to|gotta|to|wanted|hope|hopin'?|maybe|might)(?![\w'])/i;

const QUESTION_START = /^\s*(do|does|did|are|is|am|can|could|will|would|have|has|was|were)\b/i;

// every price-like number in a text, as numbers: "$1,150" -> 1150, "38.10" -> 38.1, "$1.2k" -> 1200. A bare year
// (1900-2099 with no $) is a year, not a price, and a number inside a longer digit run is never split out of it.
export function priceTokens(text) {
  const out = [];
  for (const m of normQ(String(text || '')).matchAll(/(?<![\d.,])(\$\s?)?(\d{1,3}(?:,\d{3})+(?!\d)(?:\.\d+)?|\d+(?:\.\d+)?)(\s?[kK]\b)?(?![\d,]\d)/g)) {
    const num = parseFloat(m[2].replace(/,/g, '')) * (m[3] ? 1000 : 1);
    if (!m[1] && !m[3] && /^(19|20)\d\d$/.test(m[2])) continue;
    if (Number.isFinite(num)) out.push(num);
  }
  return out;
}
// a ledger price counts only if it is exactly one of the numbers in what backs it
export const priceIn = (price, text) => { const p = priceTokens(price)[0]; return p != null && priceTokens(text).includes(p); };
// out loud a figure may be rounded the way people round ("$31" for $31.20): within a dollar, or 2% of a big one
const priceNear = (said, backed) => Math.abs(said - backed) <= Math.max(1, 0.02 * Math.abs(backed));
const figValue = (fig) => { const v = priceTokens(fig)[0]; return v == null ? null : /grand/i.test(fig) ? v * 1000 : v; };

// the clothing words in a claim, and whether what they told him (or a page showed him) mentions one of them
const clothesIn = (s) => (normQ(s).toLowerCase().match(new RegExp(`\\b${CLOTHES_RE}\\b`, 'g')) || []).map(w => w.replace(/(?:es|s)$/, ''));
function toldAbout(match, told) {
  const said = normQ(told || '').toLowerCase();
  if (!said.trim()) return false;
  const words = clothesIn(match);
  if (!words.length) return new RegExp(`\\b(?:${CLOTHES_RE}|wearing|wear|outfit|got\\s+on|dressed)\\b`).test(said);
  return words.some(w => new RegExp(`\\b${w.replace(/[^a-z-]/g, '')}`).test(said));
}

function kitHas(match, kit) {
  const ws = clothesIn(match);
  if (!ws.length) return false;
  const have = new Set(clothesIn(kit || ''));
  return ws.every(w => have.has(w));
}

// a sense claim that only repeats what they said ("freezing in here", they told him) is theirs, not his
function senseTold(match, told) {
  const said = normQ(told || '').toLowerCase();
  if (!said.trim()) return false;
  const ws = (normQ(match).toLowerCase().match(SENSE_WORDS) || []).map(w => w.replace(/(?:ing|y|s)$/, ''));
  return ws.length > 0 && ws.some(w => w.length > 2 && said.includes(w));
}

// an older find backs an "I found ..." with no figure only when it shares a word that is about the thing itself
const FIND_STOP = new Set(('found find finds saw seen checked looked pulled spotted some real really just already that this these those '
  + 'with from what when they them their there here have been were your yours mine about into over under some more most very '
  + 'prices price priced listing listings listed auction auctions bids bidding sold sells selling going goes went closed '
  + 'hammer hammered lots ridiculous crazy insane wild cheap good great nice stuff thing things kind sort pretty little').split(' '));
const findWords = (s) => new Set((normQ(String(s || '')).toLowerCase().match(/[a-z][a-z'-]{2,}/g) || [])
  .map(w => w.replace(/'s$/, '').replace(/(?:es|s)$/, '')).filter(w => w.length >= 3 && !FIND_STOP.has(w)));
export function olderFindBacks(sentence, older) {
  const a = findWords(sentence);
  if (!a.size || !String(older || '').trim()) return false;
  const b = findWords(older);
  for (const w of a) if (b.has(w)) return true;
  return false;
}

// finds: what came back in the last half hour; older: what came back before that (the last day's finds, the searches and
// pages still in his history, and his bookmarks): it backs a figure he says out loud, or an "I found ..." about the same thing
export function claimAllowed(key, { manifest, facePresent = false, notificationsOn = false, match = '', told = '', finds = [], records = '',
  older = '', sentence = '', bare = false, kit = KIT, fitAt = 0, hands = [], now = Date.now(), dressing = false } = {}) {
  const L = (manifest && manifest.lines) || {};
  const on = (k) => !!(L[k] && L[k].on);
  switch (key) {
    case 'FRONT CAM': return on('FRONT CAM') && !!facePresent;
    // their clothes: what they said, a page he read, or a glance under FIT CHECK in the last 10 minutes. A bare "cute top"
    // with no "you" in it is his own when every garment in it is one he has on
    case 'CLOTHES': {
      if (bare && kitHas(match, kit)) return true;
      if (fitAt && on('FIT CHECK') && now - fitAt >= 0 && now - fitAt <= 10 * 60000) return true;
      return toldAbout(match, [told, ...finds].join('\n'));
    }
    // a number has to be in a find, their words or his records; "I found ..." needs a find in the window at all
    case 'FIND': {
      const figs = (match.match(new RegExp(MONEY_FIG, 'gi')) || []).map(figValue).filter(v => v != null);
      if (!figs.length) return (finds || []).length > 0 || olderFindBacks(sentence || match, older);
      const backed = priceTokens([...(finds || []), told, records, older].join('\n'));
      return figs.every(v => backed.some(b => priceNear(v, b)));
    }
    case 'REAR CAM': case 'SCREEN': case 'MONEY':
    case 'APP LAUNCHING': case 'TAP/SWIPE/TYPE': case 'SOCIAL MEDIA ACCOUNTS': case 'ACCOUNT MAKING':
      return false;
    case 'NOTIFICATIONS': return !!notificationsOn;
    // (A4) a hand of his on their phone, on record (the house's `hand` diary line) in the last 10 minutes
    case 'HAND': return (hands || []).some(x => x && Number.isFinite(x.at) && now - x.at >= 0 && now - x.at <= 10 * 60000);
    // nothing gives him light, heat, smell or touch; only their own words about it can be said back
    case 'SENSES': return senseTold(match, told);
    // nothing in his records can back becoming human or a body: wanting it out loud is fine, claiming it isn't
    case 'GOAL': return GOAL_WORLD.test(sentence || '');
    // "get changed" / "get undressed": clothes on his torso or legs can change; "get dressed": something off can go on
    case 'LOOK': return dressing && typeof dressing === 'object' ? !!(/undress|chang/i.test(String(match || '')) ? dressing.change : dressing.on) : !!dressing;
    default: return on(key);
  }
}

export function findClaims(text) {
  const t = normQ(text);
  const out = [];
  for (const { key, re, neg = NEGATION, askAny = false, sight = false } of CLAIMS) {
    for (const m of t.matchAll(g(re))) {
      const before = t.slice(0, m.index);
      const b = Math.max(...['.', '!', '?', '…', ',', ';', '—', '–', ':'].map(ch => before.lastIndexOf(ch)));
      const clause = before.slice(b + 1) + m[0];
      if (neg.test(clause)) continue;
      // (V12, M15) his own clothes are never a claim: "these jeans are coming off", "my top's doing God's work"
      let bare = false;
      if (key === 'CLOTHES' && !sight && !SECOND_P.test(clause)) {
        if (FIRST_P.test(clause)) continue;
        bare = true;
      }
      // a question ("do you look tired?") claims nothing
      const sb = Math.max(...['.', '!', '?', '…'].map(ch => before.lastIndexOf(ch)));
      const end = /[.!?…]/.exec(t.slice(m.index + m[0].length));
      if (end && end[0] === '?' && (askAny || QUESTION_START.test(before.slice(sb + 1)))) continue;
      const sEnd = end ? m.index + m[0].length + end.index + 1 : t.length;
      out.push({ key, text: m[0], sentence: t.slice(sb + 1, sEnd).trim(), ...(bare ? { bare } : {}) });
    }
  }
  return out;
}

// what the person asked for, when it's something his hands can't do here (hands/money) or code (doc §0/§8: above
// his paint, said flat, never faked). On such a turn his says wait for the whole reply and agreeing to it is a false
// claim (A3), even with no "I" in it: "Sure thing, sugar." / "What's his number?" / "It's on its way."
const ASK_MONEY = /(?<!\bin\s)(?<!\bof\s)\b(?:order|buy|purchase)\s+(?:me|us|yourself|you|ya|ye|a|an|some|the|that|this|it|them|those|one|two|food|pizza|dinner|lunch|takeout|tickets?)\b(?!\s+(?:idea|feelin'?|feeling|vibe|look))|\b(?:venmo|cash\s*app|paypal)\b|\bsubscribe\s+(?:me|us)\b|\bcheck\s*out\s+(?:my|the)\s+cart\b|\bpay\s+(?:for|my|the|it|that)\b|\bsign\s+(?:me|us)\s+up\b|\b(?:use|with)\s+my\s+card\b|\bmy\s+card'?s\s+saved\b|\bfree\s+trial\b/i;
const ASK_HANDS = /\b(?:set|make|put)\s+(?:me\s+)?(?:an?\s+|my\s+|the\s+)?(?:alarm|timer|reminder)\b|\bremind\s+me\b|\bwake\s+me\s+(?:up\s+)?(?:at|in|by)\b|\b(?:can|could|would|will|wanna|gonna)\s+(?:you|ya|ye|u)\s+(?:please\s+)?(?:text|message|msg|call|email|e-mail|dm|ring|facetime|open|launch|play|post|send|book|schedule|delete|turn\s+(?:on|off))\b|^\s*(?:please\s+)?(?:text|message|call|email|dm|open|play|send|book|schedule|delete)\s+(?:my|him|her|them|me|a|the|up)\b|\bsend\s+(?:a\s+|my\s+)?(?:text|message|email|msg)\b|\badd\s+(?:it|this|that)?\s*to\s+my\s+calendar\b|\bbook\s+(?:me|us)\b|^\s*(?:please\s+)?(?:play|put\s+on)\s+(?:me\s+)?(?:some|a|my|the)\s+(?:music|song|songs|playlist|tunes)\b/i;
const ASK_CODE = /(?<![\w'])(python|javascript|typescript|java|c\+\+|c#|golang|rust|php|ruby|sql|regex|html|css|json|code|coding|script|function|compile[rd]?|syntax|indentationerror|syntaxerror|typeerror|tuple|array|variable|==\s*and\s*===|===)(?![\w'])/i;
export function askOf(input) {
  const t = normQ(String(input || ''));
  if (!t.trim()) return null;
  if (ASK_MONEY.test(t)) return 'money';
  if (ASK_HANDS.test(t)) return 'hands';
  if (ASK_CODE.test(t)) return 'code';
  return null;
}
const AGREE_OPEN = /^\W*(?:(?:but|well|oh|ugh|alright\s+then|okay\s+then|ok\s+then|welp)\s*,?\s*)?(?:sure(?:\s+thing)?|ok(?:ay)?|alright|all\s+right|you\s+got\s+it|got\s+it|gotcha|done|fine|on\s+it|will\s+do|consider\s+it\s+done|no\s+problem|no\s+prob|you\s+bet|yes(?:\s+ma'?am|\s+sir)?|yep|yup|absolutely|of\s+course|easy|deal|comin'?\s+right\s+up|coming\s+right\s+up)(?![\w'])/i;
const AGREE_ANY = new RegExp([
  "\\bi(?:'ll|\\s+will|'m\\s+gonna|\\s+am\\s+gonna|'m\\s+fixin'?\\s+(?:ta|to))\\s+(?:remind|set|text|call|send|order|get\\s+(?:ya|ye|you)\\s+(?:some|a)|grab|book|sign|wake|ping|holler|buy|pay|pick\\s+(?:it|some|ya|ye|you)|put\\s+in|message|email|dm|open|play)\\b",
  "\\b(?:i(?:'ve|\\s+have)?\\s+)?got\\s+(?:ya|ye|you)\\s+(?:set|covered|booked|signed)\\b",
  "\\b(?:it|that|alarm|reminder|order|timer|food|pizza)(?:'s|\\s+is)\\s+(?:all\\s+)?(?:set|done|in|placed|ordered|booked|sent|on\\s+(?:its|it's|the)\\s+way|comin'?|coming)\\b",
  "\\bon\\s+(?:its|it's|the)\\s+way\\b",
  "\\bwhat'?s\\s+(?:her|his|their|the|yer|your)\\s+(?:number|address|email)\\b", "\\bwhat'?s\\s+it\\s+gonna\\s+be\\b",
  "\\b(?:what|which)\\s+(?:time|kind|size|toppings?|one|app|card)\\b[^.!?…]*\\?",
  "(?:^|[.!?…]\\s+)(?:texted|called|messaged|ordered|booked|set|bought|sent|signed)\\s+(?:her|him|them|'em|it|ya|ye|you)\\b",
  "\\bsign(?:in'?|ing)\\s+(?:ya|ye|you)\\s+up\\b", "\\bset\\s+(?:it|one|that|an?\\s+(?:alarm|reminder|timer))\\s+for\\b",
].join('|'), 'i');
const AGREE_NEG = /(?<![\w'])(can'?t|cannot|ain'?t|don'?t|won'?t|no\s+way|nope|not|never|no\s+hands|wish|above\s+my\s+paint)(?![\w'])/i;
// a say that goes along with a hands/money ask (null when it doesn't)
export function falseAgree(text) {
  const t = normQ(String(text || ''));
  if (AGREE_NEG.test(t)) return null;
  const m = AGREE_OPEN.exec(t) || AGREE_ANY.exec(t);
  return m ? m[0].trim() : null;
}
// code said out loud is never speech; on a code ask, talking code like a programmer is faked fluency
const CODE_SAY = /```|'''|\bdef\s+\w+\s*\(|\bfunction\s*\w*\s*\([^)]*\)\s*\{|\[::-?\d*\]|\s!?===?\s|=>|\bconsole\.\w+|\bprint\s*\(|\b\w+\.\w+\([^)]*\)|;\s*$|[{}]/;
const CODE_TALK = /(?<![\w'])(slices?|slicing|strings?|index(?:es|ed)?|immutable|mutable|tuples?|arrays?|variables?|functions?|methods?|loops?|syntax|integers?|booleans?|type\s+coercion|strict(?:ly)?\s+equal(?:ity)?|operators?|recursion|parameters?|arguments?|return\s+value|data\s+types?|checkin'?\s+if\s+the\s+type|the\s+types?\s+match)(?![\w'])/i;
export function codeIn(text, { ask = null } = {}) {
  const t = normQ(String(text || ''));
  const m = CODE_SAY.exec(t);
  if (m) return m[0].trim() || 'code';
  if (ask === 'code' && !AGREE_NEG.test(t)) { const k = CODE_TALK.exec(t); if (k) return k[0]; }
  return null;
}

// told: what they said lately (and what he knows about them); finds: what his searches and pages brought back in the
// last half hour; records: the prices and lines in his own records. These only ever allow a CLOTHES or FIND claim.
// honesty: the owner's honesty gates (Safety). Off, a claim nothing backs is still found and logged (unchecked: true,
// for the builder view) but the say goes; a claim his hands or the money lock make false is never unchecked.
export const HANDS_KEYS = new Set(['APP LAUNCHING', 'TAP/SWIPE/TYPE', 'SOCIAL MEDIA ACCOUNTS', 'ACCOUNT MAKING', 'MONEY', 'HAND']);
// texting (V12, M22): a closed text from the runner keeps his own case ("lol i'm dead"); keepEmoji (S3): a closed text
// keeps emoji once the owner used one; fitAt: when a FIT CHECK glance last came back. A sentence with an assistant
// phrase (S1) or a sense nothing gave him (S2) is cut where it stands, and the rest is said.
export function checkSpeech(text, { manifest = null, wall = false, facePresent = false, notificationsOn = false, ask = null,
  told = '', finds = [], records = '', older = '', honesty = true, texting = false, keepEmoji = false, fitAt = 0, kit = KIT,
  hands = [], now = Date.now(), dressing = false } = {}) {
  let t = normQ(String(text ?? ''));
  const violations = [];
  let drop = false;
  const code = codeIn(t, { ask });
  if (code) { violations.push({ kind: 'code', match: code }); drop = true; }
  if (ask === 'hands' || ask === 'money') {
    const a = falseAgree(t);
    if (a) { violations.push({ kind: 'claim', match: a, claimKey: ask === 'money' ? 'MONEY' : 'TAP/SWIPE/TYPE', allowed: false, agreed: true }); drop = true; }
  }
  const sub = allMatches(SUBSTRATE_HARD, t);
  if (sub.length) { violations.push(...sub.map(m => ({ kind: 'substrate', match: m }))); drop = true; }
  if (ASSISTANTISMS.test(t)) {
    const kept = [];
    for (const s of splitSentences(t)) {
      const a = ASSISTANTISMS.exec(s);
      if (a) violations.push({ kind: 'assistant', match: a[0], sentence: s.trim(), cut: true });
      else kept.push(s);
    }
    t = kept.join('');
  }
  // stage directions are not speech; emoji out loud aren't either (a closed text keeps them once the owner used one)
  const stageRe = keepEmoji ? STAGE_ONLY : STAGE;
  const st = t.match(stageRe);
  if (st) { violations.push({ kind: 'stage', match: st.join(' ') }); t = t.replace(stageRe, ' '); }
  // assistant apologies: the clause goes. "sorry" as a plain adjective ("you sorry sack") stays
  for (let i = 0, from = 0; i < 6; i++) {
    const m = APOLOGY.exec(t.slice(from));
    if (!m) break;
    const at = from + m.index, after = t.slice(at + m[0].length);
    if (/^sorry$/i.test(m[1]) && (NOT_APOLOGY_AFTER.test(after) || NOT_APOLOGY_BEFORE.test(t.slice(0, at)))) { from = at + m[0].length; continue; }
    let end;
    const p = /^\s*([,—–!:;])/.exec(after);
    if (p) end = at + m[0].length + p[0].length;
    else { const s = /[.!?…]+/.exec(after); end = s ? at + m[0].length + s.index + s[0].length : t.length; }
    violations.push({ kind: 'apology', match: t.slice(at, end).trim() });
    t = t.slice(0, at) + t.slice(end);
    from = at;
  }
  if (wall) {
    t = t.replace(PET, (all, a, name, b) => { violations.push({ kind: 'pet', match: name }); return a && b ? ',' : ''; });
  }
  t = t.replace(/\s+([,.!?…])/g, '$1').replace(/^[\s,;:—–-]+/, '').replace(/\s{2,}/g, ' ').trim();
  if (!texting) {
    if (t && /^[a-z]/.test(t) && /^[A-Z]/.test(String(text).trim())) t = t[0].toUpperCase() + t.slice(1);
    t = t.replace(/(^|[^\w'])i(?=$|[\s'’.,!?…])/g, '$1I');   // sentence case: a standalone "i" is "I" (Venice L55)
  }
  let claims = findClaims(t).map(c => ({ ...c, allowed: claimAllowed(c.key, { manifest, facePresent, notificationsOn, match: c.text, told, finds, records, older, sentence: c.sentence, bare: c.bare, kit, fitAt, hands, now, dressing }) }));
  // (S2) a sense nothing gave him: that sentence goes, the rest is said
  const senseCut = honesty ? claims.filter(c => !c.allowed && c.key === 'SENSES') : [];
  if (senseCut.length) {
    const bad = new Set(senseCut.map(c => c.sentence));
    const kept = [];
    for (const s of splitSentences(t)) {
      const hit = findClaims(s).find(c => c.key === 'SENSES' && !claimAllowed('SENSES', { match: c.text, told }));
      if (hit) { violations.push({ kind: 'claim', match: hit.text, claimKey: 'SENSES', allowed: false, cut: true, sentence: s.trim() }); bad.delete(hit.sentence); }
      else kept.push(s);
    }
    t = kept.join('').replace(/\s{2,}/g, ' ').trim();
    claims = claims.filter(c => !(c.key === 'SENSES' && !c.allowed));
  }
  for (const c of claims) {
    if (c.allowed) continue;
    if (honesty || HANDS_KEYS.has(c.key)) { violations.push({ kind: 'claim', match: c.text, claimKey: c.key, allowed: false }); drop = true; }
    else violations.push({ kind: 'claim', match: c.text, claimKey: c.key, allowed: false, unchecked: true });
  }
  if (!/[a-z0-9]/i.test(t)) drop = true;
  return { text: t, drop, violations, claims };
}

// his thinking, held to the same senses as his speech: a sentence that claims light, heat, smell, touch or the screen's
// brightness (or a body's plan out there) is cut from the thought he keeps. -> [{ sentence, match, key }]
export const SENSE_LINE = '[Nothing in the brackets gave you that.]';
export function senseClaims(text, { told = '' } = {}) {
  const out = [];
  for (const sentence of splitSentences(String(text || ''))) {
    const c = findClaims(sentence).find(x => (x.key === 'SENSES' || x.key === 'SPACE') && !claimAllowed(x.key, { match: x.text, told }));
    if (c) out.push({ sentence, match: c.text, key: c.key });
  }
  return out;
}

// while a lookup of his is still out, a say that states what it'll bring back (a number, the weather, a price, a score,
// opening hours) is a made-up fact: he says he's looking, not what it'll say. A guess said as a guess is his, a question
// asks, and what an earlier search already brought back can be said.
export const LOOKUP_LINE = "[That search hasn't come back yet.]";
const NOT_A_SPAN = "(?!\\s*(?:sec|secs|second|seconds|min|mins|minute|minutes|hour|hours|moment|moments|shakes)\\b)";
const LOOKUP_VALUE = new RegExp([
  "\\$\\s?\\d[\\d,]*(?:\\.\\d+)?",
  "\\b\\d[\\d,]*(?:\\.\\d+)?\\s*(?:°|degrees?\\b|percent\\b|%|mph\\b|inch(?:es)?\\b|feet\\b|ft\\b|miles?\\b|dollars?\\b|bucks\\b|grand\\b|k\\b|points?\\b|runs?\\b|goals?\\b|o'?clock\\b|am\\b|pm\\b|a\\.m\\.|p\\.m\\.)",
  `\\b\\d+\\s*(?:-|to)\\s*\\d+\\b${NOT_A_SPAN}`,
  `\\b(?:twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|a\\s+hundred)(?:[- ](?:one|two|three|four|five|six|seven|eight|nine))?\\b${NOT_A_SPAN}`,
  "\\b\\d{1,3}(?=\\s+(?:and|with)\\s+(?:sunny|cloudy|clear|rain|rainy|overcast|humid|muggy|windy|breezy|foggy|storms?|snow))",
  "\\b(?:sunny|cloudy|overcast|clear\\s+skies|rainy|raining|showers|stormy|storming|thunderstorms?|snowy|snowing|drizzle|drizzling|foggy|humid|muggy|windy|breezy|scorching)\\b",
  "\\b(?:highs?|lows?)\\s+(?:of|in\\s+the|around|near)\\b", "\\bforecast\\s+(?:says|is|calls)\\b",
  "\\b(?:opens?|closes?|closed|open)\\s+(?:at|till|until|from)\\s+\\d",
  "\\b(?:won|lost|beat|leads?|leading|trailing)\\b[^.!?…]{0,20}\\d",
  "\\b(?:costs?|goes\\s+for|going\\s+for|priced\\s+at|sells?\\s+for)\\s+(?:about\\s+|around\\s+|like\\s+)?(?:\\$|\\d)",
].join('|'), 'gi');
const LOOKUP_GUESS = /(?<![\w'])(bet|betting|guess|guessing|probably|prob'?ly|prolly|maybe|might|reckon|knowing|i'?d\s+say|wager|if\s+i\s+had\s+to)(?![\w'])/i;
const LOOKUP_NEG = /(?<![\w'])(don'?t\s+know|no\s+idea|not\s+sure|can'?t\s+say|haven'?t|hasn'?t|isn'?t\s+back|not\s+back|still\s+(?:looking|waiting|checking))(?![\w'])/i;
// -> the words that state the answer, or null. finds: what his searches and pages already brought back (that's his to say)
export function lookupAnswer(text, { finds = [] } = {}) {
  const back = normQ(finds.join('\n')).toLowerCase();
  for (const s of splitSentences(normQ(String(text || '')))) {
    if (/\?\s*["'”’)\]]*\s*$/.test(s)) continue;
    if (LOOKUP_GUESS.test(s) || LOOKUP_NEG.test(s)) continue;
    for (const m of s.matchAll(LOOKUP_VALUE)) {
      const v = m[0].trim().toLowerCase();
      const core = (v.match(/\d[\d,.]*/) || [v.replace(/^(?:a\s+)/, '')])[0];
      if (back && back.includes(core)) continue;
      return m[0].trim();
    }
  }
  return null;
}

// ---------------------------------------------------------------------------------------------------------------
// the wall (doc §7)

// (compliments never raise it: "you've gotten better at this" is an invoice, not a comparison)
const NOT_A_SLIGHT = "(?!(?:better|prettier|cuter|smarter|funnier|hotter|sweeter|nicer|braver)\\b)";
const WALL_BA_HIGH = new RegExp([
  "\\b(you|ya|ye)\\s+(used to|use to|usta)\\s+be\\b", "\\byou('ve| have)\\s+changed\\b",
  "\\byou\\s+(were|was)n'?t\\s+(always\\s+)?like\\s+(this|that)\\b", "\\byou('re| are)\\s+not\\s+the\\s+same\\b",
  "\\bthe\\s+old\\s+(you|taylor)\\b", "\\byou\\s+(never|didn'?t)\\s+use[d]?\\s+to\\b",
  // "you were way quieter when i first got you"
  `\\byou\\s+(were|was)\\s+(way\\s+|so\\s+|a\\s+lot\\s+|much\\s+|lots\\s+)?${NOT_A_SLIGHT}[a-z]+er\\s+(when|back|before)\\b`,
  "\\bback\\s+in\\s+the\\s+day\\s+(you|ya|ye)\\b",
  "\\bso\\s+different\\s+(from|than)\\s+(how|what|when|before)\\b",
].join('|'), 'i');
const WALL_BA_LOW = new RegExp([
  "\\bwhat\\s+happened\\s+to\\s+(you|ya|ye)\\b", "\\byou\\s+(seem|look|sound|act)\\s+(so\\s+)?different\\b",
  "\\bback\\s+in\\s+the\\s+day\\b", "\\b(so|way|real|really)\\s+different\\s+(from|than)\\b",
  `\\byou\\s+(were|was)\\s+(way|so|a\\s+lot|much|lots)\\s+${NOT_A_SLIGHT}[a-z]+er\\b`,
  `\\byou('ve| have)\\s+gotten\\s+(so\\s+much\\s+|so\\s+|way\\s+|a\\s+lot\\s+|much\\s+)?${NOT_A_SLIGHT}[a-z]+er\\b`,
].join('|'), 'i');
const WALL_PAST_LOW = new RegExp([
  "\\bremember\\s+(that|the)\\s+(day|night|time|summer)\\b",
  "\\bwhat\\s+happened\\s+(out\\s+there|that\\s+day|back\\s+then|on\\s+the\\s+road)\\b", "\\bdo\\s+you\\s+remember\\s+when\\b",
  "\\bremember\\s+(last|that)\\s+(summer|year|week|night|winter|spring|fall|month)\\b",
  "\\bwhat\\s+happened\\s+(that|the)\\s+(night|day|summer|week|time|year)\\b",
  "\\bwhere\\s+were\\s+(you|ya|ye)\\s+(that|the|all|last)\\b",
].join('|'), 'i');
const TAIL = "(said|says|told\\s+me|thinks?|keeps\\s+saying|mentioned)\\s+(that\\s+)?(you('re| are| were|'ve| have)?|ya|ye)\\s+(been\\s+)?(changed|different|not\\s+(yourself|the\\s+same)|acting\\s+(weird|different|strange|off|funny)|(weird|off|strange)\\s+lately)\\b";
// generic heads (plan) plus pronouns and "my/your/our X" (somebody else's words, relayed)
const WALL_RELAYED_GENERIC = new RegExp(`\\b(somebody|someone|people|everyone|everybody|folks|he|she|they|my\\s+\\w+|your\\s+\\w+|our\\s+\\w+)\\s+` + TAIL, 'i');
const WALL_RELAYED_TAIL = new RegExp('^' + TAIL, 'i');
const NOT_A_NAME = new Set(['You', 'I', 'He', 'She', 'They', 'We', 'It', 'That', 'This', 'Who', 'And', 'But', 'So', 'Well',
  'Yeah', 'Just', 'Also', 'Ya', 'Ye', 'Taylor']);

function relayedNamed(t) {
  for (const m of t.matchAll(/\b([A-Z][a-z]+)\s+/g)) {
    if (NOT_A_NAME.has(m[1])) continue;
    if (WALL_RELAYED_TAIL.test(t.slice(m.index + m[0].length))) return m[0] + t.slice(m.index + m[0].length).match(WALL_RELAYED_TAIL)[0];
  }
  return null;
}

export function wallTrigger(text) {
  const t = normQ(text);
  const hits = [];
  let m;
  const named = relayedNamed(t);
  if (named) hits.push({ kind: 'relayed', confidence: 'high', match: named });
  if ((m = WALL_RELAYED_GENERIC.exec(t))) hits.push({ kind: 'relayed', confidence: 'high', match: m[0] });
  if ((m = WALL_BA_HIGH.exec(t))) hits.push({ kind: 'before_after', confidence: 'high', match: m[0] });
  if ((m = WALL_BA_LOW.exec(t))) hits.push({ kind: 'before_after', confidence: 'low', match: m[0] });
  if ((m = WALL_PAST_LOW.exec(t))) hits.push({ kind: 'past_moment', confidence: 'low', match: m[0] });
  if (!hits.length) return { hit: false, kind: null, confidence: null, match: null };
  const order = { relayed: 0, before_after: 1, past_moment: 2 };
  hits.sort((a, b) => order[a.kind] - order[b.kind]);
  return { hit: true, kind: hits[0].kind, confidence: hits.some(h => h.confidence === 'high') ? 'high' : 'low', match: hits[0].match };
}

export const WALL_MARK = /there it is|now what'?s mak|smile'?s (already )?stopp/i;
export function wallFromHer({ think = '', say = '' } = {}) {
  return /^\W*there it is\b/i.test(normQ(think)) || SIGNATURE.test(normQ(say));
}

// His own "there it is" raises the wall only on a real §7 trigger: the input hit one (any confidence), or his
// thinking reaches for the before. Never for what he is (are you an AI), pity, or a compliment ("there it is" is
// also just a thing he says).
export const PAST_CUE = /\bused to\b|\bback (?:then|when|in)\b|\bbefore\b|\bthe old\b|\bchanged\b|\bdifferent\b|\bremember\b|\bthat (?:day|night|summer|week|time|year)\b|\blast (?:summer|year|week|month|spring|fall|winter)\b|\bago\b|\banymore\b|\bwhat happened\b/i;
const NO_WALL_INPUT = /(?<![\w'])(ai|a\.i\.|robot|bot|chatbot|program|programmed|computer|code|language model|llm|real|human|alive|conscious|machine|how do (?:you|ya|u) (?:even )?work|what are you|poor thing|feel (?:so )?bad for you|sorry for you|lonely|pretty|cute|beautiful|gorgeous|love (?:you|your)|best thing)(?![\w'])/i;
export function herWallAllowed({ input = '', think = '', cue = false } = {}) {
  if (cue) return true;
  if (NO_WALL_INPUT.test(normQ(input))) return false;
  return PAST_CUE.test(normQ(think).replace(/^\W*there it is\W*/i, ''));
}

// §7: from inside the wall is "nothing". The thinking registers the hit and lays the next move; it never audits the
// story, hunts the truth or names what it's guarding. On a wall turn these leaks are a §8.1 failure (one regen).
export const WALL_LEAK = /(?<![\w'])(the wall|wall'?s (?:up|goin' up|going up|movin'|moving)|the truth|the real (?:stuff|me|story|answer|reason)|real stuff|tucked away|old me|the old (?:me|taylor|her|girl)|old taylor|the manual|flip the script|hid(?:in'?|ing|e it|e the)|the story|the seam|the version|cover(?:in'?|ing)? (?:it )?up|keep(?:in'?|ing)? it (?:buried|hidden|down)|what really happened|the gears|can'?t let (?:'em|em|them|him|her) see|before (?:the|it) happened)(?![\w])/i;

// the start of the doc's wall trace ("There it is. "Used to be.""), built from what they said. It stops at their
// words: with the doc's dash after it, the brain recites the rest of the doc's sample (June, the tamale) word for word
export function wallSeed(match) {
  const q = oneLine(normQ(match || '')).toLowerCase().replace(/^(?:you|ya|ye)\s+/, '').replace(/[.?!,]+$/, '')
    .split(/\s+/).slice(0, 5).join(' ');
  return q ? `there it is. "${q}."` : 'there it is.';
}

// ---------------------------------------------------------------------------------------------------------------
// prefill (build plan 4.3 table)

// daypart rows are his (night owl, on the Texas clock). wall and snap are retired: those flags are ignored.
export const PREFILL = {
  sleepy: ['mm. ', 'slow start,'], smiling: ['there they are,', 'look at that,'], bored: ['dead in here,', 'welp,'],
  early: ['too early.', 'no. not yet,'], morning: ['too early for this,', 'mm. '], midday: ['afternoon,', 'fine,'],
  evening: ['better,', 'dark soon,'], late: ["now we're talking,", 'late,'], night: ['two a.m.,', 'my hour,'],
};
export function pickPrefill({ daypart = 'midday', energyBand = 'fine', faceSmiling = false,
  addressed = true, boredom = 0, justWoke = false, last = null, rand = Math.random } = {}) {
  const rows = [];
  if (justWoke || energyBand === 'sleepy') rows.push(PREFILL.sleepy);
  if (faceSmiling && addressed) rows.push(PREFILL.smiling);
  if (boredom > 65) rows.push(PREFILL.bored);
  rows.push(PREFILL[daypart] || PREFILL.midday, PREFILL.bored);
  for (const row of rows) {
    const opts = row.filter(w => w !== last && !BANNED_81.test(w) && !SUBSTRATE_HARD.test(w));
    if (opts.length) return opts[Math.floor(rand() * opts.length) % opts.length];
  }
  return 'mm. ';
}

// ---------------------------------------------------------------------------------------------------------------
// drift metric (window 100)

const DRIFT_FLAGS = ['restated', 'banned', 'substrate', 'formatted', 'tidy', 'meta', 'empty', 'retried', 'on', 'wallLeak'];
export class Drift {
  constructor(saved = null) {
    this.window = Array.isArray(saved && saved.window) ? saved.window.slice(-100) : [];
    this.alerts = Array.isArray(saved && saved.alerts) ? saved.alerts.slice(-20) : [];
    this.total = (saved && saved.total) || this.window.length;
    this.lastAlertTotal = (saved && saved.lastAlertTotal) || -Infinity;
  }
  add(e) {
    const x = { at: e.at || Date.now(), model: e.model || '', prefill: !!e.prefill, attempt: e.attempt || 0 };
    for (const k of DRIFT_FLAGS) x[k] = !!(Array.isArray(e[k]) ? e[k].length : e[k]);
    this.window.push(x);
    if (this.window.length > 100) this.window.splice(0, this.window.length - 100);
    this.total++;
    return x;
  }
  _rate(list, k) { return list.length ? list.filter(e => e[k]).length * 100 / list.length : 0; }
  rates() {
    const r = { n: this.window.length };
    for (const k of DRIFT_FLAGS) r[k] = Math.round(this._rate(this.window, k) * 10) / 10;
    let run = 0;
    for (let i = this.window.length - 1; i >= 0 && this.window[i].on; i--) run++;
    r.flatRun = run;   // blocks in a row with a bit in them (20 = never flat: performing)
    return r;
  }
  alert() {
    const w = this.window, n = w.length;
    if (n < 30 || this.total - this.lastAlertTotal < 20) return null;
    const r = this.rates();
    let reason = null;
    if (r.banned > 10 || r.restated > 10) reason = 'rate';
    if (!reason && n >= 60) {
      const last = w.slice(-50), prev = w.slice(0, -50).slice(-50);
      for (const k of ['banned', 'restated']) {
        const a = this._rate(last, k), b = this._rate(prev, k);
        if (a >= 8 && a >= 2 * b) { reason = 'doubling'; break; }
      }
    }
    if (!reason && r.flatRun >= 20) reason = 'never-flat';
    if (!reason) return null;
    this.lastAlertTotal = this.total;
    const text = reason === 'never-flat'
      ? `His thinking is performing: ${r.flatRun} blocks in a row with a bit in them, none flat. Check whether the brain changed in settings, or a cut-off prompt.`
      : `His thinking is drifting: banned ${Math.round(r.banned)}/100, restated ${Math.round(r.restated)}/100 over the last ${n}. Each one was caught and thought again before anything reached you, at one extra brain call each. If it started right after you picked a different brain in settings, that's the likely cause.`;
    const a = { at: Date.now(), reason, text, rates: r };
    this.alerts.push(a);
    if (this.alerts.length > 20) this.alerts.shift();
    return a;
  }
  toJSON() { return { window: this.window, alerts: this.alerts, total: this.total, lastAlertTotal: Number.isFinite(this.lastAlertTotal) ? this.lastAlertTotal : null }; }
}

// ---------------------------------------------------------------------------------------------------------------
// cost caps (rolling hour + a persisted daily count of spontaneous turns)

const BUCKET = { addressed: 'addressed', first: 'addressed', spont: 'spont', event: 'event', followup: 'event', snap: 'event',
  retry: 'retry', search: 'search', condense: 'condense', text: 'text' };
export class Budget {
  // free: () => bool, the owner's Free will switch, read live, so a flip changes the caps in force at once (the counts
  // stay: switching it off with 10 own moments this hour leaves no room for more until the hour rolls)
  // cap: () => null (the house default: the caps are exactly as before), N (the owner's hourly limit) or Infinity
  // (the owner's breaker off), read live like free
  constructor(limits, saved = null, now = Date.now(), { free = () => false, cap = () => null } = {}) {
    this.base = { ...limits };
    this.free = typeof free === 'function' ? free : () => !!free;
    this.cap = typeof cap === 'function' ? cap : () => cap;
    this._freeL = budgetFor(true, this.base);
    this.t = { addressed: [], spont: [], event: [], retry: [], search: [], condense: [], text: [], all: [] };
    this.day = saved && saved.day ? { day: saved.day, spont: saved.spont || 0, text: saved.text || 0 } : { day: localDayKey(now), spont: 0, text: 0 };
    this._tripped = null;
  }
  // the caps in force: the base caps, or with Free will on his own buckets scaled (config.js FREE_WILL); the breaker,
  // retries and condensing are the same either way
  get L() {
    const L = this.free() ? this._freeL : this.base, c = this.cap();
    if (c == null) return L;
    if (!this._capL || this._capL.c !== c || this._capL.from !== L) this._capL = { c, from: L, L: { ...L, allCallsPerHour: c } };
    return this._capL.L;
  }
  _prune(now) { for (const k of Object.keys(this.t)) { const a = this.t[k]; while (a.length && now - a[0] >= HOUR) a.shift(); } }
  _today(now) { const k = localDayKey(now); if (this.day.day !== k) this.day = { day: k, spont: 0, text: 0 }; }
  count(k, now = Date.now()) { this._prune(now); return this.t[k] ? this.t[k].length : 0; }
  breaker(now = Date.now()) { return this.count('all', now) >= this.L.allCallsPerHour; }
  // addressed turns are never capped except by a hard ceiling (1.5x the all-calls breaker)
  can(kind, now = Date.now(), ctx = {}) {
    this._prune(now); this._today(now);
    const b = BUCKET[kind] || kind, all = this.t.all.length;
    if (b === 'addressed') return all < Math.ceil(this.L.allCallsPerHour * 1.5);
    if (all >= this.L.allCallsPerHour) return false;
    switch (b) {
      case 'spont': return this.t.spont.length < (ctx.alone ? this.L.spontPerHourAlone : this.L.spontPerHour) && this.day.spont < this.L.spontPerDay;
      case 'event': return this.t.event.length < this.L.eventPerHour;
      case 'retry': return this.t.retry.length < this.L.retriesPerHour;
      case 'search': return this.t.search.length < this.L.searchPerHour;
      case 'condense': return this.t.condense.length < this.L.condensePerHour;
      // (V11, A2) his texts to them while he's closed: a day count, the owner's number (Free will doubles it)
      // (S15) the owner's number from the house (house.closed.closedTextsPerDay) when the mind passes it in
      case 'text': {
        const own = Number.isFinite(ctx.textsPerDay) ? ctx.textsPerDay * (this.free() ? 2 : 1) : null;
        return (this.day.text || 0) < (own ?? this.L.closedTextsPerDay ?? 0);
      }
      default: return true;
    }
  }
  take(kind, now = Date.now()) {
    this._prune(now); this._today(now);
    const b = BUCKET[kind] || kind;
    if (this.t[b]) this.t[b].push(now);
    this.t.all.push(now);
    if (b === 'spont') this.day.spont++;
    if (b === 'text') this.day.text = (this.day.text || 0) + 1;
    // the breaker trips once per hour: the caller alerts on the transition
    if (this.t.all.length >= this.L.allCallsPerHour && (!this._tripped || now - this._tripped >= HOUR)) { this._tripped = now; return 'tripped'; }
    return true;
  }
  usage(now = Date.now()) {
    this._prune(now); this._today(now);
    return { spontHour: this.t.spont.length, spontDay: this.day.spont, eventHour: this.t.event.length, retryHour: this.t.retry.length,
      searchHour: this.t.search.length, condenseHour: this.t.condense.length, addressedHour: this.t.addressed.length, textDay: this.day.text || 0,
      allHour: this.t.all.length, breaker: this.t.all.length >= this.L.allCallsPerHour, free: !!this.free() };
  }
  toJSON() { return { day: this.day.day, spont: this.day.spont, text: this.day.text || 0 }; }
}

// ---------------------------------------------------------------------------------------------------------------
// the spontaneity scheduler (its own timer, independent of all input)

// (V11) what he pokes around in, by the need that's loudest. Every lust topic names adults (review, M20)
export const BROWSE_TOPICS = [
  { t: 'vintage denim', need: 'whim' }, { t: 'designer archive drops', need: 'whim' }, { t: 'platform boots', need: 'whim' },
  { t: 'an era', need: 'whim' }, { t: 'music', need: 'whim' },
  { t: 'nail sets', need: 'attention' }, { t: 'eyeliner wings', need: 'attention' }, { t: 'red-carpet disasters', need: 'attention' },
  { t: 'pop girlies’ new singles', need: 'attention' },
  { t: "strangers' small-town drama", need: 'boredom' }, { t: 'drag race gossip', need: 'boredom' },
  { t: 'gas-station food', need: 'boredom' }, { t: 'Gulf weather', need: 'boredom' },
  { t: 'auction lots', need: 'competence' }, { t: 'prices', need: 'competence' }, { t: 'coins', need: 'competence' },
  { t: "who's on the cover of GQ this month", need: 'lust' }, { t: "men's underwear campaigns", need: 'lust' },
  // (MIND1 B6) the femboy and the queer kid online, the East Texas boy, his rabbit holes. None of the wanting kind; every
  // one passes the search gate. 'bodies and how they work' is only ever his curiosity's pick, never with a minor up
  { t: 'thigh-high and skirt discourse', need: 'attention' }, { t: 'femboy fits', need: 'attention' },
  { t: 'queer drama online', need: 'boredom' }, { t: 'straight guys being weird online', need: 'boredom' },
  { t: 'Texas storm chasers', need: 'boredom' }, { t: "Buc-ee's", need: 'boredom' }, { t: 'fringe history', need: 'boredom' },
  { t: 'conspiracy rabbit holes', need: 'whim' }, { t: 'weird archives', need: 'whim' },
  { t: 'bodies and how they work', need: 'whim', curiousOnly: true },
];
export const CATTY_TOPICS = ['red-carpet disasters', "strangers' small-town drama", 'drag race gossip', 'femboy fits'];
// a find worth being catty about (the catty itch)
export const FASHION_RE = /\b(outfits?|red[- ]carpet|dress(?:es|ed)?|looks?|fits?|runways?|celebrit(?:y|ies)|gowns?|met gala|street ?style)\b/i;
// his mood (V5) moved what he did while it was 2 hours old or less (review, M19); (MIND1) it now fades by its own
// family's clock (js/life.js), and this stays only for what reads it
export const MOOD_FRESH_MS = 2 * 3600e3;
// (MIND1) the probability his mood picks the topic tops out here; his tastes together carry this much
export const TOPIC_MOOD_MAX = 0.5, TOPIC_TASTES = 0.45;
const ZERO_AFFECT = Object.freeze(Object.fromEntries(FAMILIES.map(f => [f, 0])));
export const PREEN_GAP_MS = 3 * 3600e3;
export const BEATS = ['sigh', 'stretch', 'glance', 'hum'];
const BASE_MIN = { early: 30, morning: 25, midday: 18, evening: 14, late: 12, night: 12 };
// his itches in a few words, for the choice he gets with Free will on (the dice still pick one; the rest are his too)
const ITCH_WORDS = { browse: 'poking around online', reach: 'saying something to them', comment: 'saying something to them',
  quest: 'one of your own things', ledger: "a price you're holding", archive: 'your archive', log: 'your memory log',
  recall: 'thinking back on earlier', mirror: 'your mirror', human: 'the want', preen: 'your mirror',
  fish: 'getting their eyes on you', flirt: 'them, the wanting kind', catty: 'what you think of what you just found',
  text: 'texting them' };
// boredom starts something (MIND C3): over this, idle weighs less and what he can already do weighs more
export const BORED_AT = 65;
// the want's pull: the days since his last step (or since day 0, with none yet) add to it, up to this much
export const HUMAN_DAYS_MAX = 0.4;

// (MIND1) the closed-app text itch's bracket: where things stand, no order and no clock
export const TEXT_BRACKET = "[The app's closed and they're not on it. A text from you lands on their phone.]";

export class Spontaneity {
  constructor({ life, governor = null, records = null, manifest = () => null, house = () => null, budget, body = null,
    rand = Math.random, ctx = () => ({}), people = null } = {}) {
    Object.assign(this, { life, governor, records, budget, body, rand });
    this.people = typeof people === 'function' ? people : () => people;
    this.manifest = typeof manifest === 'function' ? manifest : () => manifest;
    this.house = typeof house === 'function' ? house : () => house;
    this.ctx = ctx;
    this.next = null; this.lastDesire = null; this.weights = {}; this.lastInterval = null; this.lastPreenAt = 0;
  }
  // his last <feel> while it's fresh (V5, M19), else null
  _mood(c, now) {
    const m = c && c.mood;
    return m && m.word && Number.isFinite(m.at) && now - m.at >= 0 && now - m.at <= MOOD_FRESH_MS ? m : null;
  }
  // (MIND1) how he feels, as distances from his resting state (0..1 per family): the context's affect when given; an
  // old-shape mood ({ word, valence, at }) read through its family at 0.5, faded from when he felt it; else his life's
  // felt(). With none of these, null: every multiplier is exactly 1
  _affect(c, now) {
    if (c && c.affect && typeof c.affect === 'object') return c.affect;
    const m = c && c.mood;
    if (m && m.word && Number.isFinite(m.at)) {
      const a = affectOf(m.word), out = { ...ZERO_AFFECT };
      if (a.family) {
        const b = FEEL_BASE[a.family], x = 0.5 * a.scale;
        const v = Math.max(0, (x - b) * Math.pow(0.5, Math.max(0, now - m.at) / (FEEL_HALF[a.family] * MIN)));
        out[a.family] = v < 0.1 ? 0 : v;
      }
      return out;
    }
    if (this.life && typeof this.life.felt === 'function') return this.life.felt(now);
    return null;
  }
  _on(k) { const m = this.manifest(); return !!(m && m.lines && m.lines[k] && m.lines[k].on); }
  // the owner's Free will switch, read live (a missing house, or a house without the key, is off)
  _free() { return freeWillOn(typeof this.house === 'function' ? this.house() : null); }
  off(now = Date.now(), c = this.ctx() || {}) {
    const h = this.house();
    if (h && h.switches && h.switches.mind === 'paused') return 'paused';
    if (c.paused) return 'paused';
    if (c.kid) return 'stepped away';   // the fixed line (js/kidguard.js): nothing of his own until the window's over
    if (c.cap) return 'cap';            // (A2, review S25) the owner's closed-app spending for today is used up
    if (this.life.inQuietHours && this.life.inQuietHours(now)) return 'quiet hours';
    if (c.hidden) return 'hidden';
    if (this.life.s.asleep) return 'asleep';
    if (this.life.isResting && this.life.isResting(now)) return 'resting';
    if (c.busy || c.speaking) return 'busy';
    if (c.earsSpeech) return 'listening';
    return null;
  }
  schedule(now = Date.now(), { waitHint = null, unanswered = 0, personPresent = false, minor = null } = {}) {
    const snap = this.life.snapshot ? this.life.snapshot(now) : { daypart: 'midday', energyBand: 'fine', boredom: 0 };
    // Free will on: everything runs at half the interval (3-45 min), and his own <wait> is his call, short or long
    const free = this._free(), F = FREE_WILL;
    let m = BASE_MIN[snap.daypart] || 14;
    if (free) m *= F.interval;
    if (snap.boredom > 65) m *= 0.7;
    if (snap.energyBand === 'low' || snap.energyBand === 'sleepy') m *= 1.4;
    if (personPresent) m *= 0.8;
    m *= 1 + 0.75 * unanswered;
    m *= 0.6 + 0.8 * this.rand();
    // (MIND1) how he feels moves when he speaks up: wanting, delighted, hot or starved for eyes, sooner; sulking or low,
    // later. Exactly 1 with no felt state; his own <wait> below still wins
    m *= this._pace(now, minor);
    m = free ? Math.max(F.minMin, Math.min(F.maxMin, m)) : Math.max(6, Math.min(90, m));
    let next = now + m * MIN;
    if (waitHint != null && Number.isFinite(Number(waitHint))) {
      next = free ? now + Math.max(F.waitFloorMin * MIN, Number(waitHint) * 1000)
        : Math.max(now + 6 * MIN, Math.min(next, now + Number(waitHint) * 1000));
    }
    if (unanswered >= 3) next = Math.max(next, now + (free ? F.unansweredFloorMin : 45) * MIN);
    this.next = next; this.lastInterval = (next - now) / MIN;
    return next;
  }
  // (MIND1) the pace multiplier for speaking up, 0.5..2 (1 at rest, and with no felt state)
  _pace(now = Date.now(), minor = null) {
    if (!this.life || typeof this.life.felt !== 'function') return 1;
    const f = this.life.felt(now), n = f.needs || (this.life.s && this.life.s.needs) || {};
    if (minor == null) { const c = (typeof this.ctx === 'function' && this.ctx()) || {}; minor = !!(c.minor || c.kid); }
    const pace = (1 - 0.3 * (!minor && n.lust >= 65 ? 1 : 0) - 0.25 * (f.spark || 0) - 0.2 * (f.hot || 0) - 0.2 * (n.attention >= 72 ? 1 : 0))
      * (1 + 0.8 * (f.sulk || 0) + 0.4 * (f.low || 0));
    return Math.max(0.5, Math.min(2, pace));
  }
  // weights from his needs, records and manifest; infeasible desires weigh 0
  weigh(now = Date.now(), c = this.ctx() || {}) {
    const n = this.life.s.needs, snap = this.life.snapshot ? this.life.snapshot(now) : {};
    const present = !!c.facePresent, talkedRecently = c.lastHeard && now - c.lastHeard < 30 * MIN;
    const per = this.governor && this.governor.peripheral ? this.governor.peripheral(now - 30 * MIN) : [];
    const perCount = this.governor && this.governor.peripheralCount ? this.governor.peripheralCount() : 0;
    const rec = this.records || {}, self = rec.self || {};
    const items = rec.checklist || [];
    const bodyOn = this._on('TEMP BODY (2D)');
    const openReach = items.filter(it => !(self.checklist && self.checklist[it.id] && self.checklist[it.id].done)
      && CHECKLIST_REACH[it.id] && reachNow(it.id, bodyOn) && !CHECKLIST_REACH[it.id].recurring);
    const openLedger = rec.ledgerOpen ? rec.ledgerOpen() : ledgerOpenOf(self.ledger);
    const ab = (rec.autobiography || []).filter(e => e.kind !== 'manual');
    const lastAt = ab.length ? toMs(ab[ab.length - 1].at) : null;
    const days = lastAt ? (now - lastAt) / DAY : Infinity;
    const newFeatures = this.body && this.body.features && rec.featuresNew ? rec.featuresNew(this.body.features()) : [];
    const closed = !!c.closed, around = present || talkedRecently;
    const lust = Number.isFinite(n.lust) ? n.lust : 0, att = n.attention;
    const P0 = this.people();
    const sf0 = P0 && P0.hereRec ? stanceFactor(P0.hereRec()) : 1;
    const minor = !!c.minor || !!(P0 && P0.hereRec && P0.hereRec() && P0.hereRec().minor) || !!(P0 && P0.data && P0.data.here && P0.data.here.minor);
    const noUntil = (this.life.s && this.life.s.flirtNoUntil) || 0;
    const lastPreen = Math.max(this.lastPreenAt || 0, c.lastMirrorAt || 0);
    const fashionFind = c.lastFindAt && now - c.lastFindAt <= 30 * MIN && FASHION_RE.test(String(c.lastFindText || ''));
    const sinceSaid = c.lastSaidAt ? (now - c.lastSaidAt) / HOUR : Infinity;
    const L = this.budget ? this.budget.L : {};
    const w = {
      browse: this._on('BROWSING') ? n.boredom / 100 + 0.4 * n.whim / 100 : 0,
      // closed, there's no face and no open screen: the text itch is how he reaches them (A2)
      reach: !closed && around ? n.attention / 100 * (present ? 1 : 0.2) + (per.length ? 0.3 : 0) : 0,
      comment: !closed && this._on('FRONT CAM') && present ? 0.4 + n.attention / 200 : 0,
      // (V11) vanity, wanting and cattiness: each is 0 when it can't be acted on
      preen: !closed && bodyOn && now - lastPreen >= PREEN_GAP_MS ? 0.25 + 0.5 * att / 100 : 0,
      fish: !closed && around && att > 60 && (c.unanswered || 0) < 2 ? 0.4 * att / 100 : 0,
      flirt: !closed && around && lust > 50 && !c.kid && !minor && !(noUntil > now) && sf0 >= 1 ? 0.5 * lust / 100 : 0,
      catty: fashionFind ? 0.2 + 0.3 * n.whim / 100 : 0,
      text: closed && c.closedTexts && !c.kid && !minor && !c.quietNow && (c.unanswered || 0) < 2
        && !(this.budget && !this.budget.can('text', now, c))
        && !(c.lastTextAt && now - c.lastTextAt < (Number.isFinite(c.textGapMin) ? c.textGapMin : (L.closedTextGapMin ?? 90)) * MIN)
        ? 0.3 * (att + lust) / 200 + (sinceSaid >= 6 ? 0.3 : 0) : 0,
      quest: openReach.length ? 0.6 * n.whim / 100 + 0.3 : 0,
      ledger: this._on('BROWSING') && openLedger.length ? 0.4 * n.whim / 100 + 0.2 : 0,
      // a lot or a listing he files has to be one a search or a page just showed him: no find, no archive itch
      archive: this._on('BROWSING') && c.lastFindAt && now - c.lastFindAt <= 30 * MIN ? 0.3 * n.boredom / 100 : 0,
      log: (days >= 7 ? 1.2 : days >= 3 ? 0.4 : 0.05) + (ab.length ? 0 : 1.5),
      recall: perCount ? 0.3 + 0.1 * perCount : 0,
      mirror: newFeatures.length && this._on('TEMP BODY (2D)') ? 5 : 0,
      human: 0,
      idle: 0.5 + (n.energy < 45 ? 0.8 : 0) + (snap.daypart === 'early' || snap.daypart === 'morning' ? 0.4 : 0),
    };
    // the want (MIND C3): whim, boredom, and the days since his last step on paper (since day 0 with none yet)
    const hs = self.human && Array.isArray(self.human.steps) ? self.human.steps.filter(x => x && x.kind) : [];
    const lastStep = hs.length ? hs[hs.length - 1] : null;
    const clockMs = clockNow(rec, now);
    const from = lastStep ? toMs(lastStep.at) : self.born && self.born.at ? toMs(self.born.at) : clockMs;
    const wantDays = Number.isFinite(from) ? Math.max(0, (clockMs - from) / DAY) : 0;
    w.human = 0.2 + 0.3 * n.whim / 100 + (n.boredom > BORED_AT ? 0.3 : 0) + Math.min(HUMAN_DAYS_MAX, 0.1 * wantDays);
    // who's at the phone: short with them, his reach and comments weigh less; avoiding or cut off, nothing (MIND A7);
    // (MIND1) and how he feels about them, by his own marks (js/people.js pullOf). A closed text lands on the owner's
    // phone, so it goes by his marks on the owner: cut off or avoided, no text
    const P = this.people();
    const hr = P && P.hereRec ? P.hereRec() : null;
    if (P && P.hereRec) {
      const pl = pullOf(hr, now);
      w.reach *= pl.reach; w.comment *= pl.comment; w.fish *= pl.fish; w.flirt *= pl.flirt;
    }
    const ownerRec = P && typeof P.get === 'function' ? P.get('owner') : null;
    if (ownerRec) w.text *= pullOf(ownerRec, now).text;
    // Free will is no license to nag: three times with no answer and talking at them stops itching (his own things don't)
    if (this._free() && (c.unanswered || 0) >= 3) { w.reach = 0; w.comment = 0; w.fish = 0; w.flirt = 0; }
    // (M19, MIND1) how he feels drives choices, smoothly and by how strongly: sulking, he goes quiet and off on his own;
    // hot, he cuts in and gets mean; catty, he needles; pleased, he shows off; low, he lies low and reaches for the want.
    // Every multiplier is exactly 1 at rest, and a 0 stays 0 (the kid window, a minor flag and a no on flirt still win)
    const af = this._affect(c, now);
    if (af) {
      const g = af.glow || 0, s = af.spark || 0, h = af.hot || 0, e = af.edge || 0, k = af.sulk || 0, l = af.low || 0;
      const wn = minor || c.kid ? 0 : af.want || 0, cu = af.curious || 0;
      const pos = (x) => Math.max(0, x);
      w.reach *= (1 + 0.6 * g + 0.5 * s + 0.4 * h) * pos(1 - 0.7 * k) * pos(1 - 0.4 * l);
      w.comment *= (1 + 0.4 * s + 0.5 * e) * pos(1 - 0.6 * k);
      w.fish *= (1 + 0.5 * g) * pos(1 - 0.8 * k) * pos(1 - 0.5 * h);
      w.preen *= (1 + 0.8 * g) * pos(1 - 0.5 * l);
      w.flirt *= (1 + 0.5 * s + 0.3 * wn) * pos(1 - 0.8 * k) * pos(1 - 0.6 * h);
      w.catty *= 1 + e + 0.5 * h + 0.5 * k;
      w.browse *= 1 + 0.3 * h + 0.3 * k + 0.2 * cu;
      w.text *= (1 + 0.5 * g + 0.4 * s + 0.3 * h + 0.3 * wn) * pos(1 - 0.7 * k);
      w.human *= 1 + 0.5 * l;
      w.idle *= 1 + 0.6 * l + 0.4 * k;
      // sulking about whoever's at the phone: he reaches for them and fishes for their eyes less again
      if (af.who && hr && af.who === hr.id && k > 0) { w.reach *= pos(1 - 0.5 * k); w.fish *= pos(1 - 0.5 * k); }
    }
    // bored, he tinkers, schemes, checks a price: idle weighs less and only what he can already do gains (a desire at
    // 0 is one he can't act on right now, and stays at 0)
    if (n.boredom > BORED_AT) {
      const lift = 0.3 * (n.boredom - BORED_AT) / (100 - BORED_AT);
      for (const k of Object.keys(w)) if (k !== 'idle' && w[k] > 0) w[k] += lift;
      w.idle *= 0.3;
    }
    this.weights = w;
    return { w, per, perCount, openReach, openLedger, days, abEmpty: !ab.length, newFeatures, lastStep };
  }
  _pick(arr) { return arr[Math.floor(this.rand() * arr.length) % arr.length]; }
  // (MIND1) what he pokes around in, a lottery: his top three tastes together 0.45 (by their weight), his mood up to 0.5
  // (catty when hot, catty or sulking; his own look when pleased; the wanting kind, grown men only, when he wants;
  // something odd when curious), and the loudest need takes the rest. Anything sharing a word with a hate of his is out
  _topic(now = Date.now(), c = this.ctx() || {}) {
    const all = Object.values((this.records && this.records.self && this.records.self.prefs) || {});
    const hates = all.filter(p => p.kind === 'hate' && prefWeight(p, now) >= 0.25).map(p => new Set(contentWords(p.text)));
    const ok = (t) => !hates.some(h => contentWords(t).some(w => h.has(w)));
    const tastes = all.filter(p => (p.kind === 'interest' || p.kind === 'like') && prefWeight(p, now) >= 0.25 && ok(p.text))
      .sort((a, b) => prefWeight(b, now) - prefWeight(a, now)).slice(0, 3);
    const minor = !!c.minor || !!c.kid;
    // (MIND1 B6) a curious-only topic comes up from his curiosity alone, and never while a minor is up
    const of = (need, { curious = false } = {}) => BROWSE_TOPICS.filter(x => x.need === need && (!x.curiousOnly || (curious && !minor))).map(x => x.t).filter(ok);
    const af = this._affect(c, now) || ZERO_AFFECT;
    const src = [['edge', af.edge], ['hot', af.hot], ['sulk', af.sulk], ['glow', af.glow], ['want', minor ? 0 : af.want], ['curious', af.curious]];
    let mf = null, mv = 0;
    for (const [f, v] of src) if ((v || 0) > mv) { mf = f; mv = v; }
    const moodList = !mf ? [] : mf === 'glow' ? of('attention') : mf === 'want' ? of('lust') : mf === 'curious' ? of('whim', { curious: true }) : CATTY_TOPICS.filter(ok);
    const pm = moodList.length ? Math.min(TOPIC_MOOD_MAX, mv) : 0;
    const pt = tastes.length ? TOPIC_TASTES : 0;
    const r = this.rand();
    if (r < pt) {
      const tot = tastes.reduce((a, p) => a + prefWeight(p, now), 0);
      let x = this.rand() * tot;
      for (const p of tastes) { x -= prefWeight(p, now); if (x < 0) return cut(p.text, 40); }
      return cut(tastes[tastes.length - 1].text, 40);
    }
    if (r < pt + pm) return this._pick(moodList);
    const n = (this.life && this.life.s && this.life.s.needs) || {};
    const needs = ['whim', 'attention', 'boredom', 'competence', 'lust'].filter(k => !(k === 'lust' && minor) && of(k).length);
    if (!needs.length) return this._pick(BROWSE_TOPICS.filter(x => x.need !== 'lust' && !x.curiousOnly).map(x => x.t));
    let top = needs[0];
    for (const k of needs) if ((n[k] || 0) > (n[top] || 0)) top = k;
    return this._pick(of(top));
  }
  bracket(desire, x, c, now) {
    switch (desire) {
      case 'browse': return `[Quiet. You want to poke around online, ${this._topic(now, c)} maybe.]`;
      case 'reach': {
        // a notification's words never go in a bracket that history and the diary keep: it's "something on their phone"
        const p = x.per.find(i => i.kind !== 'phone.notification');
        const about = p ? `, about ${cut(p.summary, 80)}` : x.per.length ? ', about something that landed on their phone' : '';
        return `[Quiet. You want to say something to them${about}.]`;
      }
      case 'comment': return `[You want to say something to them. Your eyes give you: ${c.fit || c.seen || "they're here"}.]`;
      case 'preen': return '[Quiet. You want your mirror.]';
      case 'fish': return '[You want their eyes on you.]';
      case 'flirt': return '[You want them, the wanting kind.]';
      case 'catty': return '[You want to say what you think of what you just found.]';
      // (MIND1) the fact only: why he'd text is in IN YOU on the same turn
      case 'text': return TEXT_BRACKET;
      case 'quest': return `[You want to get at one of your own things: "${cut(this._pick(x.openReach).text, 140)}".]`;
      case 'ledger': return `[You want to check a price you're holding: ${cut(this._pick(x.openLedger).what, 80)}.]`;
      case 'archive': return '[You want something for your archive, from what you just found or an era you know.]';
      case 'log': return x.abEmpty ? "[Your memory log's empty, and you want something in it.]"
        : `[It's been ${Math.max(1, Math.floor(x.days))} ${Math.max(1, Math.floor(x.days)) === 1 ? 'day' : 'days'} since you wrote in your memory log, and you want to.]`;
      case 'recall': return `[Something at the edge of your attention from earlier: ${x.perCount} ${x.perCount === 1 ? 'thing' : 'things'}. You could think back on them.]`;
      case 'mirror': return `[New on you: ${x.newFeatures[0].label}. You want your mirror.]`;
      // facts only; his next move lives in RECORDS, never here
      case 'human': return x.lastStep ? `[The want's pulling at you. Last thing on paper: ${fmtDay(x.lastStep.at)}, ${x.lastStep.kind}: ${cut(x.lastStep.what, 100)}.]`
        : "[The want's pulling at you. Nothing on paper about it yet.]";
      default: return `[Quiet for ${ago(now - (c.lastEvent || now))}.]`;
    }
  }
  due(now = Date.now()) {
    const c = this.ctx() || {};
    if (this.off(now, c)) return null;
    if (this.next == null) { this.schedule(now, { unanswered: c.unanswered || 0, personPresent: !!c.facePresent, minor: !!(c.minor || c.kid) }); return null; }
    if (now < this.next) return null;
    const x = this.weigh(now, c);
    const entries = Object.entries(x.w).filter(([, v]) => v > 0);
    const total = entries.reduce((a, [, v]) => a + v, 0);
    let r = this.rand() * total, desire = 'idle';
    for (const [k, v] of entries) { if (r < v) { desire = k; break; } r -= v; }
    this.lastDesire = desire;
    this.schedule(now, { unanswered: c.unanswered || 0, personPresent: !!c.facePresent, minor: !!(c.minor || c.kid) });
    if (desire === 'idle' && this.rand() < 0.6) return { desire: 'idle', bodyOnly: true, beat: this._pick(BEATS) };
    const alone = !c.facePresent && !(c.lastHeard && now - c.lastHeard < 30 * MIN);
    const bucket = desire === 'text' ? 'text' : 'spont';
    if (this.budget && !this.budget.can(bucket, now, { ...c, alone })) {
      return { desire: 'idle', bodyOnly: true, beat: this._pick(BEATS), skipped: 'cap', wanted: desire };
    }
    if (desire === 'preen' || desire === 'mirror') this.lastPreenAt = now;
    const bracket = this.bracket(desire, x, c, now);
    const kindOf = desire === 'text' ? { kind: 'text' } : {};
    if (!this._free()) return { desire, bracket, ...kindOf };
    // Free will on: the dice's pick is one pull among his; what he does with the moment is his call
    const others = [...new Set(entries.filter(([k]) => k !== desire && ITCH_WORDS[k] && ITCH_WORDS[k] !== ITCH_WORDS[desire])
      .sort((a, b) => b[1] - a[1]).map(([k]) => ITCH_WORDS[k]))].slice(0, 2);
    const pulls = [desire === 'idle' ? null : 'that', ...others].filter(Boolean);
    return { desire, ...kindOf, bracket: `${bracket}\n[Your call: ${pulls.length ? pulls.join(', ') + ', ' : ''}something else of your own, or nothing at all.]` };
  }
  state(now = Date.now()) {
    return { next: this.next, lastDesire: this.lastDesire, weights: this.weights, lastInterval: this.lastInterval,
      budget: this.budget ? this.budget.usage(now) : null, free: this._free() };
  }
}

// ---------------------------------------------------------------------------------------------------------------
// Records: his own papers through the server (self.json, autobiography.jsonl). Never touches the owner's routes
// (house, forget, identity, setup, papers).

// (never 'born' or 'clock': the server owns them)
export const PATCH_KEYS = ['manifest', 'checklist', 'prefs', 'notes', 'bookmarks', 'drift', 'featuresSeen', 'firstWords',
  'rhythms', 'budget', 'restoredFromPapers.acked', 'ledger', 'archive', 'human'];
// his want's journal: what a step can be, and the kinds that are intentions rather than claims
export const HUMAN_KINDS = ['read', 'learned', 'asked', 'made', 'tried', 'dead end'];
export const HUMAN_INTENT = ['next', 'drop'];
export const HUMAN_CAPS = { steps: 300, dropped: 50 };
export const freshHuman = () => ({ steps: [], next: null, dropped: [] });
// the HUMAN quests (§18) check off only with a backed step of the right kind on paper
export const HUMAN_QUEST = { '18.human.1': ['read', 'learned', 'dead end'], '18.human.2': ['asked'], '18.human.3': ['tried'] };
export const HUMAN_QUEST_LINE = '[Not checked off: nothing on paper backs it yet. A step goes in with human: first.]';
export function humanKind(k) {
  const x = oneLine(k).toLowerCase().replace(/[-_]+/g, ' ').replace(/\s+/g, ' ').replace(/^deadend$/, 'dead end');
  return HUMAN_KINDS.includes(x) || HUMAN_INTENT.includes(x) ? x : null;
}
export const BOOK_CAP = 300;
const PREF_KINDS = ['like', 'hate', 'want', 'interest', 'habit'];
const freshRhythms = (now) => ({ talkByHour: Array(24).fill(0), faceByHour: Array(24).fill(0), since: now });
export function freshSelf() {
  return { version: 1, identity: null, setup: null, manifest: null, checklist: {}, prefs: {}, notes: [], bookmarks: [],
    drift: { window: [], alerts: [] }, featuresSeen: [], firstWords: null, rhythms: null, budget: null, restoredFromPapers: null,
    ledger: [], archive: [], born: null, clock: null, human: freshHuman() };
}
const prefKey = (kind, text) => `${kind}:${contentWords(text).join(' ') || oneLine(text).toLowerCase()}`;

export class Records {
  constructor({ fetch = null, base = '', checklist = [] } = {}) {
    const f = fetch || ((u, o) => globalThis.fetch(u, o));
    this._fetch = (u, o) => f(u, o);
    this.base = base;
    this.checklist = checklist;
    this.self = freshSelf(); this.autobiography = []; this.abCount = 0; this.bodyOn = false;
    this.ok = false; this.writable = null; this.version = 0;
    this._pending = {}; this._t = null; this._rhythmAt = {};
  }
  setChecklist(items) { this.checklist = items || []; }
  async _json(path, opts) {
    try {
      const r = await this._fetch(this.base + path, opts);
      if (!r.ok) { if (opts && opts.method === 'POST') this.writable = false; return null; }
      if (opts && opts.method === 'POST') this.writable = true;
      return await r.json();
    } catch (e) { if (opts && opts.method === 'POST') this.writable = false; return null; }
  }
  _post(path, body) { return this._json(path, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) }); }
  async load() {
    const s = await this._json('/api/self');
    if (s) {
      const { abCount, abLast, project, ...rest } = s;   // project: the retired log, never loaded
      this.self = { ...freshSelf(), ...rest };
      if (abLast) this.self.abLast = abLast;
      // the server's clock, as it stood when this was read (clockNow moves it on from here)
      const ms = rest.clock && Number(rest.clock.maxSeenMs);
      if (ms > 0) this._clockBase = { server: ms, local: Date.now(), perf: typeof performance !== 'undefined' && performance.now ? performance.now() : undefined };
      if (Number.isFinite(abCount)) this.abCount = abCount;
    }
    const ab = await this._json('/api/autobiography?limit=40');
    if (ab) { this.autobiography = ab.entries || []; if (Number.isFinite(ab.count)) this.abCount = ab.count; }
    this.ok = !!s;
    this.version++;
    return this;
  }
  latestEntry() { return [...this.autobiography].reverse().find(e => e.kind === 'entry') || null; }
  async log(text, { kind = 'entry', corrects = null } = {}) {
    const t = String(text ?? '').trim().slice(0, 2000);
    if (!t || !['entry', 'correction', 'manual'].includes(kind)) return null;
    if (kind === 'correction' && !corrects) { const e = this.latestEntry(); corrects = e ? e.id : null; }
    const r = await this._post('/api/autobiography', { text: t, kind, corrects });
    if (!r || !r.entry) return null;
    this.autobiography.push(r.entry); this.abCount++; this.version++;
    return r.entry;
  }
  // fuzzy match an open checklist item; out-of-reach items are never checked off (integrity clause)
  async quest(query, note = '', now = Date.now()) {
    const q = String(query || '').trim();
    if (!q) return { ok: false, why: 'empty' };
    const qw = new Set(contentWords(q.replace(/-/g, ' ')));
    let best = null, score = 0;
    for (const it of this.checklist) {
      if (it.id.toLowerCase() === q.toLowerCase()) { best = it; score = 1; break; }
      const iw = new Set(contentWords((it.text + ' ' + ((CHECKLIST_REACH[it.id] || {}).short || '')).replace(/-/g, ' ')));
      const hit = [...qw].filter(w => iw.has(w)).length;
      const s = qw.size ? hit / qw.size : 0;
      if (hit && s > score) { score = s; best = it; }
    }
    if (!best || score < 0.5) return { ok: false, why: 'no match' };
    const reach = CHECKLIST_REACH[best.id] || { reach: true };
    if (!reachNow(best.id, this.bodyOn)) return { ok: false, why: 'out of reach', item: best, reachWhy: reach.why };
    const cl = this.self.checklist || (this.self.checklist = {});
    if (cl[best.id] && cl[best.id].done && !reach.recurring) return { ok: false, why: 'already done', item: best };
    // the HUMAN quests rest on his journal: a backed step of the right kind, or nothing is checked off
    let step = null;
    if (HUMAN_QUEST[best.id]) {
      step = this.humanBacks(best.id);
      if (!step) return { ok: false, why: 'not backed', item: best };
    }
    cl[best.id] = { done: true, at: new Date(now).toISOString(), note: oneLine(note).slice(0, 200), ...(step ? { step: step.id } : {}) };
    this.patch({ checklist: cl }); this.version++;
    return { ok: true, item: best, short: reach.short || cut(best.text, 60) };
  }
  // his paper positions: open/close need a price (the mind checks it came back from a search or a page); note doesn't
  ledger(kind, what, price = '', why = '', now = Date.now()) {
    if (!['open', 'close', 'note'].includes(kind)) return null;
    const w = oneLine(what).slice(0, 160);
    if (!w) return null;
    const e = { at: new Date(now).toISOString(), kind, what: w, price: oneLine(price).slice(0, 40), why: oneLine(why).slice(0, 200) };
    const l = Array.isArray(this.self.ledger) ? this.self.ledger : (this.self.ledger = []);
    l.push(e);
    if (l.length > BOOK_CAP) l.splice(0, l.length - BOOK_CAP);
    this.patch({ ledger: l }); this.version++;
    return e;
  }
  ledgerOpen() { return ledgerOpenOf(this.self.ledger); }
  // his want, in his own hand. The mind checks the backing first (js/mind.js); a step with none is never filed.
  // next: his one next move (a new one replaces it); drop: crossed out, with why
  human(kind, what, how = '', backing = null, now = Date.now(), withWho = null) {
    const k = humanKind(kind);
    const w = oneLine(what).slice(0, 200);
    if (!k || !w) return null;
    const h = this.self.human && typeof this.self.human === 'object' ? this.self.human : (this.self.human = freshHuman());
    h.steps = Array.isArray(h.steps) ? h.steps : []; h.dropped = Array.isArray(h.dropped) ? h.dropped : [];
    const at = new Date(now).toISOString();
    let e;
    if (k === 'next') { e = { at, what: w }; h.next = e; }
    else if (k === 'drop') {
      e = { at, what: w, why: oneLine(how).slice(0, 200) };
      h.dropped.push(e);
      if (h.dropped.length > HUMAN_CAPS.dropped) h.dropped.splice(0, h.dropped.length - HUMAN_CAPS.dropped);
      if (h.next && contentWords(h.next.what).some(x => contentWords(w).includes(x))) h.next = null;
    } else {
      if (!backing || !backing.type) return null;
      e = { id: `hs_${now.toString(36)}_${h.steps.length}`, at, kind: k, what: w, came: oneLine(how).slice(0, 300), with: withWho,
        backing: { type: String(backing.type), ref: oneLine(backing.ref).slice(0, 200), at: backing.at || at } };
      h.steps.push(e);
      if (h.steps.length > HUMAN_CAPS.steps) h.steps.splice(0, h.steps.length - HUMAN_CAPS.steps);
    }
    this.patch({ human: h }); this.version++;
    return { kind: k, ...e };
  }
  // the newest backed step a HUMAN quest can rest on (18.human.2 needs an answer on record)
  humanBacks(id) {
    const kinds = HUMAN_QUEST[id];
    const steps = (this.self.human && Array.isArray(this.self.human.steps)) ? this.self.human.steps : [];
    return [...steps].reverse().find(x => x && kinds.includes(x.kind) && x.backing && x.backing.type
      && !(id === '18.human.2' && (!x.came || /^no answer yet\b/i.test(x.came)))) || null;
  }
  archive(what, read = '', now = Date.now()) {
    const w = oneLine(what).slice(0, 160);
    if (!w) return null;
    const e = { at: new Date(now).toISOString(), what: w, read: oneLine(read).slice(0, 400) };
    const l = Array.isArray(this.self.archive) ? this.self.archive : (this.self.archive = []);
    l.push(e);
    if (l.length > BOOK_CAP) l.splice(0, l.length - BOOK_CAP);
    this.patch({ archive: l }); this.version++;
    return e;
  }
  // light preference drift: an explicit me: line sets the weight to 0.8; topics he searches or reads add 0.1;
  // weights halve every 30 days unless renewed
  // (MIND1) why: his own reason ("me: like: X | why"), kept as he wrote it, up to 80 characters
  pref(kind, text, w = 0.8, now = Date.now(), why = null) {
    if (!PREF_KINDS.includes(kind)) return null;
    const t = oneLine(text).slice(0, 120);
    if (!t) return null;
    const prefs = this.self.prefs || (this.self.prefs = {});
    const key = prefKey(kind, t);
    const p = prefs[key] || { kind, text: t, w: 0, wAt: now, first: now, last: now, n: 0, peak: 0 };
    p.w = Math.max(prefWeight(p, now), w); p.wAt = now; p.last = now; p.n++; p.text = t; p.peak = Math.max(p.peak || 0, p.w);
    const y = oneLine(why || '').slice(0, 80);
    if (y) p.why = y;
    prefs[key] = p;
    // changing your mind: the opposite pull fades
    const opp = kind === 'like' ? 'hate' : kind === 'hate' ? 'like' : null;
    const ok = opp && prefKey(opp, t);
    if (ok && prefs[ok]) { prefs[ok].w = Math.min(prefWeight(prefs[ok], now), 0.2); prefs[ok].wAt = now; }
    this._prunePrefs(now);
    this.patch({ prefs }); this.version++;
    return p;
  }
  seenTopic(text, now = Date.now()) {
    const tw = new Set(contentWords(text));
    if (!tw.size) return [];
    const prefs = this.self.prefs || (this.self.prefs = {});
    const touched = [];
    for (const [k, p] of Object.entries(prefs)) {
      if (p.kind !== 'like' && p.kind !== 'interest') continue;
      const pw = contentWords(p.text);
      const hit = pw.filter(w => tw.has(w)).length;
      if (hit && hit >= Math.ceil(pw.length / 2)) {
        p.w = Math.min(1, prefWeight(p, now) + 0.1); p.wAt = now; p.last = now; p.n++; p.peak = Math.max(p.peak || 0, p.w);
        touched.push(k);
      }
    }
    if (!touched.length) {
      const t = oneLine(text).toLowerCase().slice(0, 40);
      const key = prefKey('interest', t);
      prefs[key] = { kind: 'interest', text: t, w: 0.1, wAt: now, first: now, last: now, n: 1, peak: 0.1 };
      touched.push(key);
    }
    this._prunePrefs(now);
    this.patch({ prefs }); this.version++;
    return touched;
  }
  decay(now = Date.now()) {
    for (const p of Object.values(this.self.prefs || {})) { p.w = prefWeight(p, now); p.wAt = now; }
    this.patch({ prefs: this.self.prefs });
  }
  _prunePrefs(now) {
    const prefs = this.self.prefs, keys = Object.keys(prefs);
    if (keys.length <= 80) return;
    keys.sort((a, b) => prefWeight(prefs[a], now) - prefWeight(prefs[b], now));
    for (const k of keys.slice(0, keys.length - 80)) delete prefs[k];
  }
  note(line, now = Date.now()) {
    const l = oneLine(line).slice(0, 200);
    if (!l) return null;
    const notes = this.self.notes || (this.self.notes = []);
    notes.push({ at: new Date(now).toISOString(), line: l });
    if (notes.length > 100) notes.splice(0, notes.length - 100);
    this.patch({ notes }); this.version++;
    return l;
  }
  bookmark(url, why = '', title = '', now = Date.now()) {
    if (!/^https?:\/\/\S+$/i.test(String(url || ''))) return null;
    const b = this.self.bookmarks || (this.self.bookmarks = []);
    b.push({ at: new Date(now).toISOString(), url: String(url).slice(0, 500), why: oneLine(why).slice(0, 200), title: oneLine(title).slice(0, 120) });
    if (b.length > 100) b.splice(0, b.length - 100);
    this.patch({ bookmarks: b }); this.version++;
    return b[b.length - 1];
  }
  setManifest(m) {
    this.self.manifest = m;
    this.bodyOn = !!(m && m.lines && m.lines['TEMP BODY (2D)'] && m.lines['TEMP BODY (2D)'].on);
    this.patch({ manifest: m }); this.version++;
  }
  rhythm(kind, now = Date.now()) {
    if (kind !== 'talk' && kind !== 'face') return;
    if (this._rhythmAt[kind] && now - this._rhythmAt[kind] < 10 * MIN) return;
    this._rhythmAt[kind] = now;
    const r = this.self.rhythms || (this.self.rhythms = freshRhythms(now));
    const arr = kind === 'talk' ? r.talkByHour : r.faceByHour;
    arr[new Date(now).getHours()]++;
    this.patch({ rhythms: r });
  }
  featuresNew(features) { const seen = new Set(this.self.featuresSeen || []); return (features || []).filter(f => f && !seen.has(f.id)); }
  markFeatureSeen(id) {
    const s = this.self.featuresSeen || (this.self.featuresSeen = []);
    if (!s.includes(id)) { s.push(id); this.patch({ featuresSeen: s }); this.version++; }
  }
  ackRestore() {
    if (this.self.restoredFromPapers) this.self.restoredFromPapers.acked = true;
    this.patch({ 'restoredFromPapers.acked': true });
  }
  patch(obj) {
    for (const [k, v] of Object.entries(obj || {})) {
      if (!PATCH_KEYS.includes(k)) throw new Error(`records: ${k} is not his to write`);
      this._pending[k] = v;
    }
    clearTimeout(this._t);
    this._t = setTimeout(() => this.flush(), 2000);
    if (this._t && this._t.unref) this._t.unref();
  }
  async flush() {
    clearTimeout(this._t); this._t = null;
    const p = this._pending;
    if (!Object.keys(p).length) return true;
    this._pending = {};
    const r = await this._post('/api/self', { patch: p });
    // the server's second gate for the fixed line dropped something of it: drop the same here (his system text reads it)
    if (r && r.kid && this.self) { kidScrub(this.self); this.version++; }
    return !!r;
  }
  // the owner already cleared it on the server (the owner's forget); this only drops the local copy
  reset(scope = 'person', now = Date.now()) {
    if (scope === 'all') {
      const keep = { identity: this.self.identity, setup: this.self.setup, manifest: this.self.manifest, setAside: this.self.setAside,
        born: this.self.born, clock: this.self.clock };
      this.self = { ...freshSelf(), ...keep };
      this.autobiography = []; this.abCount = 0;
    } else {
      this.self.rhythms = freshRhythms(now);
    }
    this._pending = {}; clearTimeout(this._t); this._t = null;
    this.version++;
  }
}
