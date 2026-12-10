// node --test tests/unit/hands/runners.test.mjs -- every test file runs (H0, a standing check). Every *.test.mjs,
// *.browser.mjs, test_*.py and *.e2e.mjs under tests/, and every script in tests/live/, is named in tests/run.sh or a
// tests/unit/*/run.sh, or matched by a glob there (the hands folder and tests/e2e/hands_*.e2e.mjs). The runners other
// than the hands one list their files by name, so a new file anywhere else would never run: new cases for an
// existing suite go into that suite's existing files. Two files ran by no runner before the hands build; nothing new
// may join them.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync, statSync, existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../..');
const rel = (p) => path.relative(ROOT, p).split(path.sep).join('/');

// run by hand, not by a runner (the base before the hands build)
const BASELINE_UNRUN = {
  'tests/live/smoke_live.mjs': 'the first live smoke, kept as it was; no runner names it',
  'tests/live/a9_head.mjs': 'run by hand (tests/run.sh names it only in a comment: "a9_head.mjs is manual")',
};

const IS_TEST = (f) => /\.test\.mjs$|\.browser\.mjs$|\.e2e\.mjs$/.test(f) || /(^|\/)test_[^/]*\.py$/.test(f) || /^tests\/live\/[^/]+\.mjs$/.test(f);

function walk(dir) {
  const out = [];
  for (const n of readdirSync(dir)) {
    const p = path.join(dir, n);
    if (statSync(p).isDirectory()) { if (n !== '__pycache__' && n !== 'node_modules') out.push(...walk(p)); } else out.push(p);
  }
  return out;
}

// a runner's text as sh reads it: continued lines joined, comments out, each `for X in LIST; do BODY done` written out
// once per item with $X (or ${X}) put in
function shellText(src) {
  const lines = src.replace(/\\\n/g, ' ').split('\n').map((l) => {
    let q = null;
    for (let i = 0; i < l.length; i++) {
      const c = l[i];
      if (q) { if (c === q) q = null; else if (c === '\\' && q === '"') i++; continue; }
      if (c === '"' || c === "'") { q = c; continue; }
      if (c === '#' && (i === 0 || /\s/.test(l[i - 1]))) return l.slice(0, i);
    }
    return l;
  });
  let text = lines.join('\n');
  const loops = [];
  for (const m of text.matchAll(/\bfor\s+(\w+)\s+in\s+([^;\n]+?)\s*(?:;|\n)\s*do\b([\s\S]*?)\bdone\b/g)) {
    const [, v, list, body] = m;
    for (const item of list.trim().split(/\s+/)) loops.push(body.replace(new RegExp(`\\$\\{?${v}\\}?(?!\\w)`, 'g'), item));
  }
  return text + '\n' + loops.join('\n');
}

const globRe = (g) => new RegExp('^' + g.split('*').map(s => s.replace(/[.+?^${}()|[\]\\]/g, '\\$&')).join('[^/]*') + '$');

// what a runner names: concrete paths under tests/ and globs under tests/
function namedBy(src) {
  const names = new Set(), globs = [];
  for (const m of shellText(src).matchAll(/(?:^|[\s"'=(])(?:\.\/)?(tests\/[\w./*$-]+)/g)) {
    const t = m[1].replace(/["')]+$/, '');
    if (t.includes('$')) continue;
    if (t.includes('*')) globs.push(t); else names.add(path.posix.normalize(t));
  }
  return { names, globs };
}

function runners() {
  const list = ['tests/run.sh'];
  for (const d of readdirSync(path.join(ROOT, 'tests/unit')).sort()) if (existsSync(path.join(ROOT, 'tests/unit', d, 'run.sh'))) list.push(`tests/unit/${d}/run.sh`);
  return list;
}

test('the parser reads the shapes the runners use: names, for-loops (with comments in them), globs, continued lines', () => {
  const src = [
    '# sh tests/unit/zz/commented.test.mjs is only a comment',
    'node --test tests/unit/a/one.test.mjs \\',
    '  tests/unit/a/two.test.mjs   # trailing comment tests/unit/a/three.test.mjs',
    'for t in test_x test_y; do',
    '  # a comment inside the loop',
    '  PATH="$P" python3 -B "tests/unit/b/$t.py"',
    'done',
    'for f in js/a.js tests/unit/c/four.browser.mjs; do node --check "$f"; done',
    'set -- tests/e2e/hands_*.e2e.mjs',
    'echo "a # in quotes is not a comment tests/unit/d/five.test.mjs"',
  ].join('\n');
  const { names, globs } = namedBy(src);
  for (const n of ['tests/unit/a/one.test.mjs', 'tests/unit/a/two.test.mjs', 'tests/unit/b/test_x.py', 'tests/unit/b/test_y.py',
    'tests/unit/c/four.browser.mjs', 'tests/unit/d/five.test.mjs']) assert.ok(names.has(n), n);
  for (const n of ['tests/unit/zz/commented.test.mjs', 'tests/unit/a/three.test.mjs']) assert.ok(!names.has(n), n);
  assert.deepEqual(globs, ['tests/e2e/hands_*.e2e.mjs']);
  assert.ok(globRe(globs[0]).test('tests/e2e/hands_card.e2e.mjs'));
  assert.ok(!globRe(globs[0]).test('tests/e2e/sub/hands_card.e2e.mjs'));
});

test('every test file under tests/ is run by a runner; the hands folder and the hands e2e files by glob', () => {
  const R = runners();
  assert.ok(R.includes('tests/unit/hands/run.sh'));
  const top = readFileSync(path.join(ROOT, 'tests/run.sh'), 'utf8');
  const all = { names: new Set(), globs: [] };
  for (const r of R) {
    const src = readFileSync(path.join(ROOT, r), 'utf8');
    // a folder runner only runs if tests/run.sh runs it
    if (r !== 'tests/run.sh') assert.ok(namedBy(top).names.has(r), `tests/run.sh never runs ${r}`);
    const { names, globs } = namedBy(src);
    for (const n of names) all.names.add(n);
    all.globs.push(...globs);
  }
  // the hands globs are there and cover what a hands package ships
  for (const sample of ['tests/unit/hands/x.test.mjs', 'tests/unit/hands/test_x.py', 'tests/unit/hands/x.browser.mjs', 'tests/e2e/hands_x.e2e.mjs'])
    assert.ok(all.globs.some(g => globRe(g).test(sample)), `no runner glob picks up ${sample}`);
  const files = walk(path.join(ROOT, 'tests')).map(rel).filter(IS_TEST).sort();
  assert.ok(files.length > 50, `${files.length} test files`);
  const run = (f) => all.names.has(f) || all.globs.some(g => globRe(g).test(f));
  const unrun = files.filter(f => !run(f));
  assert.deepEqual(unrun.filter(f => !(f in BASELINE_UNRUN)), [], 'test files no runner names or globs (add the file to its suite\'s runner, or put its cases in an existing file)');
  assert.equal(Object.keys(BASELINE_UNRUN).length, 2, 'nothing new joins the files run by hand');
  // and every test file a runner names is there
  const missing = [...all.names].filter(n => IS_TEST(n) && !existsSync(path.join(ROOT, n)));
  assert.deepEqual(missing, [], 'a runner names a test file that is not there');
});
