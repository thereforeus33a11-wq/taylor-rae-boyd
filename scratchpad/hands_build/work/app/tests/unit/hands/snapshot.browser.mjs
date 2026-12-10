// His body's snapshot (H10) in Chromium with the shipped rig (tests/unit/body/rig.html): the Closet's preview
// picture is him, not a blank buffer. The rig's WebGL2 context has no preserveDrawingBuffer, so snapshot() draws and
// reads in one task; here it is taken while the page's frame loop runs, twice between frames, and through Presence.
//   node --test tests/unit/hands/snapshot.browser.mjs
// Static files only (python3 -m http.server on 127.0.0.1); no app server, no key, no network. Skips without Playwright.
import test from 'node:test';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { spawn } from 'node:child_process';
import net from 'node:net';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const require = createRequire(import.meta.url);
let chromium = null;
try { ({ chromium } = require('playwright')); } catch (e) { try { ({ chromium } = require('/opt/node-tools/node_modules/playwright')); } catch (e2) { chromium = null; } }
const HERE = path.dirname(fileURLToPath(import.meta.url));
const APP = path.resolve(HERE, '../../..');
const skip = chromium ? false : 'playwright not installed';

let srv, browser, page;

test.before(async () => {
  if (skip) return;
  const port = await new Promise((res) => { const s = net.createServer(); s.listen(0, '127.0.0.1', () => { const p = s.address().port; s.close(() => res(p)); }); });
  srv = spawn('python3', ['-m', 'http.server', String(port), '--bind', '127.0.0.1'], { cwd: APP, stdio: 'ignore', env: { ...process.env, PYTHONDONTWRITEBYTECODE: '1' } });
  const base = `http://127.0.0.1:${port}`;
  for (let i = 0; i < 100; i++) {
    try { const r = await fetch(`${base}/tests/unit/body/rig.html`); if (r.ok) break; } catch (e) { /* not up yet */ }
    await new Promise(r => setTimeout(r, 100));
  }
  browser = await chromium.launch({ args: ['--enable-unsafe-swiftshader', '--use-angle=swiftshader'] });
  const ctx = await browser.newContext({ viewport: { width: 412, height: 870 }, deviceScaleFactor: 1 });
  page = await ctx.newPage();
  page.on('pageerror', e => console.log('[pageerror]', e.message));
  await page.goto(`${base}/tests/unit/body/rig.html?view=bust`);
  await page.waitForFunction(() => window.H && (window.H.ready || window.H.error), null, { timeout: 120000 });
  // the 2D body and Presence over the page's rig and body, and a reader for a data URL's pixels
  await page.evaluate(async () => {
    const { Body2D } = await import('/js/bodies/body2d.js');
    const { Presence } = await import('/js/bodies/presence.js');
    const H = window.H;
    H.b2 = new Body2D({ rig: H.rig, body: H.body });
    H.P = new Presence();
    H.P.use(H.b2);
    H.stats = (url) => new Promise((res, rej) => {
      const img = new Image();
      img.onload = () => {
        const c = document.createElement('canvas'); c.width = img.width; c.height = img.height;
        const x = c.getContext('2d'); x.drawImage(img, 0, 0);
        const d = x.getImageData(0, 0, c.width, c.height).data;
        let opaque = 0; const colours = new Set();
        for (let i = 0; i < d.length; i += 4) { if (d[i + 3] > 0) { opaque++; if (colours.size < 64) colours.add(`${d[i]},${d[i + 1]},${d[i + 2]},${d[i + 3]}`); } }
        res({ w: img.width, h: img.height, opaque: opaque / (d.length / 4), colours: colours.size });
      };
      img.onerror = () => rej(new Error('not a picture'));
      img.src = url;
    });
    // let a few real frames go by first (his layered body composes on the first draws)
    await new Promise(r => { let n = 0; const f = () => (++n > 20 ? r() : requestAnimationFrame(f)); requestAnimationFrame(f); });
  });
});

test.after(async () => {
  if (browser) await browser.close();
  if (srv) srv.kill();
});

const notBlank = (s, what) => {
  assert.ok(s.opaque >= 0.05, `${what}: at least 5% opaque (${(s.opaque * 100).toFixed(1)}%)`);
  assert.ok(s.colours > 1, `${what}: not all one colour (${s.colours})`);
};

test('the rig has no preserved buffer (why snapshot draws and reads in one task)', { skip }, async () => {
  const r = await page.evaluate(() => {
    const gl = window.H.rig.gl;
    return { webgl2: typeof WebGL2RenderingContext !== 'undefined' && gl instanceof WebGL2RenderingContext, preserve: gl.getContextAttributes().preserveDrawingBuffer };
  });
  assert.equal(r.webgl2, true);
  assert.equal(r.preserve, false);
});

test('a snapshot is him: small, PNG, not blank; taken twice between frames, both are not blank', { skip }, async () => {
  const first = await page.evaluate(async () => {
    const H = window.H;
    await new Promise(r => requestAnimationFrame(() => setTimeout(r, 0)));   // just after a frame was shown
    const url = H.b2.snapshot(240);
    return { head: url && url.slice(0, 22), stats: url ? await H.stats(url) : null };
  });
  assert.equal(first.head, 'data:image/png;base64,');
  assert.ok(first.stats.w <= 240 && first.stats.w > 100, `width ${first.stats.w}`);
  notBlank(first.stats, 'first');
  // the second in a later task, after the first was shown and before the next frame draws
  const second = await page.evaluate(async () => {
    const H = window.H;
    await new Promise(r => setTimeout(r, 0));
    const url = H.b2.snapshot(240);
    return url ? H.stats(url) : null;
  });
  notBlank(second, 'second');
  // and with his frame loop paused (nothing else drawing at all)
  const paused = await page.evaluate(async () => {
    const H = window.H;
    H.live = false;
    await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(() => setTimeout(r, 0))));
    const url = H.b2.snapshot(160);
    H.live = true;
    return url ? H.stats(url) : null;
  });
  assert.ok(paused.w <= 160);
  notBlank(paused, 'paused');
});

test('through Presence; away or gone, no picture', { skip }, async () => {
  const r = await page.evaluate(async () => {
    const H = window.H;
    const url = H.P.body.snapshot(200);
    const s = url ? await H.stats(url) : null;
    H.b2.away();
    const away = H.b2.snapshot(200);
    H.b2.present();
    const { Presence } = await import('/js/bodies/presence.js');
    const none = new Presence().body.snapshot(200);
    return { s, away, none };
  });
  assert.ok(r.s && r.s.w <= 200);
  notBlank(r.s, 'presence');
  assert.equal(r.away, null);
  assert.equal(r.none, null);
});
