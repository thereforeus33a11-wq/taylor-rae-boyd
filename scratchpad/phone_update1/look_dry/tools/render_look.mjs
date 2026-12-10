// render_look.mjs - load a look rig in an APP COPY (tests/unit/body/look.html, the real js/rig.js + js/body.js) in
// headless Chromium at phone size and save frames: rest, blink, mouths, gaze, lids, every face, framings, head moves.
//   node render_look.mjs /abs/live_copy /abs/out_frames_dir
// Static files only (python3 -m http.server on 127.0.0.1), no app server, no key, no network.
import { createRequire } from 'node:module';
import { spawn } from 'node:child_process';
import { mkdirSync, writeFileSync } from 'node:fs';
import net from 'node:net';
import path from 'node:path';

const require = createRequire(import.meta.url);
let chromium;
try { ({ chromium } = require('playwright')); } catch (e) { ({ chromium } = require('/opt/node-tools/node_modules/playwright')); }
const APP = path.resolve(process.argv[2]);
const OUT = path.resolve(process.argv[3]);
if (!APP.endsWith('/live_copy')) { console.error('refusing: not a live_copy'); process.exit(2); }
mkdirSync(OUT, { recursive: true });
const W = 412, H = 915;

const port = await new Promise((res) => { const s = net.createServer(); s.listen(0, '127.0.0.1', () => { const p = s.address().port; s.close(() => res(p)); }); });
const srv = spawn('python3', ['-m', 'http.server', String(port), '--bind', '127.0.0.1'], { cwd: APP, stdio: 'ignore', env: { ...process.env, PYTHONDONTWRITEBYTECODE: '1' } });
const base = `http://127.0.0.1:${port}`;
for (let i = 0; i < 200; i++) { try { const r = await fetch(`${base}/tests/unit/body/look.html`); if (r.ok) break; } catch (e) { /* not up */ } await new Promise(r => setTimeout(r, 100)); }

const report = { size: [W, H], dpr: 1, errors: [], frames: [] };
const browser = await chromium.launch({ args: ['--enable-unsafe-swiftshader', '--use-angle=swiftshader', '--autoplay-policy=no-user-gesture-required'] });
try {
  const ctx = await browser.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
  const page = await ctx.newPage();
  page.on('pageerror', e => report.errors.push('pageerror: ' + e.message));
  page.on('console', m => { if (m.type() === 'error' || m.type() === 'warning') report.errors.push(m.type() + ': ' + m.text()); });
  const t0 = Date.now();
  await page.goto(`${base}/tests/unit/body/look.html?view=face`);
  await page.waitForFunction(() => window.H && (window.H.ready || window.H.error), null, { timeout: 240000 });
  report.loadMs = Date.now() - t0;
  const err = await page.evaluate(() => window.H.error);
  if (err) { report.errors.push('harness: ' + err); throw new Error(err); }
  report.rig = await page.evaluate(() => ({ size: H.rig.M.size, plate: H.rig.M.plate_box, views: H.rig.M.views, gpuMB: +(H.rig.gpuBytes() / 1048576).toFixed(2),
    maxTex: H.rig.gl.getParameter(H.rig.gl.MAX_TEXTURE_SIZE), features: H.body.features().map(f => f.id), drawn: H.body.drawn }));
  // settle the body a little (live idle), then pause the loop; every shot sets the rig's params directly
  await page.evaluate(() => { H.live = false; H.face = { present: true, x: 0, y: 0 }; H.step(1.5); });
  const set = (st) => page.evaluate((st) => {
    const p = H.rig.params;
    Object.assign(p, { expr: 'neutral', prevExpr: 'neutral', exprT: 1, lids: 'open', blink: 0, gaze: [0, 0], mouth: null, prevMouth: null,
      mouthT: 1, mouthAmt: 0, roll: 0, headT: [0, 0], turn: [0, 0], breath: 0, sway: [0, 0], body: 0, smileHold: 0, pitch: 0 });
    Object.assign(p, st.p || {});
    if (st.view) H.view(st.view);
    H.rig.draw(1 / 60);
    return { expr: p.expr, blink: p.blink, gaze: p.gaze, mouth: p.mouth };
  }, st);
  const shot = async (name, st) => {
    const info = await set(st);
    await page.screenshot({ path: path.join(OUT, name + '.png') });
    report.frames.push({ name, ...st, info });
  };
  const F = 'face';
  await shot('01_rest_face', { view: F });
  await shot('02_blink_mid', { view: F, p: { blink: 0.5 } });
  await shot('03_blink_closed', { view: F, p: { blink: 1 } });
  for (const [i, v] of ['talk', 'A', 'E', 'O', 'U', 'F'].entries()) await shot(`1${i}_mouth_${v}`, { view: F, p: { mouth: v, mouthAmt: 1 } });
  await shot('20_gaze_left', { view: F, p: { gaze: [-5.5, 0.3] } });     // body.js 'right' = his right = screen left
  await shot('21_gaze_right', { view: F, p: { gaze: [5.5, 0.3] } });
  await shot('22_gaze_up', { view: F, p: { gaze: [0, -2.8] } });
  await shot('23_gaze_down', { view: F, p: { gaze: [0, 3.8] } });
  await shot('24_lids_half', { view: F, p: { lids: 'half' } });
  await shot('25_lids_wide', { view: F, p: { lids: 'wide' } });
  const faces = ['smile', 'smug', 'annoyed', 'pout', 'sad', 'worried', 'think', 'angry', 'shy', 'grin', 'laugh', 'surprised'];
  for (const [i, e] of faces.entries()) await shot(`3${String(i).padStart(2, '0')}_face_${e}`, { view: F, p: { expr: e, prevExpr: e } });
  await shot('50_smile_blink', { view: F, p: { expr: 'smile', prevExpr: 'smile', blink: 1 } });
  await shot('51_smile_talkA', { view: F, p: { expr: 'smile', prevExpr: 'smile', mouth: 'A', mouthAmt: 1, smileHold: 1 } });
  await shot('52_xfade_neutral_angry', { view: F, p: { expr: 'angry', prevExpr: 'neutral', exprT: 0.5 } });
  await shot('60_bust_rest', { view: 'bust' });
  await shot('61_full_rest', { view: 'full' });
  await shot('62_bust_head_tilt_turn', { view: 'bust', p: { roll: 0.08, turn: [10, 2], headT: [0, -3] } });
  await shot('63_bust_head_tilt_other', { view: 'bust', p: { roll: -0.08, turn: [-10, 0], pitch: 10 } });
  await shot('64_bust_breath_sway', { view: 'bust', p: { breath: 1, sway: [8, 3] } });
  await shot('65_face_head_tilt', { view: F, p: { roll: 0.08, turn: [8, 2] } });
  // live: the real body driving him for a few seconds (blinks, saccades, mouth from a fake voice)
  await page.evaluate(() => { H.view('bust'); H.mouthOn = true; H.step(2.2); });
  await page.screenshot({ path: path.join(OUT, '70_live_bust_talking.png') });
  await page.evaluate(() => { H.view('face'); H.mouthOn = false; H.step(3.0); });
  await page.screenshot({ path: path.join(OUT, '71_live_face_idle.png') });
  report.gpuMBafter = await page.evaluate(() => +(H.rig.gpuBytes() / 1048576).toFixed(2));
} catch (e) {
  report.errors.push('run: ' + String(e && e.stack || e));
} finally {
  await browser.close();
  srv.kill();
  writeFileSync(path.join(OUT, 'report.json'), JSON.stringify(report, null, 1));
  console.log(JSON.stringify({ frames: report.frames.length, errors: report.errors, loadMs: report.loadMs, rig: report.rig }, null, 1));
}
