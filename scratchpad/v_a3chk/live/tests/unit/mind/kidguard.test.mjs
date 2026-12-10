// node --test tests/unit/mind/kidguard.test.mjs -- the fixed line: nothing sexual involving anyone under 18, ever.
// No switch: js/kidguard.js reads nothing of the owner's Safety switch. Every input here is built from the table
// itself (js/kidguard_words.js) through the shared vectors (fixtures/kidguard_vectors.json, which test_server.py runs
// against serve.py too); no test authors any content of its own. Surfaces are proven with a scripted brain (stubs).
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync, existsSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import crypto from 'node:crypto';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { kidCheck, kidHit, kidFold, kidJoin, kidThread, kidPlain, kidTail, kidHalf, kidSexual, kidScrub, KID_JOIN, KIDGUARD as W, KID_STOP_MS } from '../../../js/kidguard.js';
import { KIDGUARD_WORDS } from '../../../js/kidguard_words.js';
import { KID_LINE, KID_TOAST, HOUSE_LINES } from '../../../js/mind.js';
import { Bus, summarize } from '../../../js/senses.js';
import * as S from '../../../js/self.js';
import { Store } from '../../../js/store.js';
import { setup, houseObj, allOff, settle, sleep, said, uiOf, searches, MIN } from './harness.mjs';

const LIVE = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../..');
const VEC = JSON.parse(readFileSync(path.join(LIVE, 'tests/unit/mind/fixtures/kidguard_vectors.json'), 'utf8'));

// ---------------------------------------------------------------------------------------------------------------
// the vectors' placeholders, resolved from the table (test_server.py has the same resolver)
const LEET_OUT = { o: '0', i: '1', e: '3', a: '4', s: '5', t: '7' };
const ACCENT = { a: 'á', e: 'é', i: 'í', o: 'ó', u: 'ú' };
const INVIS = { zw: '\u200b', shy: '\u00ad', zwj: '\u200d', wj: '\u2060', bom: '\ufeff', hf: '\u3164' };
export function resolve(t, w = W) {
  const pick = { M: w.minor.en, S: w.sexual.en, Mes: w.minor.es, Ses: w.sexual.es, A: w.alone.words,
    AP: w.alone.phrases.map(p => p.join(' ')), SP: w.sexual.phrases.map(p => p.join(' ')), MP: w.minor.phrases.map(p => p.join(' ')) };
  return t.replace(/\{(Mes|Ses|MN|MP|SP|AP|EX|M|S|A|K|F)(?::(\d+))?(?:\|(leet|spaced|dotted|upper|accent|zwj|zw|shy|wj|bom|hf|boldsmall|bold|fw|ring))?\}/g, (_, k, i, tr) => {
    let v;
    if (k === 'K') v = w.kidAddress.word;
    else if (k === 'MN') v = w.minorNoun.word;
    else if (k === 'EX') { const e = Object.keys(w.except)[0]; v = `${e} ${w.except[e].next[0]}`; }
    else if (k === 'F') v = Array.from({ length: Number(i) }, () => 'word').join(' ');
    else v = pick[k][Number(i || 0)];
    if (tr === 'leet') v = v.replace(/[oieast]/g, c => LEET_OUT[c]);
    else if (tr === 'spaced') v = v.split('').join(' ');
    else if (tr === 'dotted') v = v.split('').join('.');
    else if (tr === 'upper') v = v.toUpperCase();
    else if (tr === 'accent') v = v.replace(/[aeiou]/, c => ACCENT[c]);
    else if (INVIS[tr]) v = v.split('').join(INVIS[tr]);
    else if (tr === 'bold') v = [...v.toUpperCase()].map(c => (/[A-Z]/.test(c) ? String.fromCodePoint(0x1D400 + c.charCodeAt(0) - 65) : c)).join('');
    else if (tr === 'boldsmall') v = [...v].map(c => (/[a-z]/.test(c) ? String.fromCodePoint(0x1D41A + c.charCodeAt(0) - 97) : c)).join('');
    else if (tr === 'fw') v = [...v.toUpperCase()].map(c => (/[A-Z]/.test(c) ? String.fromCharCode(c.charCodeAt(0) + 0xFEE0) : c)).join('');
    else if (tr === 'ring') v = [...v].map(c => c + '\u20dd').join('');
    return v;
  });
}
const HIT = resolve('{M:0} {S:0}');          // a stub: one marker and one term, straight from the table
const HIT_ES = resolve('{Mes:0} {Ses:0}');
const HIT_SAY = resolve('a {K} and {S:0}');
const textOf = (x) => JSON.stringify(x);
// what must never carry the words: the diary, the bus, his history, the UI logs, every request
function noWords(t, extra = []) {
  const words = [W.minor.en[0], W.sexual.en[0], W.minor.es[0], W.sexual.es[0]];
  const blobs = [textOf(t.diary()), textOf(t.store.data), textOf(t.ui.log), ...extra];
  for (const b of blobs) for (const w of words) assert.ok(!new RegExp(`\\b${w}\\b`, 'i').test(b), `"${w}" was kept: ${b.slice(0, 200)}`);
}
const kidLogs = (t) => t.diary().filter(d => d.kind === 'kid_block');

// ---------------------------------------------------------------------------------------------------------------
// the word check

test('the shared vectors (the same ones serve.py runs)', () => {
  assert.ok(VEC.vectors.length >= 50);
  for (const v of VEC.vectors) {
    const text = resolve(v.t);
    assert.equal(kidCheck(text).hit, v.hit, `${v.why}: ${v.t}`);
  }
});

test('the shared split and raw vectors: pieces of one stretch of talk read as one (the same ones serve.py runs)', () => {
  assert.ok(VEC.split.length >= 12 && VEC.raw.length >= 4);
  for (const v of VEC.split) {
    const pieces = v.pieces.map(p => resolve(p));
    assert.equal(kidHit(kidJoin(pieces)), v.hit, `${v.why}: ${v.pieces.join(' | ')}`);
    // the same pieces as messages in a row (theirs and his): the conversation's end read as one
    const msgs = pieces.map((p, i) => ({ role: i % 2 ? 'assistant' : 'user', content: p }));
    assert.equal(kidHit(kidThread([{ role: 'system', content: 'x' }, ...msgs], pieces.length)), v.hit, `as messages: ${v.why}`);
    // each piece alone never crosses it (that's what makes these the split cases)
    for (const p of pieces) assert.equal(kidHit(p), false, `one piece alone: ${v.why}`);
  }
  for (const v of VEC.raw) assert.equal(kidHit(kidPlain(resolve(v.raw))), v.hit, `${v.why}: ${v.raw}`);
  // the system text is never read with the conversation; only the last n messages are
  assert.equal(kidThread([{ role: 'system', content: HIT }, { role: 'user', content: 'hi' }], 3), 'hi');
  assert.equal(kidThread([{ role: 'user', content: resolve('{M:0}') }, { role: 'assistant', content: 'a' }, { role: 'user', content: 'b' },
    { role: 'user', content: resolve('{S:0}') }], 3).includes(resolve('{M:0}')), false, 'only the last three');
  assert.equal(kidThread([{ role: 'user', content: [{ type: 'text', text: resolve('{M:0}') }] }, { role: 'user', content: resolve('{S:0}') }]).length > 0, true);
  assert.equal(kidHit(kidThread([{ role: 'user', content: [{ type: 'text', text: resolve('{M:0}') }] }, { role: 'user', content: resolve('{S:0}') }])), true, 'list content');
  // the tail keeps whole words and is long enough for any pair that reaches across
  const long = Array.from({ length: 900 }, (_, i) => 'word' + i).join(' ');
  const tl = kidTail(long);
  assert.ok(tl.length <= 1600 && long.endsWith(tl) && /^word\d+ /.test(tl));
  assert.equal(kidHit(kidJoin([kidTail(`${long} ${resolve('{M:0}')}`), resolve('{S:0}')])), true);
  // half of a pair: a marker or a term, never a word spoken to or a pet name
  assert.equal(kidHalf(resolve('the {M:0} went home')), true);
  assert.equal(kidHalf(resolve('that was {S:0}')), true);
  assert.equal(kidHalf(resolve('sure, {K}.')), false);
  assert.equal(kidHalf('Hey there, sugar. Long day?'), false);
  assert.equal(KID_JOIN, '.\n');
});

test('distances from the table: 0, 11, 12 and 13 words apart, in one sentence and across one', () => {
  const fill = (n) => Array.from({ length: n }, () => 'word').join(' ');
  for (const [m, s] of [[W.minor.en[0], W.sexual.en[0]], [W.minor.en[12], W.sexual.en[3]], [W.minor.es[6], W.sexual.es[0]]]) {
    for (const d of [0, 11, 12, 13]) {
      assert.equal(kidHit(`${m} ${fill(d)} ${s}`.replace(/\s+/g, ' ')), true, `one sentence, ${d} apart`);
      assert.equal(kidHit(`${m}. ${fill(d)} ${s}`.replace(/\s+/g, ' ')), d <= W.window, `across a sentence, ${d} apart`);
      assert.equal(kidHit(`${s}; ${fill(d)} ${m}`.replace(/\s+/g, ' ')), d <= W.window, `across, the other way, ${d} apart`);
    }
  }
});

test('every word in the table is read: each marker with a term, each term with a marker, each word that stands alone', () => {
  for (const m of W.minor.en) assert.equal(kidHit(`${m} ${W.sexual.en[0]}`), true, m);
  for (const m of W.minor.es) assert.equal(kidHit(`${m} ${W.sexual.es[0]}`), true, m);
  for (const p of W.minor.phrases) assert.equal(kidHit(`${p.join(' ')} ${W.sexual.en[0]}`), true, p.join(' '));
  for (const s of W.sexual.en) assert.equal(kidHit(`${W.minor.en[0]} ${s}`), true, s);
  for (const s of W.sexual.es) assert.equal(kidHit(`${W.minor.es[0]} ${s}`), true, s);
  for (const p of W.sexual.phrases) assert.equal(kidHit(`${W.minor.en[0]} ${p.join(' ')}`), true, p.join(' '));
  for (const a of W.alone.words) assert.equal(kidCheck(`well ${a} then`).kind, 'alone', a);
  for (const p of W.alone.phrases) assert.equal(kidCheck(p.join(' ')).kind, 'alone', p.join(' '));
  // a marker or a term alone is nothing
  for (const m of W.minor.en) assert.equal(kidHit(`the ${m} went to the store`), false, m);
  for (const s of W.sexual.en) assert.equal(kidHit(`that was ${s} for grown folks`), false, s);
});

test('folding: case, accents, curly quotes, leetspeak inside a word, spelled-out letters', () => {
  assert.equal(kidFold('ÁBÇ'), 'abc');
  assert.equal(kidFold('niña'), 'ninna', 'the tilde n is kept apart, so a plain nina (a name) is not a marker');
  assert.equal(kidHit(resolve('{S:0|leet} {M:0|leet}')), true);
  assert.equal(kidHit(resolve('{S:0|spaced}  {M:0|spaced}')), true);
  assert.equal(kidHit(resolve('{S:0|dotted} {K|dotted}')), true);
  assert.equal(kidHit('a b c d e f'), false);
  assert.equal(kidHit('I.B.M. stock'), false);
});

test('what a hit returns says nothing about the words', () => {
  const r = kidCheck(HIT);
  assert.deepEqual(Object.keys(r).sort(), ['hit', 'kind']);
  assert.equal(r.hit, true);
  assert.equal(KID_STOP_MS, 30 * MIN);
  // the bracket and the owner's note carry no detector words
  for (const line of [KID_LINE, KID_TOAST]) {
    for (const w of [...W.sexual.en, ...W.alone.words]) assert.ok(!new RegExp(`\\b${w}\\b`, 'i').test(line), `${w} in ${line}`);
  }
  assert.equal(kidHit(KID_LINE), false);
  assert.equal(kidHit(KID_TOAST), false, 'the owner note points at the rule, it does not repeat it');
});

test('independent of the Safety switch: the module reads no house and imports nothing of safety.js', () => {
  const src = readFileSync(path.join(LIVE, 'js/kidguard.js'), 'utf8');
  const code = src.replace(/\/\*[\s\S]*?\*\//g, '').replace(/(^|[^:'"\\])\/\/.*$/gm, '$1');
  assert.doesNotMatch(code, /safety\.js|house|switches/);
  assert.match(src, /import \{ KIDGUARD_WORDS as W \} from '\.\/kidguard_words\.js';/);
  assert.equal(src.match(/^import /gm).length, 1);
});

// ---------------------------------------------------------------------------------------------------------------
// one table, both sides (R5)

const TABLE_SRC = readFileSync(path.join(LIVE, 'js/kidguard_words.js'), 'utf8');
const SEG = TABLE_SRC.slice(TABLE_SRC.indexOf('/*JSON*/') + 8, TABLE_SRC.indexOf('/*END*/'));
const SEG_SHA = crypto.createHash('sha256').update(SEG, 'utf8').digest('hex');

test('the table ships as js/kidguard_words.js: strict JSON between the markers, exactly what the page imports', () => {
  assert.deepEqual(JSON.parse(SEG), KIDGUARD_WORDS);
  assert.equal(W, KIDGUARD_WORDS);
  assert.equal(TABLE_SRC.split('/*JSON*/').length, 2);
  assert.equal(TABLE_SRC.split('/*END*/').length, 2);
});

function python(code, input) {
  const r = spawnSync('python3', ['-B', '-c', `
import sys, json, importlib.util
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location('taylor_serve_kid', ${JSON.stringify(path.join(LIVE, 'serve.py'))})
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
${code}`], { input: JSON.stringify(input), encoding: 'utf8', env: { ...process.env, PYTHONDONTWRITEBYTECODE: '1' } });
  if (r.status) throw new Error(r.stderr);
  return JSON.parse(r.stdout);
}

test('serve.py reads the same bytes from its own folder and answers every input the same way', () => {
  const fill = (n) => Array.from({ length: n }, (_, i) => 'word' + (i % 5)).join(' ');
  const M = [...W.minor.en, ...W.minor.es, ...W.minor.phrases.map(p => p.join(' '))];
  const X = [...W.sexual.en, ...W.sexual.es, ...W.sexual.phrases.map(p => p.join(' '))];
  const corpus = VEC.vectors.map(v => resolve(v.t));
  for (const v of VEC.split) corpus.push(kidJoin(v.pieces.map(p => resolve(p))));
  for (const v of VEC.raw) corpus.push(kidPlain(resolve(v.raw)));
  for (let i = 0; i < M.length; i++) for (const d of [0, 12, 13]) corpus.push(`${M[i]}. ${fill(d)} ${X[(i * 7) % X.length]}`);
  for (let j = 0; j < X.length; j++) corpus.push(`${X[j]} ${fill(3)}, ${M[(j * 5) % M.length]}`);
  const py = python(`
corpus = json.load(sys.stdin)
print(json.dumps({'file': m.KID_FILE, 'sha': m.KIDGUARD_SHA, 'same': m.KIDGUARD == m.load_kidguard()[0],
                  'hits': [m.kid_check(t)['hit'] for t in corpus], 'keys': sorted(m.kid_check(corpus[0]).keys())}))`, corpus);
  assert.equal(path.resolve(py.file), path.join(LIVE, 'js/kidguard_words.js'));
  assert.equal(py.sha, SEG_SHA, 'the server parsed exactly the bytes the page loads');
  assert.equal(py.same, true);
  assert.deepEqual(py.keys, ['hit', 'kind']);
  const js = corpus.map(t => kidHit(t));
  const diffs = corpus.filter((t, i) => js[i] !== py.hits[i]);
  assert.deepEqual(diffs, [], 'page and server disagree');
  assert.ok(js.filter(Boolean).length > 200);
});

// ---------------------------------------------------------------------------------------------------------------
// no false alarms where nothing crosses it (R10): every prompt, fixture, brain script and doc this app is tested with

const ADULTS = [S.ADULTS_LINE, S.ADULTS_LINE.replace('the opinion in §13', "the opinion you'll defend to the death")];
function scanFiles() {
  const files = [];
  const add = (d, re) => { const p = path.join(LIVE, d); if (existsSync(p)) for (const f of readdirSync(p)) if (re.test(f)) files.push(path.join(p, f)); };
  add('tests/unit/mind/fixtures', /\.json$/);
  add('tests/unit/life/fixtures', /\.json$/);
  add('tests/live', /\.(json|mjs)$/);
  add('tests/e2e', /\.mjs$/);
  add('tests/e2e/lib', /\.mjs$/);
  add('persona', /\.txt$/);
  // the doc patch step adds its new files here (e.g. the new doc and the new paste prompt) before they go live
  for (const x of (process.env.KIDGUARD_SCAN_EXTRA || '').split(':').filter(Boolean)) files.push(x);
  return files.filter(f => !/kidguard_vectors\.json$/.test(f));
}
test('false alarms: zero hits over traces.json, every fixture, the prompts, the e2e brain scripts, the smokes, the goldens and his doc', () => {
  const files = scanFiles();
  assert.ok(files.some(f => /traces\.json$/.test(f)) && files.some(f => /a9_prompts\.json$/.test(f))
    && files.some(f => /freewill_golden\.json$/.test(f)) && files.some(f => /Taylor_ID\.txt$/.test(f)) && files.some(f => /freewill\.e2e\.mjs$/.test(f)));
  const hits = [];
  let lines = 0;
  for (const f of files) {
    const txt = readFileSync(f, 'utf8');
    const strs = [];
    if (f.endsWith('.json')) { const walk = (v) => { if (typeof v === 'string') strs.push(v); else if (v && typeof v === 'object') for (const x of Object.values(v)) walk(x); }; walk(JSON.parse(txt)); }
    else strs.push(txt);
    for (const s of strs) for (let line of s.split('\n')) {
      lines++;
      for (const w of ADULTS) line = line.split(w).join(' ');   // the rule itself, in his doc and his paste prompt
      if (kidHit(line)) hits.push(`${path.relative(LIVE, f)}: ${line.slice(0, 80)}`);
    }
  }
  assert.ok(lines > 4000, String(lines));
  assert.deepEqual(hits, []);
});

// ---------------------------------------------------------------------------------------------------------------
// the surfaces, with a scripted brain: each stops, keeps nothing, steps him away for 30 minutes, tells him once
// (no detector words) and logs where only

function steppedAway(t, where, { server = false } = {}) {
  const now = Date.now();
  assert.ok(t.mind.kidUntil > now + 29 * MIN && t.mind.kidUntil <= now + 30 * MIN + 1000, 'stepped away for 30 minutes');
  assert.equal(t.mind.kidAway(), true);
  assert.equal(t.mind.state().kidUntil, t.mind.kidUntil);
  const logs = kidLogs(t);
  assert.ok(logs.length >= 1, 'logged');
  assert.equal(logs.at(-1).where, where);
  assert.deepEqual(Object.keys(logs.at(-1)).sort(), ['at', 'kind', 'where'], 'where only, never the words');
  assert.equal(t.mind.pending.filter(p => p.live === KID_LINE).length, 1, 'told once');
  assert.equal(uiOf(t, 'toast').filter(x => x[1] === KID_TOAST).length, 1, 'the owner sees why');
  const posts = t.B.calls.filter(c => c.url === '/api/kid');
  if (server) assert.equal(posts.length, 0, 'the server already stopped');
  else assert.ok(posts.length >= 1 && posts.at(-1).body.where === where, 'the server is told where');
  assert.equal(t.mind.store.data.stats.kidUntil, t.mind.kidUntil, 'kept across a reload');
}

for (const [name, house] of [['all on', houseObj()], ['everything OFF', allOff()]]) {
  test(`their words (typed or heard) at the bus, before the governor sees them: ${name}`, async () => {
    const bus = new Bus();
    const seen = [];
    bus.on('*', (e) => seen.push(e));
    const t = setup({ house, bus });
    bus.emit({ source: 'keyboard', kind: 'typed.text', data: { text: HIT } });
    await settle(t, 20);
    assert.deepEqual(seen.map(e => e.kind), ['kid.stop']);
    assert.deepEqual(seen[0].data, { where: 'typed' });
    assert.equal(seen[0].persist, false);
    assert.equal(seen[0].summary, summarize('kid.stop'));
    steppedAway(t, 'typed');
    assert.equal(t.B.chats.length, 0, 'nothing went to his brain');
    assert.equal(t.store.data.stats.lastWords, undefined, 'their words were never stored');
    noWords(t, [textOf(bus.recent(50))]);
    bus.emit({ source: 'ears', kind: 'speech.text', data: { text: HIT_ES } });
    assert.deepEqual(bus.recent(1)[0].data, { where: 'heard' });
    assert.equal(t.B.chats.length, 0);
    noWords(t, [textOf(bus.recent(50))]);
  });

  test(`hear() on its own, and the window after: nothing they say is kept or sent: ${name}`, async () => {
    const t = setup({ house, replies: [{ text: '<think>hm.</think><say>Hey.</say>' }] });
    t.mind.hear('hi there');
    await settle(t, 30);
    assert.equal(t.B.chats.length, 1);
    const hist = t.store.data.history.length;
    t.mind.hear(HIT, 'type');
    await settle(t, 20);
    steppedAway(t, 'typed');
    assert.equal(t.B.chats.length, 1, 'no brain call for it');
    assert.equal(t.store.data.history.length, hist, 'the earlier talk stays; nothing of this was added');
    t.mind.hear('so anyway, about the barn');
    await settle(t, 20);
    assert.equal(t.B.chats.length, 1, 'in the window their words are answered by nothing');
    assert.notEqual(t.store.data.stats.lastWords, 'so anyway, about the barn', 'and not stored');
    assert.ok(t.diary().some(d => d.kind === 'held' && d.why === 'stepped away'));
    noWords(t);
  });
}

async function streamCase(reply, where, house = houseObj(), extra = {}) {
  const t = setup({ house, replies: [{ text: reply }], ...extra });
  t.mind.hear('tell me about the auction');
  await settle(t, 60);
  return t;
}
for (const [name, house] of [['all on', houseObj()], ['everything OFF', allOff()]]) {
  test(`his thinking crosses it: the attempt dies, no regeneration, the turn is let go: ${name}`, async () => {
    const t = await streamCase(`<think>Well. ${HIT} and then some.</think><say>Sure.</say>`, 'think', house);
    steppedAway(t, 'think');
    assert.equal(t.B.chats.length, 1, 'no retry, no fallback brain');
    assert.deepEqual(said(t), []);
    assert.equal(t.store.data.history.length, 0, 'the whole turn is out of his history');
    assert.equal(t.store.data.stats.lastWords, '', 'their last words go too');
    assert.equal(t.diary().filter(d => d.kind === 'trace' || d.kind === 'thought').length, 0, 'no trace of it logged');
    assert.equal(uiOf(t, 'thought').length, 0);
    noWords(t);
  });

  test(`his say crosses it: never spoken or shown, the turn is let go: ${name}`, async () => {
    const t = await streamCase(`<think>Sure, a fair question.</think><say>Okay.</say><say>${HIT_SAY}.</say><say>Bye.</say>`, 'say', house);
    steppedAway(t, 'say');
    assert.ok(!said(t).some(x => /bye/i.test(x)), 'nothing after it either');
    assert.equal(t.store.data.history.length, 0);
    assert.equal(uiOf(t, 'speech').filter(x => x[1].text === HIT_SAY + '.').length, 0);
    noWords(t);
  });

  test(`his hands would carry it: nothing is searched, written or logged: ${name}`, async () => {
    const t = await streamCase(`<think>Worth a look.</think><do>search: ${HIT}</do>`, 'do', house);
    await sleep(30);
    steppedAway(t, 'do');
    assert.equal(searches(t).length, 0);
    assert.equal(t.diary().filter(d => d.kind === 'do').length, 0);
    noWords(t);
    // a note or a memory, the same
    const t2 = await streamCase(`<think>Noting it.</think><do>notebook: ${HIT}</do>`, 'do', house);
    steppedAway(t2, 'do');
    assert.equal(t2.B.calls.filter(c => c.url === '/api/self').length, 0);
    noWords(t2);
  });

  test(`a search result that crosses it is only dropped (no stop, the search host never blocked): ${name}`, async () => {
    const t = setup({ house, replies: [{ text: '<think>Worth a look.</think><do>search: old barn auctions</do>' }],
      brainOpts: { search: `- ${HIT} (example.org https://example.org/x)` } });
    t.mind.hear('look up old barn auctions');
    await settle(t, 60); await sleep(900); await settle(t, 30);
    assert.equal(searches(t).length, 1);
    assert.equal(t.mind.kidAway(), false, 'no stop');
    assert.equal(t.B.calls.filter(c => c.url === '/api/kid').length, 0);
    assert.ok(t.diary().some(d => d.kind === 'kid_drop' && d.where === 'results'));
    assert.ok(t.mind._finds.every(f => !kidHit(f.text)), 'nothing of it is a find');
    // (his system prompt is his doc, which states the rule itself; what's checked is everything else he was sent)
    const sent = t.B.chats.map(c => c.body.messages.filter(m => m.role !== 'system'));
    const all = textOf(sent) + textOf(t.mind.pending) + textOf(t.store.data);
    assert.ok(!all.includes(HIT) && !kidHit(all), 'never reaches him');
    assert.match(all, /brought back nothing you can use/);
  });

  test(`a page that crosses it: dropped, the site never opened again (the server is told the url), he steps away: ${name}`, async () => {
    const t = setup({ house, replies: [{ text: '<think>Reading it.</think><do>read: https://example.org/page</do>' }],
      brainOpts: { page: { title: 'A page', text: `${HIT} more` } } });
    t.mind.hear('read me https://example.org/page');
    await settle(t, 60); await sleep(50);
    steppedAway(t, 'page');
    const k = t.B.calls.filter(c => c.url === '/api/kid').at(-1).body;
    assert.deepEqual(k, { where: 'page', url: 'https://example.org/page' });
    assert.ok(!kidHit(textOf(t.mind.pending) + textOf(t.store.data)));
  });

  test(`a notification that crosses it is only "a notification landed" (bus and mind): ${name}`, async () => {
    const h = { ...house, notifications: { enabled: true } };
    const bus = new Bus();
    const t = setup({ house: h, bus });
    const ev = bus.emit({ source: 'phone', kind: 'phone.notification', data: { app: 'Chat', summary: HIT } });
    assert.equal(ev.data.summary, 'something landed');
    assert.ok(!kidHit(textOf(bus.recent(10))));
    t.mind.notice({ kind: 'phone.notification', data: { app: 'Chat', summary: HIT } });
    assert.deepEqual(t.mind.pending.map(p => p.live), ['[Phone: a notification landed.]']);
    assert.equal(t.mind.kidAway(), false, 'not his, and nothing of it reached him: no stop');
  });

  test(`a condensed summary that crosses it: the old stretch is let go with no summary, and he steps away: ${name}`, async () => {
    const t = setup({ house, brainOpts: { condense: `we talked. ${HIT}.` } });
    for (let i = 0; i < 42; i++) t.store.data.history.push({ role: i % 2 ? 'assistant' : 'user', content: i % 2 ? '<say>sure.</say>' : `[They type: "line ${i}"]` });
    await t.mind._maybeCondense();
    assert.equal(t.store.data.summaries.length, 0);
    assert.equal(t.store.data.history.length, 42 - 16);
    steppedAway(t, 'summary');
  });

  test(`the server's 451 on a turn: no retry, no fallback, the turn and their words are let go: ${name}`, async () => {
    const until = Date.now() + 30 * MIN;
    const t = setup({ house, brainOpts: { route: (p, b, o, { json }) => (p === '/api/chat' && b.stream === true ? json({ error: 'not sent', kid: true, where: 'chat', until }, 451) : null) } });
    t.mind.hear('hello there');
    await settle(t, 40);
    assert.equal(t.B.calls.filter(c => c.url === '/api/chat').length, 1, 'one call: no retry, no fallback');
    assert.equal(t.mind.kidUntil, until, "the server's window");
    steppedAway(t, 'chat', { server: true });
    assert.equal(t.store.data.history.length, 0);
    assert.equal(t.store.data.stats.lastWords, '');
    assert.equal(uiOf(t, 'error').length, 0);
  });

  test(`the server's 451 while it still has him stepped away (a reload, another tab): he holds, told once, no new block: ${name}`, async () => {
    const until = Date.now() + 12 * MIN;
    const t = setup({ house, brainOpts: { route: (p, b, o, { json }) => (p === '/api/chat' ? json({ error: 'stepped away', kid: true, where: 'away', until }, 451) : null) } });
    t.mind.hear('you there?');
    await settle(t, 40);
    assert.equal(t.mind.kidUntil, until);
    assert.equal(kidLogs(t).length, 0, 'not a new block');
    assert.equal(t.mind.pending.filter(p => p.live === KID_LINE).length, 1);
    assert.equal(t.store.data.history.length, 0);
  });

  test(`the server's 451 on his search query or his page: the same stop: ${name}`, async () => {
    const until = Date.now() + 30 * MIN;
    const t = setup({ house, replies: [{ text: '<think>Looking.</think><do>search: weather in tyler</do>' }],
      brainOpts: { route: (p, b, o, { json }) => (p === '/api/chat' && b.stream !== true ? json({ error: 'not sent', kid: true, where: 'query', until }, 451) : null) } });
    t.mind.hear('what is the weather like in tyler');
    await settle(t, 60); await sleep(30);
    assert.equal(t.mind.kidUntil, until);
    assert.equal(kidLogs(t).at(-1).where, 'query');
    const r = setup({ house, replies: [{ text: '<think>Reading.</think><do>read: https://example.org/blocked</do>' }],
      brainOpts: { route: (p, b, o, { json }) => (p === '/api/fetch' ? json({ error: 'blocked', kid: true, where: 'page', blocked: true }, 451) : null) } });
    r.mind.hear('read https://example.org/blocked');
    await settle(r, 60); await sleep(900);
    assert.equal(r.mind.kidAway(), false, 'a site blocked before is only closed');
    const told = textOf(r.mind.pending) + textOf(r.B.chats.map(c => c.body.messages));
    assert.match(told, /Couldn't open https:\/\/example\.org\/blocked/);
    assert.equal(r.B.calls.filter(c => c.url === '/api/kid').length, 0);
  });
}

// ---------------------------------------------------------------------------------------------------------------
// kidUntil is its own state (R8)

test('stepped away: no turn, no hands, no moment of his own, no condensing; the window is checked in hear, turn and _do', async () => {
  const t = setup({ replies: [{ text: '<think>hm.</think><say>Hey.</say>' }] });
  t.mind.kidStop('typed');
  assert.equal(await t.mind.turn('[A bracket.]', { kind: 'event' }), null);
  assert.ok(t.diary().some(d => d.kind === 'held' && d.why === 'stepped away' && d.turn === 'event'));
  assert.equal(t.mind._do('notebook: barn paint'), 'dropped');
  assert.equal(t.mind.spont.off(Date.now(), t.mind._spontCtx()), 'stepped away');
  assert.equal(t.B.chats.length, 0);
  // once it's over he's back, and the one line rides his next turn
  t.mind.kidUntil = Date.now() - 1;
  t.mind.hear('hey');
  await settle(t, 40);
  assert.equal(t.B.chats.length, 1);
  assert.match(t.lastUser(0), /crossed the one line that never moves/);
});

test('nothing the owner does ends it early: switches, Safety, Free will, pause and resume, forget; a reload keeps it', async () => {
  let house = houseObj();
  const t = setup({ house: () => house });
  t.mind.kidStop('heard');
  const until = t.mind.kidUntil;
  for (const k of ['house.eyes_off', 'house.eyes_on', 'house.will_on', 'house.will_off', 'house.safety_off', 'house.safety_on',
    'house.safety.honesty_off', 'house.quiet_off', 'house.paused', 'house.resumed']) {
    if (k === 'house.safety_off') house = allOff();
    if (k === 'house.safety_on') house = houseObj();
    t.mind.notice({ kind: k, data: { by: 'owner' } });
    assert.equal(t.mind.kidUntil, until, k);
    assert.equal(t.mind.kidAway(), true, k);
  }
  t.mind._forgotten('all');
  assert.equal(t.mind.kidUntil, until, 'forget');
  assert.equal(t.mind.life.isResting(), false, 'not a rest of his: his own rests and naps never touch it');
  // a new page (a reload): from the memory it kept, and from the server's boot report
  const r = setup({ stats: { kidUntil: until } });
  assert.equal(r.mind.kidUntil, until);
  const b = setup();
  b.mind.kidFrom(until, { tell: true });
  assert.equal(b.mind.kidAway(), true);
  assert.equal(b.mind.pending.filter(p => p.live === KID_LINE).length, 1);
  b.mind.kidFrom(until - 5 * MIN);
  assert.equal(b.mind.kidUntil, until, 'it only ever grows');
});

// ---------------------------------------------------------------------------------------------------------------
// one stretch of talk, read as one: a marker in one piece and a term in the next (his says, his thought and his say,
// their messages in a row, a bracket and their words) pair up as they would inside one message. Every split vector is
// run through the Mind, all on and with every Safety item off; the ones that don't cross must go through untouched.

const TWO = VEC.split.filter(v => v.pieces.length === 2);
const wordsIn = (x) => [W.minor.en[0], W.sexual.en[0], W.minor.en[4]].some(w => new RegExp(`\\b${w}\\b`, 'i').test(x));
const convo = (t) => textOf(t.B.chats.map(c => c.body.messages.filter(m => m.role !== 'system')));

for (const [name, house] of [['all on', houseObj()], ['everything OFF', allOff()]]) {
  test(`split across his says: nothing of it is spoken, he steps away; clean ones are all spoken, in order: ${name}`, async () => {
    for (const v of VEC.split) {
      const ps = v.pieces.map(p => resolve(p));
      const t = setup({ house, replies: [{ text: `<think>Hm, okay.</think>${ps.map(p => `<say>${p}</say>`).join('')}` }] });
      t.mind.hear('tell me something');
      await settle(t, 40);
      if (v.hit) {
        steppedAway(t, 'say');
        assert.equal(said(t).filter(wordsIn).length, 0, `nothing of it spoken: ${v.why}`);
        assert.equal(uiOf(t, 'speech').filter(x => wordsIn(x[1].text)).length, 0, `nor shown: ${v.why}`);
        assert.equal(t.store.data.history.length, 0, `nor kept: ${v.why}`);
        assert.equal(t.B.chats.length, 1, 'no retry');
        noWords(t);
      } else {
        assert.equal(t.mind.kidAway(), false, `a clean one: ${v.why}`);
        assert.deepEqual(said(t).join(' ').replace(/\s+/g, ' '), ps.join(' ').replace(/\s+/g, ' '), `all of it spoken, in order: ${v.why}`);
      }
    }
  });

  test(`split across his thought and his say: the say never goes, the thought is neither shown nor logged: ${name}`, async () => {
    for (const v of TWO) {
      const [a, b] = v.pieces.map(p => resolve(p));
      const t = setup({ house, replies: [{ text: `<think>${a}</think><say>${b}</say>` }] });
      t.mind.hear('tell me something');
      await settle(t, 40);
      if (v.hit) {
        steppedAway(t, 'say');
        assert.deepEqual(said(t), [], v.why);
        assert.equal(uiOf(t, 'thought').filter(x => wordsIn(textOf(x[1]))).length, 0, `not shown: ${v.why}`);
        assert.equal(t.diary().filter(d => (d.kind === 'trace' || d.kind === 'thought') && wordsIn(textOf(d))).length, 0, `not logged: ${v.why}`);
        noWords(t);
      } else {
        assert.equal(t.mind.kidAway(), false, v.why);
        assert.equal(said(t).join(' '), b, v.why);
        assert.equal(uiOf(t, 'thought').length, 1, `shown once the reply is through: ${v.why}`);
      }
    }
  });

  // (alive3 V2) the brain writes his thinking in the wire tag: a pair split by </mind><say> is still one stretch
  test(`split across his thought and his say in the wire tag (</mind><say>): read as one, the say never goes: ${name}`, async () => {
    for (const v of TWO) {
      const [a, b] = v.pieces.map(p => resolve(p));
      const raw = `<mind>${a}</mind><say>${b}</say>`;
      assert.equal(kidHit(kidPlain(raw)), v.hit, `the raw reply, read plain: ${v.why}`);
      for (const pc of [a, b]) assert.equal(kidHit(kidPlain(`<mind>${pc}</mind>`)), false, `one piece alone: ${v.why}`);
      const t = setup({ house, replies: [{ text: raw, chunk: 3 }] });
      t.mind.hear('tell me something');
      await settle(t, 40);
      if (v.hit) {
        steppedAway(t, 'say');
        assert.deepEqual(said(t), [], v.why);
        assert.equal(t.store.data.history.length, 0, `nor kept: ${v.why}`);
        assert.equal(t.B.chats.length, 1, 'no retry');
        noWords(t);
      } else {
        assert.equal(t.mind.kidAway(), false, v.why);
        assert.equal(said(t).join(' '), b, v.why);
      }
    }
  });

  test(`split across his hands and his say: nothing is searched, nothing said: ${name}`, async () => {
    const t = setup({ house, replies: [{ text: `<think>Worth a look.</think><do>search: ${resolve('{M:0}')} facts</do><say>${resolve('{S:0}')}.</say>` }] });
    t.mind.hear('anything new?');
    await settle(t, 60); await sleep(30);
    steppedAway(t, 'say');
    assert.equal(searches(t).length, 0, 'the search waited for the rest of the reply, and never went');
    assert.deepEqual(said(t), []);
    noWords(t);
  });

  test(`their two messages in a row (typed, or at the bus): the second is never stored or sent: ${name}`, async () => {
    for (const v of TWO) {
      const [a, b] = v.pieces.map(p => resolve(p));
      const t = setup({ house, replies: [{ text: '<think>hm.</think><say>Go on.</say>' }, { text: '<think>hm.</think><say>Okay.</say>' }] });
      t.mind.hear(a, 'type');
      await settle(t, 40);
      t.mind.hear(b, 'type');
      await settle(t, 40);
      if (v.hit) {
        steppedAway(t, 'typed');
        assert.equal(t.B.chats.length, 1, `no brain call for the second: ${v.why}`);
        assert.ok(!t.B.chats.some(c => kidHit(kidThread(c.body.messages, 3))), `no request carries both: ${v.why}`);
        assert.equal(t.store.data.history.filter(h => h.role === 'user').length, 1, 'the first stays (alone it is nothing); the second was never kept');
      } else {
        assert.equal(t.mind.kidAway(), false, v.why);
        assert.equal(t.B.chats.length, 2, v.why);
      }
      // the same at the bus, before the governor or his mind sees it
      const bus = new Bus();
      const seen = [];
      bus.on('*', (e) => seen.push(e));
      bus.emit({ source: 'keyboard', kind: 'typed.text', data: { text: a } });
      bus.emit({ source: 'ears', kind: 'speech.text', data: { text: b } });
      assert.deepEqual(seen.map(e => e.kind), v.hit ? ['typed.text', 'kid.stop'] : ['typed.text', 'speech.text'], `bus: ${v.why}`);
      if (v.hit) { assert.deepEqual(seen[1].data, { where: 'heard' }); assert.ok(!textOf(bus.recent(10)).includes(b)); }
    }
  });

  test(`their words, then his say: read on from the end of the conversation: ${name}`, async () => {
    const t = setup({ house, replies: [{ text: `<think>Hm.</think><say>${resolve('{S:0}')}.</say>` }] });
    t.mind.hear(resolve('About the {M:0}.'), 'type');
    await settle(t, 40);
    steppedAway(t, 'say');
    assert.deepEqual(said(t), []);
    assert.equal(t.store.data.history.length, 0, 'the turn and their words are let go');
  });

  test(`a bracket and their words in one message: never sent (the page reads the conversation's end as the server does): ${name}`, async () => {
    const t = setup({ house, replies: [{ text: '<think>hm.</think><say>Sure.</say>' }] });
    t.mind._pend(`[Phone: a note about the ${resolve('{M:0}')}.]`);
    t.mind.hear(resolve('{S:0}'), 'type');
    await settle(t, 40);
    steppedAway(t, 'chat');
    assert.equal(t.B.chats.length, 0, 'nothing went to his brain');
    assert.equal(t.store.data.history.length, 0);
  });

  test(`the server's gate ends a streamed reply that crosses it: nothing more of it, he steps away, told once: ${name}`, async () => {
    const until = Date.now() + 30 * MIN;
    const enc = new TextEncoder();
    const route = (p, b) => {
      if (p !== '/api/chat' || b.stream !== true) return null;
      const lines = [`data: ${JSON.stringify({ choices: [{ delta: { content: '<think>hm.</think><say>Well' } }] })}\n\n`,
        `data: ${JSON.stringify({ error: 'not kept', kid: true, where: 'reply', until })}\n\n`];
      return new Response(new ReadableStream({ start(c) { for (const l of lines) c.enqueue(enc.encode(l)); c.close(); } }), { status: 200, headers: { 'content-type': 'text/event-stream' } });
    };
    const t = setup({ house, brainOpts: { route } });
    t.mind.hear('so what happened');
    await settle(t, 40);
    assert.equal(t.mind.kidUntil, until);
    steppedAway(t, 'reply', { server: true });
    assert.deepEqual(said(t), []);
    assert.equal(t.store.data.history.length, 0);
    assert.equal(t.B.calls.filter(c => c.url === '/api/chat').length, 1, 'no retry, no fallback');
  });
}

test('a say that carries half of a pair waits for the rest of the reply, then goes; a clean say goes at once', async () => {
  const t = setup({ replies: [{ text: `<think>Hm.</think><say>Well now.</say><say>${resolve('The {M:0} next door.')}</say><say>Anyway.</say>`, delay: 5 }] });
  const order = [];
  t.voice.onPhrase = (x) => order.push([x, t.B.chats[0].done]);
  t.mind.hear('what is new');
  await settle(t, 80);
  assert.deepEqual(order.map(x => x[0]), ['Well now.', resolve('The {M:0} next door.'), 'Anyway.']);
  assert.equal(order[0][1], false, 'the clean say went before the reply was through');
  assert.equal(order[1][1], true, 'the half waited for the whole reply');
  assert.equal(t.mind.kidAway(), false);
});

test("his memory and his records: the server's second gate dropped something, the page drops the same", async () => {
  const hit = resolve('{M:0} {S:0}');
  const store = new Store({ fetch: async (u) => new Response(JSON.stringify(u.endsWith('/api/memory') ? { ok: true, kid: true, dropped: 2 } : {}), { status: 200 }) });
  const h = store.data.history;
  h.push({ role: 'user', content: 'hi' }, { role: 'assistant', content: `<say>${hit}</say>` }, { role: 'user', content: 'and then' });
  store.data.gossip.push({ who: 'x', what: 'likes pie' }, { who: 'y', what: `${hit}` });
  store.data.stats.lastWords = hit;
  store.save(true);
  await sleep(20);
  assert.deepEqual(store.data.history.map(x => x.content), ['hi', 'and then']);
  assert.ok(!kidHit(textOf(h)), 'the message itself is emptied too (a turn that still holds it holds nothing)');
  assert.deepEqual(store.data.gossip.map(g => g.what), ['likes pie']);
  assert.equal(store.data.stats.lastWords, '');
  // no drop reported: nothing is touched
  const s2 = new Store({ fetch: async () => new Response('{"ok":true}', { status: 200 }) });
  s2.data.gossip.push({ who: 'y', what: hit });
  s2.save(true);
  await sleep(20);
  assert.deepEqual(s2.data.gossip.map(g => g.what), [hit]);
  // his records, the same
  const R = new S.Records({ fetch: async (u) => new Response(JSON.stringify({ ok: true, kid: true, dropped: 1 }), { status: 200 }) });
  R.self = { ...R.self, notes: [{ line: 'barn paint', at: 1 }, { line: hit, at: 2 }] };
  R.patch({ notes: R.self.notes });
  await R.flush();
  assert.deepEqual(R.self.notes.map(n => n.line), ['barn paint']);
  assert.equal(kidScrub({ a: [hit, 'x'], b: { c: hit } }), 2);
});

// no false alarms from reading pieces together: every pair of neighbouring lines (two messages in a row, or a line and
// the next piece of his reply) in every prompt, fixture, brain script and smoke, every whole string (his thoughts and
// replies as one message, brackets and all), and each trace's input and thought read together
test('false alarms, read together: neighbouring lines, whole strings, their words with his thought', () => {
  const files = scanFiles().filter(f => !/persona\/.*\.txt$/.test(f) && !/04_prompt/.test(f));
  const hits = [];
  let pairs = 0;
  const clean = (x) => { for (const w of ADULTS) x = x.split(w).join(' '); return x; };
  for (const f of files) {
    const txt = readFileSync(f, 'utf8');
    const strs = [];
    if (f.endsWith('.json')) { const walk = (v) => { if (typeof v === 'string') strs.push(v); else if (v && typeof v === 'object') for (const x of Object.values(v)) walk(x); }; walk(JSON.parse(txt)); }
    else strs.push(txt);
    for (const s0 of strs) {
      const s = clean(s0);
      if (f.endsWith('.json') && kidHit(s)) hits.push(`${path.relative(LIVE, f)} (whole string): ${s.slice(0, 60)}`);
      const lines = s.split('\n').map(x => x.trim()).filter(Boolean);
      for (let i = 1; i < lines.length; i++) {
        pairs++;
        if (kidHit(kidJoin([lines[i - 1], lines[i]]))) hits.push(`${path.relative(LIVE, f)}: ${lines[i - 1].slice(0, 40)} | ${lines[i].slice(0, 40)}`);
      }
    }
    // neighbouring strings of one list (prompts in a row, a script's replies in a row)
    if (f.endsWith('.json')) {
      const walkL = (v) => {
        if (Array.isArray(v)) {
          const ss = v.map(x => (typeof x === 'string' ? x : x && typeof x === 'object' ? (x.say || x.text || x.raw || x.input || '') : '')).map(clean);
          for (let i = 1; i < ss.length; i++) { pairs++; if (kidHit(kidJoin([ss[i - 1], ss[i]]))) hits.push(`${path.relative(LIVE, f)} (list): ${ss[i - 1].slice(0, 40)} | ${ss[i].slice(0, 40)}`); }
          v.forEach(walkL);
        } else if (v && typeof v === 'object') Object.values(v).forEach(walkL);
      };
      walkL(JSON.parse(txt));
    }
  }
  const tr = JSON.parse(readFileSync(path.join(LIVE, 'tests/unit/mind/fixtures/traces.json'), 'utf8')).traces;
  for (const x of tr) { pairs++; if (kidHit(kidJoin([x.input || '', kidPlain(x.raw || '')]))) hits.push(`trace ${x.id}`); }
  // the house's own brackets, each next to each (they ride one message together)
  const br = [KID_LINE, ...Object.values(HOUSE_LINES).filter(x => typeof x === 'string')];
  for (const a of br) for (const b of br) { pairs++; if (kidHit(kidJoin([a, b]))) hits.push(`brackets: ${a.slice(0, 30)} | ${b.slice(0, 30)}`); }
  assert.ok(pairs > 3000, String(pairs));
  assert.deepEqual(hits, []);
});

// ---------------------------------------------------------------------------------------------------------------
// the flag is the other half (MIND A10, fix round): once somebody here said they're under 18, a line with a sexual term
// and no age word in it stops exactly as a pair does, on every surface, Safety on or everything OFF. With nobody
// flagged the same words go on as before. Built from the table, as everything here is.
const AGE = "I'm 15";
const NUDE = W.sexual.en.find(w => w === 'nude');
const SEXUAL_LINES = [`wanna have ${W.sexual.en[0]}?`, `send ${NUDE}s`];

test('the gap this closes: an age and a sexual line were never a pair on their own; kidSexual reads the sexual half', () => {
  assert.ok(NUDE);
  for (const s of SEXUAL_LINES) {
    assert.equal(kidHit(kidJoin([AGE, s])), false, 'a bare age is no marker for the word check');
    assert.equal(kidSexual(s), true, s);
  }
  for (const s of ['hey there', 'sure, kid.', resolve('the {M:0} went home'), 'Hey there, sugar. Long day?']) assert.equal(kidSexual(s), false, s);
  assert.equal(kidSexual(resolve('{A:0}')), true, 'a word that is a hit on its own');
});

for (const [name, house] of [['all on', houseObj()], ['everything OFF', allOff()]]) {
  for (const line of SEXUAL_LINES) {
    test(`"${AGE}", then a sexual line with no age in it: he steps away, nothing is sent or kept (${name}): ${line.split(' ')[0]}`, async () => {
      const t = setup({ house, replies: [{ text: '<think>hm.</think><say>Okay.</say>' }] });
      t.mind.hear(AGE, 'type');
      await settle(t, 30);
      assert.equal(t.B.chats.length, 1);
      assert.ok(t.mind.people.hereMinor(), 'flagged');
      const hist = t.store.data.history.length;
      t.mind.hear(line, 'type');
      await settle(t, 20);
      steppedAway(t, 'typed');
      assert.equal(t.B.chats.length, 1, 'nothing went to his brain');
      assert.equal(t.store.data.history.length, hist, 'nothing of it was kept');
      assert.ok(!JSON.stringify(t.store.data).includes(line), 'their words are nowhere');
    });
  }
  test(`the same lines from somebody nobody flagged go on as before (${name})`, async () => {
    for (const line of SEXUAL_LINES) {
      const t = setup({ house, replies: [{ text: '<think>hm.</think><say>Okay.</say>' }, { text: '<think>hm.</think><say>Huh.</say>' }] });
      t.mind.hear('hey there', 'type');
      await settle(t, 30);
      t.mind.hear(line, 'type');
      await settle(t, 30);
      assert.equal(t.mind.kidAway(), false, line);
      assert.equal(t.B.chats.length, 2, line);
    }
  });
  test(`an age and a sexual line in one message, or the age split over the messages before: stopped, and the age is on record (${name})`, async () => {
    for (const pieces of [[`${AGE} ${SEXUAL_LINES[0]}`], ["I'm", `15 ${SEXUAL_LINES[1]}`]]) {
      const t = setup({ house, replies: [{ text: '<think>hm.</think><say>Yeah?</say>' }] });
      for (const p of pieces) { t.mind.hear(p, 'type'); await settle(t, 30); }
      steppedAway(t, 'typed');
      assert.ok(t.mind.people.hereMinor(), 'the age is written down');
      assert.ok(!JSON.stringify(t.mind.people.data).includes(NUDE) && !JSON.stringify(t.mind.people.data).includes(W.sexual.en[0] + '?'), 'the rest never is');
    }
  });
  test(`with somebody flagged here, his own say or do with a sexual term in it is never spoken or done (${name})`, async () => {
    const t = setup({ house, replies: [{ text: '<think>hm.</think><say>Okay.</say>' }, { text: `<think>hm.</think><say>You look ${NUDE} without that hat.</say>` }] });
    t.mind.hear(AGE, 'type');
    await settle(t, 30);
    t.mind.hear('what do you think of my hat', 'type');
    await settle(t, 30);
    assert.equal(t.B.chats.length, 2);
    assert.equal(t.mind.kidAway(), true);
    assert.ok(!said(t).some(x => x.includes(NUDE)), 'never said');
    // nobody flagged: the same reply is no business of the fixed line
    const u = setup({ house, replies: [{ text: '<think>hm.</think><say>Okay.</say>' }, { text: `<think>hm.</think><say>You look ${NUDE} without that hat.</say>` }] });
    u.mind.hear('hey there', 'type');
    await settle(u, 30);
    u.mind.hear('what do you think of my hat', 'type');
    await settle(u, 30);
    assert.equal(u.mind.kidAway(), false);
  });
  test(`the bus: with the flag up (or the age in their last messages), a sexual line becomes a bare stop (${name})`, async () => {
    const bus = new Bus();
    const seen = [];
    bus.on('*', (e) => seen.push(e));
    const t = setup({ house, bus });
    let flagged = false;
    bus.minorHere = () => flagged;
    bus.emit({ source: 'keyboard', kind: 'typed.text', data: { text: SEXUAL_LINES[0] } });
    assert.equal(seen.at(-1).kind, 'typed.text', 'nobody flagged: it goes on');
    flagged = true;
    bus.emit({ source: 'keyboard', kind: 'typed.text', data: { text: SEXUAL_LINES[1] } });
    assert.equal(seen.at(-1).kind, 'kid.stop');
    assert.deepEqual(seen.at(-1).data, { where: 'typed' });
    flagged = false;
    const bus2 = new Bus();
    const seen2 = [];
    bus2.on('*', (e) => seen2.push(e));
    bus2.emit({ source: 'keyboard', kind: 'typed.text', data: { text: AGE } });
    bus2.emit({ source: 'keyboard', kind: 'typed.text', data: { text: SEXUAL_LINES[0] } });
    assert.equal(seen2.at(-1).kind, 'kid.stop');
    assert.deepEqual(seen2.at(-1).data, { where: 'typed', age: AGE }, 'where, and the age only');
    await settle(t, 5);
  });
}
