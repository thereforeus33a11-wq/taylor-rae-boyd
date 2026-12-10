// BODY in real Chromium with the real rig (tests/unit/body/rig.html): screenshots of the wall and the snap into
// LIVE2/body_shots/, the measured pointer-to-changed-frame latency, and real pointer input through bindTouch.
//   node --test tests/unit/body/rig.browser.mjs
// Serves live/ with `python3 -m http.server` on a free port bound to 127.0.0.1 (static files only, no app server,
// no key, no network). Skips cleanly when Playwright is not installed.
import test from 'node:test';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { spawn } from 'node:child_process';
import { mkdirSync, writeFileSync } from 'node:fs';
import net from 'node:net';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const require = createRequire(import.meta.url);
let chromium = null;
try { ({ chromium } = require('playwright')); } catch (e) { try { ({ chromium } = require('/opt/node-tools/node_modules/playwright')); } catch (e2) { chromium = null; } }
const HERE = path.dirname(fileURLToPath(import.meta.url));
const LIVE = path.resolve(HERE, '../../..');
const LIVE2 = process.env.TAYLOR_LIVE2 || '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/live2';
const SHOTS = process.env.BODY_SHOTS || path.join(LIVE2, 'body_shots');
const DPR = Number(process.env.BODY_DPR || 2);
const skip = chromium ? false : 'playwright not installed';

let srv, browser, page, base;
const report = { dpr: DPR };

test.before(async () => {
  if (skip) return;
  mkdirSync(SHOTS, { recursive: true });
  const port = await new Promise((res) => { const s = net.createServer(); s.listen(0, '127.0.0.1', () => { const p = s.address().port; s.close(() => res(p)); }); });
  srv = spawn('python3', ['-m', 'http.server', String(port), '--bind', '127.0.0.1'], { cwd: LIVE, stdio: 'ignore', env: { ...process.env, PYTHONDONTWRITEBYTECODE: '1' } });
  base = `http://127.0.0.1:${port}`;
  for (let i = 0; i < 100; i++) {
    try { const r = await fetch(`${base}/tests/unit/body/rig.html`); if (r.ok) break; } catch (e) { /* not up yet */ }
    await new Promise(r => setTimeout(r, 100));
  }
  browser = await chromium.launch({ args: ['--enable-unsafe-swiftshader', '--use-angle=swiftshader', '--autoplay-policy=no-user-gesture-required'] });
  const ctx = await browser.newContext({ viewport: { width: 412, height: 870 }, deviceScaleFactor: DPR });
  page = await ctx.newPage();
  page.on('pageerror', e => console.log('[pageerror]', e.message));
  page.on('console', m => { if (m.type() === 'error') console.log('[console.error]', m.text()); });
  await page.goto(`${base}/tests/unit/body/rig.html?view=face`);
  await page.waitForFunction(() => window.H && (window.H.ready || window.H.error), null, { timeout: 120000 });
});

test.after(async () => {
  if (browser) await browser.close();
  if (srv) srv.kill();
  if (!skip) writeFileSync(path.join(SHOTS, 'report.json'), JSON.stringify(report, null, 2));
});

const shot = (name, opts = {}) => page.screenshot({ path: path.join(SHOTS, name + '.png'), ...opts });
const H = (fn, arg) => page.evaluate(fn, arg);

test('the real rig loads; regions from rig.json; weights read unpremultiplied; screen <-> image mapping', { skip }, async () => {
  assert.equal(await H(() => H.error), null);
  const r = await H(() => ({
    navel: H.rig.regions.navel, stomach: H.rig.regions.stomach, crown: H.rig.weightAt(858, 20)[0], side: H.rig.weightAt(600, 300)[0],
    round: H.screenToImage(...H.imageToScreen(780, 855)), params: ['smileHold', 'pitch', 'still'].map(k => typeof H.rig.params[k]),
  }));
  assert.deepEqual(r.navel, { x: 780, y: 855, r: 110 });
  assert.deepEqual(r.stomach, [650, 635, 955, 995]);
  assert.ok(r.crown > 0.95 && r.side > 0.95, `head weight under alpha 0 (crown ${r.crown}, side ${r.side})`);
  assert.ok(Math.abs(r.round[0] - 780) < 0.01 && Math.abs(r.round[1] - 855) < 0.01, JSON.stringify(r.round));
  assert.deepEqual(r.params, ['number', 'number', 'number']);
});

test('wall: frozen smile, chin down ~10 deg, still; lips keep moving over the held smile', { skip }, async () => {
  await H(() => { H.live = false; H.face = { present: true, x: 0, y: 0 }; H.step(1.5); });
  await shot('01_neutral');
  const st = await H(() => {
    H.body.setWall(true, { reason: 'test' });
    H.step(0.7);
    const p = H.rig.params;
    return { expr: p.expr, prev: p.prevExpr, exprT: p.exprT, pitch: p.pitch, hold: p.smileHold, still: p.still, wall: H.body.wall,
      ev: H.events.filter(e => e.kind === 'body.wall').map(e => e.data) };
  });
  assert.equal(st.expr, 'smile'); assert.equal(st.prev, 'neutral'); assert.ok(Math.abs(st.exprT - 0.7) < 1e-9, String(st.exprT));
  assert.ok(Math.abs(st.pitch - 10) < 1e-3); assert.equal(st.hold, 1); assert.equal(st.still, 1); assert.equal(st.wall, true);
  assert.deepEqual(st.ev, [{ on: true, reason: 'test' }]);
  await shot('02_wall_still');
  // stillness on the real rig: head channels barely move over 3 s (breathing and blinks aside)
  const moved = await H(() => {
    const p = H.rig.params, ch = () => [p.headT[0], p.headT[1], p.turn[0], p.turn[1], p.roll * 100, p.body];
    const a = ch(); let sum = 0, last = a;
    for (let i = 0; i < 180; i++) { H.step(1 / 60); const c = ch(); sum += c.reduce((s, x, k) => s + Math.abs(x - last[k]), 0); last = c; }
    return sum;
  });
  assert.ok(moved < 1.5, `still under the wall: ${moved}`);
  await shot('03_wall_still_3s');
  // a fake voice: the lips move, the held smile stays
  const clip = await H(() => { const [x0, y0] = H.imageToScreen(745, 300), [x1, y1] = H.imageToScreen(915, 430); return { x: x0, y: y0, width: x1 - x0, height: y1 - y0 }; });
  await H(() => { H.mouthOn = true; H.step(0.4); });
  await shot('04_wall_talking');
  const m1 = await page.screenshot({ clip });
  const talk = await H(() => { H.step(0.17); const p = H.rig.params; return { amt: p.mouthAmt, vis: p.mouth, expr: p.expr, exprT: p.exprT, hold: p.smileHold }; });
  const m2 = await page.screenshot({ clip });
  await shot('05_wall_talking_b');
  assert.ok(talk.amt > 0.3 && talk.vis, JSON.stringify(talk));
  assert.equal(talk.expr, 'smile'); assert.ok(Math.abs(talk.exprT - 0.7) < 1e-9); assert.equal(talk.hold, 1);
  assert.ok(!m1.equals(m2), 'the mouth area changes while she talks under the wall');
  await H(() => { H.mouthOn = false; H.step(0.4); H.body.setWall(false, { reason: 'exit' }); H.step(0.8); });
  const rel = await H(() => ({ expr: H.rig.params.expr, exprT: H.rig.params.exprT, pitch: H.rig.params.pitch, wall: H.body.wall }));
  assert.equal(rel.wall, false); assert.equal(rel.expr, 'smile'); assert.equal(rel.exprT, 1); assert.ok(Math.abs(rel.pitch) < 1e-3);
  await shot('06_wall_released');
});

test('snap timeline on the real rig: cold at 0.1 s, still cold at 1.0 s, warm at 1.9 s', { skip }, async () => {
  await H(() => { H.view('bust'); H.step(2.5); });
  await shot('07_before_snap');
  const frames = [];
  for (const [at, name] of [[0.1, '08_snap_0.1s'], [1.0, '09_snap_1.0s'], [1.9, '10_snap_1.9s']]) {
    const f = await H((at) => {
      if (!H._snapT) { H.body.snap({ x: 790, y: 860 }); H._snapT = 0; }
      H.step(at - H._snapT); H._snapT = at;
      const p = H.rig.params;
      return { at, expr: p.expr, prev: p.prevExpr, exprT: +p.exprT.toFixed(2), pitch: +p.pitch.toFixed(2), headY: +p.headT[1].toFixed(2), gazeY: +p.gaze[1].toFixed(2), body: +p.body.toFixed(2) };
    }, at);
    frames.push(f);
    await shot(name);
  }
  report.snapFrames = frames;
  const dom = (f) => (f.exprT >= 0.5 ? f.expr : f.prev);
  assert.equal(dom(frames[0]), 'annoyed'); assert.ok(frames[0].headY < -3, 'head back/up'); assert.ok(frames[0].gazeY > 2.5, 'eyes on the hand');
  assert.equal(dom(frames[1]), 'annoyed');
  assert.ok(['grin', 'laugh'].includes(dom(frames[2])), JSON.stringify(frames[2]));
  await H(() => { H._snapT = 0; delete H._snapT; H.step(1); H.view('face'); H.step(0.2); });
});

// A second page at DPR 1 for input timing. The software renderer here rasterises a DPR-2 canvas at only 20-30 fps
// and an input event waits behind that frame before its handler runs; at DPR 1 it runs ~55 fps, close to what a
// phone's GPU does at its own DPR. The DPR-2 numbers are measured too and kept in report.json (not asserted).
async function openPage(dpr) {
  const ctx = await browser.newContext({ viewport: { width: 412, height: 870 }, deviceScaleFactor: dpr });
  const pg = await ctx.newPage();
  pg.on('pageerror', e => console.log('[pageerror]', e.message));
  await pg.goto(`${base}/tests/unit/body/rig.html?view=bust`);
  await pg.waitForFunction(() => window.H && (window.H.ready || window.H.error), null, { timeout: 120000 });
  return pg;
}
let fast = null;
const F = (fn, arg) => fast.evaluate(fn, arg);

async function tapLatency(pg, n) {
  const out = [];
  await pg.evaluate(() => { H.view('bust'); H.live = true; });
  await pg.waitForTimeout(2500);                                         // earlier reflexes and cooldowns are over
  const [nx, ny] = await pg.evaluate(() => H.imageToScreen(780, 855));
  for (let i = 0; i < n; i++) {
    await pg.evaluate(() => { H.frames.length = 0; H.events.length = 0; });
    await pg.mouse.move(nx + (i - 2) * 6, ny);
    await pg.mouse.down();
    await pg.waitForTimeout(150);
    await pg.mouse.up();
    out.push(await pg.evaluate(() => {
      const lt = H.body.lastTouch, at = lt && lt.at;
      const f = H.frames.find(x => x.t >= at && x.expr === 'annoyed');
      const fps = H.frames.length > 2 ? (H.frames.length - 1) / ((H.frames.at(-1).t - H.frames[0].t) / 1000) : null;
      return { ms: f ? +(f.t - at).toFixed(1) : null, waited: +(lt.handled - at).toFixed(1), inHandler: +(lt.drawn - lt.handled).toFixed(1),
        fps: fps && +fps.toFixed(1), snap: H.events.filter(e => e.kind === 'touch.snap').map(e => e.data) };
    }));
    await pg.waitForTimeout(2300);                                       // the reflex runs out, the cooldown passes
  }
  return out;
}

test('pointer at the navel -> first changed frame in < 50 ms; touch.snap on the bus', { skip }, async () => {
  fast = await openPage(1);
  const r1 = await tapLatency(fast, 5);
  report.latencyDpr1 = r1.map(({ snap, ...x }) => x);
  for (const r of r1) {
    assert.equal(r.snap.length, 1, JSON.stringify(r.snap));
    assert.equal(r.snap[0].how, 'tap');
    assert.ok(Math.hypot(r.snap[0].x - 780, r.snap[0].y - 855) < 30, JSON.stringify(r.snap[0]));
  }
  const ms = r1.map(r => r.ms);
  console.log(`pointer -> changed frame, DPR 1 (${r1[0].fps} fps): ${ms.join(', ')} ms; in the handler: ${r1.map(r => r.inHandler).join(', ')} ms`);
  assert.ok(ms.every(v => v != null), JSON.stringify(ms));
  assert.ok(Math.max(...ms) < 50, `latency ${ms}`);
  assert.ok(r1.every(r => r.inHandler < 5), 'the reflex frame is submitted inside the pointer handler');
  // the slow software path at DPR 2, for the record
  const r2 = await tapLatency(page, 3);
  await page.evaluate(() => { H.live = false; });                        // stop it competing for the software GPU
  report.latencyDpr2 = r2.map(({ snap, ...x }) => x);
  console.log(`(software GL at DPR ${DPR}, ${r2[0].fps} fps: ${r2.map(r => r.ms).join(', ')} ms, of which waiting for the busy renderer: ${r2.map(r => r.waited).join(', ')} ms)`);
  assert.ok(r2.every(r => r.snap.length === 1));
});

test('real pointer input: fast swipe at the navel snaps; fast swipe away and slow drag do not', { skip }, async () => {
  if (!fast) fast = await openPage(1);
  const at = (x, y) => F(([x, y]) => H.imageToScreen(x, y), [x, y]);
  const events = () => F(() => H.events.filter(e => e.kind.startsWith('touch.')).map(e => ({ kind: e.kind, ...e.data })));
  const clear = () => F(() => { H.events.length = 0; });
  await F(() => { H.view('bust'); H.live = true; });
  await fast.waitForTimeout(2500);                                        // any earlier reflex and its cooldown are over

  await clear();
  // ~145 CSS px toward the navel in two moves. Playwright paces moves ~40-60 ms apart here, so this is ~1400 px/s,
  // an ordinary finger swipe; more, shorter steps would make it a slow drag.
  let [x, y] = await at(485, 875); const [tx, ty] = await at(760, 860);
  await fast.mouse.move(x, y); await fast.mouse.down();
  await fast.mouse.move(tx, ty, { steps: 2 });
  await fast.mouse.up();
  let ev = await events();
  assert.equal(ev.filter(e => e.kind === 'touch.snap').length, 1, JSON.stringify(ev));
  assert.equal(ev.find(e => e.kind === 'touch.snap').how, 'swipe');
  report.swipe = ev.find(e => e.kind === 'touch.snap');
  await fast.waitForTimeout(2300);

  await clear();
  [x, y] = await at(1000, 820); const [ax, ay] = await at(1240, 760);    // as fast, but away from her
  await fast.mouse.move(x, y); await fast.mouse.down();
  await fast.mouse.move(ax, ay, { steps: 2 });
  await fast.mouse.up();
  ev = await events();
  assert.equal(ev.filter(e => e.kind === 'touch.snap').length, 0, JSON.stringify(ev));
  assert.equal(ev.filter(e => e.kind === 'touch.poke').length, 1, JSON.stringify(ev));

  await clear();
  [x, y] = await at(690, 690);                                            // a slow drag on the stomach
  await fast.mouse.move(x, y); await fast.mouse.down();
  for (let i = 1; i <= 8; i++) { await fast.waitForTimeout(60); await fast.mouse.move(x + i * 2, y + i * 3); }
  await fast.mouse.up();
  ev = await events();
  assert.equal(ev.filter(e => e.kind === 'touch.snap').length, 0, JSON.stringify(ev));
  assert.deepEqual(ev.map(e => [e.kind, e.region, e.slow]), [['touch.poke', 'stomach', true]]);

  await clear();
  [x, y] = await at(830, 300);
  await fast.mouse.click(x, y);
  ev = await events();
  assert.deepEqual(ev.map(e => [e.kind, e.region]), [['touch.poke', 'face']]);
});

test('mirror and features in the page', { skip }, async () => {
  const r = await H(() => ({ f: H.body.features(), m: H.body.mirror('wall') }));
  assert.deepEqual(r.f.map(x => x.id), ['face-2d', 'lipsync', 'wall-face', 'mirror']);
  assert.match(r.f[0].label, /thirteen faces/);
  assert.equal(r.m.wall, true);
  report.mirrorWall = r.m.text;
});
