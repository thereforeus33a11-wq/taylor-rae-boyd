// node --test tests/unit/hands/addons.test.mjs -- his add-ons on the page (H7): the view-tree whitelist and its
// renderer (space/viewtree.js), KidGuard over every view tree's texts joined into one, and js/addons.js driving the
// real add-on host (addon/host.js with the vendored QuickJS) inside a small fake page: his corner, the 200 ms draw
// deadline, the switches, the port's fixed vocabulary, themes, and the maker's two proposals (api.garment, api.print).
// KidGuard's page check is a stub with kidPage's signature here (H11 brings the real one; H25 runs it end to end).
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import vm from 'node:vm';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../..');
const A = await import(path.join(ROOT, 'js/addons.js'));
const VT = globalThis.HisViewTree;
const QJS = readFileSync(path.join(ROOT, 'vendor/quickjs/quickjs.js'), 'utf8');
const HOST = readFileSync(path.join(ROOT, 'addon/host.js'), 'utf8');

// stub KidGuard words (placeholders, never real ones): a marker and a term anywhere in the text together are a stop;
// a marker alone is a flag. kidPage's signature: (text, now, minor) -> 'stop' | 'flag' | null.
const MARK = 'zqmarkq';
const TERM = 'zqtermq';
const calls = { page: [] };
function kidPage(text, now, minor) {
  calls.page.push(text);
  const m = text.includes(MARK) || minor, s = text.includes(TERM);
  return m && s ? 'stop' : m ? 'flag' : null;
}
const keptLine = (text, flagged) => !(flagged && text.includes(TERM));
const wait = (ms) => new Promise(r => setTimeout(r, ms));
async function until(fn, ms = 4000, what = 'condition') {
  const t0 = Date.now();
  for (;;) { const v = fn(); if (v) return v; if (Date.now() - t0 > ms) throw new Error('timed out: ' + what); await wait(10); }
}

// --- a small fake page: iframes run the real host in their own realm ----------------------------------------------
function fakePage({ silent = false } = {}) {
  const parentWin = { name: 'app page' };
  const ops = [];
  const listeners = {};
  class El {
    constructor(tag) { this.tag = tag; this.attrs = {}; this.dataset = {}; this.style = {}; this.children = []; this.parent = null; this.ls = {}; this.hidden = false; }
    setAttribute(k, v) { this.attrs[k] = String(v); }
    addEventListener(t, f) { (this.ls[t] = this.ls[t] || []).push(f); }
    appendChild(c) { c.parent = this; this.children.push(c); if (c.tag === 'iframe') c._run(); return c; }
    remove() { if (this.parent) this.parent.children = this.parent.children.filter(x => x !== this); this.parent = null; this.gone = true; }
    getBoundingClientRect() { return { left: 0, top: 0 }; }
    getContext() { return { ops, save() {}, restore() {}, scale() {}, setTransform() {}, clearRect() {}, beginPath() {}, rect() {}, roundRect() {},
      fill() { ops.push('fill'); }, stroke() { ops.push('stroke'); }, arc() {}, moveTo() {}, lineTo() {}, closePath() {}, clip() {},
      translate() {}, rotate() {}, fillRect() { ops.push('fillRect'); }, fillText(t) { ops.push('text:' + t); } }; }
    click(x, y) { for (const f of this.ls.click || []) f({ clientX: x, clientY: y }); }
    _run() {
      const fl = [];
      const win = { addEventListener: (t, f) => { if (t === 'message') fl.push(f); }, parent: parentWin };
      this.contentWindow = { postMessage: (data, origin, ports) => { if (!this.gone) for (const f of fl) f({ source: parentWin, data, ports: ports || [] }); } };
      this.frameWin = win;
      if (!silent) {
        const ctx = vm.createContext({ window: win, atob, WebAssembly, Uint8Array, Blob, Date, Math, JSON, Promise, Object, Array, String, Error, console });
        ctx.globalThis = ctx;
        vm.runInContext(QJS, ctx);
        vm.runInContext(HOST, ctx);
      } else {
        // a frame that takes the port and never answers (a hung engine)
        fl.push((ev) => { ev.ports[0].onmessage = () => {}; });
      }
      setImmediate(() => { for (const f of this.ls.load || []) f(); });
    }
  }
  const body = new El('body');
  const corner = new El('div');
  const doc = {
    body,
    createElement: (t) => new El(t),
    getElementById: (id) => (id === 'his-corner' ? corner : null),
    addEventListener: (t, f) => { (listeners[t] = listeners[t] || []).push(f); },
    removeEventListener: (t, f) => { listeners[t] = (listeners[t] || []).filter(x => x !== f); },
    dispatch: (t, detail) => { for (const f of listeners[t] || []) f({ detail }); },
  };
  return { doc, body, corner, ops, frames: () => body.children.filter(c => c.tag === 'iframe') };
}

const CLOCK = `// clock: his Texas time in his colours
widget({
  size: [160, 96],
  every: 60,
  draw(api) {
    const t = api.now();
    return api.box({ fill: 'glass', radius: 12 }, [
      api.text(t.h + ':' + String(t.m).padStart(2, '0'), { x: 12, y: 20, size: 32, color: 'ink', part: 'face' }),
      api.text(t.daypart, { x: 12, y: 64, size: 14, color: 'accent' }),
    ]);
  },
  tap(api, part) { api.save({ taps: ((api.state && api.state.taps) || 0) + 1 }); },
});`;

function mk(page, house, more = {}) {
  const facts = [], owner = [], kids = [], errors = [], props = [], fetched = [], applied = [];
  const host = A.mountAddons({
    doc: page.doc, house: () => house, kidPage, keptLine, dpr: () => 1,
    fetch: (u) => { fetched.push(u); return Promise.resolve({ ok: false, json: async () => ({}) }); },
    apply: async (b) => { applied.push(b); return { status: 200, body: { current: {}, v: 1 } }; },
    onFact: (f) => facts.push(f), onOwner: (o) => owner.push(o), onKid: (k) => kids.push(k),
    onError: (id, e) => errors.push({ id, ...e }), onProposal: (p) => props.push(p),
    ...more,
  });
  return { host, facts, owner, kids, errors, props, fetched, applied };
}

const ON = () => ({ switches: { hands: 'on', addons: 'on', style: 'on', mind: 'awake' } });

// --- the view tree ------------------------------------------------------------------------------------------------
test('view trees: the whitelist (400 parts, inside its size, fonts from the list, colours as tokens or hex, no javascript:, paths of 64)', () => {
  const S = [160, 96];
  const many = (n) => ({ t: 'box', kids: Array.from({ length: n - 1 }, () => ({ t: 'rect', x: 1, y: 1, w: 2, h: 2 })) });
  assert.equal(VT.check(many(400), S).ok, true);
  assert.match(VT.check(many(401), S).why, /over 400 parts/);
  const t0 = Date.now();
  const huge = { t: 'box', kids: Array.from({ length: 10000 }, (_, i) => ({ t: 'text', x: 1, y: 1, text: 'n' + i })) };
  assert.equal(VT.check(huge, S).ok, false);
  let deep = { t: 'rect' };
  for (let i = 0; i < 10000; i++) deep = { t: 'box', kids: [deep] };
  assert.equal(VT.check(deep, S).ok, false);
  assert.ok(Date.now() - t0 < 500, 'refused at once, not walked');
  // inside its size
  assert.match(VT.check({ t: 'rect', x: 150, y: 0, w: 20, h: 10 }, S).why, /outside/);
  assert.match(VT.check({ t: 'text', x: -1, y: 0, text: 'x' }, S).why, /outside/);
  assert.match(VT.check({ t: 'circle', x: 5, y: 5, r: 6 }, S).why, /outside/);
  assert.match(VT.check({ t: 'box', x: 100, kids: [{ t: 'rect', x: 50, w: 20, h: 2 }] }, S).why, /outside/, 'kids sit inside their box, inside the size');
  // fonts: the list is space/fonts.json's
  const fonts = JSON.parse(readFileSync(path.join(ROOT, 'space/fonts.json'), 'utf8'));
  assert.deepEqual(VT.FONTS, ['phone', ...fonts.fonts.map(f => f.id)]);
  for (const f of VT.FONTS) assert.equal(VT.check({ t: 'text', text: 'a', font: f }, S).ok, true, f);
  assert.match(VT.check({ t: 'text', text: 'a', font: 'Comic Sans' }, S).why, /not on the list/);
  assert.match(VT.check({ t: 'text', text: 'a', font: 'url(x)' }, S).why, /not on the list/);
  // colours
  for (const c of ['wall', 'glass', 'ink', 'accent', 'accent2', 'line', '#abc', '#A0B1C2']) assert.equal(VT.check({ t: 'rect', fill: c }, S).ok, true, c);
  for (const c of ['red', 'url(#x)', 'rgb(1,2,3)', 'var(--his-wall)', '#12345', 'expression(x)']) assert.equal(VT.check({ t: 'rect', fill: c }, S).ok, false, c);
  // no javascript: anywhere, spaced or cased
  for (const s of ['javascript:alert(1)', 'JaVaScRiPt :x', 'java\u0000script:x', ' javascript\t: x']) {
    assert.match(VT.check({ t: 'text', text: s }, S).why, /javascript/, JSON.stringify(s));
  }
  assert.equal(VT.check({ t: 'rect', fill: 'javascript:x' }, S).ok, false);
  assert.equal(VT.check({ t: 'text', text: 'a', part: 'javascript:x' }, S).ok, false);
  // paths
  const pts = (n) => Array.from({ length: n }, (_, i) => [i % 160, i % 96]);
  assert.equal(VT.check({ t: 'path', points: pts(64) }, S).ok, true);
  assert.match(VT.check({ t: 'path', points: pts(65) }, S).why, /over 64 points/);
  // only known parts, only their keys
  for (const bad of [{ t: 'html', text: 'x' }, { t: 'image', id: 'x' }, { t: 'text', text: 'x', href: 'y' }, { t: 'rect', style: 'x' },
    { t: 'text', text: 'x', onclick: 'y' }, { t: '__proto__' }, null, 'box', [1], { t: 'box', kids: 'x' }]) {
    assert.equal(VT.check(bad, S).ok, false, JSON.stringify(bad));
  }
  // texts in drawing order, cleaned and cut; parts
  const r = VT.check({ t: 'row', x: 2, y: 2, kids: [{ t: 'text', text: 'one‮', part: 'a' }, { t: 'text', text: 'x'.repeat(500) }] }, [400, 96]);
  assert.equal(r.ok, true);
  assert.deepEqual(r.texts, ['one', 'x'.repeat(200)]);
  assert.deepEqual(r.parts, ['a']);
});

test('view trees: the renderer draws a checked list with canvas calls only; a tap finds its part', () => {
  const r = VT.check({ t: 'box', fill: 'glass', kids: [
    { t: 'text', x: 4, y: 4, text: 'howdy', size: 20, part: 'hi', w: 80 },
    { t: 'circle', x: 120, y: 50, r: 10, fill: '#ff0000', part: 'dot' },
    { t: 'bar', x: 4, y: 80, w: 100, h: 8, value: 0.5 },
    { t: 'line', x: 0, y: 0, x2: 10, y2: 10 },
    { t: 'path', points: [[1, 1], [20, 20], [1, 20]], closed: true, fill: 'accent' },
    ...['stripes', 'gingham', 'houndstooth', 'leopard', 'toile'].map(k => ({ t: 'pattern', kind: k, x: 0, y: 0, w: 30, h: 30, colors: ['ink', 'wall', 'accent'], angle: 45 })),
  ] }, [160, 96]);
  assert.equal(r.ok, true, r.why);
  const seen = new Set();
  const g = new Proxy({}, {
    get: (o, k) => (k in o ? o[k] : (seen.add(k), () => {})),
    set: (o, k, v) => { if (!['fillStyle', 'strokeStyle', 'lineWidth', 'font', 'textAlign', 'textBaseline', 'globalAlpha'].includes(k)) throw new Error('set ' + k); o[k] = v; return true; },
  });
  VT.draw(g, r.list, { colors: { glass: '#101010' } });
  const CANVAS = ['save', 'restore', 'scale', 'beginPath', 'roundRect', 'rect', 'fill', 'stroke', 'arc', 'moveTo', 'lineTo', 'closePath',
    'clip', 'translate', 'rotate', 'fillRect', 'fillText'];
  for (const k of seen) assert.ok(CANVAS.includes(k), 'only canvas calls: ' + String(k));
  assert.ok(seen.has('fillText'));
  assert.equal(VT.hit(r.list, 10, 10), 'hi');
  assert.equal(VT.hit(r.list, 121, 51), 'dot');
  assert.equal(VT.hit(r.list, 150, 5), null);
  // the source holds no markup sinks
  const src = readFileSync(path.join(ROOT, 'space/viewtree.js'), 'utf8') + readFileSync(path.join(ROOT, 'js/addons.js'), 'utf8') + HOST;
  assert.doesNotMatch(src, /innerHTML|outerHTML|insertAdjacentHTML|document\.write|\beval\s*\(|new\s+Function/);
});

test('KidGuard: every text of a tree joined into one and checked whole (a marker in one node, the term in another, never draws)', () => {
  const tree = { t: 'box', kids: [{ t: 'text', x: 1, y: 1, text: 'hello ' + MARK }, { t: 'text', x: 1, y: 40, text: 'later ' + TERM }] };
  const r = VT.check(tree, [160, 96]);
  // node by node, neither text alone is a stop
  assert.notEqual(kidPage(r.texts[0]), 'stop');
  assert.notEqual(kidPage(r.texts[1]), 'stop');
  calls.page.length = 0;
  assert.equal(A.kidVerdict(r.texts, { kidPage, keptLine }), 'stop');
  assert.equal(calls.page.length, 1, 'one check over the whole');
  assert.ok(calls.page[0].includes(MARK) && calls.page[0].includes(TERM));
  assert.ok(calls.page[0].includes('.\n'), 'joined with KID_JOIN');
  assert.equal(A.kidVerdict(['just ' + MARK], { kidPage, keptLine }), 'flag');
  assert.equal(A.kidVerdict(['a clock', '2:05'], { kidPage, keptLine }), null);
  assert.equal(A.kidVerdict(['', '  '], { kidPage, keptLine }), null);
  // the kept-line check while a flag is held
  assert.equal(A.kidVerdict(['some ' + TERM], { kidPage, keptLine, flagged: true }), 'stop');
  assert.equal(A.kidVerdict(['some ' + TERM], { kidPage, keptLine, flagged: false }), null);
  // minor here counts as a marker; the clock goes through
  let got = null;
  A.kidVerdict(['x'], { kidPage: (t, now, minor) => { got = [now, minor]; return null; }, now: 123, minor: true });
  assert.deepEqual(got, [123, true]);
  // no page check at all: nothing with words draws
  assert.equal(A.kidVerdict(['a clock'], { kidPage: 'none', keptLine }), 'flag');
  // strings of a proposal, keys too
  assert.deepEqual(A.stringsOf({ name: 'crop', parts: [{ [MARK]: 1 }, 'b'] }), ['name', 'crop', 'parts', MARK, 'b']);
});

test('his Texas time: the only clock an add-on gets', () => {
  const t = A.texasNow(Date.UTC(2026, 6, 4, 7, 30, 15));       // 02:30 in Texas (CDT)
  assert.deepEqual(t, { h: 2, m: 30, s: 15, day: 'Saturday', date: '2026-07-04', daypart: 'night' });
  assert.equal(A.texasNow(Date.UTC(2026, 0, 5, 18, 0, 0)).daypart, 'afternoon');   // noon CST
});

// --- the host, the frames and the page ----------------------------------------------------------------------------
test('a widget: the frame loads, his clock draws in his corner, a tap reaches it; forged messages are dropped and counted', async () => {
  const page = fakePage();
  const house = ON();
  const T = mk(page, house, { load: async () => ({ clock: { kind: 'widget', name: 'witching hour', v: 2, live: true, slot: 1 } }),
    source: async (id, v) => (id === 'clock' && v === 2 ? CLOCK : null) });
  await T.host.refresh();
  await until(() => page.ops.some(o => o.startsWith('text:')), 8000, 'the clock drew');
  assert.equal(page.frames().length, 1);
  const fr = page.frames()[0];
  assert.equal(fr.attrs.sandbox, 'allow-scripts', 'sandboxed: scripts only');
  assert.equal(fr.attrs.allow, '');
  assert.equal(fr.src, '/addon/host.html');
  assert.ok(fr.hidden);
  assert.equal(page.corner.children.length, 1, 'one canvas in his corner');
  assert.ok(page.ops.includes('text:night') || page.ops.some(o => /^text:(morning|afternoon|evening|night)$/.test(o)));
  // the owner taps his clock: the tap reaches it (its state counts), and he gets the fact once an hour
  const f = T.host.frames.get('w:clock');
  page.corner.children[0].click(20, 30);
  await until(() => T.host.states.get('clock'), 3000, 'the tap saved state');
  assert.deepEqual(JSON.parse(T.host.states.get('clock')), { taps: 1 });
  assert.deepEqual(T.facts, [{ key: 'addon_tapped', fills: { kind: 'widget', name: 'witching hour' } }]);
  await wait(50);
  page.corner.children[0].click(20, 30);
  await until(() => JSON.parse(T.host.states.get('clock')).taps === 2, 3000);
  assert.equal(T.facts.length, 1, 'once an hour');
  // forged message types from the frame are dropped and counted; an answer nobody asked for too
  const d0 = T.host.dropped;
  for (const m of [{ type: 'eval', code: 'x' }, { type: 'navigate' }, 'draw', null, [1], { type: 'draw', tree: { t: 'rect' } }]) f._msg(m);
  assert.equal(T.host.dropped, d0 + 6);
  assert.deepEqual(T.fetched, [], 'no network from his add-ons');
  T.host.removeAll();
});

test('the switches: Hands off or Add-ons off removes every frame in the same tick; a pause takes the Try frame and the theme, his widgets stay', async () => {
  const page = fakePage();
  const house = ON();
  const idx = { clock: { kind: 'widget', name: 'clock', v: 1, live: true, slot: 1 }, two: { kind: 'widget', name: 'two', v: 1, live: true, slot: 2 },
    night: { kind: 'theme', name: 'after midnight', v: 1, live: true } };
  const code = { clock: CLOCK, two: CLOCK, night: 'theme({ every: 60, style(api) { return { accent: api.now().h < 5 ? "oxblood" : "aqua" }; } });' };
  const T = mk(page, house, { load: async () => idx, source: async (id) => code[id] });
  await T.host.refresh();
  await until(() => T.applied.length === 1 && page.corner.children.length === 2, 8000, 'two widgets and the theme');
  assert.deepEqual(T.applied[0].by, 'theme:night');
  assert.deepEqual(T.applied[0].theme, 'night');
  assert.ok(['oxblood', 'aqua'].includes(T.applied[0].change.accent));
  await T.host.tryRun({ code: CLOCK, kind: 'widget', name: 'clock copy' });
  assert.equal(page.frames().length, 4);
  // His mind paused: the Try frame and the theme go at once; the widgets keep drawing
  house.switches.mind = 'paused';
  page.doc.dispatch('his:switch', { key: 'mind', value: 'paused' });
  assert.deepEqual([...T.host.frames.keys()].sort(), ['w:clock', 'w:two']);
  assert.equal(page.frames().length, 2);
  assert.deepEqual(await T.host.tryRun({ code: CLOCK, kind: 'widget' }), { refused: 'paused' });
  // awake again: the theme comes back
  house.switches.mind = 'awake';
  page.doc.dispatch('his:switch', { key: 'mind', value: 'awake' });
  await until(() => T.host.frames.has('theme'), 3000, 'the theme back');
  // Hands off: every frame and canvas gone in the same tick
  const frames = page.frames();
  house.switches.hands = 'off';
  page.doc.dispatch('his:switch', { key: 'hands', value: 'off' });
  assert.equal(T.host.frames.size, 0);
  assert.equal(page.frames().length, 0);
  assert.equal(page.corner.children.length, 0);
  assert.ok(frames.every(fr => fr.gone));
  // on again, then Add-ons off: the same
  house.switches.hands = 'on';
  page.doc.dispatch('his:switch', { key: 'hands', value: 'on' });
  await until(() => page.corner.children.length === 2, 8000, 'back on');
  house.switches.addons = 'off';
  page.doc.dispatch('his:switch', { key: 'addons', value: 'off' });
  assert.equal(page.frames().length, 0);
  assert.equal(page.corner.children.length, 0);
  // a refresh that was in flight lands after the switch went off: nothing mounts
  house.switches.addons = 'on';
  const p = T.host.refresh();
  house.switches.addons = 'off';
  page.doc.dispatch('his:switch', { key: 'addons', value: 'off' });
  await p;
  await wait(100);
  assert.equal(page.frames().length, 0);
  // His style off: the theme frame stays, it stops applying
  assert.equal(T.host.themeMayApply(), false);
});

test('a draw that misses 200 ms: the frame goes (addon_froze); three in an hour hold it for the hour', async () => {
  const page = fakePage({ silent: true });
  const house = ON();
  let clock = 1_000_000;
  const later = [];
  const T = mk(page, house, {
    now: () => clock,
    load: async () => ({ slow: { kind: 'widget', name: 'slow one', v: 1, live: true, slot: 1 } }),
    source: async () => CLOCK,
    timers: { set: (f, ms) => { const t = setTimeout(() => { if (ms <= 8000) f(); else later.push(f); }, Math.min(ms, 220)); return t; },
      clear: (t) => clearTimeout(t), every: () => 0, stop: () => {} },
  });
  for (let i = 1; i <= 3; i++) {
    await T.host.refresh();
    await until(() => T.host.frames.size === 0, 3000, 'removed ' + i);
    assert.equal(page.frames().length, 0);
    assert.deepEqual(T.facts.at(-1), { key: 'addon_froze', fills: { kind: 'widget', name: 'slow one' } });
    clock += 60_000;
  }
  assert.equal(T.facts.length, 3);
  assert.deepEqual(T.host.stats().held, ['slow']);
  await T.host.refresh();
  await wait(50);
  assert.equal(page.frames().length, 0, 'held for the hour');
  clock += 3600e3;
  await T.host.refresh();
  assert.equal(page.frames().length, 1, 'back after the hour');
  T.host.removeAll();
});

test('his code\'s limits: a busy loop is interrupted and the frame answers again; a memory hog is stopped; three hits hold it', async () => {
  const page = fakePage();
  const T = mk(page, ON());
  let r = await T.host.tryRun({ code: 'widget({ draw(api) { for (;;) {} } });', kind: 'widget' });
  assert.equal(r.error.why, 'slow');
  r = await T.host.tryRun({ code: 'widget({ draw(api) { let s = "x"; for (;;) s = s + s; } });', kind: 'widget' });
  assert.equal(r.error.why, 'memory');
  r = await T.host.tryRun({ code: 'widget({ draw(api) { return api.text("x".repeat(8 * 1024 * 1024)); } });', kind: 'widget' });
  assert.equal(r.error.why, 'memory');
  r = await T.host.tryRun({ code: 'widget({ draw: function f(api) { return f(api); } });', kind: 'widget' });
  assert.ok(['stack', 'memory'].includes(r.error.why), r.error.why);
  // the same frame answers after a busy loop: his tap draws again
  r = await T.host.tryRun({ code: 'let n = 0;\nwidget({ draw(api) { if (n++ === 1) for (;;) {} return api.text("n" + n, { x: 2, y: 2 }); }, tap() {} });', kind: 'widget' });
  assert.equal(r.list[0].text, 'n1');
  assert.equal((await T.host.tapTry('x')).error.why, 'slow');
  assert.equal((await T.host.tapTry('x')).list[0].text, 'n3');
  // nothing outside the engine reaches in: no fetch, timers, clock, page or storage in there
  r = await T.host.tryRun({ code: `widget({ draw(api) { return api.text([typeof fetch, typeof XMLHttpRequest, typeof WebSocket, typeof EventSource,
    typeof RTCPeerConnection, typeof navigator, typeof Image, typeof setTimeout, typeof Date, typeof document, typeof window, typeof top,
    typeof parent, typeof localStorage, typeof indexedDB, typeof postMessage, typeof importScripts, typeof require].join(" "), { x: 1, y: 1 }); } });`, kind: 'widget' });
  assert.equal(r.list[0].text, Array(18).fill('undefined').join(' '));
  // errors come back as one plain line with the line of his code where the engine gives it
  r = await T.host.tryRun({ code: 'widget({ draw(api) { return 1; } });\nnope.x;', kind: 'widget' });
  assert.deepEqual([r.error.line, r.error.why], [2, 'unset']);
  r = await T.host.tryRun({ code: 'widget({\n  draw(api) {\n    return (;\n  } });', kind: 'widget' });
  assert.deepEqual([r.error.line, r.error.why], [3, 'syntax']);
  r = await T.host.tryRun({ code: 'tool({ draw(api) { return 1; } });', kind: 'widget' });
  assert.equal(r.error.why, 'kind', 'saved as one kind, written as another');
  T.host.removeAll();
  // a widget in his corner whose draw runs past its time: three hits in the hour hold it for the hour
  const W = mk(page, ON(), {
    load: async () => ({ loop: { kind: 'widget', name: 'loop', v: 1, live: true, slot: 1 } }),
    source: async () => 'widget({ every: 3600, draw(api) { for (;;) {} } });',
  });
  await W.host.refresh();
  await until(() => (W.host.hits.get('loop') || []).length === 1, 3000, 'first hit');
  assert.equal(W.host.frames.size, 1, 'one hit: it stays');
  await W.host.frames.get('w:loop').draw();
  assert.deepEqual(W.host.stats().held, []);
  await W.host.frames.get('w:loop').draw();
  assert.deepEqual(W.host.stats().held, ['loop']);
  assert.equal(W.host.frames.size, 0);
  assert.deepEqual(W.errors.map(e => e.why), ['slow', 'slow', 'slow']);
  W.host.removeAll();
});

test('the maker: api.garment and api.print are proposals only (one event each; refused past the limit or not plain data; none while paused or off; KidGuard on their words)', async () => {
  const page = fakePage();
  const house = ON();
  const T = mk(page, house);
  const GDEF = { name: 'crop anything', base: 'tee', length: 0.6, studs: [{ at: 'hem', every: 2 }] };
  const prop = (call) => `widget({ draw(api) { const r = ${call}; return api.text(JSON.stringify(r), { x: 1, y: 1 }); } });`;
  let r = await T.host.tryRun({ code: prop(`api.garment(${JSON.stringify(GDEF)})`), kind: 'widget', id: 'cropper' });
  assert.deepEqual(JSON.parse(r.list[0].text), { ok: true, id: 'garment-1' });
  assert.deepEqual(T.props, [{ type: 'proposal', kind: 'garment', from: 'cropper', def: GDEF }]);
  r = await T.host.tryRun({ code: prop('api.print({ kind: "gingham", colors: ["oxblood", "bone"], scale: 12 })'), kind: 'widget', id: 'printer' });
  assert.equal(JSON.parse(r.list[0].text).ok, true);
  assert.deepEqual(T.props[1], { type: 'proposal', kind: 'print', from: 'printer', def: { kind: 'gingham', colors: ['oxblood', 'bone'], scale: 12 } });
  assert.equal(T.host.proposals().length, 2);
  // past the limit, or not plain data: {ok: false, why}, no event
  for (const bad of ['{ big: "x".repeat(17000) }', '{ f: function () {} }', '{ n: NaN }', '{ d: undefined }', '(() => { const o = {}; o.o = o; return o; })()', 'new Map()']) {
    for (const call of ['api.garment', 'api.print']) {
      r = await T.host.tryRun({ code: prop(`${call}(${bad})`), kind: 'widget' });
      const got = JSON.parse(r.list[0].text);
      assert.equal(got.ok, false, call + bad);
      assert.match(got.why, /plain data|over 16 KB/);
    }
  }
  assert.equal(T.props.length, 2);
  // paused: no event (the Try frame can't run then; a widget in his corner keeps drawing, its proposals are dropped)
  const W = `widget({ every: 1, draw(api) { api.garment({ name: "x" }); return api.text("w", { x: 1, y: 1 }); } });`;
  const T2 = mk(page, house, { load: async () => ({ w: { kind: 'widget', name: 'w', v: 1, live: true, slot: 1 } }), source: async () => W });
  house.switches.mind = 'paused';
  await T2.host.refresh();
  await until(() => page.ops.includes('text:w'), 8000, 'the widget drew while paused');
  assert.equal(T2.props.length, 0);
  house.switches.mind = 'awake';
  T2.host.removeAll();
  // KidGuard on the words inside them: a marker and the term -> the stop outcome; a marker alone -> refused, stopped
  r = await T.host.tryRun({ code: prop(`api.garment({ name: "${MARK}", note: "${TERM}" })`), kind: 'widget', id: 'bad' });
  assert.deepEqual(T.kids, [{ outcome: 'stop', where: 'addon', id: 'bad' }]);
  assert.equal(T.props.length, 2);
  r = await T.host.tryRun({ code: prop(`api.print({ name: "${MARK}" })`), kind: 'widget', id: 'odd' });
  assert.deepEqual(T.owner.at(-1), { kind: 'kid_flag', id: 'odd', name: 'try', category: 'minor' });
  assert.equal(T.props.length, 2);
  // no file, no network: nothing was fetched for any of it
  assert.deepEqual(T.fetched, []);
  // add-ons off: nothing runs, so nothing is proposed
  house.switches.addons = 'off';
  assert.deepEqual(await T.host.tryRun({ code: prop('api.garment({ a: 1 })'), kind: 'widget' }), { refused: 'off' });
  assert.equal(T.props.length, 2);
  T.host.removeAll();
});

test('KidGuard on the page: a marker in one node and the term in another never draw; the add-on stops; a flag tells the owner the category', async () => {
  const page = fakePage();
  const house = ON();
  const both = `widget({ draw(api) { return api.box({}, [api.text("a ${MARK}", { x: 1, y: 1 }), api.text("b ${TERM}", { x: 1, y: 50 })]); } });`;
  const T = mk(page, house, { load: async () => ({ bad: { kind: 'widget', name: 'bad', v: 1, live: true, slot: 1 } }), source: async () => both });
  await T.host.refresh();
  await until(() => T.kids.length === 1, 8000, 'the stop');
  assert.deepEqual(T.kids, [{ outcome: 'stop', where: 'addon', id: 'bad' }]);
  assert.equal(page.ops.filter(o => o.startsWith('text:')).length, 0, 'nothing of it drew');
  assert.equal(page.frames().length, 0);
  await T.host.refresh();
  assert.equal(page.frames().length, 0, 'stopped for this page\'s life');
  // his code with the words in it never runs at all
  const T2 = mk(page, house);
  assert.deepEqual(await T2.host.tryRun({ code: `// ${MARK} ${TERM}\nwidget({ draw(api) { return api.text("x"); } });`, kind: 'widget' }), { refused: 'kid' });
  assert.equal(T2.kids.length, 1);
  // a flag: refused, stopped, the owner told the category (no words)
  const T3 = mk(page, house);
  await T3.host.tryRun({ code: `widget({ draw(api) { return api.text("${MARK}", { x: 1, y: 1 }); } });`, kind: 'widget', id: 'flagged', name: 'odd one' });
  assert.deepEqual(T3.owner, [{ kind: 'kid_flag', id: 'flagged', name: 'odd one', category: 'minor' }]);
  assert.equal(T3.kids.length, 0);
  assert.equal(page.ops.filter(o => o.startsWith('text:')).length, 0);
  // without a callback, a stop reaches the server's own stop through /api/kid (where: addon), never an owner route
  const fetched = [];
  const T4 = A.mountAddons({ doc: page.doc, house: () => house, kidPage, keptLine,
    fetch: (u, init) => { fetched.push([u, init && init.body]); return Promise.resolve({ ok: true }); } });
  await T4.tryRun({ code: `widget({ draw(api) { return api.text("${MARK} ${TERM}"); } });`, kind: 'widget' });
  assert.deepEqual(fetched, [['/api/kid', '{"where":"addon"}']]);
});

test('a theme: its output goes to the style route as theme:<id>, only while Hands, Add-ons and His style are on and he is awake', async () => {
  const page = fakePage();
  const house = ON();
  const T = mk(page, house, { load: async () => ({ night: { kind: 'theme', name: 'after midnight', v: 3, live: true } }),
    source: async () => 'theme({ every: 5, style(api) { return { wall: "tar", accent: "Gulf teal" }; } });' });
  await T.host.refresh();
  await until(() => T.applied.length === 1, 8000, 'one apply');
  assert.deepEqual(T.applied, [{ change: { wall: 'tar', accent: 'Gulf teal' }, by: 'theme:night', theme: 'night' }]);
  const f = T.host.frames.get('theme');
  assert.equal(f.every, 60, 'a theme runs at most once a minute');
  // once a minute at most
  await f.draw();
  assert.equal(T.applied.length, 1);
  // His style off: nothing applied
  house.switches.style = 'off';
  f.appliedAt = 0;
  await f.draw();
  assert.equal(T.applied.length, 1);
  house.switches.style = 'on';
  // a theme that gives back words KidGuard stops never reaches the route
  const T2 = mk(page, house, { load: async () => ({ t2: { kind: 'theme', name: 't2', v: 1, live: true } }),
    source: async () => `theme({ style(api) { return { names: { room: "${MARK} ${TERM}" } }; } });` });
  await T2.host.refresh();
  await until(() => T2.kids.length === 1, 8000, 'the stop');
  assert.equal(T2.applied.length, 0);
  T.host.removeAll();
  T2.host.removeAll();
});

test('SSE addons: the owner\'s change reaches the page (its fact for him, the new index)', async () => {
  const page = fakePage();
  const house = ON();
  const T = mk(page, house, { source: async () => CLOCK, load: async () => ({}) });
  page.doc.dispatch('his:sse', { event: 'addons', data: { index: { c: { kind: 'widget', name: 'c', v: 1, live: true, slot: 1 } },
    fact: { key: 'addon_ok', fills: { kind: 'widget', name: 'c' } } } });
  assert.deepEqual(T.facts, [{ key: 'addon_ok', fills: { kind: 'widget', name: 'c' } }]);
  await until(() => page.frames().length === 1, 3000, 'mounted');
  page.doc.dispatch('his:sse', { event: 'addons', data: { index: { c: { kind: 'widget', name: 'c', v: 1, live: false, slot: 1 } },
    fact: { key: 'addon_off', fills: { kind: 'widget', name: 'c' } } } });
  await until(() => page.frames().length === 0, 3000, 'taken down');
  page.doc.dispatch('his:sse', { event: 'style', data: {} });
  assert.equal(T.facts.length, 2);
  T.host.unlisten();
});

test('the host and its files: one classic script each, nothing of his reaches the page, no owner route named', () => {
  const html = readFileSync(path.join(ROOT, 'addon/host.html'), 'utf8');
  assert.deepEqual([...html.matchAll(/<script[^>]*>/g)].map(m => m[0]),
    ['<script src="/vendor/quickjs/quickjs.js">', '<script src="/addon/host.js">']);
  assert.doesNotMatch(html, /style=|<style|on\w+=/);
  // the vendored engine: a licence, the sources, no source map, no network call in it
  const files = readdirSync(path.join(ROOT, 'vendor/quickjs')).sort();
  assert.deepEqual(files, ['LICENSE.txt', 'SOURCES.txt', 'quickjs.js']);
  assert.match(readFileSync(path.join(ROOT, 'vendor/quickjs/LICENSE.txt'), 'utf8'), /MIT License[\s\S]*Fabrice Bellard/);
  assert.doesNotMatch(QJS, /\bfetch\(|sourceMappingURL/);
  // the host's limits are the design's
  for (const re of [/MEMORY = 4 \* 1024 \* 1024/, /STACK = 256 \* 1024/, /CALL_MS = 15;/, /CODE_MAX = 16 \* 1024/, /STATE_MAX = 8 \* 1024/]) assert.match(HOST, re);
  assert.equal(A.LIMITS.drawMs, 200);
  assert.equal(A.LIMITS.corner, 3);
  assert.deepEqual(A.FROM_FRAME, ['loaded', 'draw', 'state', 'proposal', 'tell', 'error']);
});
