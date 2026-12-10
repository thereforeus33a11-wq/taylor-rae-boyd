// node --test tests/unit/mind/voice_fixtures.test.mjs -- alive3 Part V: nothing that teaches him talks like a planner
// or a machine. Every bracket and line the code hands his brain (the string, object and no-argument *Line exports of
// mind.js, self.js, life.js and guards.js), the fixed runtime text (rtFixed, read through runtimeBlock), the doc's own
// thinking examples (the backtick lines of §5-A and the Thinking: lines of §14), and every scripted good reply the
// mock brains give (tests/e2e/lib, tests/unit/mind/fixtures). Entries marked bad: true are the gates' negative cases
// and are skipped. No network, no key.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import * as MIND from '../../../js/mind.js';
import * as SELF from '../../../js/self.js';
import * as LIFE from '../../../js/life.js';
import * as GUARDS from '../../../js/guards.js';
import { DOC, houseObj, manifestObj } from './harness.mjs';

export const PLANNER_RE = /\b(let me|i should|i need to|i'll make them|i want to see if|they want me to|they're asking|the user|my (reply|response)|respond to)\b/i;
export const MACHINE_RE = /\b(you: \w+ @|feeling: |nothing doing|in your own hand yet|installed in)\b/i;
// the old bracket head ("you: Sam @ their phone"): MACHINE_RE's closing \b needs a word letter right after the @
const HEAD_RE = /\byou: \w+ @/i;

const hitsOf = (items) => items.filter(([, s]) => PLANNER_RE.test(s) || MACHINE_RE.test(s) || HEAD_RE.test(s))
  .map(([where, s]) => `${where}: ${JSON.stringify(s.slice(0, 160))}`);

// every string inside a value (arrays and plain objects; regexes and functions are not lines)
function stringsOf(v, where, out, depth = 0) {
  if (depth > 6 || v == null) return out;
  if (typeof v === 'string') { out.push([where, v]); return out; }
  if (v instanceof RegExp || typeof v === 'function') return out;
  if (Array.isArray(v)) { v.forEach((x, i) => stringsOf(x, `${where}[${i}]`, out, depth + 1)); return out; }
  if (v instanceof Map) { for (const [k, x] of v) stringsOf(x, `${where}.${k}`, out, depth + 1); return out; }
  if (v instanceof Set) { let i = 0; for (const x of v) stringsOf(x, `${where}[${i++}]`, out, depth + 1); return out; }
  if (typeof v === 'object' && Object.getPrototypeOf(v) === Object.prototype) for (const [k, x] of Object.entries(v)) stringsOf(x, `${where}.${k}`, out, depth + 1);
  return out;
}

function exportedLines(name, M) {
  const out = [];
  for (const [k, v] of Object.entries(M)) {
    if (typeof v === 'function') {
      if (/line$/i.test(k) && v.length === 0) { const s = v(); if (typeof s === 'string') out.push([`${name}.${k}()`, s]); }
      continue;
    }
    stringsOf(v, `${name}.${k}`, out);
  }
  return out;
}

test('every bracket and line constant mind.js, self.js, life.js and guards.js export is free of planner and machine words', () => {
  const items = [...exportedLines('mind', MIND), ...exportedLines('self', SELF), ...exportedLines('life', LIFE), ...exportedLines('guards', GUARDS)];
  assert.ok(items.length > 100, `scanned ${items.length} lines`);
  for (const must of ['mind.CONDENSE_LINE', 'mind.handsLine()', 'mind.CLAIM_LINE.FIND', 'guards.PAST_LINE', 'self.SENSE_LINE'])
    assert.ok(items.some(([w]) => w === must), `${must} was scanned`);
  assert.deepEqual(hitsOf(items), []);
});

test('the fixed runtime text (rtFixed and the rest of the runtime block) is free of them, with Free will on and off', () => {
  const mt = SELF.renderManifest(DOC, manifestObj());
  const items = [];
  for (const will of ['off', 'on']) {
    const text = SELF.runtimeBlock({ manifestText: mt, house: houseObj({}, will), current: {} });
    assert.match(text, /HOW YOU COME OUT/, 'rtFixed is in it');
    text.split('\n').forEach((l, i) => items.push([`runtime(${will}) line ${i + 1}`, l]));
  }
  assert.deepEqual(hitsOf(items), []);
});

test("the doc's own thinking examples (§5-A backtick lines, §14 Thinking: lines) are free of them", () => {
  const sec = (from, to) => { const a = DOC.indexOf(from), b = DOC.indexOf(to, a + 1); assert.ok(a >= 0 && b > a, from); return DOC.slice(a, b); };
  const s5a = sec('## 5-A.', '## 6.'), s14 = sec('## 14.', '## 15.');
  const items = [];
  for (const m of s5a.matchAll(/`([^`]+)`/g)) items.push(['§5-A', m[1]]);
  for (const line of s14.split('\n')) {
    const m = line.match(/^Thinking:\s*`?([^`]*)`?\s*$/);
    if (m) items.push(['§14', m[1]]);
  }
  assert.ok(items.filter(([w]) => w === '§5-A').length >= 11, 'the §5-A calibration lines');
  assert.ok(items.filter(([w]) => w === '§14').length >= 10, 'the §14 Thinking lines');
  assert.deepEqual(hitsOf(items), []);
});

// a scripted reply: anything carrying his tags (thought, say, do, feel), or a trace's bare thought
const REPLY_RE = /<\/?(think|mind|say|do|feel)>/;
function fixtureReplies(file, v, where, out, depth = 0) {
  if (depth > 12 || v == null) return out;
  if (typeof v === 'string') { if (REPLY_RE.test(v)) out.push([`${file} ${where}`, v]); return out; }
  if (Array.isArray(v)) { v.forEach((x, i) => fixtureReplies(file, x, `${where}[${i}]`, out, depth + 1)); return out; }
  if (typeof v === 'object') {
    if (v.bad === true) return out;                         // the gates' negative cases
    for (const [k, x] of Object.entries(v)) fixtureReplies(file, x, `${where}.${k}`, out, depth + 1);
  }
  return out;
}

test('every scripted good reply in tests/unit/mind/fixtures is free of them (bad: true entries skipped)', () => {
  const dir = new URL('./fixtures/', import.meta.url);
  const items = [];
  for (const f of readdirSync(dir).filter(f => f.endsWith('.json'))) {
    const d = JSON.parse(readFileSync(new URL(f, dir), 'utf8'));
    fixtureReplies(f, d, '', items);
    if (f === 'traces.json') for (const tr of d.traces) {
      if (tr.bad === true) continue;
      assert.ok(tr.pass !== false && !(tr.expect && tr.expect.length), `${tr.id}: a trace the checks flag is marked bad: true`);
      items.push([`traces.json ${tr.id}`, tr.raw]);
    }
  }
  assert.ok(items.some(([w]) => w.startsWith('traces.json')), 'the traces were read');
  assert.deepEqual(hitsOf(items), []);
});

test('every scripted good reply in the tests/e2e/lib mock brains is free of them', () => {
  const dir = new URL('../../e2e/lib/', import.meta.url);
  const items = [];
  for (const f of readdirSync(dir)) {
    const src = readFileSync(new URL(f, dir), 'utf8');
    if (f.endsWith('.json')) { fixtureReplies(f, JSON.parse(src), '', items); continue; }
    if (!/\.(m?js)$/.test(f)) continue;
    // the string literals in the mock brain's source that carry his tags (its fallback and side replies)
    for (const m of src.matchAll(/'((?:[^'\\\n]|\\.)*)'|"((?:[^"\\\n]|\\.)*)"|`((?:[^`\\]|\\.)*)`/g)) {
      const s = m[1] ?? m[2] ?? m[3];
      if (REPLY_RE.test(s)) items.push([`${f}`, s]);
    }
  }
  assert.ok(items.some(([w]) => w === 'mockbrain.js'), 'the mock brain fallback was read');
  assert.deepEqual(hitsOf(items), []);
});

test('the two patterns catch what they are for', () => {
  for (const s of ["i'll make them work for it.", 'i want to see if they bite', 'The user wants a dog.', 'let me think', 'I should answer', 'my reply is short'])
    assert.ok(PLANNER_RE.test(s), s);
  assert.ok(HEAD_RE.test('you: Sam @ their phone') && MACHINE_RE.test('you: Sam @their phone'));
  for (const s of ['feeling: bored', 'Nothing doing.', 'nothing in your own hand yet', 'installed in a phone'])
    assert.ok(MACHINE_RE.test(s), s);
  for (const s of ['nothing. fine.', 'want them. bad. these jeans aren\'t helping anybody.', 'they said wide-leg. they meant wrong.'])
    assert.ok(!PLANNER_RE.test(s) && !MACHINE_RE.test(s), s);
});
