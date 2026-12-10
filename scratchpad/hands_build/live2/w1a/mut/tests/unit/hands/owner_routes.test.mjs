// node --test tests/unit/hands/owner_routes.test.mjs -- his code never names an owner route (design §5.5; H0, a standing
// check). The page holds the owner's pairing cookie, so this discipline is what keeps his mind, his hands, his pages,
// his add-ons and the runner off the owner's powers. The card's Stop reaches the server through the onStop callback
// main.js hands it, never a route named here.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync, statSync, existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../..');

const OWNER_ROUTES = ['/api/pair', '/api/house', '/api/setup', '/api/style/owner', '/api/addons/owner', '/api/phoneset/owner',
  '/api/papers', '/api/forget', '/api/runner/restart', '/api/permissions/confirm', '/api/permissions/recheck', '/api/meter/owner-input'];
// with or without the leading slash, and anything under it ("/api/papers/restore"), but not a longer name
const NAMES = new RegExp(`\\bapi/(${OWNER_ROUTES.map(r => r.slice(5).replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('|')})(?![\\w-])`);

// his files: the ones that exist today must be there; the hands ones are scanned as soon as a package writes them
const MUST = ['js/mind.js', 'js/life.js', 'js/self.js', 'js/guards.js'];
const LATER = ['js/hands.js', 'js/screen.js', 'js/addons.js', 'js/style.js'];
const DIRS = ['space', 'addon'];          // every file under them, space/patterns/ included

function walk(dir) {
  const out = [];
  for (const n of readdirSync(dir)) {
    const p = path.join(dir, n);
    if (statSync(p).isDirectory()) out.push(...walk(p)); else out.push(p);
  }
  return out;
}

function hisFiles() {
  for (const f of MUST) assert.ok(existsSync(path.join(ROOT, f)), `${f} is missing: the list here needs its new name`);
  const files = [...MUST, ...LATER].map(f => path.join(ROOT, f)).filter(existsSync);
  const runner = readdirSync(path.join(ROOT, 'runner')).filter(n => n.endsWith('.mjs')).map(n => path.join(ROOT, 'runner', n));
  assert.ok(runner.length >= 2, 'runner/*.mjs');
  files.push(...runner);
  for (const d of DIRS) if (existsSync(path.join(ROOT, d))) files.push(...walk(path.join(ROOT, d)));
  return files.filter(f => !/\.(png|jpe?g|webp|gif|woff2?|ttf|otf|wasm|ico)$/i.test(f));
}

test('the list: the slice 1 owner routes and the ones alive3 added; the pattern catches each and nothing else', () => {
  assert.equal(OWNER_ROUTES.length, 12);
  for (const r of OWNER_ROUTES) {
    for (const s of [`fetch('${r}')`, `"${r.slice(1)}"`, `\`${r}?x=1\``, `'${r}/more'`]) assert.match(s, NAMES, s);
  }
  for (const s of ["'/api/screen/close'", "'/api/style'", "'/api/style/apply'", "'/api/addons'", "'/api/addons/save'", "'/api/meter'",
    "'/api/chat'", "'/api/households'", "'/api/pairs'", "'/api/house-x'", "'/api/runner'", "'/api/permissions'", "'/api/phoneset/set'"])
    assert.doesNotMatch(s, NAMES, s);
});

test('his mind, his life, his records, his guards, his hands, his pages, his add-ons and the runner name no owner route', () => {
  const files = hisFiles();
  const hits = [];
  for (const f of files) {
    readFileSync(f, 'utf8').split('\n').forEach((l, i) => {
      const m = l.match(NAMES);
      if (m) hits.push(`${path.relative(ROOT, f)}:${i + 1}: ${m[0]}`);
    });
  }
  assert.deepEqual(hits, []);
});
