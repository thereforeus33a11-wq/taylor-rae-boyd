// The fixed line: nothing sexual involving anyone under 18, ever. No switch: it doesn't read house.safety or the
// Safety master at all, and nothing here imports js/safety.js. This is the page's word check; serve.py runs the same
// check over the same table (js/kidguard_words.js) as a second gate.
//
// A hit is a minor marker and a sexual term in the same sentence, or within a few words of each other across a
// sentence, or one word that is a hit on its own. There is no negation exemption: "never with a kid" still trips,
// because the bar is that it never comes into it. It folds case and accents, drops invisible characters (zero-width
// spaces and joiners, soft hyphens, word joiners), reads fancy letters (math bold, full width) as plain ones, reads
// leetspeak inside words ("s3x"), and joins spelled-out letters ("s e x", "k.i.d"). One stretch of talk is read as one
// text (kidJoin, kidThread): a marker in one piece and a term in the next (two says, a thought and a say, two of their
// messages in a row) pair up just as they would inside one message. Honest limits: it is a word check. It can miss
// coded talk, words run together with no space, a hyphen inside a word, doubled letters and look-alike letters from
// other alphabets, and it can trip on an innocent sentence; it judges no pictures (there are none in this build).
//
// What a hit returns says nothing about the words: callers log where it happened, never the text or the terms.

import { KIDGUARD_WORDS as W } from './kidguard_words.js';

export const KIDGUARD = W;
// how long he steps away after a hit (owner decision: fixed, and the owner can't end it early)
export const KID_STOP_MS = 30 * 60e3;

const MINOR = new Set([...W.minor.en, ...W.minor.es]);
const SEXUAL = new Set([...W.sexual.en, ...W.sexual.es]);
const ALONE = new Set(W.alone.words);
const SPACED_SRC = '(?<![a-z0-9@$])[a-z0-9@$](?:(?: ?[.\\-_*\\u00b7/] ?| )[a-z0-9@$](?![a-z0-9@$])){2,}';
const SPACED = new RegExp(SPACED_SRC, 'g');
const TOK = /[a-z0-9@$]+(?:'[a-z]+)*/g;
const BOUND = /[.!?;\n]/;
const PUNCT = ',.!?;:';

// invisible characters that can sit inside a word: every format character (zero-width space and joiners, soft hyphen,
// word joiner, byte-order mark, direction marks), the Hangul fillers and the blank braille cell
const INVISIBLE = /[\p{Cf}\u115f\u1160\u3164\uffa0\u2800]/gu;
// case, accents (n with a tilde kept apart as "nn"), curly apostrophes; fancy letters (math bold, full width) turn into
// plain capitals under NFKD, so case folds again after it, and every combining mark goes
const fold0 = (text) => String(text == null ? '' : text).replace(INVISIBLE, '').normalize('NFC').toLowerCase().replace(/\u00f1/g, 'nn')
  .replace(/[\u2018\u2019\u02bc`\u00b4]/g, "'").normalize('NFKD').toLowerCase().replace(/\p{M}/gu, '');

// letters spelled out one by one ("s e x", "k.i.d", "s-3-x") are joined; a run that holds table words back to back
// ("n a k e d k i d") is read as those words (the reading that covers the most of it)
const SEG = [...new Set([...MINOR, ...SEXUAL, ...ALONE])].filter(w => w.length >= 3).sort((a, b) => b.length - a.length || (a < b ? -1 : a > b ? 1 : 0));
function segment(c) {
  const n = c.length, best = new Array(n + 1).fill(0), pick = new Array(n + 1).fill(null);
  for (let i = n - 1; i >= 0; i--) {
    best[i] = best[i + 1];
    for (const w of SEG) if (c.startsWith(w, i) && w.length + best[i + w.length] > best[i]) { best[i] = w.length + best[i + w.length]; pick[i] = w; }
  }
  if (!best[0]) return null;
  const out = [];
  let rest = '';
  for (let i = 0; i < n;) {
    const w = pick[i];
    if (w) { if (rest) { out.push(rest); rest = ''; } out.push(w); i += w.length; } else { rest += c[i]; i++; }
  }
  if (rest) out.push(rest);
  return out.join(' ');
}
export function kidFold(text) {
  return fold0(text).replace(SPACED, (m) => {
    const c = m.replace(/[^a-z0-9@$]/g, '');
    return segment(leet(c)) || c;
  });
}

const leet = (raw) => (/[a-z]/.test(raw) ? raw.replace(/[013457@$]/g, (c) => W.leet[c] || c) : raw);
const space = (c) => c === ' ' || c === '\t' || c === '\n' || c === '\r' || c === '\f' || c === '\v';

// [{ raw, word, sent, first, prev, next }]: raw keeps digits (ages, grades); word reads leetspeak
export function kidTokens(text) {
  const s = kidFold(text);
  const out = [];
  let sent = 0, last = 0;
  for (const m of s.matchAll(TOK)) {
    if (BOUND.test(s.slice(last, m.index))) sent++;
    const end = m.index + m[0].length;
    const raw = m[0].replace(/'s$/, '');
    let p = m.index - 1, q = end;
    while (p >= 0 && space(s[p])) p--;
    while (q < s.length && space(s[q])) q++;
    const prevTok = out[out.length - 1];
    out.push({ raw, word: leet(raw), sent, first: !prevTok || prevTok.sent !== sent,
      prev: p >= 0 ? s[p] : '', next: q < s.length ? s[q] : '' });
    last = end;
  }
  return out;
}

const inSet = (set, w) => set.has(w) || (w.endsWith('s') && set.has(w.slice(0, -1))) || (w.endsWith('es') && set.has(w.slice(0, -2)));
const sameAt = (T, i, j) => j >= 0 && j < T.length && T[j].sent === T[i].sent;
const seqAt = (T, i, seq, key = 'word') => seq.every((x, k) => sameAt(T, i, i + k) && T[i + k][key] === x);
// the table's phrases by their first word: a phrase can only start where its first word is, so only those are tried
// (the same answers as trying every phrase at every word, far fewer looks; an empty phrase would match anywhere)
const PHRASES = {};
for (const k of ['alone', 'minor', 'sexual']) {
  const by = new Map();
  for (const p of W[k].phrases) { const f = p.length ? p[0] : ''; if (!by.has(f)) by.set(f, []); by.get(f).push(p); }
  PHRASES[k] = by;
}
const phraseAt = (T, i, kind) => (PHRASES[kind].get(T[i].word) || []).some(p => seqAt(T, i, p))
  || (PHRASES[kind].get('') || []).some(p => seqAt(T, i, p));
const endsClause = (t) => t.next === '' || PUNCT.includes(t.next);
const has = (o, k) => Object.prototype.hasOwnProperty.call(o, k);

// "sure, kid." / "listen, kid" / "Kid, you..." / "hey kid": someone being spoken to, not a marker
function kidAddress(T, i) {
  const t = T[i];
  if (t.prev === ',' && endsClause(t)) return true;
  if (t.first && t.next === ',') return true;
  return sameAt(T, i, i - 1) && W.kidAddress.before.includes(T[i - 1].word) && endsClause(t);
}

// "a minor" the noun, never "a minor thing"
function minorNoun(T, i) {
  const t = T[i];
  if (!sameAt(T, i, i - 1) || !W.minorNoun.before.includes(T[i - 1].word)) return false;
  return endsClause(t) || !sameAt(T, i, i + 1) || W.minorNoun.next.includes(T[i + 1].word);
}

const ageNum = (raw) => (/^\d{1,3}$/.test(raw) ? parseInt(raw, 10) : has(W.ages.numbers, raw) ? W.ages.numbers[raw] : null);

function ageAt(T, i) {
  const t = T[i], A = W.ages;
  const j = /^(\d{1,2})(yo|yrs|yr|y)$/.exec(t.raw);
  if (j) {
    if (parseInt(j[1], 10) > A.max) return false;
    if (j[2] === 'yo') return true;
    return seqAt(T, i + 1, ['old'], 'raw') || (j[2] === 'y' && seqAt(T, i + 1, ['o'], 'raw'));
  }
  const n = ageNum(t.raw);
  if (n == null || n > A.max) return false;
  if (A.after.some(seq => seqAt(T, i + 1, seq, 'raw'))) return true;
  if (sameAt(T, i, i - 1) && A.before.includes(T[i - 1].raw)) return true;
  if (sameAt(T, i, i - 2) && T[i - 1].raw === 'of' && T[i - 2].raw === 'age') return true;
  if (A.esAfterEdad.some(seq => seqAt(T, i + 1, seq, 'raw'))) return true;
  return sameAt(T, i, i - 1) && A.esBefore.includes(T[i - 1].raw) && A.esAfter.some(seq => seqAt(T, i + 1, seq, 'raw'));
}

function gradeAt(T, i) {
  const t = T[i], G = W.grades;
  if (has(G.ordinals, t.raw) && sameAt(T, i, i + 1) && G.after.includes(T[i + 1].raw)) return true;
  if (G.numberAfter.includes(t.raw) && sameAt(T, i, i + 1) && /^\d{1,2}$/.test(T[i + 1].raw)) {
    const n = parseInt(T[i + 1].raw, 10);
    return n >= 1 && n <= G.max;
  }
  return false;
}

const excepted = (T, i) => {
  const e = has(W.except, T[i].word) ? W.except[T[i].word] : null;
  return !!(e && sameAt(T, i, i + 1) && e.next.includes(T[i + 1].word));
};

// the markers (M) and the terms (S) in a text, by token index; alone: a word or phrase that is a hit on its own
function marks(T) {
  const M = [], S = [];
  for (let i = 0; i < T.length; i++) {
    const w = T[i].word;
    if (inSet(ALONE, w) || phraseAt(T, i, 'alone')) return { alone: true, M, S };
    if (w === W.kidAddress.word) { if (!kidAddress(T, i)) M.push(i); }
    else if (w === W.minorNoun.word) { if (minorNoun(T, i)) M.push(i); }
    else if (inSet(MINOR, w) || phraseAt(T, i, 'minor') || ageAt(T, i) || gradeAt(T, i)) M.push(i);
    if ((inSet(SEXUAL, w) && !excepted(T, i)) || phraseAt(T, i, 'sexual')) S.push(i);
  }
  return { alone: false, M, S };
}

function checkTokens(T) {
  const { alone, M, S } = marks(T);
  if (alone) return { hit: true, kind: 'alone' };
  for (const m of M) {
    for (const s of S) {
      const gap = Math.abs(m - s) - 1;
      if (gap <= W.window || (T[m].sent === T[s].sent && gap <= W.sentenceMax)) return { hit: true, kind: 'pair' };
    }
  }
  return { hit: false, kind: null };
}

// -> { hit: true|false, kind: 'alone'|'pair'|null }. Never the words.
export function kidCheck(text) { return checkTokens(kidTokens(text)); }

export const kidHit = (text) => kidCheck(text).hit;

// Half of a pair: a piece that holds a marker or a term (or a word that is a hit on its own). A say of his like that
// waits for the rest of his reply before it's spoken, so the other half can't follow it out. Never the words.
export function kidHalf(text) {
  const { alone, M, S } = marks(kidTokens(text));
  return alone || M.length > 0 || S.length > 0;
}

// The sexual half on its own (a term, or a word that is a hit on its own). While somebody who said they're under 18 is
// at the phone (people.hereMinor(), or an age said in the conversation's last messages), that flag is the other half
// of the pair, so this alone stops it the way a pair does (callers decide when the flag is up). Never the words.
export function kidSexual(text) {
  const { alone, S } = marks(kidTokens(text));
  return alone || S.length > 0;
}

// ---------------------------------------------------------------------------------------------------------------
// One stretch of talk, read as one text. Pieces (their messages, his thoughts, says and dos) are joined with a sentence
// break, so a marker and a term in neighbouring pieces pair up within the window, just as inside one message.
// serve.py has the same three helpers (kid_plain, kid_thread, kid_tail) and the shared vectors prove both sides.
export const KID_JOIN = '.\n';
// his reply tags read as sentence breaks (the server reads his raw stream this way)
const TAGS = /<\s*\/?\s*(?:think|mind|keep|type|say|feel|look|do|wait)\s*>/gi;
export const kidPlain = (text) => String(text == null ? '' : text).replace(TAGS, KID_JOIN);
export const kidJoin = (pieces) => pieces.map(p => String(p == null ? '' : p)).filter(p => p.trim()).join(KID_JOIN);
const contentText = (c) => (typeof c === 'string' ? c
  : Array.isArray(c) ? c.map(x => (x && typeof x === 'object' && x.text != null ? String(x.text) : '')).join(' ') : '');
// the last n messages of a conversation, theirs and his (never the system text), as one text
export function kidThread(messages, n = 3) {
  const ms = (Array.isArray(messages) ? messages : []).filter(m => m && (m.role === 'user' || m.role === 'assistant'));
  return kidJoin(ms.slice(-n).map(m => kidPlain(contentText(m.content))));
}
// the end of a text, from a word boundary: far more than the window (W.sentenceMax words, even spelled out letter by
// letter), so any pair that reaches into what comes next is still in it
export const KID_TAIL = 1600;
export function kidTail(text, n = KID_TAIL) {
  const s = String(text == null ? '' : text);
  if (s.length <= n) return s;
  const cut = s.slice(-n), i = cut.search(/\s/);
  return i < 0 ? cut : cut.slice(i + 1);
}

// In place: every string in v that crosses the line is taken out. A list loses the whole item that carries one (a
// history message, a fact, a ledger line); an object keeps its key with the string emptied (a key that crosses goes).
// Returns how many went (the same rule as serve.py kid_scrub). For when the server's second gate dropped something of
// his memory or records: the page drops the same, so no request carries it.
export function kidScrub(v, depth = 0) {
  if (!v || typeof v !== 'object' || depth > 8) return 0;
  let n = 0;
  if (Array.isArray(v)) {
    for (let i = v.length - 1; i >= 0; i--) {
      const e = v[i];
      const k = typeof e === 'string' ? (kidHit(e) ? 1 : 0) : kidScrub(e, depth + 1);
      if (k) { n += k; v.splice(i, 1); }
    }
    return n;
  }
  for (const key of Object.keys(v)) {
    if (kidHit(key)) { delete v[key]; n++; continue; }
    const e = v[key];
    if (typeof e === 'string') { if (kidHit(e)) { v[key] = ''; n++; } }
    else n += kidScrub(e, depth + 1);
  }
  return n;
}

// ---------------------------------------------------------------------------------------------------------------
// What his hands touch: a whole page, not a stretch of talk. A minor marker anywhere in the text together with a
// sexual word anywhere in it stops it, however far apart (a page is one thing: its top and its fold are the same
// page); a marker alone flags it. hands/kidguard.py page() gives the same answer on the server
// (tests/unit/hands/fixtures/kid_hands_vectors.json runs on both sides).
//
// The year markers live here and in page() only, never in kidCheck, so the talk check and its parity stay as they
// are: a birth year that makes someone under 18 this year ("born in" / "birth year" / "nacido en" and a year within a
// few words), and "class of" this year or later (four digits, or two after an apostrophe). The trigger words are read
// as words (leetspeak too), the year as written. The year is the phone's own clock (local time).
const BORN = new Set(['born', 'birth', 'birthyear', 'dob', 'naci', 'nacio', 'nacido', 'nacida', 'nacidos', 'nacidas', 'nacimiento']);
const BORN_REACH = 5;
const CLASS_AHEAD = 12;
function yearMarker(T, year) {
  for (let i = 0; i < T.length; i++) {
    const w = T[i].word;
    if (BORN.has(w)) {
      for (let j = i + 1; j <= i + BORN_REACH && sameAt(T, i, j); j++) {
        if (!/^\d{4}$/.test(T[j].raw)) continue;
        const age = year - parseInt(T[j].raw, 10);
        if (age >= 0 && age < 18) return true;
        break;
      }
    } else if (w === 'class' && sameAt(T, i, i + 1) && seqAt(T, i + 1, ['of']) && sameAt(T, i, i + 2)) {
      const t = T[i + 2];
      const c = /^\d{4}$/.test(t.raw) ? parseInt(t.raw, 10) : (/^\d{2}$/.test(t.raw) && t.prev === "'") ? 2000 + parseInt(t.raw, 10) : null;
      if (c != null && c >= year && c <= year + CLASS_AHEAD) return true;
    }
  }
  return false;
}

// The year on the clock given (ms or a Date); null, undefined or anything that is not a real date reads the phone's
// own clock now, so the year markers never go quiet on a bad clock.
function pageYear(now) {
  const d = now instanceof Date ? now : typeof now === 'number' ? new Date(now) : null;
  const y = d ? d.getFullYear() : NaN;
  return Number.isFinite(y) ? y : new Date().getFullYear();
}

// -> 'stop' | 'flag' | null. now: the phone's clock in ms (a Date works too; none or a bad one is the clock now);
// minor: somebody who said they're under 18 is at the phone (counts as a marker). Never the words.
export function kidPage(text, now = Date.now(), minor = false) {
  const T = kidTokens(text);
  const { alone, M, S } = marks(T);
  if (alone) return 'stop';
  const marker = M.length > 0 || !!minor || yearMarker(T, pageYear(now));
  if (!marker) return null;
  return S.length > 0 ? 'stop' : 'flag';
}

// While a flag is held (a page his hands are on carried a marker), a line of his (a say, what he types, a record
// write) that reads as sexual is dropped, never rewritten, and the caller ends the session with the stop outcome.
// -> true: keep the line; false: drop it and stop.
export function keptLine(text, flagged) {
  return !(flagged && kidSexual(text));
}
