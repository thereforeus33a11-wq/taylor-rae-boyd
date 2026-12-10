// Kill switches in real Chromium (fake camera + mic): ears.pause()/resume() and eyes.stop()/start().
//   node --test tests/unit/life/killswitch.browser.mjs
// Serves the app with serve.py on a random port (scratch --data under LIVE2/testdata, no key, no network).
import test from 'node:test';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { spawn } from 'node:child_process';
import { mkdirSync, copyFileSync, existsSync } from 'node:fs';
import net from 'node:net';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const require = createRequire(import.meta.url);
let chromium;
try { ({ chromium } = require('playwright')); } catch (e) { try { ({ chromium } = require('/opt/node-tools/node_modules/playwright')); } catch (e2) { chromium = null; } }
const HERE = path.dirname(fileURLToPath(import.meta.url));
const LIVE = path.resolve(HERE, '../../..');
const LIVE2 = process.env.TAYLOR_LIVE2 || '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/live2';
const port = await new Promise((res) => { const s = net.createServer(); s.listen(0, '127.0.0.1', () => { const p = s.address().port; s.close(() => res(p)); }); });
const scratch = path.join(LIVE2, 'testdata', 'life_browser');
mkdirSync(path.join(scratch, 'data'), { recursive: true });
mkdirSync(path.join(scratch, 'persona'), { recursive: true });
// his identity: the doc in live/persona (LIVE2/Taylor_ID.txt is the earlier Taylor's and is never used here)
const doc = [path.join(LIVE, 'persona', 'Taylor_ID.txt')].find(existsSync);
if (doc) copyFileSync(doc, path.join(scratch, 'persona', 'Taylor_ID.txt'));
const env = { ...process.env, VENICE_API_KEY: '', PYTHONDONTWRITEBYTECODE: '1' };
const srv = spawn('python3', ['-B', path.join(LIVE, 'serve.py'), '--port', String(port), '--data', path.join(scratch, 'data'),
  '--persona', path.join(scratch, 'persona', 'Taylor_ID.txt')], { env, stdio: 'ignore' });
for (let i = 0; i < 100; i++) {
  try { const r = await fetch(`http://127.0.0.1:${port}/api/status`); if (r.ok) break; } catch (e) { /* not up yet */ }
  await new Promise(r => setTimeout(r, 100));
}

let browser, page;
test.before(async () => {
  if (!chromium) return;
  browser = await chromium.launch({ args: ['--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream',
    '--autoplay-policy=no-user-gesture-required', '--enable-unsafe-swiftshader', '--use-angle=swiftshader'] });
  const ctx = await browser.newContext({ permissions: ['microphone', 'camera'] });
  page = await ctx.newPage();
  page.on('pageerror', e => console.log('[pageerror]', e.message));
  await page.goto(`http://127.0.0.1:${port}/tests/unit/life/killswitch.html`);
  await page.waitForFunction(() => window.ready === true, null, { timeout: 20000 });
});
test.after(async () => { if (browser) await browser.close(); srv.kill('SIGTERM'); });

test('ears: pause releases the mic synchronously, resume never registers the worklet twice', { skip: !chromium && 'no playwright' }, async () => {
  const r = await page.evaluate(async () => {
    const ctx = new AudioContext();
    await ctx.resume();
    let adds = 0;
    const orig = ctx.audioWorklet.addModule.bind(ctx.audioWorklet);
    ctx.audioWorklet.addModule = (...a) => { adds++; return orig(...a); };
    const ears = new T.Ears(ctx, { where: 'cloud' });
    let cancels = 0, levels = 0;
    ears.onCancel = () => { cancels++; };
    ears.onLevel = () => { levels++; };
    await ears.start();
    const out = { startedOn: ears.on, adds1: adds };
    await new Promise(r => setTimeout(r, 300));
    out.levelsBefore = levels > 0;
    const tracks = ears.stream.getTracks();
    ears.state = 'speech';                                 // mid-utterance when the house flips the switch
    const t0 = performance.now();
    ears.pause();
    out.pauseMs = performance.now() - t0;
    out.ended = tracks.every(t => t.readyState === 'ended');
    out.cancels = cancels;
    out.paused = ears.paused; out.onWhilePaused = ears.on;
    ears.setOn(true);                                      // the mic button can't sneak it back on
    out.onAfterSetOn = ears.on;
    levels = 0;
    await new Promise(r => setTimeout(r, 300));
    out.levelsWhilePaused = levels;
    for (let i = 0; i < 3; i++) { await ears.resume(); ears.pause(); }
    await ears.resume();
    out.adds2 = adds;
    out.resumedOn = ears.on; out.resumedPaused = ears.paused;
    out.liveAfter = ears.stream.getTracks().every(t => t.readyState === 'live');
    levels = 0;
    await new Promise(r => setTimeout(r, 300));
    out.levelsAfter = levels > 0;
    // switched off again while the mic is still being handed over
    const p = ears.resume();
    ears.pause();
    const pending = ears.resume();
    ears.pause();
    await Promise.all([p, pending]);
    out.finalPaused = ears.paused; out.finalStream = ears.stream; out.finalOn = ears.on;
    return out;
  });
  console.log(`# ears.pause ${r.pauseMs.toFixed(2)} ms`);
  assert.equal(r.startedOn, true);
  assert.equal(r.adds1, 1);
  assert.ok(r.levelsBefore);
  assert.ok(r.pauseMs < 20, `pause took ${r.pauseMs} ms`);
  assert.equal(r.ended, true, 'mic tracks stopped');
  assert.equal(r.cancels, 1, 'mid-speech pause cancels what she was hearing');
  assert.equal(r.paused, true); assert.equal(r.onWhilePaused, false); assert.equal(r.onAfterSetOn, false);
  assert.equal(r.levelsWhilePaused, 0, 'no audio reaches her while paused');
  assert.equal(r.adds2, 1, 'addModule only once');
  assert.equal(r.resumedOn, true); assert.equal(r.resumedPaused, false); assert.equal(r.liveAfter, true);
  assert.ok(r.levelsAfter, 'audio flows again after resume');
  assert.equal(r.finalPaused, true); assert.equal(r.finalStream, null); assert.equal(r.finalOn, false);
});

test('ears: words still being transcribed when the switch flips never reach her', { skip: !chromium && 'no playwright' }, async () => {
  await page.route('**/api/transcribe', async (route) => { await new Promise(r => setTimeout(r, 400)); route.fulfill({ status: 200, contentType: 'application/json', body: '{"text":"are you there"}' }); });
  const r = await page.evaluate(async () => {
    const ctx = new AudioContext();
    const ears = new T.Ears(ctx, { where: 'cloud' });
    await ears.start();
    const heard = [];
    ears.onText = (t) => heard.push(t);
    const seg = Array.from({ length: 50 }, () => new Float32Array(Math.round(ctx.sampleRate * 0.02)).fill(0.1));
    const a = ears._transcribe(seg, { ms: 1000, overHer: false });
    await new Promise(r => setTimeout(r, 50));
    ears.pause();
    await a;
    const heardWhileOff = heard.length;
    await ears.resume();
    await ears._transcribe(seg, { ms: 1000, overHer: false });
    return { heardWhileOff, heardAfter: heard.length };
  });
  assert.equal(r.heardWhileOff, 0);
  assert.equal(r.heardAfter, 1);
  await page.unroute('**/api/transcribe');
});

test('eyes: stop is synchronous and ends the camera; start reuses the face tracker', { skip: !chromium && 'no playwright', timeout: 120000 }, async () => {
  const r = await page.evaluate(async () => {
    const eyes = new T.Eyes(document.getElementById('cam'));
    const changes = [];
    eyes.onChange = (w) => changes.push(w);
    let t0 = performance.now();
    await eyes.start();
    const out = { firstStartMs: performance.now() - t0, on1: eyes.on };
    const lm = eyes.lm;
    const tracks = eyes.stream.getTracks();
    eyes.face.present = true;                         // as if someone were in view
    t0 = performance.now();
    eyes.stop();
    out.stopMs = performance.now() - t0;
    out.ended = tracks.every(t => t.readyState === 'ended');
    out.on2 = eyes.on; out.left = changes.includes('left'); out.src = eyes.video.srcObject;
    t0 = performance.now();
    await eyes.start();
    out.secondStartMs = performance.now() - t0;
    out.sameTracker = eyes.lm === lm; out.on3 = eyes.on;
    out.live3 = eyes.stream.getTracks().every(t => t.readyState === 'live');
    // switched off while the camera is still starting: the camera is handed straight back
    eyes.stop();
    const p = eyes.start();
    eyes.stop();
    await p;
    out.on4 = eyes.on; out.stream4 = eyes.stream;
    await new Promise(r => setTimeout(r, 200));
    out.timerQuiet = eyes.on === false;
    return out;
  });
  console.log(`# eyes.stop ${r.stopMs.toFixed(2)} ms; first start ${r.firstStartMs.toFixed(0)} ms, restart ${r.secondStartMs.toFixed(0)} ms`);
  assert.equal(r.on1, true);
  assert.ok(r.stopMs < 20, `stop took ${r.stopMs} ms`);
  assert.equal(r.ended, true, 'camera tracks stopped');
  assert.equal(r.on2, false); assert.equal(r.left, true); assert.equal(r.src, null);
  assert.equal(r.sameTracker, true, 'the FaceLandmarker is reused');
  assert.equal(r.on3, true); assert.equal(r.live3, true);
  assert.ok(r.secondStartMs < r.firstStartMs, `restart ${r.secondStartMs} ms vs first ${r.firstStartMs} ms`);
  assert.equal(r.on4, false); assert.equal(r.stream4, null);
});
