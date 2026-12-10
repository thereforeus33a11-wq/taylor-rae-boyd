// His pages in real Chromium (H8): space/space.js as the page host inside a sandboxed frame.
//   node --test tests/unit/hands/space.browser.mjs
// A parent page with COOP and COEP hosts <iframe sandbox="allow-scripts" src="/space/...">, hands it a MessageChannel
// port with `init`, and talks to it the way js/screen.js will: state, look, act, stop. The plans come from the real
// motor (hands/motor.py, seeded). The pages are served by a small server here under serve.py's own SPACE_CSP (read
// from serve.py: sandbox allow-scripts, connect-src 'none', Trusted Types); the last case runs the load checks against
// serve.py itself, with its real headers. Fixture pages live in tests/unit/hands/fixtures/space and are served as /space/_t/.
// No network, no key, no spend.
import test from 'node:test';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { spawn, execFileSync } from 'node:child_process';
import { readFileSync, existsSync, statSync, mkdirSync, readdirSync } from 'node:fs';
import http from 'node:http';
import net from 'node:net';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const require = createRequire(import.meta.url);
let chromium;
try { ({ chromium } = require('playwright')); } catch (e) { try { ({ chromium } = require('/opt/node-tools/node_modules/playwright')); } catch (e2) { chromium = null; } }

const HERE = path.dirname(fileURLToPath(import.meta.url));
const APP = path.resolve(HERE, '../../..');
const FIX = path.join(HERE, 'fixtures', 'space');
const LIVE2 = process.env.TAYLOR_LIVE2 || '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/hands_build/live2';

// his pages' policy exactly as serve.py sends it (SPACE_CSP there, a run of Python string literals)
function serveCsp() {
  const src = readFileSync(path.join(APP, 'serve.py'), 'utf8');
  const m = /^SPACE_CSP = \(([\s\S]*?)\)\s*$/m.exec(src);
  if (!m) throw new Error('serve.py has no SPACE_CSP');
  return Array.from(m[1].matchAll(/"([^"]*)"/g), (x) => x[1]).join('');
}
const SPACE_CSP = serveCsp();
const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css', '.svg': 'image/svg+xml',
  '.json': 'application/json', '.woff2': 'font/woff2', '.woff': 'font/woff', '.ttf': 'font/ttf' };

const HOST_HTML = `<!doctype html><html><head><meta charset="utf-8"><style>body{margin:0}iframe{width:412px;height:915px;border:0;display:block}</style></head>
<body><script>
window.got = [];
window.openFrame = (src) => new Promise((res) => {
  const f = document.createElement('iframe');
  f.setAttribute('sandbox', 'allow-scripts');
  f.src = src;
  f.onload = () => {
    const ch = new MessageChannel();
    window.port = ch.port1;
    window.got = [];
    ch.port1.onmessage = (e) => { window.got.push(Object.assign({ at: performance.now() }, e.data)); };
    f.contentWindow.postMessage({ type: 'init' }, '*', [ch.port2]);
    window.frameEl = f;
    res();
  };
  document.body.replaceChildren(f);
});
window.openHeld = (src) => new Promise((res) => {
  const f = document.createElement('iframe');
  f.setAttribute('sandbox', 'allow-scripts');
  f.src = src;
  f.onload = () => { window.frameEl = f; window.got = []; res(); };
  document.body.replaceChildren(f);
});
window.sendInit = () => {
  const ch = new MessageChannel();
  window.port = ch.port1;
  window.got = [];
  ch.port1.onmessage = (e) => { window.got.push(Object.assign({ at: performance.now() }, e.data)); };
  window.frameEl.contentWindow.postMessage({ type: 'init' }, '*', [ch.port2]);
};
window.ask = (msg, type, timeout) => new Promise((res, rej) => {
  const n = window.got.length;
  window.sentAt = performance.now();
  window.port.postMessage(msg);
  const t0 = Date.now();
  const iv = setInterval(() => {
    const m = window.got.slice(n).find((x) => x.type === type);
    if (m) { clearInterval(iv); res(m); } else if (Date.now() - t0 > (timeout || 10000)) { clearInterval(iv); rej(new Error('no ' + type)); }
  }, 5);
});
</script></body></html>`;

let apiHits = 0;
function staticServer() {
  return new Promise((resolve) => {
    const srv = http.createServer((req, res) => {
      const u = new URL(req.url, 'http://x');
      const p = decodeURIComponent(u.pathname);
      const common = { 'Cross-Origin-Opener-Policy': 'same-origin', 'Cross-Origin-Embedder-Policy': 'require-corp', 'Cache-Control': 'no-store' };
      if (p.startsWith('/api')) { apiHits += 1; res.writeHead(404, common); res.end('{}'); return; }
      if (p === '/host.html') { res.writeHead(200, { ...common, 'Content-Type': TYPES['.html'] }); res.end(HOST_HTML); return; }
      let file = null;
      if (p.startsWith('/space/_t/')) file = path.join(FIX, p.slice('/space/_t/'.length));
      else if (p.startsWith('/space/') || p.startsWith('/vendor/fonts/')) file = path.join(APP, p);
      if (!file || file.includes('..') || !existsSync(file) || !statSync(file).isFile()) { res.writeHead(404, common); res.end('not here'); return; }
      // the headers serve.py's path_headers gives these paths: SPACE_CSP on his pages, and on everything under /space/
      // and /vendor/fonts/ (CROSS_READ) CORP cross-origin plus ACAO *, since the opaque-origin frame fetches its fonts
      // in CORS mode
      const headers = { ...common, 'Content-Type': TYPES[path.extname(file)] || 'application/octet-stream',
        'Cross-Origin-Resource-Policy': 'cross-origin', 'Access-Control-Allow-Origin': '*' };
      if (p.startsWith('/space/') && p.endsWith('.html')) headers['Content-Security-Policy'] = SPACE_CSP;
      res.writeHead(200, headers);
      res.end(readFileSync(file));
    });
    srv.listen(0, '127.0.0.1', () => resolve(srv));
  });
}

// the motor, seeded: python3 hands/motor.py functions with random.Random(seed)
function motor(fn, args, seed) {
  const code = 'import json,random,sys\nsys.path.insert(0, sys.argv[1])\nfrom hands import motor\n' +
    'a = json.loads(sys.argv[2])\nrng = random.Random(int(sys.argv[3]))\n' +
    'fn = getattr(motor, a["fn"])\nprint(json.dumps(fn(*a["args"], rng=rng)))\n';
  const out = execFileSync('python3', ['-B', '-c', code, APP, JSON.stringify({ fn, args }), String(seed || 1)], { encoding: 'utf8' });
  return JSON.parse(out);
}

const box = (t) => ({ x: t.x, y: t.y, w: t.w, h: t.h, id: t.id });

let browser, page, srv, base;
test.before(async () => {
  if (!chromium) return;
  mkdirSync(LIVE2, { recursive: true });
  srv = await staticServer();
  base = `http://127.0.0.1:${srv.address().port}`;
  browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 412, height: 915 } });
  page = await ctx.newPage();
  await page.goto(base + '/host.html');
});
test.after(async () => { if (browser) await browser.close(); if (srv) srv.close(); });

const skip = () => !chromium;
const open = async (src) => { await page.evaluate((s) => window.openFrame(s), src); };
const lookAt = async (mode) => page.evaluate((m) => window.ask({ type: 'look', mode: m }, 'look'), mode || 'read');
const act = async (plan, step) => page.evaluate(([p, s]) => window.ask({ type: 'act', plan: p, step: s }, 'result', 30000), [plan, step || 1]);
const send = async (msg) => page.evaluate((m) => window.port.postMessage(m), msg);
const got = async () => page.evaluate(() => window.got);
const frame = () => page.frames().find((f) => f.url().includes('/space/'));
const words = (lk) => lk.words.map((w) => w.t);
const touch = (lk, id) => lk.touchables.find((t) => t.id === id);
const ALL_ON = { switches: { hands: 'on', screen: 'on', style: 'on', addons: 'on' }, phoneAllowed: { wallpaper: true } };

test('his start page loads under the CSP: script, styles and SVG art, no errors, nothing reaches /api', { skip: skip() }, async () => {
  await open('/space/start.html');
  await send({ type: 'state', state: ALL_ON });
  const lk = await lookAt('glance');
  for (const w of ['Closet', 'Workshop', 'Phone', 'History']) assert.ok(words(lk).includes(w), w);
  const f = frame();
  const seen = await f.evaluate(() => ({
    space: typeof window.Space,
    bg: getComputedStyle(document.body).backgroundColor,
    art: Array.from(document.images).map((i) => i.complete && i.naturalWidth > 0),
    origin: String(window.origin),
  }));
  assert.equal(seen.space, 'object');
  assert.equal(seen.bg, 'rgb(23, 23, 26)');
  assert.deepEqual(seen.art, [true, true, true, true]);
  assert.equal(seen.origin, 'null');
  assert.deepEqual((await got()).filter((m) => m.type === 'error'), []);
  assert.equal(lk.furniture.page, 'start');
  assert.equal(lk.furniture.title, 'Start');
  assert.equal(apiHits, 0);
});

// his fonts: H6's space/fonts.css holds one @font-face "his-<id>" per font in space/fonts.json, from /vendor/fonts/;
// the case runs on any tree that has both files and at least one of the fonts.
const PHONE_STACK = 'system-ui, -apple-system, "Segoe UI", Roboto, sans-serif';
function hisFonts() {
  const dir = path.join(APP, 'vendor', 'fonts'), css = path.join(APP, 'space', 'fonts.css'), json = path.join(APP, 'space', 'fonts.json');
  if (!existsSync(dir) || !existsSync(css) || !existsSync(json)) return [];
  const list = JSON.parse(readFileSync(json, 'utf8')).fonts || [];
  return list.filter((f) => f && typeof f.id === 'string' && f.file && existsSync(path.join(dir, f.file)));
}
const HIS_FONTS = hisFonts();

test('his fonts load under the CSP: a his-<id> face through space/fonts.css, from vendor/fonts', { skip: skip() || !HIS_FONTS.length }, async () => {
  const pick = HIS_FONTS.find((x) => x.id === 'lora') || HIS_FONTS[0];
  const other = HIS_FONTS.find((x) => x !== pick);
  const fam = 'his-' + pick.id;
  const fb = ['serif', 'monospace', 'cursive'].includes(pick.fallback) ? pick.fallback : 'sans-serif';
  const stack = `"${fam}", ${fb}`;   // what js/style.js tokens() gives
  await open('/space/start.html');
  const f = frame();
  // start.html links fonts.css before space.css once H6's request is applied at the merge; until then the case links it
  // the same way
  const linked = await f.evaluate(() => new Promise((res, rej) => {
    const links = Array.from(document.querySelectorAll('link[rel="stylesheet"]'));
    const i = links.findIndex((l) => /(^|\/)fonts\.css$/.test(l.getAttribute('href') || ''));
    if (i >= 0) { res(i < links.findIndex((l) => /(^|\/)space\.css$/.test(l.getAttribute('href') || '')) ? 'page' : 'after'); return; }
    const l = document.createElement('link');
    l.rel = 'stylesheet';
    l.href = '/space/fonts.css';
    l.onload = () => res('test');
    l.onerror = () => rej(new Error('fonts.css did not load'));
    document.head.insertBefore(l, links[0] || null);
  }));
  assert.notEqual(linked, 'after', 'fonts.css comes before space.css');
  await send({ type: 'state', state: { ...ALL_ON, style: { fonts: { card: stack, caption: PHONE_STACK } } } });
  await lookAt('glance');   // the port is in order: the state is set by now
  const seen = await f.evaluate(async ([fam, otherFam]) => {
    const st = (n) => (Array.from(document.fonts).find((x) => x.family.replace(/"/g, '') === n) || {}).status || 'none';
    const t0 = Date.now();
    while (st(fam) !== 'loaded' && st(fam) !== 'error' && Date.now() - t0 < 8000) await new Promise((r) => setTimeout(r, 25));
    const root = getComputedStyle(document.documentElement);
    return {
      card: root.getPropertyValue('--his-font-card').trim(),
      caption: root.getPropertyValue('--his-font-caption').trim(),
      body: getComputedStyle(document.body).fontFamily,
      his: st(fam),
      check: document.fonts.check(`16px "${fam}"`),
      other: otherFam ? st(otherFam) : 'unloaded',
    };
  }, [fam, other ? 'his-' + other.id : null]);
  assert.equal(seen.card, stack);
  assert.equal(seen.caption, PHONE_STACK);
  assert.equal(seen.body.replace(/"/g, ''), stack.replace(/"/g, ''));   // Chrome drops the quotes a plain name doesn't need
  assert.equal(seen.his, 'loaded', `${fam} from /vendor/fonts/${pick.file}`);
  assert.equal(seen.check, true);
  assert.equal(seen.other, 'unloaded', 'a face no token names is never fetched');
  // a bare FontFace from the folder loads too
  const bare = await f.evaluate(async (url) => {
    const ff = new FontFace('TestFace', `url(${url})`);
    try { await ff.load(); return ff.status; } catch (e) { return 'error'; }
  }, '/vendor/fonts/' + pick.file);
  assert.equal(bare, 'loaded');
  assert.deepEqual((await got()).filter((m) => m.type === 'error'), []);
});

test('his style\'s font stacks reach the page as js/style.js gives them; anything else is dropped', { skip: skip() }, async () => {
  await open('/space/start.html');
  const f = frame();
  const card = async (v) => {
    await send({ type: 'state', state: { ...ALL_ON, style: { fonts: { card: v } } } });
    await lookAt('glance');
    return f.evaluate(() => getComputedStyle(document.documentElement).getPropertyValue('--his-font-card').trim());
  };
  const plain = await card(undefined);
  assert.equal(plain, 'system-ui, sans-serif');   // space.css's own
  assert.equal(await card('"his-lora", serif'), '"his-lora", serif');
  assert.equal(await card(PHONE_STACK), PHONE_STACK);
  assert.equal(await card('Special Elite'), '"Special Elite"');   // one bare family name, quoted
  for (const bad of ['url(/vendor/fonts/lora.woff2)', '"his-lora"; color: red', '"his-lora", serif}', '"his-lora, serif',
    'a"b', '', ' ', '"a", "b", "c", "d", "e", "f", "g"', '"his-lora", 9serif', 'x'.repeat(41), 7, null,
    '"his-lora", inherit', 'initial, serif', '"his-lora", UNSET', 'serif, revert']) {   // a CSS-wide word sinks the whole stack
    assert.equal(await card(bad), plain, JSON.stringify(bad));
  }
  assert.deepEqual((await got()).filter((m) => m.type === 'error'), []);
});

test('the frame cannot reach the server: fetch, XHR, beacon and socket all stopped', { skip: skip() }, async () => {
  const before = apiHits;
  const reqs = [];
  // what reached anything: a response or a finished request from the frame (a request the CSP stops never finishes)
  const onReq = (r) => { const q = r.request ? r.request() : r; if (q.frame() !== page.mainFrame() && q.url().includes('/api')) reqs.push(q.url()); };
  page.on('requestfinished', onReq);
  page.on('response', onReq);
  await open('/space/_t/sentinels.html');
  await lookAt('glance');
  await new Promise((r) => setTimeout(r, 300));
  page.off('requestfinished', onReq);
  page.off('response', onReq);
  assert.equal(apiHits, before);
  assert.deepEqual(reqs, []);
  const errs = (await got()).filter((m) => m.type === 'error').map((m) => m.msg);
  assert.ok(errs.some((m) => /connect-src/.test(m)), errs.join(' | '));
});

test('start shows only the tiles whose switches are on, named from his style', { skip: skip() }, async () => {
  await open('/space/start.html');
  const tiles = async (state) => { await send({ type: 'state', state }); return (await lookAt('glance')).touchables.map((t) => t.label); };
  assert.deepEqual(await tiles({ switches: { hands: 'off', style: 'on', addons: 'on' }, phoneAllowed: { volume: true } }), []);
  assert.deepEqual(await tiles({ switches: { hands: 'on' } }), ['History']);
  assert.deepEqual(await tiles({ switches: { hands: 'on', style: 'on' } }), ['Closet', 'History']);
  assert.deepEqual(await tiles({ switches: { hands: 'on', addons: 'on' }, phoneAllowed: { volume: false } }), ['Workshop', 'History']);
  assert.deepEqual(await tiles({ switches: { hands: 'on' }, phoneAllowed: { brightness: true } }), ['Phone', 'History']);
  assert.deepEqual(await tiles({ switches: { hands: 'on', style: true } }), ['History']);   // only 'on' is on
  const named = await tiles({ ...ALL_ON, style: { names: { closet: 'Den', workshop: 'Garage', phone: 'Buttons', start: 'Mine' } } });
  assert.deepEqual(named, ['Den', 'Garage', 'Buttons', 'History']);
  assert.equal((await lookAt('glance')).furniture.title, 'Mine');
});

test('what he can\'t see is never in the words: white on white, faint, 1 px, clipped, off-screen, covered, hidden', { skip: skip() }, async () => {
  await open('/space/_t/sentinels.html');
  const lk = await lookAt('read');
  const ws = words(lk);
  assert.ok(ws.includes('VISIBLEWORD'));
  assert.ok(ws.includes('Walls'));
  for (const s of ['SENTWHITE', 'SENTZERO', 'SENTONEPX', 'SENTCLIP', 'SENTSRONLY', 'SENTOFF', 'SENTCOVER', 'SENTHIDDEN', 'SENTNONE', 'SENTUNSEEN', 'SENTBELOW']) {
    assert.ok(!ws.includes(s), s + ' was seen');
    assert.ok(lk.allText.includes(s), s + ' missing from allText');
  }
  assert.ok(lk.allText.startsWith('Sentinels\nWalls'), lk.allText.slice(0, 40));   // the page's <title> is checked too
  const w = lk.words.find((x) => x.t === 'Walls');
  assert.equal(w.weight, 700);
  assert.equal(w.size, 26);
  assert.ok(lk.words.find((x) => x.t === 'VISIBLEWORD').block > w.block);
  assert.equal(lk.furniture.more, 'below');
  assert.equal(lk.furniture.screensDown, 0);
  assert.ok(lk.viewport.pageH > 2400 && lk.viewport.w === 412 && lk.viewport.h === 915);
  assert.ok(lk.settledMs >= 300 && lk.settledMs < 1500, String(lk.settledMs));
});

test('a sentinel below the fold shows only after a scroll plan', { skip: skip() }, async () => {
  await open('/space/_t/sentinels.html');
  let lk = await lookAt('read');
  assert.ok(!words(lk).includes('SENTBELOW'));
  let seen = false, moved = 0;
  for (let i = 0; i < 6 && !seen; i++) {
    const plan = motor('plan_scroll', ['down', 'a lot', 'quick'], 100 + i);
    const res = await act(plan, 10 + i);
    assert.equal(res.step, 10 + i);
    assert.equal(res.kind, 'stroke');
    moved += res.moved;
    lk = await lookAt('read');
    seen = words(lk).includes('SENTBELOW');
  }
  assert.ok(seen, 'never scrolled to it');
  assert.ok(moved > 900, String(moved));
  assert.ok(lk.viewport.scrollY > 0);
  assert.ok(['above', 'both'].includes(lk.furniture.more));
  // a slow drag comes back up, with no fling
  const drag = motor('plan_scroll', ['up', 'a bit', 'slow'], 7);
  assert.equal(drag.gesture, 'drag');
  const res = await act(drag, 20);
  assert.ok(res.moved < 0 && Math.abs(res.moved) <= drag.distancePx * 1.25 + 2, `${res.moved} vs ${drag.distancePx}`);
});

test('a flick keeps going after the thumb lets go, then settles', { skip: skip() }, async () => {
  await open('/space/_t/sentinels.html');
  let plan = null;
  for (let s = 1; s < 50 && !plan; s++) { const p = motor('plan_scroll', ['down', 'a lot', 'quick'], s); if (!p.overshoot && !p.short) plan = p; }
  const pts = plan.points;
  const fingerTravel = pts[0].y - pts[pts.length - 1].y;
  const res = await act(plan, 3);
  assert.ok(res.moved > fingerTravel + 20, `moved ${res.moved}, finger ${fingerTravel}`);
});

test('a tap plan from the motor lands on its chip, and the chip\'s write is reported', { skip: skip() }, async () => {
  await open('/space/_t/controls.html');
  const lk = await lookAt('glance');
  const chip = touch(lk, 'c-oxblood');
  assert.equal(chip.kind, 'chip');
  assert.equal(chip.label, 'oxblood');
  assert.equal(chip.write, 'style.set');
  assert.equal(chip.on, false);
  let plan = null;
  for (let s = 1; s < 60 && !plan; s++) {
    const p = motor('plan_tap', [box(chip), null, null], s);
    if (!p.missed) plan = p;
  }
  const res = await act(plan, 6);
  assert.equal(res.landed, 'c-oxblood');
  assert.equal(res.missed, false);
  assert.deepEqual(res.writes, [{ kind: 'style.set', value: 'oxblood' }]);
  assert.deepEqual(res.changed, [{ id: 'c-oxblood', value: true }]);
  const after = await lookAt('glance');
  assert.equal(touch(after, 'c-oxblood').on, true);
  // one chip at a time in a grid
  const bone = touch(after, 'c-bone');
  const r2 = await act({ kind: 'tap', target: 'c-bone', latencyMs: 20, hesitateMs: 0, keys: [], missed: false,
    points: [{ t: 0, x: bone.x + bone.w / 2, y: bone.y + bone.h / 2, phase: 'down' }, { t: 80, x: bone.x + bone.w / 2, y: bone.y + bone.h / 2, phase: 'up' }] }, 7);
  assert.equal(r2.landed, 'c-bone');
  const l3 = await lookAt('glance');
  assert.equal(touch(l3, 'c-oxblood').on, false);
  assert.equal(touch(l3, 'c-bone').on, true);
});

test('touchables: labelled only by visible text or the visible label they name; locked ones say why; at most 40', { skip: skip() }, async () => {
  await open('/space/_t/controls.html');
  const lk = await lookAt('glance');
  assert.equal(touch(lk, 'grain').label, 'Grain');        // its aria-label is never read
  assert.ok(!JSON.stringify(lk).includes('SECRETLABEL'));
  assert.equal(touch(lk, 'blur').label, 'Blur');
  assert.equal(touch(lk, 'blur').value, 0.2);
  assert.equal(touch(lk, 'name').field, 'name');
  assert.equal(touch(lk, 'held').locked, 'held');
  assert.equal(touch(lk, 'apply').locked, null);
  assert.equal(touch(lk, 'to-start').nav, 'start');
  for (const t of lk.touchables) for (const k of ['id', 'kind', 'label', 'x', 'y', 'w', 'h', 'write', 'locked']) assert.ok(k in t, k);
  await open('/space/_t/many.html');
  const many = await lookAt('glance');
  assert.equal(many.touchables.length, 40);
  assert.equal(many.touchables[0].label, 'c0');
});

test('a locked control takes the tap and does nothing', { skip: skip() }, async () => {
  await open('/space/_t/controls.html');
  const t = touch(await lookAt('glance'), 'held');
  const plan = motor('plan_tap', [box(t), null, null], 3);
  const res = await act(plan, 2);
  assert.equal(res.landed, 'held');
  assert.equal(res.locked, 'held');
  assert.deepEqual(res.writes, []);
});

test('a typing plan puts letters in one at a time at the planned times, slips and backspaces included', { skip: skip() }, async () => {
  await open('/space/_t/controls.html');
  const lk = await lookAt('glance');
  const field = touch(lk, 'name');
  let tap = null;
  for (let s = 1; s < 60 && !tap; s++) { const p = motor('plan_tap', [box(field), null, null], s); if (!p.missed) tap = p; }
  const r1 = await act(tap, 1);
  assert.equal(r1.focus, 'name');
  assert.equal(r1.keyboard, true);
  const up = await lookAt('glance');
  assert.equal(up.furniture.keyboard, true);
  assert.equal(touch(up, 'name').focus, true);
  for (const w of up.words) assert.ok(w.y + w.h <= 915 * 0.6 + 2, `${w.t} under the keyboard`);
  assert.ok(!words(up).includes('FOOTERWORD'));
  assert.ok(up.allText.includes('FOOTERWORD'));
  assert.ok(!up.allText.includes('?123') && !up.allText.includes('⏎'), 'the house keyboard is in allText');
  // a plan with a slip fixed by backspace
  let plan = null;
  for (let s = 1; s < 400 && !plan; s++) {
    const p = motor('plan_type', ['Taylor Rae Boyd likes his walls dark', 'casual', null], s);
    if (p.keys.some((k) => k.key === 'Backspace') && p.slips > 0) plan = p;
  }
  assert.ok(plan, 'no seed gave a slip');
  const f = frame();
  await f.evaluate(() => {
    window.__seen = [];
    window.__lit = 0;
    const t = document.querySelector('#name .space-text');
    new MutationObserver(() => window.__seen.push([performance.now(), t.textContent])).observe(t, { childList: true, characterData: true, subtree: true });
    new MutationObserver((ms) => { for (const m of ms) if (m.target.classList.contains('lit')) window.__lit += 1; })
      .observe(document.querySelector('.space-kb'), { attributes: true, subtree: true, attributeFilter: ['class'] });
  });
  const res = await act(plan, 2);
  const seen = await f.evaluate(() => window.__seen);
  const lit = await f.evaluate(() => window.__lit);
  assert.equal(res.typed, plan.typed);
  assert.equal(res.slips, plan.keys.filter((k) => k.slip).length);
  assert.equal(seen[seen.length - 1][1], plan.typed);
  assert.equal(seen.length, plan.keys.length);              // one change a key
  let prev = '';
  for (const [, text] of seen) { assert.equal(Math.abs(text.length - prev.length), 1); prev = text; }
  const t0 = seen[0][0];
  const k0 = plan.keys[0].t;
  for (let i = 0; i < seen.length; i++) {
    const want = plan.keys[i].t - k0, had = seen[i][0] - t0;
    assert.ok(Math.abs(had - want) < 60, `key ${i}: at ${had.toFixed(0)} ms, planned ${want}`);
  }
  assert.ok(lit >= plan.keys.length - 2, `lit ${lit} of ${plan.keys.length}`);
});

test('the editor: numbered lines, the cursor at the tapped line, Enter makes a line', { skip: skip() }, async () => {
  await open('/space/_t/controls.html');
  const lk = await lookAt('read');
  const ed = touch(lk, 'code');
  assert.equal(ed.kind, 'editor');
  assert.equal(ed.label, 'Code');
  assert.ok(words(lk).includes('1') && words(lk).includes('two'));
  const y2 = ed.y + 24 + 12;                    // the middle of line 2
  await act({ kind: 'tap', target: 'code', latencyMs: 10, hesitateMs: 0, keys: [], missed: false,
    points: [{ t: 0, x: ed.x + 80, y: y2, phase: 'down' }, { t: 70, x: ed.x + 80, y: y2, phase: 'up' }] }, 1);
  const keys = [{ t: 0, key: 's' }, { t: 60, key: 'Enter' }, { t: 120, key: 'x' }];
  const res = await act({ kind: 'keys', target: 'code', latencyMs: 10, hesitateMs: 0, points: [], keys, missed: false }, 2);
  assert.equal(res.typed, 's\nx');
  const text = await frame().evaluate(() => Array.from(document.querySelectorAll('#code .space-lt')).map((e) => e.textContent));
  assert.deepEqual(text, ['one', 'twos', 'x', 'three']);
  const back = await act({ kind: 'keys', latencyMs: 0, hesitateMs: 0, points: [], keys: [{ t: 0, key: 'Backspace' }, { t: 30, key: 'Backspace' }], missed: false }, 3);
  assert.equal(back.typed, '');
  const t2 = await frame().evaluate(() => Array.from(document.querySelectorAll('#code .space-lt')).map((e) => e.textContent));
  assert.deepEqual(t2, ['one', 'twos', 'three']);
});

test('a slider plan drags the knob where the motor aimed, and a toggle flips', { skip: skip() }, async () => {
  await open('/space/_t/controls.html');
  const lk = await lookAt('glance');
  const sl = touch(lk, 'blur');
  const plan = motor('plan_slider', [box(sl), sl.value, 0.8], 5);
  const res = await act(plan, 1);
  assert.equal(res.landed, 'blur');
  const v = res.changed.find((c) => c.id === 'blur').value;
  assert.ok(Math.abs(v - plan.value * 100) <= 2, `${v} vs ${plan.value}`);
  assert.deepEqual(res.writes, [{ kind: 'style.blur', value: v }]);
  assert.equal(res.moved, 0);
  const tg = touch(lk, 'grain');
  const r2 = await act(motor('plan_tap', [box(tg), null, null], 9), 2);
  assert.deepEqual(r2.changed, [{ id: 'grain', value: true }]);
  assert.deepEqual(r2.writes, [{ kind: 'style.grain', value: true }]);
});

test('links and back send nav; the frame never navigates itself; back closes the keyboard first', { skip: skip() }, async () => {
  await open('/space/start.html');
  await send({ type: 'state', state: ALL_ON });
  const tile = touch(await lookAt('glance'), 'tile-closet');
  const res = await act(motor('plan_tap', [box(tile), null, null], 4), 1);
  assert.equal(res.nav, 'closet');
  const msgs = await got();
  assert.deepEqual(msgs.filter((m) => m.type === 'nav').map((m) => m.page), ['closet']);
  assert.ok(frame().url().endsWith('/space/start.html'));

  await open('/space/_t/controls.html');
  const field = touch(await lookAt('glance'), 'name');
  await act({ kind: 'tap', target: 'name', latencyMs: 0, hesitateMs: 0, keys: [], missed: false,
    points: [{ t: 0, x: field.x + 20, y: field.y + 20, phase: 'down' }, { t: 60, x: field.x + 20, y: field.y + 20, phase: 'up' }] }, 1);
  const b1 = await act(motor('plan_back', [], 2), 2);
  assert.equal(b1.back, 'keyboard');
  assert.equal(b1.keyboard, false);
  assert.ok(!b1.nav);
  const b2 = await act(motor('plan_back', [], 3), 3);
  assert.equal(b2.nav, 'closet');
  assert.deepEqual((await got()).filter((m) => m.type === 'nav').map((m) => m.page), ['closet']);
});

test('forged messages are dropped and counted; the first port keeps working', { skip: skip() }, async () => {
  await open('/space/_t/controls.html');
  const d0 = (await lookAt('glance')).dropped;
  // a second init from the parent with a new port: ignored
  await page.evaluate(() => {
    const ch = new MessageChannel();
    window.port2got = [];
    ch.port1.onmessage = (e) => window.port2got.push(e.data);
    window.frameEl.contentWindow.postMessage({ type: 'init' }, '*', [ch.port2]);
    ch.port1.postMessage({ type: 'look', mode: 'glance' });
  });
  // the frame posting to itself
  await frame().evaluate(() => { const ch = new MessageChannel(); window.postMessage({ type: 'init' }, '*', [ch.port2]); window.postMessage({ type: 'act', plan: {} }, '*'); });
  // off the list, or the wrong shape, over the real port
  await send({ type: 'eval', code: '1' });
  await send({ type: 'act', plan: 'tap' });
  await send({ type: 'act', plan: [1, 2] });
  await send({ type: 'state', state: 'x' });
  await send({ type: 'look', mode: 'stare' });
  await send('look');
  await new Promise((r) => setTimeout(r, 200));
  const lk = await lookAt('glance');
  assert.ok(lk.dropped >= d0 + 9, `${d0} -> ${lk.dropped}`);
  assert.deepEqual(await page.evaluate(() => window.port2got), []);
  assert.equal(touch(lk, 'c-oxblood').on, false);
});

test('an init the frame posts to itself before the parent\'s is dropped; the parent\'s port is the one that works', { skip: skip() }, async () => {
  await page.evaluate((s) => window.openHeld(s), '/space/_t/controls.html');
  await frame().evaluate(async () => {
    const ch = new MessageChannel();
    window.selfGot = [];
    ch.port1.onmessage = (e) => window.selfGot.push(e.data);
    window.postMessage({ type: 'init' }, '*', [ch.port2]);
    await new Promise((r) => setTimeout(r, 100));
    ch.port1.postMessage({ type: 'look', mode: 'glance' });
    await new Promise((r) => setTimeout(r, 50));
  });
  await page.evaluate(() => window.sendInit());
  const lk = await lookAt('glance');
  assert.ok(lk.dropped >= 1, String(lk.dropped));
  assert.ok(touch(lk, 'c-oxblood'));
  await new Promise((r) => setTimeout(r, 300));
  assert.deepEqual(await frame().evaluate(() => window.selfGot), []);
});

test('scripted events and clicks from outside move nothing: house controls take plans only', { skip: skip() }, async () => {
  await open('/space/_t/controls.html');
  const lk = await lookAt('glance');
  await frame().evaluate(() => {
    for (const id of ['c-bone', 'grain', 'blur', 'apply', 'name']) {
      const el = document.getElementById(id);
      for (const t of ['pointerdown', 'pointerup', 'mousedown', 'mouseup', 'click', 'touchstart', 'touchend']) el.dispatchEvent(new Event(t, { bubbles: true }));
      el.dispatchEvent(new KeyboardEvent('keydown', { key: 'a', bubbles: true }));
    }
  });
  const bone = touch(lk, 'c-bone');
  await page.mouse.click(bone.x + bone.w / 2, bone.y + bone.h / 2);
  const tg = touch(lk, 'grain');
  await page.mouse.click(tg.x + tg.w / 2, tg.y + tg.h / 2);
  await page.keyboard.type('zz');
  const after = await lookAt('glance');
  assert.equal(touch(after, 'c-bone').on, false);
  assert.equal(touch(after, 'grain').on, false);
  assert.equal(touch(after, 'blur').value, 0.2);
  assert.equal(after.furniture.keyboard, false);
  assert.ok(!(await got()).some((m) => m.type === 'result' || m.type === 'nav'));
});

test('settle: 300 ms still, or 1.5 s at most', { skip: skip() }, async () => {
  await open('/space/_t/tick.html');
  const busy = await lookAt('glance');
  assert.ok(busy.settledMs >= 1450 && busy.settledMs < 1700, String(busy.settledMs));
  await open('/space/_t/controls.html');
  const still = await lookAt('glance');
  assert.ok(still.settledMs >= 300 && still.settledMs < 600, String(still.settledMs));
});

test('stop: no plan point plays after it', { skip: skip() }, async () => {
  await open('/space/_t/controls.html');
  const field = touch(await lookAt('glance'), 'name');
  await act({ kind: 'tap', target: 'name', latencyMs: 0, hesitateMs: 0, keys: [], missed: false,
    points: [{ t: 0, x: field.x + 20, y: field.y + 20, phase: 'down' }, { t: 60, x: field.x + 20, y: field.y + 20, phase: 'up' }] }, 1);
  const keys = Array.from('abcdefghij').map((k, i) => ({ t: i * 100, key: k }));
  const res = await page.evaluate(async (ks) => {
    const p = window.ask({ type: 'act', step: 2, plan: { kind: 'keys', latencyMs: 0, hesitateMs: 0, points: [], keys: ks, missed: false } }, 'result');
    await new Promise((r) => setTimeout(r, 350));
    window.port.postMessage({ type: 'stop' });
    return p;
  }, keys);
  assert.equal(res.stopped, true);
  const typed = await frame().evaluate(() => document.querySelector('#name .space-text').textContent);
  await new Promise((r) => setTimeout(r, 900));
  const later = await frame().evaluate(() => document.querySelector('#name .space-text').textContent);
  assert.equal(later, typed);
  assert.ok(typed.length >= 3 && typed.length <= 5, typed);
});

test('history: his phone time from state, newest first, words cleaned', { skip: skip() }, async () => {
  await open('/space/history.html');
  const at = Date.UTC(2026, 11, 9, 20, 0);
  await send({ type: 'state', state: { ...ALL_ON, history: [
    { at, minutes: 12, pages: ['start', 'closet‮/walls'] },
    { at: at + 3600e3, minutes: 3, pages: ['workshop'] },
    { at: at - 3600e3, page: 'phone' },
  ] } });
  const lk = await lookAt('read');
  const text = lk.allText;
  assert.ok(text.indexOf('workshop') < text.indexOf('closet/walls'));
  assert.ok(text.indexOf('closet/walls') < text.indexOf('phone'));
  assert.ok(!text.includes('‮'));
  assert.ok(text.includes('12 min'));
  assert.equal(lk.furniture.title, 'Phone time');
  assert.ok(lk.touchables.some((t) => t.nav === 'start' && t.label === 'Back'));
});

// serve.py itself (H1b's headers): his page and its files carry the policy and cross-origin read; the same load checks
test('serve.py: his pages load in the frame under its own headers', { skip: skip() }, async () => {
  const port = await new Promise((res) => { const s = net.createServer(); s.listen(0, '127.0.0.1', () => { const p = s.address().port; s.close(() => res(p)); }); });
  const scratch = path.join(LIVE2, 'testdata', 'space_browser');
  mkdirSync(path.join(scratch, 'data'), { recursive: true });
  const env = { ...process.env, VENICE_API_KEY: '', PYTHONDONTWRITEBYTECODE: '1', TAYLOR_TEST_KEY_FILE: path.join(scratch, 'absent_key.txt') };
  const proc = spawn('python3', ['-B', path.join(APP, 'serve.py'), '--port', String(port), '--data', path.join(scratch, 'data')], { env, stdio: 'ignore' });
  try {
    let head = null;
    for (let i = 0; i < 100 && !head; i++) {
      try { const r = await fetch(`http://127.0.0.1:${port}/space/start.html`); if (r.ok) head = r.headers; } catch (e) { /* not up yet */ }
      if (!head) await new Promise((r) => setTimeout(r, 100));
    }
    assert.ok(head, 'serve.py never answered /space/start.html');
    const csp = head.get('content-security-policy') || '';
    assert.equal(csp, SPACE_CSP, 'his page carries serve.py\'s SPACE_CSP');
    for (const d of ['sandbox allow-scripts', "connect-src 'none'", "require-trusted-types-for 'script'", "trusted-types 'none'"]) assert.ok(csp.includes(d), d);
    for (const f of ['/space/start.html', '/space/space.js', '/space/space.css', '/space/art/stickers/skull.svg']) {
      const r = await fetch(`http://127.0.0.1:${port}${f}`);
      assert.equal(r.status, 200, f);
      assert.equal(r.headers.get('cross-origin-resource-policy'), 'cross-origin', f);
      assert.equal(r.headers.get('access-control-allow-origin'), '*', f);
      await r.arrayBuffer();
    }
    const p2 = await browser.newPage({ viewport: { width: 412, height: 915 } });
    await p2.goto(`http://127.0.0.1:${port}/index.html`).catch(() => {});
    const loaded = await p2.evaluate(async () => {
      const f = document.createElement('iframe');
      f.setAttribute('sandbox', 'allow-scripts');
      f.src = '/space/start.html';
      f.style.cssText = 'width:412px;height:915px';
      const out = { got: [] };
      await new Promise((res) => { f.onload = res; document.body.append(f); });
      const ch = new MessageChannel();
      ch.port1.onmessage = (e) => out.got.push(e.data);
      f.contentWindow.postMessage({ type: 'init' }, '*', [ch.port2]);
      ch.port1.postMessage({ type: 'state', state: { switches: { hands: 'on', style: 'on' } } });
      ch.port1.postMessage({ type: 'look', mode: 'glance' });
      for (let i = 0; i < 300 && !out.got.some((m) => m.type === 'look'); i++) await new Promise((r) => setTimeout(r, 20));
      return out.got;
    });
    await p2.close();
    const lk = loaded.find((m) => m.type === 'look');
    assert.ok(lk, 'no look from the frame: ' + JSON.stringify(loaded).slice(0, 300));
    assert.ok(lk.words.some((w) => w.t === 'Closet'));
    assert.deepEqual(loaded.filter((m) => m.type === 'error'), []);
  } finally {
    proc.kill();
  }
});
