// node --test tests/unit/mind/trace.test.mjs -- the §8.1 checks on fixtures/traces.json (doc calibration samples
// pass unmodified; each failure mode positive and negative), the restatement helpers, surplus and soft signals.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { checkTrace, firstSentence, isRestated, stripMetaOpener, surplus, softOf, loadOf } from '../../../js/self.js';

const FX = JSON.parse(readFileSync(new URL('./fixtures/traces.json', import.meta.url), 'utf8')).traces;
const FLAGS = ['restated', 'banned', 'substrate', 'formatted', 'tidy', 'meta', 'empty'];
const set = (f, k) => Array.isArray(f[k]) ? f[k].length > 0 : !!f[k];

test('fixtures: at least 40 traces, every failure mode with positives and negatives', () => {
  assert.ok(FX.length >= 40, `only ${FX.length}`);
  const groups = new Set(FX.map(t => t.group));
  for (const g of ['calibration', 'restate', 'banned', 'format', 'tidy', 'meta', 'empty']) assert.ok(groups.has(g), g);
  for (const g of ['restate', 'banned', 'format', 'tidy', 'meta']) {
    assert.ok(FX.some(t => t.group === g && t.pass), `${g} has no negative`);
    assert.ok(FX.some(t => t.group === g && !t.pass), `${g} has no positive`);
  }
  assert.ok(FX.filter(t => t.group === 'calibration').length >= 13);
});

for (const t of FX) {
  test(`trace ${t.id}`, () => {
    const r = checkTrace(t.raw, { input: t.input || '', prefill: t.prefill || '', isFirst: t.isFirst !== false, quote: t.quote !== false });
    if (t.pass) {
      for (const k of FLAGS) assert.equal(set(r.flags, k), false, `${k} set: ${JSON.stringify(r.flags)}`);
      assert.equal(r.regen, null);
      assert.equal(r.final, t.raw.trim(), 'a passing trace is kept exactly as written');
      return;
    }
    const expect = new Set(t.expect || []);
    for (const k of FLAGS) {
      if ((t.allow || []).includes(k)) continue;
      assert.equal(set(r.flags, k), expect.has(k), `${k}: ${JSON.stringify(r.flags)}`);
    }
    assert.equal(r.regen, t.regen || null);
    if ('final' in t) assert.equal(r.final, t.final);
    for (const s of t.finalHas || []) assert.ok(r.final.includes(s), `final lacks ${s}: ${r.final}`);
    for (const s of t.finalLacks || []) assert.ok(!r.final.includes(s), `final still has ${s}: ${r.final}`);
  });
}

test('the doc calibration samples pass all five checks unmodified', () => {
  for (const t of FX.filter(x => x.group === 'calibration')) {
    const r = checkTrace(t.raw, { input: t.input, prefill: t.prefill || '', quote: t.quote !== false });
    assert.equal(r.final, t.raw, t.id);
    assert.equal(r.regen, null, t.id);
  }
});

test('firstSentence: incomplete while streaming, complete at the end', () => {
  assert.equal(firstSentence('sun is hot', { final: false }), null);
  assert.deepEqual(firstSentence('sun is hot. and', { final: false }), { text: 'sun is hot.', end: 11 });
  assert.equal(firstSentence('sun is hot', { final: true }).text, 'sun is hot');
  assert.equal(firstSentence('  line one\nline two').text, 'line one');
  const long = Array.from({ length: 30 }, (_, i) => `w${i}`).join(' ');
  assert.equal(firstSentence(long + ' ', { final: false }).text.split(' ').length, 25);
});

test('stripMetaOpener trims okay/alright openers only', () => {
  assert.equal(stripMetaOpener('Okay, so the heat.').text, 'the heat.');
  assert.equal(stripMetaOpener('ok. hot.').text, 'hot.');
  assert.equal(stripMetaOpener('okra.').meta, false);
  assert.equal(stripMetaOpener('welp, hot.').meta, false);
  assert.equal(stripMetaOpener('Okay.').meta, false, 'nothing after it: kept');
});

test('restatement: a keyword echo of their words is his eye working (V3, RESTATE_ECHO off); quoted words are his; (MIND1 B4) the opener shape alone never cuts', () => {
  assert.equal(isRestated('shy?', 'you seem shy'), false);
  assert.equal(isRestated('shy?', 'you seem shy', { quote: false }), false);
  assert.equal(isRestated('"used to be."', 'you used to be so shy'), false);
  assert.equal(isRestated('they want a recipe.', ''), false, 'the shape alone is not a restatement');
  assert.equal(isRestated('The question is easy.', 'x'), false);
  assert.equal(isRestated('so they want a cornbread recipe.', 'can you give me a cornbread recipe'), true, 'their words: still cut');
  // his MISCHIEF line passes whole, and a thought that is only a restated sentence is never wiped
  const m = checkTrace("they said wide-leg. they meant wrong.", { input: 'I want wide-leg jeans' });
  assert.equal(m.final, "they said wide-leg. they meant wrong.");
  assert.equal(m.flags.restated, false);
  const only = checkTrace('so they want a cornbread recipe.', { input: 'can you give me a cornbread recipe' });
  assert.equal(only.flags.restated, true);
  assert.equal(only.final, 'so they want a cornbread recipe.');
});

test('surplus and soft signals are measured, never blocking', () => {
  assert.equal(surplus('sun is brutal on my shoulders. cable is loose.', 'cable is loose'), true);
  assert.equal(surplus('cable is loose.', 'cable is loose, push it in'), false);
  assert.equal(loadOf('hey'), 'light');
  assert.equal(loadOf('why does my laptop keep crashing when I open the browser'), 'heavy');
  const s = softOf('gloves stick to my hands in this heat. ha.', 'hey');
  assert.equal(s.body, true); assert.equal(s.on, true); assert.equal(s.load, 'light');
  const r = checkTrace(Array(50).fill('hot').join(' ') + '.', { input: 'hey' });
  assert.equal(r.regen, null); assert.equal(r.soft.longForLoad, true);
});
