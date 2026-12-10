// vendor/fonts is a real folder inside this tree, never a link into the installed app (PLAN_slice1 §1), and holds
// exactly his ten fonts (space/fonts.json): woff2 files under 60 KB, each with its licence, listed in SOURCES.txt.
//   node --test tests/unit/hands/vendor_target.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { lstatSync, readdirSync, readFileSync, realpathSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const ROOT = realpathSync(path.resolve(HERE, '../../..'));
const FONTS = path.join(ROOT, 'vendor', 'fonts');

test('vendor/fonts resolves inside this tree and is no link', () => {
  for (const p of [path.join(ROOT, 'vendor'), FONTS]) {
    const st = lstatSync(p);
    assert.ok(st.isDirectory() && !st.isSymbolicLink(), p);
    assert.ok(realpathSync(p).startsWith(ROOT + path.sep), `${p} -> ${realpathSync(p)}`);
  }
  for (const f of readdirSync(FONTS)) {
    const p = path.join(FONTS, f);
    assert.ok(lstatSync(p).isFile() && !lstatSync(p).isSymbolicLink(), f);
    assert.ok(realpathSync(p).startsWith(FONTS + path.sep), f);
  }
});

test('his ten fonts: woff2 under 60 KB, each with its licence, nothing else in the folder', () => {
  const list = JSON.parse(readFileSync(path.join(ROOT, 'space', 'fonts.json'), 'utf8'));
  assert.equal(list.fonts.length, 10);
  assert.equal(list.phone.id, 'phone');
  const sources = readFileSync(path.join(FONTS, 'SOURCES.txt'), 'utf8');
  const expected = new Set(['SOURCES.txt']);
  const ids = new Set();
  for (const f of list.fonts) {
    assert.match(f.id, /^[a-z0-9-]{1,40}$/);
    assert.ok(!ids.has(f.id), f.id); ids.add(f.id);
    assert.equal(f.file, `${f.id}.woff2`);
    assert.equal(f.licence, `${f.id}.LICENSE.txt`);
    for (const k of ['name', 'kind', 'says']) assert.ok(typeof f[k] === 'string' && f[k].length > 0, `${f.id}.${k}`);
    const b = readFileSync(path.join(FONTS, f.file));
    assert.equal(b.subarray(0, 4).toString('latin1'), 'wOF2', f.file);
    assert.ok(b.length > 4000 && b.length < 60 * 1024, `${f.file}: ${b.length} bytes`);
    const lic = readFileSync(path.join(FONTS, f.licence), 'utf8');
    assert.ok(/SIL Open Font License|Apache License/.test(lic), f.licence);
    assert.ok(sources.includes(f.file) && sources.includes(f.licence), `SOURCES.txt names ${f.file}`);
    expected.add(f.file); expected.add(f.licence);
  }
  assert.deepEqual(new Set(readdirSync(FONTS)), expected);
  // his pages' faces: one per font, the same family names js/style.js uses, nothing but /vendor/fonts/ files
  const css = readFileSync(path.join(ROOT, 'space', 'fonts.css'), 'utf8').replace(/\/\*[\s\S]*?\*\//g, '');
  const faces = [...css.matchAll(/@font-face \{ font-family: "his-([a-z0-9-]+)"; src: url\("\/vendor\/fonts\/([a-z0-9-]+\.woff2)"\) format\("woff2"\); font-display: swap; \}/g)];
  assert.deepEqual(faces.map(m => [m[1], m[2]]), list.fonts.map(f => [f.id, f.file]));
  assert.equal(css.split('@font-face').length - 1, list.fonts.length);
  assert.equal(css.split('url(').length - 1, list.fonts.length);
  // the range the plan asks for
  assert.deepEqual(list.fonts.map(f => f.kind).sort(), ['condensed sans', 'didone', 'hand-lettered marker', 'mono', 'plain serif',
    'rounded sans', 'script', 'slab', 'typewriter', 'western display']);
});
