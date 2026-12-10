// measure_app.mjs: his app in headless Chromium as a phone (412 x 870 CSS px, deviceScaleFactor 1, touch, a Pixel user
// (verify copy: no server here reaches the network)
process.env.HTTPS_PROXY = process.env.https_proxy = 'http://127.0.0.1:9'; process.env.HTTP_PROXY = process.env.http_proxy = 'http://127.0.0.1:9'; process.env.NO_PROXY = process.env.no_proxy = '127.0.0.1,localhost';
// agent, CPU throttled 4x), the layered build beside the current app: load time, frames per second, GPU texture and
// buffer bytes (every WebGL texture and buffer the page allocates, counted by wrapping the WebGL calls), and the frames
// at fixed poses (the body's own motion paused, the pose set, one frame drawn and copied out).
//
//   node measure_app.mjs --new B2/app --old B2/work/live_run --out B2/shots --runs 2
//
// Each tree runs its own serve.py with scratch data (its tests/e2e/lib/harness.mjs) and a dummy venice_key.txt (written
// before the runs and removed after, only where the tree has none), the brain, speech and transcription answered in the
// browser, so nothing reaches the network.
import { mkdirSync, writeFileSync, existsSync, unlinkSync } from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const arg = (k, d) => { const i = process.argv.indexOf('--' + k); return i > 0 ? process.argv[i + 1] : d; };
const TREES = { new: path.resolve(arg('new')), old: path.resolve(arg('old')) };
const OUT = path.resolve(arg('out'));
const RUNS = Number(arg('runs', '2'));
const THROTTLE = Number(arg('throttle', '4'));
process.env.TAYLOR_LIVE2 = process.env.TAYLOR_LIVE2 || path.join(path.dirname(OUT), 'work', 'measure_live2');
mkdirSync(OUT, { recursive: true });

const PIXEL_UA = 'Mozilla/5.0 (Linux; Android 14; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Mobile Safari/537.36';
const QUIET = '<think>fine.</think><wait>900</wait>';
const POSES = [
  { name: 'rest_full', view: 'full', params: {} },
  { name: 'rest_bust', view: 'bust', params: {} },
  { name: 'breath_mid_full', view: 'full', params: { breath: 0.5 } },
  { name: 'breath_mid_bust', view: 'bust', params: { breath: 0.5 } },
  { name: 'head_turned_bust', view: 'bust', params: { roll: 0.06, headT: [4, -3], turn: [6, 2] } },
  { name: 'head_turned_face', view: 'face', params: { roll: 0.06, headT: [4, -3], turn: [6, 2] } },
  { name: 'rest_face', view: 'face', params: {} },
  { name: 'smile_face', view: 'face', params: { expr: 'smile', prevExpr: 'smile' } },
  { name: 'talk_O_face', view: 'face', params: { mouth: 'O', mouthAmt: 0.7 } },
];

// every WebGL texture and buffer the page allocates, in bytes (RGBA8 levels; mip chains from generateMipmap or
// texStorage2D), per context; a context that is lost (the rig's short-lived one that reads the weight map exactly)
// counts for nothing from then on. window.__gpuTotal() gives the bytes now: all live contexts, and the rig's own.
const GL_HOOK = () => {
  const P = window.WebGL2RenderingContext && WebGL2RenderingContext.prototype;
  if (!P) return;
  const ctxs = new Map();   // gl -> {unit, tex: {unit: texture}, buf: {target: buffer}, T: Map(texture -> {w,h,levels,storage}), B: Map(buffer -> bytes)}
  const st = window.__gpu = { peak: 0, peakMain: 0, contexts: 0, transientPeak: 0 };
  const S = (gl) => { let s = ctxs.get(gl); if (!s) { s = { unit: 0, tex: {}, buf: {}, T: new Map(), B: new Map() }; ctxs.set(gl, s); st.contexts++; } return s; };
  const bytesOf = (s) => { let t = 0, b = 0; for (const e of s.T.values()) for (const l of e.levels) t += l || 0; for (const n of s.B.values()) b += n; return { t, b }; };
  const isMain = (gl) => gl.canvas && gl.canvas.id === 'gl';
  window.__gpuTotal = () => {
    const out = { now: 0, textures: 0, buffers: 0, main: null, live: 0, lost: 0, textureList: [] };
    for (const [gl, s] of ctxs) {
      if (gl.isContextLost()) { out.lost++; continue; }
      out.live++;
      const { t, b } = bytesOf(s);
      out.textures += t; out.buffers += b; out.now += t + b;
      if (isMain(gl)) {
        out.main = { now: t + b, textures: t, buffers: b, textureCount: s.T.size, bufferCount: s.B.size };
        for (const e of s.T.values()) out.textureList.push([e.w, e.h, e.levels.reduce((x, y) => x + (y || 0), 0)]);
      }
    }
    return out;
  };
  const total = (gl) => {
    let all = 0, main = 0;
    for (const [g, s] of ctxs) {
      if (g.isContextLost()) continue;
      const { t, b } = bytesOf(s);
      all += t + b; if (isMain(g)) main += t + b;
      else if (t + b > st.transientPeak) st.transientPeak = t + b;
    }
    if (all > st.peak) st.peak = all;
    if (main > st.peakMain) st.peakMain = main;
  };
  const wrap = (name, f) => { const o = P[name]; P[name] = function (...a) { const r = o.apply(this, a); try { f.call(this, a, r); } catch (e) { /* counting only */ } return r; }; };
  const cur = (gl) => { const s = S(gl); return s.tex[s.unit]; };
  const ent = (gl, t) => { const s = S(gl); let e = s.T.get(t); if (!e) { e = { levels: [] }; s.T.set(t, e); } return e; };
  const chain = (w, h, n) => { const L = []; for (let i = 0; i < n; i++) { L.push(w * h * 4); if (w === 1 && h === 1) break; w = Math.max(1, w >> 1); h = Math.max(1, h >> 1); } return L; };
  wrap('activeTexture', function (a) { S(this).unit = a[0] - this.TEXTURE0; });
  wrap('bindTexture', function (a) { if (a[0] === this.TEXTURE_2D) S(this).tex[S(this).unit] = a[1]; });
  wrap('texImage2D', function (a) {
    if (a[0] !== this.TEXTURE_2D) return;
    const t = cur(this); if (!t) return;
    let w, h;
    if (a.length === 6) { const src = a[5]; w = src.videoWidth || src.naturalWidth || src.width; h = src.videoHeight || src.naturalHeight || src.height; } else { w = a[3]; h = a[4]; }
    const e = ent(this, t);
    if (a[1] === 0) { e.w = w; e.h = h; e.levels = [w * h * 4]; } else e.levels[a[1]] = w * h * 4;
    total(this);
  });
  wrap('texStorage2D', function (a) { const t = cur(this); if (!t) return; const e = ent(this, t); e.storage = true; e.w = a[3]; e.h = a[4]; e.levels = chain(a[3], a[4], a[1]); total(this); });
  wrap('generateMipmap', function () { const t = cur(this); const e = t && S(this).T.get(t); if (!e || e.storage || !e.w) return; e.levels = chain(e.w, e.h, 64); total(this); });
  wrap('deleteTexture', function (a) { S(this).T.delete(a[0]); total(this); });
  wrap('bindBuffer', function (a) { S(this).buf[a[0]] = a[1]; });
  wrap('bufferData', function (a) { const s = S(this), b = s.buf[a[0]]; if (!b) return; s.B.set(b, typeof a[1] === 'number' ? a[1] : (a[1] ? a[1].byteLength : 0)); total(this); });
  wrap('deleteBuffer', function (a) { S(this).B.delete(a[0]); total(this); });
};

// frames per second over 6 s of his own life, and the loop's own work per frame (the rig's draw, the body's update)
const PERF = async () => {
      const T = window.__taylor, r = T.rig, b = T.body;
      const draw = [], upd = [], iv = [];
      const od = r.draw, ou = b.update;
      r.draw = function (dt) { const t = performance.now(); const x = od.call(this, dt); draw.push(performance.now() - t); return x; };
      b.update = function (dt, o) { const t = performance.now(); const x = ou.call(this, dt, o); upd.push(performance.now() - t); return x; };
      let n = 0, last = null;
      const t0 = performance.now();
      await new Promise(res => { const f = (ts) => { n++; if (last != null) iv.push(ts - last); last = ts; if (performance.now() - t0 < 6000) requestAnimationFrame(f); else res(); }; requestAnimationFrame(f); });
      const secs = (performance.now() - t0) / 1000;
      r.draw = od; b.update = ou;
      const q = (a, p) => { const s = a.slice().sort((x, y) => x - y); return s.length ? +s[Math.min(s.length - 1, Math.floor(p * s.length))].toFixed(2) : null; };
      return { fps: +(n / secs).toFixed(1), frames: n, intervalMedianMs: q(iv, 0.5), intervalP95Ms: q(iv, 0.95),
        drawMedianMs: q(draw, 0.5), drawP95Ms: q(draw, 0.95), updateMedianMs: q(upd, 0.5), updateP95Ms: q(upd, 0.95) };
    };

async function runTree(kind, run, { shots }) {
  const tree = TREES[kind];
  const H = await import(pathToFileURL(path.join(tree, 'tests/e2e/lib/harness.mjs')).href);
  const srv = await H.startServer(`measure_${kind}_${run}`);
  const browser = await H.launch();
  const out = { kind, run, tree };
  try {
    const context = await browser.newContext({ viewport: { width: 412, height: 870 }, deviceScaleFactor: Number(arg('dpr', '1')), isMobile: true, hasTouch: true,
      userAgent: PIXEL_UA, permissions: ['microphone', 'camera'] });
    await context.addInitScript(GL_HOOK);
    await context.addInitScript((s) => { try { localStorage.setItem('taylor.settings', JSON.stringify(s)); } catch (e) { /* fine */ } },
      { engine: 'cloud', ears: 'cloud', captions: true });
    const page = await context.newPage();
    const errors = [];
    page.on('pageerror', e => errors.push(String(e && e.message || e)));
    const rigBytes = { n: 0, bytes: 0 };
    page.on('response', (r) => {
      const u = new URL(r.url());
      if (u.pathname.startsWith('/rig/')) { rigBytes.n++; rigBytes.bytes += Number(r.headers()['content-length'] || 0); }
    });
    // the three paths serve.py forwards to Venice: answered in the browser (page routes first, these behind them)
    await context.route('**/api/chat', (route) => route.fulfill({ status: 503, contentType: 'application/json', body: '{"error":"measure"}' }));
    await context.route('**/api/speech', (route) => route.fulfill({ status: 200, contentType: 'audio/wav', body: H.wav(0.5) }));
    await context.route('**/api/transcribe', (route) => route.fulfill({ status: 200, contentType: 'application/json', body: '{"text":""}' }));
    await page.route('**/api/speech', (route) => route.fulfill({ status: 200, contentType: 'audio/wav', body: H.wav(0.5) }));
    await page.route('**/api/transcribe', (route) => route.fulfill({ status: 200, contentType: 'application/json', body: '{"text":""}' }));
    await new H.MockBrain([], { fallback: QUIET }).attach(page);
    const cdp = await context.newCDPSession(page);
    await cdp.send('Emulation.setCPUThrottlingRate', { rate: THROTTLE });
    // load: the page up to the wake button, then wake to his body on the screen (the layered build: composed)
    const t0 = Date.now();
    await page.goto(srv.url + '/');
    await page.waitForSelector('#wake', { state: 'visible', timeout: 180000 });
    out.toWakeButtonMs = Date.now() - t0;
    const t1 = Date.now();
    await page.click('#wake');
    await page.waitForFunction(() => window.__taylor && window.__taylor.mind && !document.querySelector('#hud').hidden, null, { timeout: 300000 });
    out.wakeToMindMs = Date.now() - t1;
    await page.waitForFunction(() => { const r = window.__taylor.rig; return r && r.bodyTex && (!r.layers || !r.layers.bodyOk || (r._lookKey != null && !r._composing)); }, null, { timeout: 300000 });
    await page.evaluate(() => new Promise(res => requestAnimationFrame(() => requestAnimationFrame(res))));
    out.wakeToBodyMs = Date.now() - t1;
    out.wakeMetricMs = await page.evaluate(() => window.__taylor.metrics.wake.ms);
    out.rigRequests = { ...rigBytes };
    out.layers = await page.evaluate(() => { const r = window.__taylor.rig; return r.layers ? { body: r.layers.bodyOk, face: r.layers.faceOk, why: r.layers.why, composeMs: r.composeMs } : null; });
    // a few seconds of his own life (breathing, blinks, eyes), then frames per second and the loop's work per frame
    await page.waitForTimeout(3000);
    out.perf = await page.evaluate(PERF);
    out.gpu = await page.evaluate(() => {
      const g = window.__gpu, n = window.__gpuTotal(), r = window.__taylor.rig, cv = r.cv;
      return { counted: { now: n.now, peak: g.peak, main: n.main, mainPeak: g.peakMain, textureList: n.textureList,
        contexts: { made: g.contexts, live: n.live, lost: n.lost }, transientPeak: g.transientPeak },
        rig: typeof r.gpuBytes === 'function' ? { now: r.gpuBytes(), peak: r.gpuPeak } : null,
        canvas: [cv.width, cv.height], backbufferColorBytes: cv.width * cv.height * 4,
        antialias: !!(r.gl.getContextAttributes() || {}).antialias };
    });
    out.errors = errors;
    if (shots) {
      // the body's own motion paused; each pose set, one frame drawn and copied out in the same task
      await page.evaluate(() => { const T = window.__taylor; T.__upd = T.body.update; T.body.update = () => {}; });
      out.poses = [];
      for (const p of POSES) {
        const png = await page.evaluate((p) => {
          const T = window.__taylor, r = T.rig;
          const VIEWS = { face: [618, 180, 440, 420], bust: [470, 30, 780, 1050], full: [0, 0, 1664, 2496] };
          Object.assign(r.params, { expr: 'neutral', prevExpr: 'neutral', exprT: 1, lids: 'open', blink: 0, gaze: [0, 0], mouth: null, prevMouth: null,
            mouthT: 1, mouthAmt: 0, roll: 0, headT: [0, 0], turn: [0, 0], breath: 0, sway: [0, 0], body: 0, smileHold: 0, pitch: 0, still: 0 }, p.params);
          r.setView(VIEWS[p.view], true);
          r.draw(0);
          return r.cv.toDataURL('image/png');
        }, p);
        writeFileSync(path.join(OUT, `${kind}_${p.name}.frame.png`), Buffer.from(png.split(',')[1], 'base64'));
        // the page as the phone shows it (his frame under the app's own overlays), the loop drawing the same pose
        await page.evaluate(() => new Promise(res => requestAnimationFrame(() => requestAnimationFrame(() => requestAnimationFrame(res)))));
        await page.screenshot({ path: path.join(OUT, `${kind}_${p.name}.page.png`) });
        out.poses.push(p.name);
      }
      await page.evaluate(() => { const T = window.__taylor; T.body.update = T.__upd; });
    }
    // the same, unthrottled
    await cdp.send('Emulation.setCPUThrottlingRate', { rate: 1 });
    await page.waitForTimeout(1000);
    out.perf1x = await page.evaluate(PERF);
    await context.close();
  } finally {
    await browser.close();
    await srv.stop();
  }
  return out;
}

const keys = [];
for (const t of Object.values(TREES)) { const k = path.join(t, 'venice_key.txt'); if (!existsSync(k)) { writeFileSync(k, 'dummy-measure-key\n'); keys.push(k); console.log('dummy key', k); } }
const res = [];
try {
for (let run = 0; run < RUNS; run++) {
  for (const kind of ['old', 'new']) {
    const r = await runTree(kind, run, { shots: run === 0 });
    console.log(JSON.stringify({ kind, run, load: [r.toWakeButtonMs, r.wakeToMindMs, r.wakeToBodyMs, r.wakeMetricMs], fps: r.perf.fps, draw: r.perf.drawMedianMs, gpuMain: r.gpu.counted.main && r.gpu.counted.main.now, mainPeak: r.gpu.counted.mainPeak, rig: r.gpu.rig, errors: r.errors.length }));
    res.push(r);
  }
}
} finally { for (const k of keys) { unlinkSync(k); console.log('removed', k); } }
writeFileSync(path.join(OUT, 'measure.json'), JSON.stringify({ throttle: THROTTLE, viewport: [412, 870], dpr: Number(arg('dpr', '1')), ua: PIXEL_UA, poses: POSES, runs: res }, null, 1));
console.log('wrote', path.join(OUT, 'measure.json'));
