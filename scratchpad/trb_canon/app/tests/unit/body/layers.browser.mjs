// His layered body in real Chromium (tests/unit/body/rig.html?manifest=...): the compose pass against the reference
// composites, motion against the one-picture rig, the face pieces on their anchors, context loss, GPU bytes, timings.
//   node --test tests/unit/body/layers.browser.mjs
// Uses the test-only stand-in layers (tests/unit/body/testonly_layers.py), built into LIVE2/layers_testonly when that
// folder is missing or was built from another rig.json/body.jpg. Serves a temp folder holding two links (live -> this
// tree, fx -> the stand-in set) with `python3 -m http.server` on 127.0.0.1. Numbers go to LIVE2/body_shots/layers.json.
import test from 'node:test';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { spawn, spawnSync } from 'node:child_process';
import { mkdirSync, mkdtempSync, readFileSync, rmdirSync, symlinkSync, unlinkSync, writeFileSync } from 'node:fs';
import net from 'node:net';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { initial, drawState, withChange, changeable, removable, offFeatures } from '../../../js/appearance.js';
import { LIVE2, FX, md5f, fixture } from './testonly_fixture.mjs';

const require = createRequire(import.meta.url);
let chromium = null;
try { ({ chromium } = require('playwright')); } catch (e) { try { ({ chromium } = require('/opt/node-tools/node_modules/playwright')); } catch (e2) { chromium = null; } }
const HERE = path.dirname(fileURLToPath(import.meta.url));
const LIVE = path.resolve(HERE, '../../..');
const SHOTS = process.env.BODY_SHOTS || path.join(LIVE2, 'body_shots');
const skip = chromium ? false : 'playwright not installed';

const report = {};
let srv, browser, root, base;
// his own rig.json, when it has layers (the real set): tested below beside the stand-in set
const HIS = (() => { const m = JSON.parse(readFileSync(path.join(LIVE, 'rig/rig.json'), 'utf8')); return m.layers ? m : null; })();
const hisSkip = skip || (HIS ? false : 'rig/rig.json has no layers');
const HISREF = path.join(LIVE2, 'his_refs');

// two broken copies of the stand-in manifest: a base picture that is not body.jpg, an atlas that is not what it says;
// the one-picture rig (rig/rig.json without "layers"); his own rig.json with one stud-free plate that fails its md5
// (served from <root>/his, next to a link to rig/layers)
function variants() {
  const one = JSON.parse(readFileSync(path.join(LIVE, 'rig/rig.json'), 'utf8'));
  delete one.layers;
  writeFileSync(path.join(FX, 'rig_one.json'), JSON.stringify(one));
  const face = JSON.parse(readFileSync(path.join(FX, 'rig_face.json'), 'utf8'));
  const badBase = structuredClone(face); badBase.layers.base.md5 = '0'.repeat(32); delete badBase.layers.face;
  badBase.layers.items = Object.fromEntries(Object.entries(badBase.layers.items).filter(([, a]) => !a.face));
  writeFileSync(path.join(FX, 'rig_bad_base.json'), JSON.stringify(badBase));
  const badAtlas = structuredClone(face); badAtlas.layers.atlases[0].md5 = 'f'.repeat(32);
  writeFileSync(path.join(FX, 'rig_bad_atlas.json'), JSON.stringify(badAtlas));
}

test.before(async () => {
  if (skip) return;
  mkdirSync(SHOTS, { recursive: true });
  fixture(); variants();
  root = mkdtempSync(path.join(LIVE2, 'layers_root_'));
  symlinkSync(LIVE, path.join(root, 'live'));
  symlinkSync(FX, path.join(root, 'fx'));
  if (HIS) {
    // reference pictures of his pieces-off states (tests/unit/body/his_refs.py) go to LIVE2/his_refs, served at /hisref
    mkdirSync(HISREF, { recursive: true });
    symlinkSync(HISREF, path.join(root, 'hisref'));
    mkdirSync(path.join(root, 'his'));
    symlinkSync(path.join(LIVE, 'rig/layers'), path.join(root, 'his/layers'));
    const bad = structuredClone(HIS);
    const k = Object.keys(bad.layers.faceBase || {})[0];
    if (k) bad.layers.faceBase[k].md5 = '0'.repeat(32);
    writeFileSync(path.join(root, 'his/rig_bad_face.json'), JSON.stringify(bad));
  }
  const port = await new Promise((res) => { const s = net.createServer(); s.listen(0, '127.0.0.1', () => { const p = s.address().port; s.close(() => res(p)); }); });
  srv = spawn('python3', ['-m', 'http.server', String(port), '--bind', '127.0.0.1'], { cwd: root, stdio: 'ignore', env: { ...process.env, PYTHONDONTWRITEBYTECODE: '1' } });
  base = `http://127.0.0.1:${port}`;
  for (let i = 0; i < 100; i++) {
    try { const r = await fetch(`${base}/live/tests/unit/body/rig.html`); if (r.ok) break; } catch (e) { /* not up yet */ }
    await new Promise(r => setTimeout(r, 100));
  }
  browser = await chromium.launch({ args: ['--enable-unsafe-swiftshader', '--use-angle=swiftshader'] });
});

test.after(async () => {
  if (browser) await browser.close();
  if (srv) srv.kill();
  if (root) {
    for (const n of ['live', 'fx', 'hisref', 'his/layers', 'his/rig_bad_face.json']) { try { unlinkSync(path.join(root, n)); } catch (e) { /* gone */ } }
    for (const d of ['his', '']) { try { rmdirSync(path.join(root, d)); } catch (e) { /* kept */ } }
  }
  if (!skip) writeFileSync(path.join(SHOTS, 'layers.json'), JSON.stringify(report, null, 2));
});

async function open(manifest, { dpr = 1, view = 'full', init = null, initArg } = {}) {
  const ctx = await browser.newContext({ viewport: { width: 412, height: 870 }, deviceScaleFactor: dpr });
  if (init) await ctx.addInitScript(init, initArg);
  const pg = await ctx.newPage();
  pg.on('pageerror', e => console.log('[pageerror]', e.message));
  pg.on('console', m => { if (m.type() === 'error') console.log('[console.error]', m.text()); });
  const q = manifest ? `&manifest=${encodeURIComponent(manifest)}` : '';
  await pg.goto(`${base}/live/tests/unit/body/rig.html?view=${view}${q}`);
  await pg.waitForFunction(() => window.H && (window.H.ready || window.H.error), null, { timeout: 120000 });
  assert.equal(await pg.evaluate(() => H.error), null);
  await pg.evaluate(() => { H.live = false; });
  return pg;
}

// wait until the layered body has its first picture (or there is no layered body)
const composed = (pg) => pg.waitForFunction(() => !H.rig.layers.bodyOk || (H.rig._lookKey != null && !H.rig._composing), null, { timeout: 120000 });

// in-page helpers: diff of the composed picture against a reference PNG; the canvas as drawn for a pose
const PAGE_LIB = () => {
  window.L = {
    async refDiff(url) {
      const blob = await (await fetch(url)).blob();
      const bm = await createImageBitmap(blob, { premultiplyAlpha: 'none', colorSpaceConversion: 'none' });
      const c = new OffscreenCanvas(bm.width, bm.height), x = c.getContext('2d', { willReadFrequently: true });
      x.drawImage(bm, 0, 0);
      const ref = x.getImageData(0, 0, bm.width, bm.height).data, got = H.rig.readComposite();
      let max = 0, off2 = 0, off1 = 0;
      for (let i = 0; i < ref.length; i += 4) {
        const d = Math.max(Math.abs(ref[i] - got[i]), Math.abs(ref[i + 1] - got[i + 1]), Math.abs(ref[i + 2] - got[i + 2]));
        if (d > max) max = d;
        if (d >= 2) off2++; else if (d === 1) off1++;
      }
      return { max, off1, off2, n: ref.length / 4 };
    },
    pose(p) {
      const P = H.rig.params;
      Object.assign(P, { expr: 'neutral', prevExpr: 'neutral', exprT: 1, lids: 'open', blink: 0, gaze: [0, 0], mouth: null, prevMouth: null,
        mouthT: 1, mouthAmt: 0, roll: 0, headT: [0, 0], turn: [0, 0], breath: 0, sway: [0, 0], body: 0, smileHold: 0, pitch: 0 }, p.params);
      H.rig.setView(H.VIEWS[p.view] || p.view, true);
      H.rig.draw(0);
      const gl = H.rig.gl, w = gl.drawingBufferWidth, h = gl.drawingBufferHeight, px = new Uint8Array(w * h * 4);
      gl.readPixels(0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, px);
      let s = '';
      for (let i = 0; i < px.length; i += 0x8000) s += String.fromCharCode.apply(null, px.subarray(i, i + 0x8000));
      return { w, h, b64: btoa(s) };
    },
    // the face canvas: every green test-dot pixel (green above red and blue), its blobs and weighted centroid
    dot() {
      const r = H.rig, [px0, py0] = r.M.plate_box, d = r.fctx.getImageData(0, 0, r.pw, r.ph).data, W = r.pw;
      let sw = 0, sx = 0, sy = 0;
      const on = new Uint8Array(r.pw * r.ph);
      for (let y = 0; y < r.ph; y++) for (let x = 0; x < W; x++) {
        const i = (y * W + x) * 4, g = d[i + 1] - Math.max(d[i], d[i + 2]);
        if (g > 24) { on[y * W + x] = 1; sw += g; sx += g * (x + 0.5); sy += g * (y + 0.5); }
      }
      let blobs = 0;
      const seen = new Uint8Array(on.length);
      for (let k = 0; k < on.length; k++) {
        if (!on[k] || seen[k]) continue;
        blobs++;
        const st = [k]; seen[k] = 1;
        while (st.length) {
          const j = st.pop(), x = j % W, y = (j / W) | 0;
          for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [-1, -1], [1, -1], [-1, 1]]) {
            const nx = x + dx, ny = y + dy, n = ny * W + nx;
            if (nx >= 0 && ny >= 0 && nx < W && ny < r.ph && on[n] && !seen[n]) { seen[n] = 1; st.push(n); }
          }
        }
      }
      return { blobs, at: sw ? [sx / sw + px0, sy / sw + py0] : null };
    },
  };
};

const diffB64 = (a, b) => {
  const A = Buffer.from(a.b64, 'base64'), B = Buffer.from(b.b64, 'base64');
  let max = 0, off2 = 0;
  for (let i = 0; i < A.length; i++) { if ((i & 3) === 3) continue; const d = Math.abs(A[i] - B[i]); if (d > max) max = d; if (d > 2) off2++; }
  return { max, over2: off2, same: A.equals(B) };
};

const POSES = [
  { view: 'full', params: {} },
  { view: 'full', params: { breath: 1, sway: [3, -1], body: 0.6 } },
  { view: 'bust', params: {} },
  { view: 'bust', params: { roll: 0.06, headT: [4, -3], turn: [6, 2] } },
  { view: 'bust', params: { pitch: 10, breath: 0.5 } },
  { view: 'bust', params: { roll: -0.08, turn: [-7, -2], sway: [-4, 2], body: -0.5 } },
  { view: 'face', params: { expr: 'smile' } },
  { view: 'face', params: { expr: 'grin', prevExpr: 'sad', exprT: 0.4, gaze: [2, -1] } },
  { view: 'face', params: { mouth: 'O', mouthAmt: 0.7, headT: [-3, 2] } },
  { view: 'face', params: { expr: 'smile', smileHold: 1, mouth: 'A', prevMouth: 'E', mouthT: 0.5, mouthAmt: 0.6, pitch: 10 } },
  { view: 'head', params: { blink: 1, roll: 0.04 } },
  { view: [300, 1400, 1100, 1096], params: { breath: 0.8, sway: [2, 1], body: 1 } },
];

let fxPage = null, oldPage = null;

test('the stand-in set: atlases phone-sized, the dressed composite equal to body.jpg', { skip }, () => {
  const M = JSON.parse(readFileSync(path.join(FX, 'rig.json'), 'utf8')).layers;
  assert.equal(M.base.md5, md5f(path.join(LIVE, 'rig/body.jpg')));
  for (const a of M.atlases) { assert.ok(a.size[0] <= 2048 && a.size[1] <= 2048, JSON.stringify(a)); assert.equal(md5f(path.join(FX, a.file)), a.md5); }
  report.atlases = M.atlases.map(a => ({ file: a.file, size: a.size, kb: Math.round(readFileSync(path.join(FX, a.file)).length / 1024) }));
});

test('compose pass: the dressed look reads back as the reference (<=1 level, no pixel off by 2+), then choker off', { skip }, async () => {
  fxPage = await open('/fx/rig.json');
  await fxPage.evaluate(PAGE_LIB);
  await composed(fxPage);
  const st = await fxPage.evaluate(() => ({ L: H.rig.layers.bodyOk, why: H.rig.layers.why, key: H.rig._lookKey, ms: H.rig.composeMs, bands: H.rig.bands }));
  assert.equal(st.L, true, st.why);
  const d = await fxPage.evaluate(() => L.refDiff('/fx/ref_dressed.png'));
  report.dressed = { ...d, composeMs: st.ms, bands: st.bands };
  assert.ok(d.max <= 1 && d.off2 === 0, JSON.stringify(d));
  // the choker comes off: what appearance.js says to draw, composed
  const art = await fxPage.evaluate(() => H.rig.art());
  const draw = drawState(withChange(initial(), { op: 'off', id: 'choker_plain' }), art, false);
  assert.ok(!draw.parts.includes('choker') && draw.parts.includes('skin_neck_under'), JSON.stringify(draw.parts));
  const changed = await fxPage.evaluate(async (dr) => H.rig.setLook(dr), draw);
  assert.equal(changed, true);
  const d2 = await fxPage.evaluate(() => L.refDiff('/fx/ref_choker_off.png'));
  report.chokerOff = { ...d2, composeMs: await fxPage.evaluate(() => H.rig.composeMs) };
  assert.ok(d2.max <= 1 && d2.off2 === 0, JSON.stringify(d2));
  // the same look again composes nothing; back on gives the dressed picture again
  assert.equal(await fxPage.evaluate(async (dr) => H.rig.setLook(dr), draw), false);
  assert.equal(await fxPage.evaluate(async (dr) => H.rig.setLook(dr), drawState(initial(), art, false)), true);
  const d3 = await fxPage.evaluate(() => L.refDiff('/fx/ref_dressed.png'));
  assert.ok(d3.max <= 1 && d3.off2 === 0, JSON.stringify(d3));
});

test('motion: the layered body moves as the one picture did (same mesh, same weights), 12 poses', { skip }, async () => {
  oldPage = await open('/fx/rig_one.json');
  await oldPage.evaluate(PAGE_LIB);
  assert.equal(await oldPage.evaluate(() => H.rig.layers.has), false);
  assert.equal(await oldPage.evaluate(() => H.rig.art()), null);
  const out = [];
  for (const p of POSES) {
    const a = await oldPage.evaluate((p) => L.pose(p), p), b = await fxPage.evaluate((p) => L.pose(p), p);
    assert.equal(a.w, b.w); assert.equal(a.h, b.h);
    const d = diffB64(a, b);
    out.push({ view: p.view, ...d });
    assert.ok(d.max <= 2, `pose ${JSON.stringify(p)}: ${JSON.stringify(d)}`);
  }
  report.motion = out;
});

test('fallback: a base picture that is not body.jpg -> no layers drawn, the one picture exactly as before', { skip }, async () => {
  const pg = await open('/fx/rig_bad_base.json');
  await pg.evaluate(PAGE_LIB);
  const st = await pg.evaluate(() => ({ has: H.rig.layers.has, body: H.rig.layers.bodyOk, face: H.rig.layers.faceOk, why: H.rig.layers.why, art: H.rig.art() }));
  assert.equal(st.has, true); assert.equal(st.body, false); assert.equal(st.face, false); assert.equal(st.art, null);
  assert.match(st.why, /not the picture/);
  for (const p of [POSES[1], POSES[3], POSES[9]]) {
    const a = await oldPage.evaluate((p) => L.pose(p), p), b = await pg.evaluate((p) => L.pose(p), p);
    assert.equal(diffB64(a, b).same, true, JSON.stringify(p));
  }
  await pg.context().close();
});

test('an atlas that fails its md5: body from body.jpg, the face pieces still drawn', { skip }, async () => {
  const pg = await open('/fx/rig_bad_atlas.json', { view: 'face' });
  await pg.evaluate(PAGE_LIB);
  const st = await pg.evaluate(() => { const a = H.rig.art(); return { body: H.rig.layers.bodyOk, face: H.rig.layers.faceOk, parts: a && a.parts, items: a && Object.keys(a.items) }; });
  assert.equal(st.body, false); assert.equal(st.face, true); assert.equal(st.parts, null);
  assert.deepEqual(st.items, ['p_vamp_R']);
  const dot = await pg.evaluate(() => { H.rig.composeFace(true); return L.dot(); });
  assert.equal(dot.blobs, 1);
  // what he wears decides: the stud out, no dot
  await pg.evaluate(async () => { await H.rig.setLook({ parts: null, face: [], key: 'x' }); H.rig.composeFace(true); });
  assert.equal((await pg.evaluate(() => L.dot())).blobs, 0);
  await pg.context().close();
});

test('face piece: one dot, on its anchor, through every plate, mouth, crossfade and the held smile', { skip }, async () => {
  const pg = await open('/fx/rig_face.json', { view: 'face' });
  await pg.evaluate(PAGE_LIB);
  const r = await pg.evaluate(() => {
    const R = H.rig, P = R.params, plates = Object.keys(R.M.plates), mouths = [null, ...Object.keys(R.M.mouths)];
    const res = { n: 0, worst: 0, bad: [] };
    const check = (label) => {
      R.composeFace(true);
      const d = L.dot(), want = R.studAt('p_vamp_R');
      res.n++;
      const e = d.at ? Math.hypot(d.at[0] - want[0], d.at[1] - want[1]) : 99;
      if (e > res.worst) res.worst = e;
      if (d.blobs !== 1 || e > 1.5) res.bad.push({ label, blobs: d.blobs, at: d.at, want, e });
    };
    const reset = () => Object.assign(P, { prevExpr: 'neutral', exprT: 1, mouth: null, prevMouth: null, mouthT: 1, mouthAmt: 0, smileHold: 0, blink: 0, gaze: [0, 0] });
    for (const e of plates) for (const m of mouths) for (const amt of [0.3, 0.8]) for (const hold of [0, 1]) {
      reset(); Object.assign(P, { expr: e, mouth: m, mouthAmt: m ? amt : 0, smileHold: hold });
      check(`${e}/${m}/${amt}/${hold}`);
    }
    // crossfades: expression and mouth both mid-way
    for (let i = 0; i < plates.length; i++) for (const t of [0.25, 0.5, 0.75]) {
      reset(); Object.assign(P, { prevExpr: plates[i], expr: plates[(i + 5) % plates.length], exprT: t, prevMouth: 'A', mouth: mouths[1 + (i % 6)], mouthT: t, mouthAmt: 0.6, smileHold: i % 2 });
      check(`x${i}/${t}`);
    }
    // the body driving the face for a while (its own dice), checked every frame
    reset(); H.mouthOn = true;
    for (let f = 0; f < 240; f++) { H.step(1 / 30, 30); if (f % 2 === 0) check('live' + f); }
    H.mouthOn = false;
    return res;
  });
  report.faceDot = { checked: r.n, worstPx: +r.worst.toFixed(3), bad: r.bad.length };
  assert.equal(r.bad.length, 0, JSON.stringify(r.bad.slice(0, 5)));
  assert.ok(r.n >= 13 * 7 * 2 * 2);
  await pg.context().close();
});

test('context lost and restored: the same frame after the body composes again', { skip }, async () => {
  const before = await fxPage.evaluate((p) => L.pose(p), POSES[3]);
  const ev = await fxPage.evaluate(async () => {
    const seen = [];
    H.rig.on('lost', () => seen.push('lost')); H.rig.on('ready', () => seen.push('ready')); H.rig.on('dressed', () => seen.push('dressed'));
    const ext = H.rig.gl.getExtension('WEBGL_lose_context');
    ext.loseContext();
    await new Promise(r => setTimeout(r, 200));
    H.rig.draw(0);                                                 // drawing while lost does nothing
    const gpuLost = H.rig.gpuBytes();
    ext.restoreContext();
    for (let i = 0; i < 300 && !(H.rig._lookKey != null && !H.rig._composing && seen.includes('ready')); i++) { H.rig.draw(0); await new Promise(r => setTimeout(r, 50)); }
    return { seen, gpuLost, lost: H.rig.lost };
  });
  assert.deepEqual(ev.seen.slice(0, 3), ['lost', 'ready', 'dressed'], JSON.stringify(ev));
  assert.equal(ev.gpuLost, 0); assert.equal(ev.lost, false);
  const after = await fxPage.evaluate((p) => L.pose(p), POSES[3]);
  const d = diffB64(before, after);
  report.contextRestore = d;
  assert.equal(d.max, 0, JSON.stringify(d));
});

test('GPU bytes and frame times (CPU throttled 4x): the layered body holds what the one picture held', { skip }, async () => {
  const g = async (pg) => pg.evaluate(() => ({ now: H.rig.gpuBytes(), peak: H.rig.gpuPeak }));
  const gOld = await g(oldPage), gNew = await g(fxPage);
  report.gpu = { onePicture: gOld, layered: gNew, mb: { onePicture: +(gOld.now / 1048576).toFixed(1), layeredNow: +(gNew.now / 1048576).toFixed(1), layeredPeak: +(gNew.peak / 1048576).toFixed(1) } };
  assert.equal(gNew.now, gOld.now, 'at rest the composed picture takes the place of body.jpg');
  assert.ok(gNew.peak - gNew.now <= 2048 * 2048 * 4 * JSON.parse(readFileSync(path.join(FX, 'rig.json'), 'utf8')).layers.atlases.length + 4e6, JSON.stringify(report.gpu));
  const times = async (pg) => {
    const cdp = await pg.context().newCDPSession(pg);
    await cdp.send('Emulation.setCPUThrottlingRate', { rate: 4 });
    const t = await pg.evaluate(async () => {
      // one frame: the body's update and the draw, then a one-pixel read so the GPU work is done when the clock stops
      H.view('bust'); const out = [], px = new Uint8Array(4), gl = H.rig.gl;
      for (let i = 0; i < 40; i++) { const t0 = performance.now(); H.step(1 / 60); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); out.push(performance.now() - t0); }
      out.sort((a, b) => a - b);
      // and the page's own loop for 3 s: frames shown
      let n = 0; const t1 = performance.now();
      H.live = true;
      await new Promise(res => { const f = () => { n++; if (performance.now() - t1 < 3000) requestAnimationFrame(f); else res(); }; requestAnimationFrame(f); });
      H.live = false;
      return { median: +out[20].toFixed(2), p90: +out[36].toFixed(2), fps: +(n / ((performance.now() - t1) / 1000)).toFixed(1) };
    });
    let compose = null;
    if (await pg.evaluate(() => H.rig.layers.bodyOk)) {
      compose = await pg.evaluate(async () => {
        const A = H.rig.art(), now = H.rig._look || H.rig._defaultLook();
        const without = now.parts.filter(n => n !== 'choker').concat(['skin_neck_under']);
        const order = A.order, ps = order.filter(n => without.includes(n));
        const t0 = performance.now(); await H.rig.setLook({ parts: ps, face: null, key: 'throttled' }); const ms = performance.now() - t0;
        return { totalMs: +ms.toFixed(1), ...H.rig.composeMs };
      });
    }
    await cdp.send('Emulation.setCPUThrottlingRate', { rate: 1 });
    return { frame: t, compose };
  };
  report.throttled4x = { onePicture: await times(oldPage), layered: await times(fxPage) };
  const a = report.throttled4x.onePicture.frame.median, b = report.throttled4x.layered.frame.median;
  assert.ok(b <= a * 1.5 + 2, JSON.stringify(report.throttled4x));
  assert.ok(report.throttled4x.layered.compose.totalMs < 5000, JSON.stringify(report.throttled4x));
});

// --- his own layers (rig/rig.json "layers": the real set) -------------------------------------------------------------
let hisPage = null;
const pngSize = (f) => { const b = readFileSync(f); return [b.readUInt32BE(16), b.readUInt32BE(20)]; };
// the face canvas for one still state (expression, viseme, strength), as RGBA bytes
const faceAt = (pg, s) => pg.evaluate((s) => {
  const R = H.rig;
  Object.assign(R.params, { expr: s.e, prevExpr: s.e, exprT: 1, lids: 'open', blink: 0, gaze: [0, 0], mouth: s.m, prevMouth: null,
    mouthT: 1, mouthAmt: s.m ? s.amt : 0, smileHold: 0 });
  R.composeFace(true);
  const d = R.fctx.getImageData(0, 0, R.pw, R.ph).data;
  let str = '';
  for (let i = 0; i < d.length; i += 0x8000) str += String.fromCharCode.apply(null, d.subarray(i, i + 0x8000));
  return { w: R.pw, h: R.ph, b64: btoa(str) };
}, s);

test('his layers: every file loads; dressed, the composed picture reads back as body.jpg (<=1 level, none off by 2+)', { skip: hisSkip }, async () => {
  hisPage = await open(null);
  await hisPage.evaluate(PAGE_LIB);
  await composed(hisPage);
  const st = await hisPage.evaluate(() => ({ body: H.rig.layers.bodyOk, face: H.rig.layers.faceOk, why: H.rig.layers.why, ms: H.rig.composeMs }));
  assert.equal(st.body, true, st.why);
  assert.equal(st.face, true, st.why);
  const d0 = await hisPage.evaluate(() => L.refDiff('/live/rig/body.jpg'));
  // what appearance.js draws for his usual outfit: the same picture, and the four face pieces on the face canvas
  const art = await hisPage.evaluate(() => H.rig.art());
  const draw = drawState(initial(), art, false);
  await hisPage.evaluate(async (dr) => H.rig.setLook(dr), draw);
  const d1 = await hisPage.evaluate(() => L.refDiff('/live/rig/body.jpg'));
  const removableNow = Object.keys(art.items).filter(id => removable(id, art));
  report.his = { atlases: HIS.layers.atlases, parts: draw.parts.length, face: draw.face, defaultLook: d0, usual: d1, composeMs: st.ms,
    removable: removableNow, under: Object.fromEntries(Object.entries(art.under).map(([k, u]) => [k, u.status])) };
  assert.ok(d0.max <= 1 && d0.off2 === 0, JSON.stringify(d0));
  assert.ok(d1.max <= 1 && d1.off2 === 0, JSON.stringify(d1));
  assert.deepEqual(draw.face.slice().sort(), ['p_brow', 'p_septum', 'p_vamp_L', 'p_vamp_R']);
  // an item comes off only when every underlayer it reveals passed (status "passed" and its parts there)
  const passed = new Set(Object.entries(art.under).filter(([, u]) => u.status === 'passed').map(([k]) => k));
  for (const id of removableNow) {
    const rv = Array.isArray(art.items[id].reveals) ? art.items[id].reveals : Object.values(art.items[id].reveals || {}).flat();
    assert.ok(rv.every(k => passed.has(k)), id);
  }
  assert.equal(changeable(art), removableNow.length > 0);
  assert.equal(offFeatures(art).length > 0, removableNow.length > 0);
});

test('his face: at rest the face canvas is the one-picture face; through every plate and viseme it differs only at the four face pieces', { skip: hisSkip }, async () => {
  const F = HIS.layers.face, pb = HIS.plate_box;
  const size = Object.fromEntries(Object.entries(F).map(([id, f]) => [id, pngSize(path.join(LIVE, 'rig', f.sprite))]));
  const states = [{ e: 'neutral', m: null }];
  for (const e of Object.keys(HIS.plates)) states.push({ e, m: null });
  for (const m of Object.keys(HIS.mouths)) for (const amt of [0.4, 1]) states.push({ e: 'neutral', m, amt }, { e: 'grin', m, amt });
  const out = [];
  for (const s of states) {
    const a = await faceAt(oldPage, s), b = await faceAt(hisPage, s);
    const A = Buffer.from(a.b64, 'base64'), B = Buffer.from(b.b64, 'base64');
    // the boxes: each piece's sprite at this plate's spot, at this viseme's spot and at rest, grown 6 px
    const boxes = [];
    for (const [id, f] of Object.entries(F)) {
      const spots = [f.plates[s.e], f.plates.neutral, s.m && f.mouths && f.mouths[s.m]].filter(Boolean);
      for (const [x, y] of spots) {
        const x0 = Math.round(x - f.pivot[0]) - pb[0], y0 = Math.round(y - f.pivot[1]) - pb[1];
        boxes.push([x0 - 6, y0 - 6, x0 + size[id][0] + 6, y0 + size[id][1] + 6]);
      }
    }
    let max = 0, outside = 0, inside = 0;
    for (let i = 0; i < A.length; i += 4) {
      const d = Math.max(Math.abs(A[i] - B[i]), Math.abs(A[i + 1] - B[i + 1]), Math.abs(A[i + 2] - B[i + 2]), Math.abs(A[i + 3] - B[i + 3]));
      if (!d) continue;
      if (d > max) max = d;
      const x = (i / 4) % a.w, y = Math.floor(i / 4 / a.w);
      if (boxes.some(([x0, y0, x1, y1]) => x >= x0 && y >= y0 && x < x1 && y < y1)) inside++; else outside++;
    }
    out.push({ ...s, max, inside, outside });
  }
  report.hisFace = out;
  assert.ok(out[0].max <= 1, 'at rest: ' + JSON.stringify(out[0]));
  const bad = out.filter(r => r.outside > 0);
  assert.deepEqual(bad, [], JSON.stringify(bad.slice(0, 4)));
});

test('his layers: dressed he moves as the one picture did (12 poses; the faces at rest exactly, the rest outside the face pieces)', { skip: hisSkip }, async () => {
  const out = [];
  for (const p of POSES) {
    const a = await oldPage.evaluate((p) => L.pose(p), p), b = await hisPage.evaluate((p) => L.pose(p), p);
    const d = diffB64(a, b);
    const rest = !p.params.expr && !p.params.mouth;
    out.push({ view: p.view, rest, ...d });
    if (rest) assert.ok(d.max <= 2, `pose ${JSON.stringify(p)}: ${JSON.stringify(d)}`);
  }
  report.hisMotion = out;
});

test('his face: a stud-free plate that fails its md5 -> the plates with the pieces drawn in, no sprites, no face piece comes off', { skip: hisSkip }, async () => {
  const pg = await open('/his/rig_bad_face.json', { view: 'face' });
  await pg.evaluate(PAGE_LIB);
  await composed(pg);
  const st = await pg.evaluate(() => { const a = H.rig.art(); return { body: H.rig.layers.bodyOk, face: H.rig.layers.faceOk, why: H.rig.layers.why, faceItems: a && Object.keys(a.items).filter(k => a.items[k].face) }; });
  assert.equal(st.body, true, st.why);
  assert.equal(st.face, false);
  assert.deepEqual(st.faceItems, []);
  for (const s of [{ e: 'neutral', m: null }, { e: 'laugh', m: null }, { e: 'grin', m: 'O', amt: 0.8 }]) {
    const a = await faceAt(oldPage, s), b = await faceAt(pg, s);
    assert.ok(Buffer.from(a.b64, 'base64').equals(Buffer.from(b.b64, 'base64')), JSON.stringify(s));
  }
  await pg.context().close();
});

// the pieces that show no more of him, taken off as he would (js/appearance.js), and all of them together
const OFF_STATES = [
  ['choker', [['choker_plain', null]]],
  ['gloves', [['gloves_fingerless', 'R'], ['gloves_fingerless', 'L']]],
  ['nails', [['nails_black', 'R'], ['nails_black', 'L']]],
  ['boots', [['boots_combat', 'R'], ['boots_combat', 'L']]],
  ['boot_sock_R', [['boots_combat', 'R'], ['socks_black', 'R']]],
  ['face_ears_navel', [['p_septum', null], ['p_brow', null], ['p_vamp_R', null], ['p_vamp_L', null], ['p_helix_L', null],
    ['p_midhoop_L', null], ['p_lobe_L', null], ['p_rim_R', null], ['p_lobe_R', null], ['p_navel_skull', null]]],
];
OFF_STATES.push(['all', OFF_STATES.flatMap(([, c]) => c).concat([['socks_black', 'L']])]);
const offState = (changes) => changes.reduce((s, [id, side]) => withChange(s, { op: 'off', id, side }), initial());

test('his layers, pieces off: each off state composes on the GPU as its reference (<=1 level, none off by 2+); the tee and jeans stay', { skip: hisSkip }, async () => {
  const art = await hisPage.evaluate(() => H.rig.art());
  const draws = OFF_STATES.map(([name, ch]) => ({ name, draw: drawState(offState(ch), art, false) }));
  const statesF = path.join(HISREF, 'states.json');
  writeFileSync(statesF, JSON.stringify(draws.map(d => ({ name: d.name, parts: d.draw.parts }))));
  const r = spawnSync('python3', [path.join(LIVE, 'tests/unit/body/his_refs.py'), '--rig', path.join(LIVE, 'rig/rig.json'), '--states', statesF,
    '--out', HISREF], { encoding: 'utf8', env: { ...process.env, PYTHONDONTWRITEBYTECODE: '1' } });
  assert.equal(r.status, 0, r.stderr);
  const out = {};
  for (const { name, draw } of draws) {
    assert.ok(draw.parts.includes('tee') && draw.parts.includes('jeans'), name);
    const changed = await hisPage.evaluate(async (dr) => H.rig.setLook(dr), draw);
    assert.equal(changed, true, name);
    out[name] = await hisPage.evaluate((n) => L.refDiff(`/hisref/ref_${n}.png`), name);
    out[name].drop = draw.drop;
    assert.ok(out[name].max <= 1 && out[name].off2 === 0, `${name}: ${JSON.stringify(out[name])}`);
  }
  report.hisOff = out;
  await hisPage.evaluate(async (dr) => H.rig.setLook(dr), drawState(initial(), art, false));
});

test('his feet on the floor: boots off, he is drawn lower by the platform; a full view keeps the floor line, a close one follows him', { skip: hisSkip }, async () => {
  const art = await hisPage.evaluate(() => H.rig.art());
  const F = art.floor;
  assert.ok(F && F.y > 2000, JSON.stringify(F));
  const bare = drawState(offState(OFF_STATES.find(s => s[0] === 'all')[1]), art, false);
  assert.equal(bare.drop, F.y - Math.max(F.parts.skin_feet_R, F.parts.skin_feet_L));
  await hisPage.evaluate(async (dr) => H.rig.setLook(dr), bare);
  const r = await hisPage.evaluate(({ F }) => {
    const R = H.rig, at = (v, x, y, drop) => { R.setView(H.VIEWS[v], true); R.drop = drop; return R.imageToScreen(x, y); };
    const target = R.dropTarget;
    const out = {
      target,
      // the bare right foot's lowest row with the drop lands where the boot's sole was without it
      footFull: at('full', 560, F.parts.skin_feet_R, target), soleFull: at('full', 560, F.y, 0),
      // between his eyes, in the bust view and the face view: the camera follows him
      eyeBust: at('bust', 837, 367, target), eyeBust0: at('bust', 837, 367, 0),
      eyeFace: at('face', 837, 367, target), eyeFace0: at('face', 837, 367, 0),
    };
    // a pointer on his navel maps back to his navel with the drop on (touch regions stay on him)
    R.setView(H.VIEWS.full, true); R.drop = target;
    const s = R.imageToScreen(838, 985);
    out.back = R.screenToImage(s[0], s[1]);
    R.draw(0);
    return out;
  }, { F });
  report.hisFloor = r;
  assert.equal(r.target, bare.drop);
  const dy = (a, b) => Math.abs(a[1] - b[1]);
  assert.ok(dy(r.footFull, r.soleFull) < 0.75, JSON.stringify(r));
  assert.ok(dy(r.eyeBust, r.eyeBust0) < 0.5 && dy(r.eyeFace, r.eyeFace0) < 0.5, JSON.stringify(r));
  assert.ok(Math.abs(r.back[0] - 838) < 1e-6 && Math.abs(r.back[1] - 985) < 1e-6, JSON.stringify(r.back));
  // back in his usual: on the boots, no drop
  await hisPage.evaluate(async (dr) => H.rig.setLook(dr), drawState(initial(), art, false));
  assert.equal(await hisPage.evaluate(() => H.rig.dropTarget), 0);
  await hisPage.evaluate(() => { H.rig.drop = 0; });
});

// --- a look taken back before it composes; a compose that fails on the phone; only the boxes that change -----------

test('his layers: a change taken straight back before it composes leaves what was asked last on screen (the drop too)', { skip: hisSkip }, async () => {
  const art = await hisPage.evaluate(() => H.rig.art());
  const dressed = drawState(initial(), art, false);
  await hisPage.evaluate(async (d) => H.rig.setLook(d), dressed);
  const glove = drawState(withChange(initial(), { op: 'off', id: 'gloves_fingerless', side: 'R' }), art, false);
  const boots = drawState(withChange(withChange(initial(), { op: 'off', id: 'boots_combat', side: 'R' }), { op: 'off', id: 'boots_combat', side: 'L' }), art, false);
  const out = {};
  for (const [name, a] of [['glove', glove], ['boots', boots]]) {
    out[name] = await hisPage.evaluate(async ([a, b]) => {
      const p1 = H.rig.setLook(a), p2 = H.rig.setLook(b);
      const res = await Promise.all([p1, p2]);
      await new Promise(r => setTimeout(r, 300));
      return { res, key: H.rig._lookKey, want: b.key, composing: H.rig._composing, drop: H.rig.dropTarget };
    }, [a, dressed]);
    assert.equal(out[name].key, out[name].want, `${name}: ${JSON.stringify(out[name])}`);
    assert.equal(out[name].composing, false);
    assert.equal(out[name].drop, 0);
  }
  const d = await hisPage.evaluate(() => L.refDiff('/live/rig/body.jpg'));
  assert.ok(d.max <= 1 && d.off2 === 0, JSON.stringify(d));
  report.hisRace = { ...out, dressed: d };
});

test('his layers: after the first compose only the boxes where a piece came or went are drawn again; the picture is the full compose\'s', { skip: hisSkip }, async () => {
  const art = await hisPage.evaluate(() => H.rig.art());
  const dressed = drawState(initial(), art, false);
  const all = drawState(offState(OFF_STATES.find(s => s[0] === 'all')[1]), art, false);
  await hisPage.evaluate(async (d) => H.rig.setLook(d), dressed);
  const part = await hisPage.evaluate(async (d) => { await H.rig.setLook(d); return { region: H.rig.composeMs.region, ms: H.rig.composeMs }; }, all);
  const full = H_IW_IH(HIS);
  assert.ok(part.region > 0 && part.region < full / 2, JSON.stringify(part));
  // the same look composed whole (as at wake) reads back the same, byte for byte
  const same = await hisPage.evaluate(async (d) => {
    const a = H.rig.readComposite();
    H.rig._drawnParts = null; H.rig._lookKey = null;
    await H.rig.setLook(d);
    const b = H.rig.readComposite();
    let n = 0;
    for (let i = 0; i < a.length; i++) if (a[i] !== b[i]) n++;
    return { n, region: H.rig.composeMs.region };
  }, all);
  assert.deepEqual([same.n, same.region], [0, full]);
  await hisPage.evaluate(async (d) => H.rig.setLook(d), dressed);
  report.hisPartial = { region: part.region, of: full };
});
function H_IW_IH(M) { return M.size[0] * M.size[1]; }

// createImageBitmap of an atlas (premultiplyAlpha 'none') rejects, as it can on a phone short of memory (from the start,
// or once window.__failDecode is set)
const DECODE_FAILS = (fromStart) => {
  const o = window.createImageBitmap;
  window.__decodeFails = 0;
  window.__failDecode = fromStart !== false;
  window.createImageBitmap = function (src, opts, ...rest) {
    if (window.__failDecode && opts && opts.premultiplyAlpha === 'none' && src instanceof Blob) { window.__decodeFails++; return Promise.reject(new Error('test: decode failed')); }
    return o.call(this, src, opts, ...rest);
  };
};
// figure pixels below the face (not the clear colour) in the full view, drawn now
const FIGURE = () => {
  const R = H.rig;
  R.setView(H.VIEWS.full, true); R.draw(0);
  const gl = R.gl, w = gl.drawingBufferWidth, h = gl.drawingBufferHeight, px = new Uint8Array(w * h * 4);
  gl.readPixels(0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, px);
  let n = 0;
  for (let y = 0; y < Math.floor(h * 0.45); y++) for (let x = 0; x < w; x++) {     // GL rows from the bottom: his lower half
    const i = (y * w + x) * 4;
    if (Math.abs(px[i] - 201) > 6 || Math.abs(px[i + 1] - 201) > 6 || Math.abs(px[i + 2] - 204) > 6) n++;
  }
  return n;
};

test('his layers: the atlas won\'t decode at wake -> he is drawn from body.jpg, nothing of his body comes off, no retrying', { skip: hisSkip }, async () => {
  const refPg = hisPage || await open(null);
  await composed(refPg);
  const ref = await refPg.evaluate(FIGURE);
  if (!hisPage) await refPg.context().close();
  const pg = await open(null, { init: DECODE_FAILS, initArg: true });
  await pg.evaluate(() => { window.__art = []; H.rig.on('art', (e) => window.__art.push(e)); H.rig.draw(0); });
  await pg.waitForFunction(() => !H.rig.layers.bodyOk, null, { timeout: 60000 });
  await pg.evaluate(async () => { for (let i = 0; i < 30; i++) { H.rig.draw(1 / 60); await new Promise(r => setTimeout(r, 50)); } });
  const r = await pg.evaluate(() => {
    const a = H.rig.art();
    return { bodyOk: H.rig.layers.bodyOk, faceOk: H.rig.layers.faceOk, why: H.rig.layers.why, fails: window.__decodeFails, events: window.__art.length,
      parts: a && a.parts, items: a && Object.keys(a.items) };
  });
  r.figure = await pg.evaluate(FIGURE);
  report.hisDecodeFail = { ...r, ref };
  assert.equal(r.bodyOk, false);
  assert.equal(r.faceOk, true, r.why);
  assert.equal(r.parts, null);
  assert.ok(r.items.every(id => art0(id)), JSON.stringify(r.items));
  assert.ok(r.fails >= 1 && r.fails <= 2, `decode tried ${r.fails} times`);
  assert.match(r.why, /^compose: /);
  assert.ok(r.figure > ref * 0.9, `figure px ${r.figure} vs ${ref}`);
  // the body.jpg picture through the mesh is the one-picture rig's
  await pg.context().close();
});
const art0 = (id) => ['p_septum', 'p_brow', 'p_vamp_R', 'p_vamp_L'].includes(id);

test('his layers: a compose that fails after a change -> body.jpg is drawn, his look is told the body art changed', { skip: hisSkip }, async () => {
  const pg = await open(null, { init: DECODE_FAILS, initArg: false });
  await pg.evaluate(PAGE_LIB);
  await composed(pg);
  const art = await pg.evaluate(() => H.rig.art());
  const choker = drawState(withChange(initial(), { op: 'off', id: 'choker_plain' }), art, false);
  const r = await pg.evaluate(async (d) => {
    window.__art = []; H.rig.on('art', (e) => window.__art.push(e));
    H.rig._dropAtlasBitmaps();
    window.__failDecode = true;
    const res = await H.rig.setLook(d);
    for (let i = 0; i < 20; i++) { H.rig.draw(1 / 60); await new Promise(r => setTimeout(r, 50)); }
    return { res, bodyOk: H.rig.layers.bodyOk, key: H.rig._lookKey, events: window.__art.length, fails: window.__decodeFails,
      artParts: H.rig.art() && H.rig.art().parts };
  }, choker);
  assert.deepEqual([r.res, r.bodyOk, r.key, r.events, r.artParts], [false, false, null, 1, null], JSON.stringify(r));
  assert.equal(r.fails, 1);
  await pg.evaluate(() => { window.__failDecode = false; });
  const d = await pg.evaluate(() => L.refDiff('/live/rig/body.jpg'));
  report.hisLaterFail = { ...r, bodyTexVsBodyJpg: d };
  await pg.context().close();
});
