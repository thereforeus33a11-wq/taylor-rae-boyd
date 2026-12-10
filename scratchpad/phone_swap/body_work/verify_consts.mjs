// Screenshot checks of the app constants on his rig (tests/unit/body/rig.html, the app's own rig.js and body.js).
//   node verify_consts.mjs OUTDIR
// Serves live/ statically on 127.0.0.1 (no app server, no key, no network). Writes PNGs and verify.json into OUTDIR.
import { createRequire } from 'node:module';
import { spawn } from 'node:child_process';
import { mkdirSync, writeFileSync } from 'node:fs';
import net from 'node:net';
import path from 'node:path';

const require = createRequire(import.meta.url);
let chromium;
try { ({ chromium } = require('playwright')); } catch (e) { ({ chromium } = require('/opt/node-tools/node_modules/playwright')); }
const LIVE = '/home/user/kyoko-agent/taylor/live';
const OUT = process.argv[2];
mkdirSync(OUT, { recursive: true });
const sleep = (ms) => new Promise(r => setTimeout(r, ms));
const port = await new Promise((res) => { const s = net.createServer(); s.listen(0, '127.0.0.1', () => { const p = s.address().port; s.close(() => res(p)); }); });
const srv = spawn('python3', ['-m', 'http.server', String(port), '--bind', '127.0.0.1'], { cwd: LIVE, stdio: 'ignore', env: { ...process.env, PYTHONDONTWRITEBYTECODE: '1' } });
const base = `http://127.0.0.1:${port}`;
for (let i = 0; i < 100; i++) { try { if ((await fetch(base + '/tests/unit/body/rig.html')).ok) break; } catch (e) { /* */ } await sleep(100); }
const browser = await chromium.launch({ args: ['--enable-unsafe-swiftshader', '--use-angle=swiftshader'] });
const R = {};
try {
  const ctx = await browser.newContext({ viewport: { width: 412, height: 870 }, deviceScaleFactor: 2 });
  const page = await ctx.newPage();
  const errs = [];
  page.on('pageerror', e => errs.push(e.message));
  await page.goto(base + '/tests/unit/body/rig.html?view=bust');
  await page.waitForFunction(() => window.H && (window.H.ready || window.H.error), null, { timeout: 120000 });
  R.error = await page.evaluate(() => H.error);
  // a still, neutral pose drawn straight from params (no body noise)
  const pose = (over = {}, view = null) => page.evaluate(async ([over, view]) => {
    H.live = false;
    const p = H.rig.params;
    Object.assign(p, { expr: 'neutral', prevExpr: 'neutral', exprT: 1, lids: 'open', blink: 0, gaze: [0, 0], mouth: null, prevMouth: null,
      mouthT: 1, mouthAmt: 0, roll: 0, headT: [0, 0], turn: [0, 0], breath: 0, sway: [0, 0], body: 0, smileHold: 0, pitch: 0, still: 0 }, over);
    if (view) H.rig.setView(view, true);
    H.rig.draw(0); H.rig.draw(0);
    await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
  }, [over, view]);
  const shot = (name) => page.screenshot({ path: path.join(OUT, name + '.png') });
  const map = (pts) => page.evaluate((pts) => pts.map(([x, y]) => H.rig.imageToScreen(x, y)), pts);
  const V = await page.evaluate(() => H.VIEWS);
  R.views = V;
  // views: the app's three framings (and the old face/full for comparison)
  for (const [name, v] of [['face', V.face], ['bust', V.bust], ['full', V.full], ['face_old', [640, 110, 440, 420]], ['full_old', [0, 0, 1696, 2528]]]) {
    await pose({}, v);
    await shot('view_' + name);
    R['map_' + name] = await map([[0, 0], [1664, 2496], [776, 373], [898, 360], [837, 367], [838, 60], [838, 506], [588, 330], [1072, 330]]);
  }
  // pitch: neutral at 0 and 10 deg in the head view, new centre and the old one
  const head = [668, 210, 340, 360];
  R.pitchCenter = await page.evaluate(async () => (await import('/js/rig.js')).PITCH.center.slice());
  await pose({ pitch: 0 }, head); await shot('pitch_0');
  await pose({ pitch: 10 }, head); await shot('pitch_10_new');
  await page.evaluate(async () => { (await import('/js/rig.js')).PITCH.center.splice(0, 2, 815, 300); });
  await pose({ pitch: 10 }, head); await shot('pitch_10_old');
  await page.evaluate(async (c) => { (await import('/js/rig.js')).PITCH.center.splice(0, 2, ...c); }, R.pitchCenter);
  R.map_head = await map([[776, 373], [898, 360], [837, 367], [838, 506], [838, 60]]);
  // breath: neutral and a breath 20x the normal peak (linear in the shader), bust view; markers mapped
  await pose({ breath: 0 }, V.bust); await shot('breath_0');
  await pose({ breath: 20 }, V.bust); await shot('breath_20');
  R.map_breath = await map([[845, 700], [672, 650], [1016, 650]]);
  // touch gaze: the retired snap's "eyes on the hand" from his centre; a hand at the face centre, his left hand, his right hip
  R.gaze = await page.evaluate(() => {
    const out = {};
    for (const [k, x, y] of [['centre', 835, 370], ['hisLeftHand', 1320, 1180], ['hisRightHand', 350, 1180], ['navel', 838, 985], ['hair', 838, 120]]) {
      H.body._lastSnapAt = -1e9; H.body._snap = null;
      H.body.snap({ x, y }); out[k] = H.rig.params.gaze.map(v => +v.toFixed(2));
      H.body._snap = null;
    }
    return out;
  });
  for (const [k, g] of Object.entries(R.gaze)) {
    if (k === 'centre') continue;
    await pose({ gaze: g }, V.face); await shot('gaze_' + k);
  }
  R.errors = errs;
} finally {
  await browser.close();
  srv.kill();
}
writeFileSync(path.join(OUT, 'verify.json'), JSON.stringify(R, null, 2));
console.log(JSON.stringify(R, null, 1).slice(0, 3000));
