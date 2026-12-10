// His style in real Chromium (H6): css/app.css and css/his.css on a small page with the caption, an owner pill and his
// corner; js/style.js applies his style and takes it off. His caption and corner take his tokens, the owner's pill
// never changes, Readable captions keeps a bad pair on the owner's look, and each of his ten fonts loads from
// /vendor/fonts/. The page's requests are answered from this tree (no server, no network).
//   node --test --test-concurrency=1 tests/unit/hands/style.browser.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { readFileSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const require = createRequire(import.meta.url);
let chromium = null;
try { ({ chromium } = require('playwright')); } catch (e) { try { ({ chromium } = require('/opt/node-tools/node_modules/playwright')); } catch (e2) { chromium = null; } }
const skip = chromium ? false : 'playwright not installed';
const HERE = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(HERE, '../../..');
const ORIGIN = 'http://his-style.test';
const TYPES = { '.css': 'text/css', '.js': 'text/javascript', '.json': 'application/json', '.woff2': 'font/woff2' };
const FONTS = JSON.parse(readFileSync(path.join(ROOT, 'space/fonts.json'), 'utf8')).fonts;

const PAGE = `<!doctype html><html><head><meta charset="utf-8"><meta name="theme-color" content="#c9c9cc">
<link rel="stylesheet" href="/css/app.css"><link rel="stylesheet" href="/css/his.css"></head><body>
<div id="hud"><div id="top"><span id="state" class="pill">awake</span></div>
<div id="caption" class="his-caption" aria-live="polite"><span>Well, howdy.</span></div>
<div id="his-corner" class="his-glass">his corner</div></div>
<script type="module">import * as S from '/js/style.js'; window.S = S; window.T = await S.loadTables(); window.ready = true;</script>
</body></html>`;

const PLAIN = {
  v: 0, held: false, wall: 'fog', glass: 'smoke', ink: 'chalk', accent: 'aqua', accent2: 'peach', line: 'steel',
  fonts: { caption: 'phone', card: 'phone', corner: 'phone' },
  finish: { radius: 16, blur: 10, border: 'none', shadow: 'none', grain: 'none' },
  room: { kind: 'solid', stops: [], angle: 180, pattern: null, blur: 0, dim: 0 }, stickers: [],
  corner: { side: 'right', size: 'small', widgets: [] },
  layout: { captionPos: 'bottom', captionSize: 19, cardSide: 'right', framing: null },
  names: {}, phone: { case: 'plain', keyboard: 'plain', thumb: 'aqua' },
};
const HOUSE = { switches: { hands: 'on', style: 'on' }, hands: { topTint: 'on' } };

let browser, page;
const asked = [];

test.before(async () => {
  if (skip) return;
  browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 412, height: 870 } });
  page = await ctx.newPage();
  await page.route('**/*', async (route) => {
    const u = new URL(route.request().url());
    asked.push(u.pathname);
    if (u.origin !== ORIGIN) return route.abort();
    if (u.pathname === '/') return route.fulfill({ status: 200, contentType: 'text/html', body: PAGE });
    const rel = path.normalize(decodeURIComponent(u.pathname)).replace(/^\/+/, '');
    if (!/^(css|js|space|vendor\/fonts)\//.test(rel)) return route.fulfill({ status: 404, body: '' });
    try {
      return route.fulfill({ status: 200, contentType: TYPES[path.extname(rel)] || 'application/octet-stream', body: readFileSync(path.join(ROOT, rel)) });
    } catch (e) { return route.fulfill({ status: 404, body: '' }); }
  });
  await page.goto(ORIGIN + '/');
  await page.waitForFunction(() => window.ready === true);
});

test.after(async () => { if (browser) await browser.close(); });

const look = () => page.evaluate(() => {
  const cs = (sel, pseudo) => getComputedStyle(document.querySelector(sel), pseudo);
  const span = cs('#caption span'), cap = cs('#caption'), pill = cs('#state'), corner = cs('#his-corner');
  return {
    his: document.body.getAttribute('data-his'), tint: document.querySelector('meta[name="theme-color"]').content,
    capSize: cap.fontSize, capFont: cap.fontFamily, spanColor: span.color, spanBg: span.backgroundColor, spanRadius: span.borderRadius,
    pill: [pill.backgroundColor, pill.color, pill.fontFamily, pill.fontSize, pill.borderRadius].join(' | '),
    cornerBg: corner.backgroundColor, cornerColor: corner.color, cornerFont: corner.fontFamily,
  };
});

test('plain: the owner\'s look; his style: his caption and corner, the owner\'s pill untouched; plain again at once', { skip }, async () => {
  const before = await look();
  assert.equal(before.his, null);
  assert.equal(before.capSize, '19px');
  assert.equal(before.spanColor, 'rgb(243, 244, 246)');
  assert.equal(before.spanBg, 'rgba(22, 24, 30, 0.58)');
  const style = { ...PLAIN, v: 5, wall: 'oxblood', glass: 'oxblood', ink: 'bone', fonts: { caption: 'lora', card: 'phone', corner: 'rye' },
    finish: { ...PLAIN.finish, radius: 4, border: 'stitched' }, layout: { ...PLAIN.layout, captionSize: 24 } };
  await page.evaluate(([s, h]) => window.S.applyStyle(s, { house: h, tables: window.T }), [style, HOUSE]);
  const after = await look();
  assert.equal(after.his, '5');
  assert.equal(after.tint, '#4a0f17');
  assert.equal(after.capSize, '24px');
  assert.match(after.capFont, /his-lora/);
  assert.equal(after.spanColor, 'rgb(232, 223, 204)');
  assert.equal(after.spanBg, 'rgba(74, 15, 23, 0.86)');
  assert.equal(after.spanRadius, '4px');
  assert.equal(after.cornerBg, 'rgba(74, 15, 23, 0.86)');
  assert.match(after.cornerFont, /his-rye/);
  assert.equal(after.pill, before.pill, 'the owner\'s pill reads none of his tokens');
  await page.evaluate(() => window.S.plainStyle());
  const again = await look();
  assert.deepEqual(again, before);
});

test('Readable captions keeps a pair he saved while it was off on the owner\'s look, and the size at its floor', { skip }, async () => {
  const before = await look();
  const bad = { ...PLAIN, v: 6, ink: 'ash', glass: 'fog', layout: { ...PLAIN.layout, captionSize: 14 } };
  await page.evaluate(([s, h]) => window.S.applyStyle(s, { house: h, tables: window.T }), [bad, HOUSE]);
  let l = await look();
  assert.equal(l.spanColor, before.spanColor);
  assert.equal(l.spanBg, before.spanBg);
  assert.equal(l.capSize, '19px');
  await page.evaluate(([s, h]) => window.S.applyStyle(s, { house: { ...h, safety: { captionFloor: 'off' } }, tables: window.T }), [bad, HOUSE]);
  l = await look();
  assert.equal(l.spanColor, 'rgb(154, 154, 154)');
  assert.equal(l.capSize, '14px');
  await page.evaluate(() => window.S.plainStyle());
});

test('each of his ten fonts loads from /vendor/fonts/ when he picks it', { skip }, async () => {
  for (const f of FONTS) {
    const style = { ...PLAIN, v: 7, fonts: { caption: f.id, card: f.id, corner: f.id } };
    const r = await page.evaluate(async ([s, h, id]) => {
      window.S.applyStyle(s, { house: h, tables: window.T });
      const faces = await document.fonts.load(`20px "his-${id}"`, 'Howdy');
      const face = [...document.fonts].find(x => x.family === `his-${id}` || x.family === `"his-${id}"`);
      return { n: faces.length, status: face && face.status, check: document.fonts.check(`20px "his-${id}"`, 'Howdy') };
    }, [style, HOUSE, f.id]);
    assert.deepEqual(r, { n: 1, status: 'loaded', check: true }, f.id);
    assert.ok(asked.includes(`/vendor/fonts/${f.file}`), f.file);
  }
  await page.evaluate(() => window.S.plainStyle());
  assert.ok(!asked.some(p => p.startsWith('/api/')), 'nothing asked of the server here');
});
