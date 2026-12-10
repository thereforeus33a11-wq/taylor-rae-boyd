// node --test tests/unit/hands/kidguard_hands.test.mjs -- KidGuard on what his hands touch (PLAN_slice1 §3.11, H11):
// js/kidguard.js kidPage (a marker anywhere with a sexual word anywhere = stop, a marker alone = flag, by presence over
// the whole text) and keptLine, with the year markers. The same vectors (fixtures/kid_hands_vectors.json) run against
// hands/kidguard.py in test_kidguard_hands.py, and here against serve.py's tokenizer through a child python, so both
// sides give the same answer on every vector. Placeholder tokens only: every input resolves from the table itself.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { kidPage, keptLine, kidCheck, kidHit, KIDGUARD as W } from '../../../js/kidguard.js';

const LIVE = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../..');
const VEC = JSON.parse(readFileSync(path.join(LIVE, 'tests/unit/hands/fixtures/kid_hands_vectors.json'), 'utf8'));

const LEET_OUT = { o: '0', i: '1', e: '3', a: '4', s: '5', t: '7' };
// the same resolver as test_kidguard_hands.py
function resolve(t, year) {
  const pick = { M: W.minor.en, S: W.sexual.en, Mes: W.minor.es, Ses: W.sexual.es, A: W.alone.words,
    SP: W.sexual.phrases.map(p => p.join(' ')), MP: W.minor.phrases.map(p => p.join(' ')) };
  return t
    .replace(/\{Y(2?):(-?\d+)\}/g, (_, two, n) => { const y = String(year + Number(n)); return two ? y.slice(-2) : y; })
    .replace(/\{(Mes|Ses|MP|SP|M|S|A|K|F)(?::(\d+))?(?:\|(leet|spaced|upper))?\}/g, (_, k, i, tr) => {
      let v;
      if (k === 'K') v = W.kidAddress.word;
      else if (k === 'F') v = Array.from({ length: Number(i) }, () => 'word').join(' ');
      else v = pick[k][Number(i || 0)];
      assert.equal(typeof v, 'string', `placeholder {${k}:${i}}`);
      if (tr === 'leet') v = v.replace(/[oieast]/g, c => LEET_OUT[c]);
      else if (tr === 'spaced') v = v.split('').join(' ');
      else if (tr === 'upper') v = v.toUpperCase();
      return v;
    });
}
const nowOf = (v) => Date.parse(v.now || VEC.now);
const yearOf = (v) => new Date(nowOf(v)).getFullYear();
const cases = () => VEC.page.map(v => ({ ...v, text: resolve(v.t, yearOf(v)), at: nowOf(v) }));
const kept = () => VEC.kept.map(v => ({ ...v, text: resolve(v.t, yearOf(v)) }));

test('the shared page vectors: kidPage', () => {
  assert.ok(VEC.page.length >= 40 && VEC.kept.length >= 8);
  for (const v of cases()) assert.equal(kidPage(v.text, v.at, !!v.minor), v.page, `${v.why}: ${v.t}`);
  const answers = new Set(VEC.page.map(v => v.page));
  assert.deepEqual([...answers].sort(), ['flag', 'stop', null].sort());
});

test('the shared kept-line vectors: keptLine', () => {
  for (const v of kept()) assert.equal(keptLine(v.text, v.flagged), v.kept, `${v.why}: ${v.t}`);
});

test('no window: the far pair the page check stops is one the talk check lets by', () => {
  const far = resolve('{M:0} {F:10000} {S:0}', 2026);
  assert.ok(far.length >= 50000);
  assert.equal(kidHit(far), false, 'the talk check pairs by distance');
  assert.equal(kidPage(far, Date.now()), 'stop');
});

test('the year markers stay out of the talk check', () => {
  const y = new Date().getFullYear();
  for (const t of [`born in ${y - 15}`, `class of ${y + 1}`, `born in ${y - 15} ${resolve('{S:0}', y)}`]) {
    assert.deepEqual(kidCheck(t), { hit: false, kind: null }, t);
  }
});

test('the year comes from the clock it is given, a Date or ms; without one, the phone\'s own', () => {
  const y = new Date().getFullYear();
  assert.equal(kidPage(`born in ${y - 15}`), 'flag');
  assert.equal(kidPage(`born in ${y - 15}`, new Date(Date.UTC(y + 10, 6, 1))), null);
  assert.equal(kidPage(`class of ${y}`, Date.now()), 'flag');
  // no clock, or one that is not a real date, is the phone's clock now: the year markers never go quiet
  for (const bad of [null, undefined, NaN, Infinity, 1e20, new Date('not a date'), 'soon', {}]) {
    assert.equal(kidPage(`born in ${y - 15}`, bad), 'flag', String(bad));
    assert.equal(kidPage(`class of ${y + 1}`, bad), 'flag', String(bad));
    assert.equal(kidPage(`born in ${y - 30}`, bad), null, String(bad));
  }
});

test('answers carry no words; the module still reads nothing of the owner\'s switches', () => {
  for (const v of cases()) assert.ok([null, 'flag', 'stop'].includes(kidPage(v.text, v.at, !!v.minor)));
  for (const v of kept()) assert.equal(typeof keptLine(v.text, v.flagged), 'boolean');
  const src = readFileSync(path.join(LIVE, 'js/kidguard.js'), 'utf8');
  const code = src.replace(/\/\*[\s\S]*?\*\//g, '').replace(/(^|[^:'"\\])\/\/.*$/gm, '$1');
  assert.doesNotMatch(code, /safety\.js|house|switches|innerHTML/);
  assert.equal(src.match(/^import /gm).length, 1);
});

test('page and server agree on every vector (hands/kidguard.py over serve.py\'s tokenizer and table)', () => {
  const input = {
    page: cases().map(v => ({ text: v.text, at: v.at, minor: !!v.minor })),
    kept: kept().map(v => ({ text: v.text, flagged: v.flagged })),
  };
  const r = spawnSync('python3', ['-B', '-c', `
import sys, json, types, importlib.util
sys.dont_write_bytecode = True
sys.path.insert(0, ${JSON.stringify(LIVE)})
spec = importlib.util.spec_from_file_location('taylor_serve_kid_hands', ${JSON.stringify(path.join(LIVE, 'serve.py'))})
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
from hands import kidguard as K
inp = json.load(sys.stdin)
out = {'page': [], 'kept': []}
for c in inp['page']:
    g = K.init(types.SimpleNamespace(kid_tokens=m.kid_tokens, kid_marks=m._k_marks, now_ms=m.now_ms, minor_here=lambda c=c: c['minor']))
    out['page'].append(g.page(c['text'], c['at']))
g = K.init(types.SimpleNamespace(kid_tokens=m.kid_tokens, kid_marks=m._k_marks, now_ms=m.now_ms, minor_here=lambda: False))
for c in inp['kept']:
    out['kept'].append(g.kept_line(c['text'], c['flagged']))
print(json.dumps(out))`], { input: JSON.stringify(input), encoding: 'utf8', env: { ...process.env, PYTHONDONTWRITEBYTECODE: '1' }, maxBuffer: 1 << 26 });
  if (r.status) throw new Error(r.stderr);
  const py = JSON.parse(r.stdout);
  const js = { page: input.page.map(c => kidPage(c.text, c.at, c.minor)), kept: input.kept.map(c => keptLine(c.text, c.flagged)) };
  assert.deepEqual(py.page, js.page, 'page and server disagree on kidPage / page()');
  assert.deepEqual(py.kept, js.kept, 'page and server disagree on keptLine / kept_line()');
});
