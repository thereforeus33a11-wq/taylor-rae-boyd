// unlock_shots.mjs: his app in headless Chromium as a phone (412 x 870 CSS px, deviceScaleFactor 1, touch, a Pixel user
// agent), each piece that comes off taken off through the app's own path (T.look.state, then presence.body.dress of
// look.view()), and the frames drawn at rest and with his head turned.
//
//   node unlock_shots.mjs --app B2/app --out B2/shots
//
// Per state and pose:
//   unlock_<state>_<pose>.png        the canvas in the app view for that piece (face, bust, hand_R, hand_L, feet or full)
//   unlock_<state>_<pose>.page.png   the page as the phone shows it, the loop drawing the same pose
//   unlock_<state>_<pose>_close.png  a close frame on the piece (magnified by the rig itself)
//   unlock_<state>_<pose>_nodrop*.png feet states only: the same frames with the drop held at 0, for the diff check
// unlock_dressed_<view>_<pose>[_close_<state>].png are the dressed frames in the same views. unlock_shots.json holds the
// views, the piece boxes on the canvas, the drops and the parts drawn; unlock_check.py reads it.
//
// The server runs with scratch data (tests/e2e/lib/harness.mjs); the brain, speech and transcription are answered in
// the browser, so nothing reaches the network.
import { mkdirSync, writeFileSync, readFileSync } from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const arg = (k, d) => { const i = process.argv.indexOf('--' + k); return i > 0 ? process.argv[i + 1] : d; };
const APP = path.resolve(arg('app'));
const OUT = path.resolve(arg('out'));
mkdirSync(OUT, { recursive: true });
const RIG = JSON.parse(readFileSync(path.join(APP, 'rig/rig.json'), 'utf8'));
const L = RIG.layers, P = L.parts, IT = L.items;

const PIXEL_UA = 'Mozilla/5.0 (Linux; Android 14; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Mobile Safari/537.36';
const QUIET = '<think>fine.</think><wait>900</wait>';
const POSES = { rest: {}, turn: { roll: 0.06, headT: [4, -3], turn: [6, 2] } };

// the parts an off change takes away (its own parts, or its side's)
const partsOf = (id, side) => { const a = IT[id]; return a.sides ? (side ? a.sides[side] : Object.values(a.sides).flat()) : a.parts; };
const boxOf = (names) => {
  const b = names.filter(n => P[n] && P[n].bbox).map(n => P[n].bbox);
  return [Math.min(...b.map(x => x[0])), Math.min(...b.map(x => x[1])), Math.max(...b.map(x => x[2])), Math.max(...b.map(x => x[3]))];
};
const pad = (b, p) => [b[0] - p, b[1] - p, b[2] + p, b[3] + p];
const rect = (b) => [b[0], b[1], b[2] - b[0], b[3] - b[1]];

const hand = (s) => boxOf([`gloves_${s}`, `nails_${s}`, `skin_hands_under_${s}`, `skin_tips_${s}`]);
const feet = boxOf(['boots_R', 'boots_L']);
const VIEWS = {
  face: [618, 180, 440, 420],
  bust: [470, 30, 780, 1050],
  hand_R: rect(pad(hand('R'), 60)),
  hand_L: rect(pad(hand('L'), 60)),
  // his feet and a floor band under the soles, so the floor line shows
  feet: rect([feet[0] - 60, feet[1] - 120, feet[2] + 60, L.floor.y + 60]),
  full: [0, 0, 1664, 2496],
};

const off = (id, side = null) => [id, side];
const STATES = [
  ['helix_L', [off('p_helix_L')], 'face'],
  ['midhoop_L', [off('p_midhoop_L')], 'face'],
  ['lobe_L', [off('p_lobe_L')], 'face'],
  ['rim_R', [off('p_rim_R')], 'face'],
  ['lobe_R', [off('p_lobe_R')], 'face'],
  ['septum', [off('p_septum')], 'face'],
  ['brow', [off('p_brow')], 'face'],
  ['vamp_R', [off('p_vamp_R')], 'face'],
  ['vamp_L', [off('p_vamp_L')], 'face'],
  ['navel', [off('p_navel_skull')], 'bust'],
  ['choker', [off('choker_plain')], 'bust'],
  ['glove_R', [off('gloves_fingerless', 'R')], 'hand_R'],
  ['glove_L', [off('gloves_fingerless', 'L')], 'hand_L'],
  ['nails_R', [off('nails_black', 'R')], 'hand_R'],
  ['nails_L', [off('nails_black', 'L')], 'hand_L'],
  ['boot_R', [off('boots_combat', 'R')], 'feet'],
  ['boot_L', [off('boots_combat', 'L')], 'feet'],
  ['sock_R', [off('boots_combat', 'R'), off('socks_black', 'R')], 'feet'],
  ['sock_L', [off('boots_combat', 'L'), off('socks_black', 'L')], 'feet'],
  ['boots', [off('boots_combat', 'R'), off('boots_combat', 'L')], 'feet'],
  ['barefoot', [off('boots_combat', 'R'), off('boots_combat', 'L'), off('socks_black', 'R'), off('socks_black', 'L')], 'feet'],
];
const ALL = [...new Map(STATES.flatMap(([, c]) => c).map(c => [c.join(':'), c])).values()];
STATES.push(['all', ALL, 'full']);
// a close frame on the piece: its box with room round it, magnified by the rig (single pieces only)
const CLOSE = {};
for (const [name, ch] of STATES) {
  if (name === 'all' || name === 'boots' || name === 'barefoot') continue;
  const b = boxOf(ch.flatMap(([id, side]) => partsOf(id, side)));
  const s = Math.max(b[2] - b[0], b[3] - b[1]);
  CLOSE[name] = rect(pad(b, Math.max(24, Math.round(0.6 * s))));
}

const H = await import(pathToFileURL(path.join(APP, 'tests/e2e/lib/harness.mjs')).href);
const srv = await H.startServer('unlock_shots');
const browser = await H.launch();
const man = { app: APP, viewport: [412, 870], dpr: 1, ua: PIXEL_UA, poses: POSES, views: VIEWS, close: CLOSE, floor: L.floor, states: {}, frames: [] };
try {
  const context = await browser.newContext({ viewport: { width: 412, height: 870 }, deviceScaleFactor: 1, isMobile: true, hasTouch: true,
    userAgent: PIXEL_UA, permissions: ['microphone', 'camera'] });
  await context.addInitScript((s) => { try { localStorage.setItem('taylor.settings', JSON.stringify(s)); } catch (e) { /* fine */ } },
    { engine: 'cloud', ears: 'cloud', captions: true });
  const page = await context.newPage();
  const errors = [];
  page.on('pageerror', e => errors.push(String(e && e.message || e)));
  await context.route('**/api/chat', (route) => route.fulfill({ status: 503, contentType: 'application/json', body: '{"error":"shots"}' }));
  await context.route('**/api/speech', (route) => route.fulfill({ status: 200, contentType: 'audio/wav', body: H.wav(0.5) }));
  await context.route('**/api/transcribe', (route) => route.fulfill({ status: 200, contentType: 'application/json', body: '{"text":""}' }));
  await new H.MockBrain([], { fallback: QUIET }).attach(page);
  await page.goto(srv.url + '/');
  await page.waitForSelector('#wake', { state: 'visible', timeout: 180000 });
  await page.click('#wake');
  await page.waitForFunction(() => window.__taylor && window.__taylor.mind && !document.querySelector('#hud').hidden, null, { timeout: 300000 });
  await page.waitForFunction(() => { const r = window.__taylor.rig; return r && r.bodyTex && r.layers && r.layers.bodyOk && r._lookKey != null && !r._composing; }, null, { timeout: 300000 });
  // the body's own motion paused (no breath, blinks or drift between frames)
  await page.evaluate(() => { const T = window.__taylor; T.__upd = T.body.update; T.body.update = () => {}; });

  // his look set through the app: the state in T.look, then his body dressed in look.view(); waits for the compose
  const dress = (changes) => page.evaluate(async (changes) => {
    const T = window.__taylor, A = await import('/js/appearance.js');
    let s = A.initial();
    for (const [id, side] of changes) s = A.withChange(s, { op: 'off', id, side });
    T.look.state = s;
    const v = T.look.view();
    await T.presence.body.dress(v);
    const r = T.rig;
    for (let i = 0; i < 600 && (r._composing || r._lookKey == null); i++) await new Promise(res => setTimeout(res, 50));
    const d = A.drawState(v.state, v.art, v.hold);
    return { drop: r.dropTarget, drawDrop: d.drop, parts: d.parts, key: d.key, onYou: T.look.onYou(), dressLine: T.look.dressLine() };
  }, changes);

  // one frame: the pose set, the view set at once, the drop at its target (or held), drawn and copied out; the piece
  // boxes (body.jpg px) mapped to canvas px through the view drawn
  const frame = (pose, view, dropMode, boxes) => page.evaluate(({ pose, view, dropMode, boxes }) => {
    const T = window.__taylor, r = T.rig;
    Object.assign(r.params, { expr: 'neutral', prevExpr: 'neutral', exprT: 1, lids: 'open', blink: 0, gaze: [0, 0], mouth: null, prevMouth: null,
      mouthT: 1, mouthAmt: 0, roll: 0, headT: [0, 0], turn: [0, 0], breath: 0, sway: [0, 0], body: 0, smileHold: 0, pitch: 0, still: 0 }, pose);
    r.setView(view, true);
    r.drop = dropMode === 'hold0' ? 0 : r.dropTarget;
    const keepTarget = r.dropTarget;
    if (dropMode === 'hold0') r.dropTarget = 0;
    r.draw(0);
    const png = r.cv.toDataURL('image/png');
    const cr = r.cv.getBoundingClientRect(), sx = r.cv.width / cr.width, sy = r.cv.height / cr.height;
    const map = (b) => { const a = r.imageToScreen(b[0], b[1]), c = r.imageToScreen(b[2], b[3]); return [(a[0] - cr.left) * sx, (a[1] - cr.top) * sy, (c[0] - cr.left) * sx, (c[1] - cr.top) * sy]; };
    const out = { png, canvas: [r.cv.width, r.cv.height], drop: r.drop, viewNow: r._viewNow(), boxes: Object.fromEntries(Object.entries(boxes).map(([k, b]) => [k, map(b)])),
      scale: r.cv.width / r._viewNow()[2] };
    r.dropTarget = keepTarget;
    return out;
  }, { pose, view, dropMode, boxes });

  const save = (name, f) => { writeFileSync(path.join(OUT, name), Buffer.from(f.png.split(',')[1], 'base64')); delete f.png; return f; };
  const pageShot = async (name) => {
    await page.evaluate(() => new Promise(res => requestAnimationFrame(() => requestAnimationFrame(() => requestAnimationFrame(res)))));
    await page.screenshot({ path: path.join(OUT, name) });
  };

  // dressed: every view and every close frame, both poses
  const dressed = await dress([]);
  man.states.dressed = { changes: [], ...dressed };
  // parts with pixels only (choker_shadow is an empty part)
  const boxesFor = (ch) => { const ns = ch.flatMap(([id, side]) => partsOf(id, side)).filter(n => P[n] && P[n].bbox); return { piece: boxOf(ns), ...Object.fromEntries(ns.map(n => [n, P[n].bbox])) }; };
  for (const [pose, prm] of Object.entries(POSES)) {
    for (const [v, rc] of Object.entries(VIEWS)) {
      const f = save(`unlock_dressed_${v}_${pose}.png`, await frame(prm, rc, 'target', {}));
      man.frames.push({ state: 'dressed', pose, view: v, file: `unlock_dressed_${v}_${pose}.png`, ...f });
      await page.evaluate((rc) => window.__taylor.rig.setView(rc, true), rc);
      await pageShot(`unlock_dressed_${v}_${pose}.page.png`);
    }
    for (const [s, rc] of Object.entries(CLOSE)) {
      const ch = STATES.find(x => x[0] === s)[1];
      const f = save(`unlock_dressed_${pose}_close_${s}.png`, await frame(prm, rc, 'target', boxesFor(ch)));
      man.frames.push({ state: 'dressed', pose, view: 'close_' + s, file: `unlock_dressed_${pose}_close_${s}.png`, ...f });
    }
  }

  for (const [name, ch, v] of STATES) {
    const d = await dress(ch);
    man.states[name] = { changes: ch, view: v, ...d };
    console.log(JSON.stringify({ state: name, drop: d.drop, parts: d.parts.length }));
    const bx = boxesFor(ch);
    for (const [pose, prm] of Object.entries(POSES)) {
      const f = save(`unlock_${name}_${pose}.png`, await frame(prm, VIEWS[v], 'target', bx));
      man.frames.push({ state: name, pose, view: v, file: `unlock_${name}_${pose}.png`, ...f });
      await page.evaluate((rc) => window.__taylor.rig.setView(rc, true), VIEWS[v]);
      await pageShot(`unlock_${name}_${pose}.page.png`);
      if (d.drop) {
        const g = save(`unlock_${name}_${pose}_nodrop.png`, await frame(prm, VIEWS[v], 'hold0', bx));
        man.frames.push({ state: name, pose, view: v, nodrop: true, file: `unlock_${name}_${pose}_nodrop.png`, ...g });
      }
      if (CLOSE[name]) {
        const c = save(`unlock_${name}_${pose}_close.png`, await frame(prm, CLOSE[name], 'target', bx));
        man.frames.push({ state: name, pose, view: 'close_' + name, file: `unlock_${name}_${pose}_close.png`, ...c });
        if (d.drop) {
          const g = save(`unlock_${name}_${pose}_close_nodrop.png`, await frame(prm, CLOSE[name], 'hold0', bx));
          man.frames.push({ state: name, pose, view: 'close_' + name, nodrop: true, file: `unlock_${name}_${pose}_close_nodrop.png`, ...g });
        }
      }
    }
  }
  // back in his usual
  const back = await dress([]);
  man.back = { drop: back.drop, key: back.key, sameAsDressed: back.key === dressed.key };
  man.errors = errors;
  await context.close();
} finally {
  await browser.close();
  await srv.stop();
}
writeFileSync(path.join(OUT, 'unlock_shots.json'), JSON.stringify(man, null, 1));
console.log('wrote', path.join(OUT, 'unlock_shots.json'), 'frames', man.frames.length, 'errors', (man.errors || []).length);
