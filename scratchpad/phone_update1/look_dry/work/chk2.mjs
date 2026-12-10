// Loads the real rig from ../../../rig/ and the real body. Driven by tests/unit/body/rig.browser.mjs.
//   ?view=face|bust|full|head   framing (same rects as the app, plus a tight head crop)
//   ?manifest=URL               rig.json from another place (tests/unit/body/layers.browser.mjs: the test-only layers)
//   window.H                    controls: manual stepping, a fake mouth signal, a fake face, frame log
import { Rig } from '../../../js/rig.js';
import { Body } from '../../../js/body.js';

const VIEWS = { face: [618, 180, 440, 420], bust: [470, 30, 780, 1050], full: [0, 0, 1664, 2496], head: [668, 210, 340, 360] };
const q = new URLSearchParams(location.search);
const events = [];
const bus = { emit(ev) { const e = { ts: Date.now(), ...ev }; events.push(e); return e; } };
// ?manifest=URL loads rig.json from there (a test layer set); the plates and the rest still come from rig/
const rig = new Rig(document.getElementById('gl'), '../../../rig/', q.get('manifest') ? { manifest: q.get('manifest') } : {});
if (q.get('rawweights') === '0') rig.useRawWeights = false;   // the old 2D-canvas weight read, for comparison
const H = window.H = { ready: false, error: null, events, frames: [], live: true, mouthOn: false, face: null, tag: '' };
try {
  await rig.load();
  if (rig.M.views) { Object.assign(VIEWS, rig.M.views); VIEWS.head = rig.M.views.face; }   /* look2 */
  if (rig.M.bg) document.documentElement.style.setProperty('--bg', `rgb(${rig.M.bg.join(',')})`);
  rig.setView(VIEWS[q.get('view') || 'bust'], true);
  const body = new Body(rig, { bus });
  body.bindTouch(rig.cv);
  const VIS = ['A', 'E', 'O', 'talk', 'U', 'F', 'A', 'talk'];
  let mt = 0;
  const mouth = (dt) => {
    if (!H.mouthOn) return null;
    mt += dt;
    const amt = 0.35 + 0.3 * Math.abs(Math.sin(mt * 7.3)) + 0.15 * Math.sin(mt * 2.1);
    return { amt, vis: VIS[Math.floor(mt / 0.11) % VIS.length], level: amt };
  };
  // every draw is logged (the loop's, and the one the body makes inside a pointer event for the reflex)
  const draw0 = rig.draw.bind(rig);
  rig.draw = (dt) => {
    draw0(dt);
    const p = rig.params;
    H.frames.push({ t: performance.now(), expr: p.expr, exprT: p.exprT, pitch: p.pitch });
    if (H.frames.length > 600) H.frames.splice(0, 300);
  };
  const frame = (dt) => {
    body.update(dt, { mouth: mouth(dt), face: H.face });
    rig.draw(dt);
    document.getElementById('tag').textContent = H.tag;
  };
  Object.assign(H, {
    rig, body, VIEWS,
    // advance the body by `secs` of simulated time in fixed steps (screenshots); the rAF loop is paused meanwhile
    step(secs, fps = 60) { const n = Math.max(1, Math.round(secs * fps)); for (let i = 0; i < n; i++) frame(1 / fps); },
    view(name) { rig.setView(VIEWS[name] || name, true); },
    imageToScreen: (x, y) => rig.imageToScreen(x, y),
    screenToImage: (x, y) => rig.screenToImage(x, y),
  });
  let last = performance.now();
  const loop = (now) => {
    const dt = Math.max(0.001, (now - last) / 1000); last = now;
    if (H.live) frame(dt);
    requestAnimationFrame(loop);
  };
  requestAnimationFrame(loop);
  H.ready = true;
} catch (e) {
  H.error = String(e && e.stack || e);
  console.error(e);
}
