// His pages, read as files (H8): space/space.js, space/space.css, start.html, history.html and the art in space/art/.
//   node --test tests/unit/hands/space_static.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync, statSync, existsSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const APP = path.resolve(HERE, '../../..');
const SPACE = path.join(APP, 'space');
const read = (p) => readFileSync(path.join(APP, p), 'utf8');

function walk(dir) {
  const out = [];
  for (const n of readdirSync(dir)) {
    const p = path.join(dir, n);
    if (statSync(p).isDirectory()) out.push(...walk(p)); else out.push(p);
  }
  return out;
}

test('the settle numbers are hands/motor.py\'s SETTLE_STILL_MS and SETTLE_MAX_MS', () => {
  const js = read('space/space.js'), py = read('hands/motor.py');
  for (const name of ['SETTLE_STILL_MS', 'SETTLE_MAX_MS']) {
    const a = new RegExp('const ' + name + ' = (\\d+);').exec(js);
    const b = new RegExp('^' + name + ' = (\\d+)', 'm').exec(py);
    assert.ok(a && b, name);
    assert.equal(a[1], b[1], name);
  }
  assert.equal(/const SETTLE_STILL_MS = (\d+)/.exec(js)[1], '300');
  assert.equal(/const SETTLE_MAX_MS = (\d+)/.exec(js)[1], '1500');
});

test('nothing under space/ writes HTML from strings, evaluates code or calls the server', () => {
  const bad = [/\binnerHTML\b/, /\bouterHTML\b/, /insertAdjacentHTML/, /document\.write/, /\beval\s*\(/, /new\s+Function\b/,
    /\bfetch\s*\(/, /XMLHttpRequest/, /WebSocket/, /EventSource/, /sendBeacon/, /\/api\//, /setTimeout\s*\(\s*['"`]/];
  for (const f of walk(SPACE).filter((f) => /\.(js|html|css)$/.test(f))) {
    const src = readFileSync(f, 'utf8');
    for (const re of bad) assert.ok(!re.test(src), `${path.relative(APP, f)}: ${re}`);
  }
});

test('his pages: space.css and space.js (deferred), no inline script or style, a known page id', () => {
  for (const [file, id] of [['space/start.html', 'start'], ['space/history.html', 'history']]) {
    const html = read(file);
    assert.match(html, /<link rel="stylesheet" href="space\.css">/);
    assert.match(html, /<script src="space\.js" defer><\/script>/);
    assert.ok(!/<script(?![^>]*\bsrc=)[^>]*>/.test(html), file + ': inline script');
    assert.ok(!/<style\b/.test(html) && !/\sstyle="/.test(html) && !/\son[a-z]+="/.test(html), file);
    assert.match(html, new RegExp(`<body data-page="${id}"`));
    assert.ok(!/\shref="https?:/.test(html) && !/\ssrc="https?:/.test(html), file);
  }
});

test('space.js keeps to the frame contract: the port, the four messages in, the four out', () => {
  const js = read('space/space.js');
  assert.match(js, /const IN_TYPES = \['state', 'look', 'act', 'stop'\];/);
  for (const t of ['look', 'result', 'nav', 'error']) assert.match(js, new RegExp(`send\\('${t}'`), t);
  assert.match(js, /e\.source !== window\.parent/);
  assert.match(js, /d\.type !== 'init'/);
  assert.match(js, /const MAX_TOUCHABLES = 40;/);
  assert.match(js, /const MAX_ALLTEXT = 200 \* 1024;/);
  // house controls listen to no input events: only plans move them
  for (const ev of ['pointerdown', 'pointerup', 'mousedown', 'touchstart', 'keydown', 'input', 'change']) {
    assert.ok(!new RegExp(`addEventListener\\('${ev}'`).test(js), ev);
  }
});

test('the sticker sheet: twelve hand-written SVGs, cases and keyboard art; no scripts, links or pictures inside', () => {
  const meta = JSON.parse(read('space/art/stickers.json'));
  assert.equal(meta.stickers.length, 12);
  for (const id of ['skull', 'pines', 'watermelon-vape', 'sewing-machine', 'bike', 'safety-pins', 'window-unit']) assert.ok(meta.stickers.includes(id), id);
  const files = [...meta.stickers.map((s) => `space/art/stickers/${s}.svg`), ...meta.cases.map((c) => `space/art/cases/${c}.svg`)];
  for (const k of meta.keyboards) {
    if (k === 'plain') continue;
    assert.match(read('space/space.css'), new RegExp(`html\\[data-keyboard="${k}"\\]`), k);
  }
  for (const f of walk(path.join(SPACE, 'art')).filter((f) => f.endsWith('.svg'))) files.push(path.relative(APP, f));
  for (const f of new Set(files)) {
    assert.ok(existsSync(path.join(APP, f)), f);
    const svg = read(f);
    assert.match(svg, /^<svg xmlns="http:\/\/www\.w3\.org\/2000\/svg" viewBox="[\d .]+"/, f);
    assert.ok(!/<script|<foreignObject|<image|\son[a-z]+=|href=|javascript:|url\((?!#)/i.test(svg), f);
  }
  for (const url of read('space/space.css').match(/url\("[^"]+"\)/g) || []) {
    const rel = /url\("([^"]+)"\)/.exec(url)[1];
    assert.ok(existsSync(path.join(SPACE, rel)), rel);
  }
});
