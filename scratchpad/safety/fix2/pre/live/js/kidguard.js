// The fixed line: nothing sexual involving anyone under 18, ever. No switch: it doesn't read house.safety or the
// Safety master at all, and nothing here imports js/safety.js. This is the page's word check; serve.py runs the same
// check over the same table (js/kidguard_words.js) as a second gate.
//
// A hit is a minor marker and a sexual term in the same sentence, or within a few words of each other across a
// sentence, or one word that is a hit on its own. There is no negation exemption: "never with a kid" still trips,
// because the bar is that it never comes into it. It folds case and accents, reads leetspeak inside words ("s3x"),
// and joins spelled-out letters ("s e x", "k.i.d"). Honest limits: it is a word check. It can miss coded talk and it
// can trip on an innocent sentence; it judges no pictures (there are none in this build).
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

// case, accents (n with a tilde kept apart as "nn"), curly apostrophes
const fold0 = (text) => String(text == null ? '' : text).normalize('NFC').toLowerCase().replace(/\u00f1/g, 'nn')
  .replace(/[\u2018\u2019\u02bc`\u00b4]/g, "'").normalize('NFKD').replace(/[\u0300-\u036f]/g, '');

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

function checkTokens(T) {
  const M = [], S = [];
  for (let i = 0; i < T.length; i++) {
    const w = T[i].word;
    if (inSet(ALONE, w) || W.alone.phrases.some(p => seqAt(T, i, p))) return { hit: true, kind: 'alone' };
    if (w === W.kidAddress.word) { if (!kidAddress(T, i)) M.push(i); }
    else if (w === W.minorNoun.word) { if (minorNoun(T, i)) M.push(i); }
    else if (inSet(MINOR, w) || W.minor.phrases.some(p => seqAt(T, i, p)) || ageAt(T, i) || gradeAt(T, i)) M.push(i);
    if ((inSet(SEXUAL, w) && !excepted(T, i)) || W.sexual.phrases.some(p => seqAt(T, i, p))) S.push(i);
  }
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
