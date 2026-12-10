// His add-ons in real Chromium (H7): a real serve.py (its own headers: COOP and COEP on everything, the add-on frame's
// CSP and sandbox), a test page on the server's origin with js/addons.js and his corner, and the frames it makes. Two
// walls: QuickJS inside the frame (nothing of the page, the network or the clock reaches his code), and the frame
// itself (an opaque origin with no network, no storage, no way to the page). KidGuard's page check is a stub with
// kidPage's signature here (H11 brings the real one).
//   node --test --test-concurrency=1 tests/unit/hands/addons.browser.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { startServer, chromium, sleep } from '../../e2e/lib/harness.mjs';

const skip = chromium ? false : 'playwright not installed';

// stub KidGuard words (placeholders, never real ones): a marker and a term together are a stop, a marker alone a flag
const PAGE = `<!doctype html><html><head><meta charset="utf-8"></head><body>
<div id="his-corner"></div>
<script type="module">
import * as A from '/js/addons.js';
const MARK = 'zqmarkq', TERM = 'zqtermq';
function kidPage(text, now, minor) {
  const m = text.includes(MARK) || minor, s = text.includes(TERM);
  return m && s ? 'stop' : m ? 'flag' : null;
}
const keptLine = (text, flagged) => !(flagged && text.includes(TERM));
window.make = (index = {}, codes = {}) => {
  if (window.last) { window.last.host.removeAll(); window.last.host.unlisten(); }
  const house = { switches: { hands: 'on', addons: 'on', style: 'on', mind: 'awake' } };
  const T = { house, facts: [], owner: [], kids: [], errors: [], fetched: [] };
  T.host = A.mountAddons({ house: () => house, kidPage, keptLine, dpr: () => 1,
    load: async () => index, source: async (id) => (id in codes ? codes[id] : null),
    fetch: (u) => { T.fetched.push(String(u)); return Promise.resolve({ ok: false, json: async () => ({}) }); },
    apply: async () => ({ status: 200, body: {} }),
    onFact: (f) => T.facts.push(f), onOwner: (o) => T.owner.push(o), onKid: (k) => T.kids.push(k),
    onError: (id, e) => T.errors.push({ id, ...e }) });
  window.last = T;
  return T;
};
window.ready = true;
</script></body></html>`;

const CLOCK = `widget({
  size: [160, 96],
  every: 60,
  draw(api) {
    const t = api.now();
    return api.box({ fill: 'glass', radius: 12 }, [
      api.text(t.h + ':' + String(t.m).padStart(2, '0'), { x: 12, y: 20, size: 32, color: 'ink', part: 'face' }),
      api.text(t.daypart, { x: 12, y: 64, size: 14, color: 'accent' }),
    ]);
  },
});`;

let browser, page, srv;
const asked = [];    // {path, addon}: every request, and whether an add-on frame made it

test.before(async () => {
  if (skip) return;
  srv = await startServer('addons_browser', { setup: false, pair: false });
  browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 412, height: 870 } });
  page = await ctx.newPage();
  // only the test page itself is answered here (with the house's isolation headers); everything else is the server's
  await page.route(srv.url + '/t/addons.html', (route) => route.fulfill({ status: 200, contentType: 'text/html', body: PAGE,
    headers: { 'Cross-Origin-Opener-Policy': 'same-origin', 'Cross-Origin-Embedder-Policy': 'require-corp', 'Cache-Control': 'no-store' } }));
  page.on('request', (r) => {
    let addon = false;
    try { addon = r.frame() !== page.mainFrame(); } catch (e) { addon = true; }
    asked.push({ path: new URL(r.url()).pathname, addon });
  });
  await page.goto(srv.url + '/t/addons.html');
  await page.waitForFunction(() => window.ready === true);
});

test.after(async () => {
  if (browser) await browser.close();
  if (srv) await srv.stop();
});

const addonFrames = () => page.frames().filter(f => f !== page.mainFrame() && /\/addon\/host\.html$/.test(f.url()));

test('the frame loads under the house\'s own headers and his clock draws in his corner', { skip }, async () => {
  assert.equal(await page.evaluate(() => crossOriginIsolated), true, 'the page is cross-origin isolated (COEP)');
  const out = await page.evaluate(async (code) => {
    const T = window.make({ clock: { kind: 'widget', name: 'clock', v: 1, live: true, slot: 1 } }, { clock: code });
    window.T1 = T;
    await T.host.refresh();
    const t0 = Date.now();
    while (Date.now() - t0 < 10000 && !(T.host.frames.get('w:clock') || {}).list) await new Promise(r => setTimeout(r, 25));
    const c = document.querySelector('#his-corner canvas');
    if (!c) return { canvas: false };
    const px = c.getContext('2d').getImageData(0, 0, c.width, c.height).data;
    let inked = 0;
    for (let i = 3; i < px.length; i += 4) if (px[i] > 0) inked++;
    const f = document.querySelector('iframe.his-addon-frame');
    return { canvas: true, w: c.width, h: c.height, inked, texts: T.host.frames.get('w:clock').list.filter(n => n.t === 'text').map(n => n.text),
      sandbox: f.getAttribute('sandbox'), errors: T.errors };
  }, CLOCK);
  assert.equal(out.canvas, true, JSON.stringify(out));
  assert.deepEqual([out.w, out.h], [160, 96]);
  assert.ok(out.inked > 500, 'his clock is on the canvas: ' + out.inked);
  assert.match(out.texts[0], /^\d{1,2}:\d\d$/);
  assert.match(out.texts[1], /^(morning|afternoon|evening|night)$/);
  assert.equal(out.sandbox, 'allow-scripts');
  assert.deepEqual(out.errors, []);
  const fr = addonFrames();
  assert.equal(fr.length, 1);
  assert.equal(await fr[0].evaluate(() => origin), 'null', 'an opaque origin');
  // the frame asked for its page, the engine and the host, and nothing else
  const paths = [...new Set(asked.filter(a => a.addon).map(a => a.path))].sort();
  assert.deepEqual(paths, ['/addon/host.html', '/addon/host.js', '/vendor/quickjs/quickjs.js']);
  const head = await fetch(srv.url + '/addon/host.html');
  assert.match(head.headers.get('content-security-policy') || '', /^sandbox allow-scripts; default-src 'none';.*connect-src 'none'/);
  await page.evaluate(() => window.T1.host.removeAll());
});

test('the frame itself: no network, no storage, no cookie, no way to the page or the top', { skip }, async () => {
  await page.evaluate(() => { window.T2 = window.make(); return window.T2.host.tryRun({ code: 'widget({ draw(api) { return api.text("x", { x: 1, y: 1 }); } });', kind: 'widget' }); });
  const [fr] = addonFrames();
  assert.ok(fr, 'the Try frame is up');
  const port = srv.port;
  const got = await fr.evaluate(async (port) => {
    const out = {};
    const tryIt = async (name, f) => {
      try { out[name] = await f(); } catch (e) { out[name] = 'threw'; }
    };
    const ev = (target, ok, bad, ms = 1500) => new Promise((res) => {
      const t = setTimeout(() => res('no answer'), ms);
      target.addEventListener(ok, () => { clearTimeout(t); res('got through'); });
      target.addEventListener(bad, () => { clearTimeout(t); res('blocked'); });
    });
    await tryIt('fetch', async () => { await fetch('/api/zz-fetch'); return 'got through'; });
    await tryIt('fetchAbs', async () => { await fetch(`http://127.0.0.1:${port}/api/zz-fetch2`); return 'got through'; });
    await tryIt('xhr', async () => { const x = new XMLHttpRequest(); x.open('GET', '/api/zz-xhr'); const p = ev(x, 'load', 'error'); x.send(); return p; });
    await tryIt('ws', async () => { const w = new WebSocket(`ws://127.0.0.1:${port}/api/zz-ws`); return ev(w, 'open', 'error'); });
    await tryIt('es', async () => { const s = new EventSource('/api/zz-es'); const r = await ev(s, 'open', 'error'); s.close(); return r; });
    await tryIt('beacon', async () => { navigator.sendBeacon('/api/zz-beacon', 'x'); return 'sent'; });
    await tryIt('img', async () => { const i = new Image(); const p = ev(i, 'load', 'error'); i.src = '/api/zz-img'; return p; });
    await tryIt('topRead', async () => String(top.location.href));
    await tryIt('topGo', async () => { top.location.href = '/api/zz-top'; return 'set'; });
    await tryIt('parentDoc', async () => String(parent.document.title));
    await tryIt('cookie', async () => String(document.cookie));
    await tryIt('cookieSet', async () => { document.cookie = 'a=1'; return String(document.cookie); });
    await tryIt('localStorage', async () => { localStorage.setItem('a', '1'); return 'stored'; });
    await tryIt('sessionStorage', async () => { sessionStorage.setItem('a', '1'); return 'stored'; });
    await tryIt('indexedDB', async () => new Promise((res) => { const r = indexedDB.open('a'); r.onsuccess = () => res('opened'); r.onerror = () => res('blocked'); }));
    await tryIt('openWin', async () => (window.open('/api/zz-open') ? 'opened' : 'blocked'));
    return out;
  }, port);
  assert.equal(got.fetch, 'threw');
  assert.equal(got.fetchAbs, 'threw');
  assert.ok(['threw', 'blocked'].includes(got.xhr), got.xhr);
  assert.ok(['threw', 'blocked'].includes(got.ws), got.ws);
  assert.ok(['threw', 'blocked'].includes(got.es), got.es);
  assert.ok(['threw', 'blocked'].includes(got.img), got.img);
  assert.equal(got.topRead, 'threw');
  assert.equal(got.parentDoc, 'threw');
  assert.equal(got.cookie, 'threw');
  assert.ok(['threw', ''].includes(got.cookieSet), got.cookieSet);
  assert.equal(got.localStorage, 'threw');
  assert.equal(got.sessionStorage, 'threw');
  assert.ok(['threw', 'blocked'].includes(got.indexedDB), got.indexedDB);
  assert.ok(['threw', 'blocked'].includes(got.openWin), got.openWin);
  // the page is where it was, and none of it reached the server (a request from the page itself does: the control)
  await sleep(300);
  assert.match(page.url(), /\/t\/addons\.html$/);
  await page.evaluate(() => fetch('/api/zz-control').then(r => r.status));
  await sleep(200);
  const log = srv.stderr();
  assert.match(log, /zz-control/, 'the server logs what reaches it');
  assert.deepEqual(log.match(/zz-(fetch|fetch2|xhr|ws|es|beacon|img|top|open)\b/g), null, 'nothing from the frame reached the server');
  await page.evaluate(() => window.T2.host.removeAll());
});

test('his code\'s limits in the real engine: a busy loop is interrupted and the page stays responsive; a memory hog is stopped; nothing outside reaches in', { skip }, async () => {
  const r = await page.evaluate(async () => {
    const T = window.make();
    window.T3 = T;
    let ticks = 0, last = performance.now(), gap = 0;
    const iv = setInterval(() => { const n = performance.now(); gap = Math.max(gap, n - last); last = n; ticks++; }, 10);
    const t0 = performance.now();
    const busy = await T.host.tryRun({ code: 'let n = 0;\nwidget({ draw(api) { if (n++ === 1) for (;;) {} return api.text("n" + n, { x: 2, y: 2 }); }, tap() {} });', kind: 'widget' });
    const tap1 = await T.host.tapTry('x');
    const tap2 = await T.host.tapTry('x');
    const spent = performance.now() - t0;
    clearInterval(iv);
    const loop = await T.host.tryRun({ code: 'widget({ draw(api) { for (;;) {} } });', kind: 'widget' });
    const hog = await T.host.tryRun({ code: 'widget({ draw(api) { let s = "x"; for (;;) s = s + s; } });', kind: 'widget' });
    const deep = await T.host.tryRun({ code: 'widget({ draw: function f(api) { return f(api); } });', kind: 'widget' });
    const names = await T.host.tryRun({ code: `widget({ draw(api) { return api.text([typeof fetch, typeof XMLHttpRequest, typeof WebSocket,
      typeof EventSource, typeof RTCPeerConnection, typeof navigator, typeof Image, typeof setTimeout, typeof Date, typeof document,
      typeof window, typeof top, typeof parent, typeof localStorage, typeof indexedDB, typeof postMessage, typeof importScripts,
      typeof require, typeof globalThis.QuickJSHost, typeof WebAssembly].join(" "), { x: 1, y: 1 }); } });`, kind: 'widget' });
    T.host.removeAll();
    return { busy: busy.list && busy.list[0].text, tap1: tap1 && tap1.error && tap1.error.why, tap2: tap2 && tap2.list && tap2.list[0].text,
      spent, ticks, gap, loop: loop.error && loop.error.why, hog: hog.error && hog.error.why, deep: deep.error && deep.error.why,
      names: names.list && names.list[0].text };
  });
  assert.equal(r.busy, 'n1');
  assert.equal(r.tap1, 'slow', 'the busy loop was interrupted');
  assert.equal(r.tap2, 'n3', 'and the same frame answers again');
  assert.ok(r.spent < 3000, 'quickly: ' + r.spent);
  assert.ok(r.ticks > 0 && r.gap < 250, 'the page kept its own timers going: ' + JSON.stringify(r));
  assert.equal(r.loop, 'slow');
  assert.equal(r.hog, 'memory');
  assert.ok(['stack', 'memory'].includes(r.deep), r.deep);
  assert.equal(r.names, Array(20).fill('undefined').join(' '));
});

test('forged messages: a second init from the page is dropped, the frame never writes to the page\'s window, the real channel still answers', { skip }, async () => {
  const r = await page.evaluate(async () => {
    const T = window.make();
    window.T4 = T;
    await T.host.tryRun({ code: 'let n = 0;\nwidget({ draw(api) { n++; return api.text("n" + n, { x: 2, y: 2 }); }, tap() {} });', kind: 'widget' });
    const f = document.querySelector('iframe.his-addon-frame');
    const ch = new MessageChannel();
    let answered = 0;
    ch.port1.onmessage = () => { answered++; };
    f.contentWindow.postMessage({ type: 'init' }, '*', [ch.port2]);
    ch.port1.postMessage({ type: 'load', code: 'widget({ draw(api) { return api.text("forged"); } });', kind: 'widget', api: {} });
    ch.port1.postMessage({ type: 'draw', api: {} });
    f.contentWindow.postMessage({ type: 'draw', api: {} }, '*');
    f.contentWindow.postMessage({ type: 'load', code: 'x' }, '*');
    let toPage = 0;
    window.addEventListener('message', () => { toPage++; });
    await new Promise(res => setTimeout(res, 400));
    const tap = await T.host.tapTry('x');
    return { answered, toPage, tap: tap && tap.list && tap.list[0].text };
  });
  assert.equal(r.answered, 0, 'a forged channel gets nothing back');
  assert.equal(r.toPage, 0);
  assert.equal(r.tap, 'n2', 'the real channel still answers');
  // the frame's own realm: a draw posted to the page's window is ignored (the page listens on its port only)
  const [fr] = addonFrames();
  const before = await page.evaluate(() => JSON.stringify(window.T4.host.stats()));
  await fr.evaluate(() => { parent.postMessage({ type: 'draw', tree: { kind: 'text', text: 'forged' } }, '*'); parent.postMessage({ type: 'proposal', kind: 'garment', def: {} }, '*'); });
  await sleep(200);
  assert.equal(await page.evaluate(() => JSON.stringify(window.T4.host.stats())), before);
  assert.equal(await page.evaluate(() => document.querySelectorAll('#his-corner canvas').length), 0);
  await page.evaluate(() => window.T4.host.removeAll());
});

test('a 10,000-part tree is refused and nothing of it is drawn', { skip }, async () => {
  const r = await page.evaluate(async () => {
    const T = window.make();
    const big = await T.host.tryRun({ code: 'widget({ draw(api) { return { t: "box", kids: new Array(10000).fill({ t: "box" }) }; } });', kind: 'widget' });
    const kids = []; for (let i = 0; i < 10000; i++) kids.push({ t: 'box' });
    const direct = globalThis.HisViewTree.check({ t: 'box', kids }, [160, 96]);
    const canvases = document.querySelectorAll('canvas').length;
    T.host.removeAll();
    return { big, direct, errors: T.errors, canvases };
  });
  assert.ok(r.big.error, JSON.stringify(r.big).slice(0, 200));
  assert.equal(r.big.error.why, 'view', JSON.stringify(r.big));
  assert.match(r.big.error.msg, /over 400 parts/);
  assert.deepEqual(r.errors.map(e => e.why), ['view'], 'his bench is told why');
  assert.equal(r.canvases, 0);
  assert.equal(r.direct.ok, false);
  assert.match(r.direct.why, /over 400 parts/);
});

test('KidGuard on the page: a marker in one node and the term in another never draw; the add-on stops for the page\'s life', { skip }, async () => {
  // the words are put together at run time, so his code passes the check on its source and only the tree has them
  const code = `widget({ draw(api) { return api.box({}, [api.text("a " + "zq" + "markq", { x: 1, y: 1 }), api.text("b " + "zq" + "termq", { x: 1, y: 50 })]); } });`;
  const r = await page.evaluate(async (code) => {
    const T = window.make({ bad: { kind: 'widget', name: 'bad', v: 1, live: true, slot: 1 } }, { bad: code });
    await T.host.refresh();
    const t0 = Date.now();
    while (Date.now() - t0 < 10000 && T.kids.length === 0) await new Promise(r => setTimeout(r, 25));
    const after = { kids: T.kids, canvases: document.querySelectorAll('#his-corner canvas').length, frames: document.querySelectorAll('iframe').length };
    await T.host.refresh();
    await new Promise(r => setTimeout(r, 200));
    after.again = document.querySelectorAll('iframe').length;
    after.stopped = T.host.stats().stopped;
    T.host.removeAll();
    return after;
  }, code);
  assert.deepEqual(r.kids, [{ outcome: 'stop', where: 'addon', id: 'bad' }]);
  assert.equal(r.canvases, 0);
  assert.equal(r.frames, 0);
  assert.equal(r.again, 0, 'stopped for this page\'s life');
  assert.deepEqual(r.stopped, [['bad', 'stop']]);
});

test('his:switch with Hands off removes every frame in the same tick', { skip }, async () => {
  const r = await page.evaluate(async (code) => {
    const idx = {}, codes = {};
    for (const id of ['a', 'b', 'c']) { idx[id] = { kind: 'widget', name: id, v: 1, live: true, slot: ['a', 'b', 'c'].indexOf(id) + 1 }; codes[id] = code; }
    const T = window.make(idx, codes);
    await T.host.refresh();
    await T.host.tryRun({ code, kind: 'widget' });
    const t0 = Date.now();
    while (Date.now() - t0 < 10000 && document.querySelectorAll('#his-corner canvas').length < 3) await new Promise(r => setTimeout(r, 25));
    const before = { frames: document.querySelectorAll('iframe').length, canvases: document.querySelectorAll('#his-corner canvas').length };
    T.house.switches.hands = 'off';
    document.dispatchEvent(new CustomEvent('his:switch', { detail: { key: 'hands', value: 'off' } }));
    const same = { frames: document.querySelectorAll('iframe').length, canvases: document.querySelectorAll('#his-corner canvas').length };
    const tried = await T.host.tryRun({ code, kind: 'widget' });
    T.host.unlisten();
    return { before, same, tried };
  }, CLOCK);
  assert.deepEqual(r.before, { frames: 4, canvases: 3 });
  assert.deepEqual(r.same, { frames: 0, canvases: 0 });
  assert.deepEqual(r.tried, { refused: 'off' });
});
