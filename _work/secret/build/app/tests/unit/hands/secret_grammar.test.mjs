// T-grammar (SECRET_SPEC §5.1, §8): alive/secret.py's Grammar, a Python port of the page's TagParser, reads every
// reply the way the page does. The shared fixture and 5,000 seeded random replies (tags, verb tags, stray closers,
// repeated tags, <wait>, newline and middle-dot do bodies, <hush> spans closed, unclosed, nested and stray, prefill on
// and off, untagged replies) go through the hush step (Python), then through the page's own TagParser with mind.js's
// do-line split and plain-reply rule, and through the Python Grammar (spawned python3 -B); the spoken spans must be
// identical. SECRET_FUZZ_SEED picks another seed.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import path from 'node:path';
import { TagParser, ACTIONS } from '../../../js/mind.js';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(HERE, '..', '..', '..');
const FIX = JSON.parse(readFileSync(path.join(HERE, 'fixtures', 'secret_grammar.json'), 'utf8'));
const SPOKEN = new Set(['share', 'type'].filter(v => ACTIONS.includes(v)));
const norm = (s) => String(s).replace(/\s+/g, ' ').trim();

// the page: TagParser, then mind.js's own reads of what it gives (_actDo's line split and verb, _speakPlain's rule)
function pageSpoken(text, prefill) {
  const out = [];
  const p = new TagParser({ prefill, on: {
    think() {},
    say(t, cont) {
      if (cont && out.length && out[out.length - 1][0] === 'say' && out[out.length - 1].open) out[out.length - 1][1] += ' ' + t;
      else { const e = ['say', t]; e.open = true; out.push(e); }
    },
    tag(tag, body) {
      for (const e of out) e.open = false;
      if (tag !== 'do') return;
      for (const line of body.split(/\n+|\s+·\s+/)) {
        const m = line.trim().match(/^([a-z]+)\s*:?\s*([\s\S]*)$/i);
        if (!m) continue;
        const v = m[1].toLowerCase();
        if (SPOKEN.has(v)) out.push(['do', v, norm(m[2].trim())]);
      }
    },
    after() {},
  } });
  // a say span ends where its tag ends: the parser's sayCont says the next phrase is the same say
  const push = p._content.bind(p);
  p._content = (tag, content) => { push(tag, content); if (tag === 'say') for (const e of out) e.open = false; };
  p.push(text);
  p.end();
  if (prefill == null && text.trim() && !/[<>]/.test(text) && !out.length) out.push(['plain', norm(text)]);
  return out.map(e => e[0] === 'do' ? e.slice(0, 3) : [e[0], norm(e[1])]).filter(e => (e[0] === 'do' ? e[2] : e[1]) !== '');
}

// the Python side: the hush step, then the Grammar's spoken spans
const PY = `
import json, sys
sys.path.insert(0, ${JSON.stringify(ROOT)})
from alive import secret as S
g = S.grammar_for(${JSON.stringify(ROOT)})
cases = json.load(sys.stdin)
out = []
for c in cases:
    h = S.scrub_hush(c['text'], g)
    out.append({'hushed': h, 'spoken': S.spoken_of(S.spans(h, g, c.get('prefill') is not None))})
json.dump(out, sys.stdout, ensure_ascii=False)
`;

function python(cases) {
  const r = spawnSync('python3', ['-B', '-c', PY], { input: JSON.stringify(cases), encoding: 'utf8', maxBuffer: 1 << 28 });
  assert.equal(r.status, 0, r.stderr);
  return JSON.parse(r.stdout);
}

function compare(cases, res) {
  for (let i = 0; i < cases.length; i++) {
    const c = cases[i], r = res[i];
    if (c.hushed !== undefined) assert.equal(r.hushed, c.hushed, `hush: ${c.why || i}`);
    const page = pageSpoken(r.hushed, c.prefill ?? null);
    const py = r.spoken;
    if (process.env.SECRET_FUZZ_DEBUG && JSON.stringify(py) !== JSON.stringify(page)) { console.log(JSON.stringify({ i, c, hushed: r.hushed, py, page })); continue; }
    assert.deepEqual(py.map(e => JSON.stringify(e)), page.map(e => JSON.stringify(e)), `spoken spans differ (${c.why || 'fuzz #' + i})`);
  }
}

test('the shared fixture: the page and the port find the same spoken spans', () => {
  compare(FIX.cases, python(FIX.cases));
});

function mulberry32(seed) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6D2B79F5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1) >>> 0;
    t = (t ^ ((t + (Math.imul(t ^ (t >>> 7), t | 61) >>> 0)) >>> 0)) >>> 0;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

const NAMES = ['think', 'mind', 'say', 'feel', 'look', 'do', 'wait', 'share', 'search', 'remember', 'log', 'show', 'read'];
const WORDS = ['hi', 'there', 'okay.', 'so', 'yeah!', 'a', 'well,', 'what?', 'the thing', 'x', '...', 'me too', 'really.'];
const LINES = ['share: hi there', 'search: a thing', 'log: noted', 'remember: Sam - likes tea', 'share: ok.', 'show: a link',
  'notebook: page', 'type: hello', 'gossip: x'];
const HUSH = ['<hush>', '</hush>', '< hush >', '<HUSH>', '</ Hush>'];

function reply(r) {
  const pick = (a) => a[Math.floor(r() * a.length)];
  const n = 1 + Math.floor(r() * 12);
  const parts = [];
  for (let i = 0; i < n; i++) {
    const k = r();
    if (k < 0.18) parts.push(`<${pick(NAMES)}>`);
    else if (k < 0.32) parts.push(`</${pick(NAMES)}>`);
    else if (k < 0.42) parts.push(pick(HUSH));
    else if (k < 0.52) parts.push(`<do>${pick(LINES)}${r() < 0.5 ? '\n' : ' · '}${pick(LINES)}</do>`);
    else if (k < 0.57) parts.push(`<wait>${Math.floor(r() * 90)}</wait>`);
    else if (k < 0.62) parts.push(`<feel>happy ${(r()).toFixed(1)} | about: ${pick(WORDS)}</feel>`);
    else if (k < 0.66) parts.push(r() < 0.5 ? '<' : '>');
    else if (k < 0.70) parts.push('<b>');
    else if (k < 0.74) parts.push(`<${pick(['share', 'say'])}>${pick(WORDS)}</${pick(['share', 'say'])}>`);
    else parts.push(pick(WORDS));
  }
  const sep = pick(['', ' ', '\n', ' ']);
  const untagged = r() < 0.08;
  const text = untagged ? parts.filter(p => !/[<>]/.test(p)).join(' ') || 'just words.' : parts.join(sep);
  const pf = r();
  return { text, prefill: pf < 0.7 ? null : (pf < 0.85 ? '' : 'pf') };
}

test('5,000 seeded random replies: the same spoken spans on both sides', () => {
  const seed = Number(process.env.SECRET_FUZZ_SEED || 20261210);
  const r = mulberry32(seed);
  const cases = [];
  for (let i = 0; i < 5000; i++) cases.push(reply(r));
  compare(cases, python(cases));
});
