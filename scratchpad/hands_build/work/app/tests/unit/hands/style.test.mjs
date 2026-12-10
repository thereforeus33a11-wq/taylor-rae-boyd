// His style on the page (js/style.js, css/his.css; H6): the readout's words, the tokens (only under body[data-his],
// read only by his selectors), plain at once, Readable captions holding a bad pair back, the shared contrast vectors,
// and his:switch with Hands off and with His style off each putting the page back to plain in the same tick.
//   node --test tests/unit/hands/style.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import * as S from '../../../js/style.js';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(HERE, '../../..');
const read = (...p) => readFileSync(path.join(ROOT, ...p), 'utf8');
const T = S.makeTables(JSON.parse(read('space/chips.json')), JSON.parse(read('space/fonts.json')));

const PLAIN = {
  v: 0, held: false, wall: 'fog', glass: 'smoke', ink: 'chalk', accent: 'aqua', accent2: 'peach', line: 'steel',
  fonts: { caption: 'phone', card: 'phone', corner: 'phone' },
  finish: { radius: 16, blur: 10, border: 'none', shadow: 'none', grain: 'none' },
  room: { kind: 'solid', stops: [], angle: 180, pattern: null, blur: 0, dim: 0 }, stickers: [],
  corner: { side: 'right', size: 'small', widgets: [] },
  layout: { captionPos: 'bottom', captionSize: 19, cardSide: 'right', framing: null },
  names: { room: 'Room', start: 'Start', closet: 'Closet', workshop: 'Workshop', phone: 'Phone', phoneName: 'Phone', widgets: {} },
  phone: { case: 'plain', keyboard: 'plain', thumb: 'aqua' },
};
const his = (over) => ({ ...structuredClone(PLAIN), v: 3, ...over });

// a page as small as style.js needs: body (attributes, inline style), the theme-color meta, events on the document
class Style { constructor() { this.m = new Map(); } setProperty(k, v) { this.m.set(k, String(v)); } removeProperty(k) { this.m.delete(k); } getPropertyValue(k) { return this.m.get(k) || ''; } }
class El {
  constructor(tag) { this.tagName = tag; this.attrs = new Map(); this.style = new Style(); this.children = []; this.id = ''; }
  setAttribute(k, v) { this.attrs.set(k, String(v)); if (k === 'id') this.id = String(v); }
  getAttribute(k) { return this.attrs.has(k) ? this.attrs.get(k) : null; }
  removeAttribute(k) { this.attrs.delete(k); }
  get firstChild() { return this.children[0] || null; }
  insertBefore(el, ref) { const i = ref ? this.children.indexOf(ref) : -1; if (i < 0) this.children.push(el); else this.children.splice(i, 0, el); return el; }
}
class Doc extends EventTarget {
  constructor() { super(); this.body = new El('body'); this.meta = new El('meta'); this.meta.setAttribute('content', '#c9c9cc'); this.body.insertBefore(new El('canvas'), null); }
  querySelector(sel) { return sel === 'meta[name="theme-color"]' ? this.meta : null; }
  getElementById(id) { return this.body.children.find(c => c.id === id) || null; }
  createElement(tag) { return new El(tag); }
}
const hisProps = (d) => [...d.body.style.m.keys()].filter(k => k.startsWith('--his-'));
const isPlain = (d) => d.body.getAttribute('data-his') === null && hisProps(d).length === 0 &&
  [...d.body.attrs.keys()].every(k => !k.startsWith('data-his')) && d.meta.getAttribute('content') === '#c9c9cc';
const flip = (d, key, value) => d.dispatchEvent(new CustomEvent('his:switch', { detail: { key, value } }));
const tick = () => new Promise(r => setTimeout(r, 0));

test('the readout says what his room looks like, in words', () => {
  assert.equal(S.readout(PLAIN, T), "Your room now: fog walls, smoke glass, aqua accent, the phone's own type.");
  assert.equal(S.readout(his({ wall: 'oxblood' }), T), "Your room now: oxblood walls, smoke glass, aqua accent, the phone's own type.");
  assert.equal(S.readout(his({ wall: 'oxblood', glass: 'bone', accent: 'dusty rose', fonts: { caption: 'lora', card: 'phone', corner: 'phone' }, finish: { ...PLAIN.finish, border: 'stitched' } }), T),
    "Your room now: oxblood walls, bone glass, dusty rose accent, a plain book serif on your captions, the phone's own type on your phone card and corner, stitched edges.");
  assert.equal(S.readout(his({ wall: '#4a0f17', accent: '#4b1017', fonts: { caption: 'rye', card: 'rye', corner: 'rye' } }), T),
    'Your room now: oxblood walls, smoke glass, accent near oxblood, a Western poster face.', 'an exact chip colour reads by its name, another by the nearest');
  assert.equal(S.readout(his({ wall: 'gulf TEAL' }), T).split(',')[0], 'Your room now: Gulf teal walls');
  for (const f of JSON.parse(read('space/fonts.json')).fonts) {
    const line = S.readout(his({ fonts: { caption: f.id, card: f.id, corner: f.id } }), T);
    assert.ok(line.endsWith(`, ${f.says}.`), line);
    assert.ok(!/\[|\]|\d/.test(f.says), f.says);
  }
});

test('tokens: plain values, his values, the caption floor holding a bad pair back', () => {
  const t = S.tokens(PLAIN, T);
  assert.deepEqual(Object.keys(t.props).sort(), [...S.TOKENS].sort());
  assert.equal(t.props['--his-wall'], '#c9c9cc');
  assert.equal(t.props['--his-glass'], `rgba(22, 24, 30, ${S.GLASS_ALPHA})`);
  assert.equal(t.props['--his-caption-size'], '19px');
  assert.equal(t.data.hisCaption, 'his');
  assert.deepEqual(t.fonts, []);
  const t2 = S.tokens(his({ wall: 'oxblood', fonts: { caption: 'lora', card: 'rye', corner: 'lora' }, finish: { radius: 0, blur: 20, border: 'double', shadow: 'hard', grain: 'light' }, layout: { ...PLAIN.layout, captionSize: 26, captionPos: 'middle', cardSide: 'left' }, corner: { side: 'left', size: 'large', widgets: [] } }), T);
  assert.equal(t2.props['--his-wall'], '#4a0f17');
  assert.equal(t2.props['--his-font-caption'], '"his-lora", serif');
  assert.equal(t2.props['--his-font-card'], '"his-rye", serif');
  assert.deepEqual(t2.fonts.sort(), ['lora', 'rye']);
  assert.equal(t2.props['--his-border'], '3px double #c3c7cf');
  assert.equal(t2.props['--his-shadow'], '4px 4px 0 #c3c7cf');
  assert.equal(t2.props['--his-radius'], '0px');
  assert.equal(t2.props['--his-caption-size'], '26px');
  assert.deepEqual({ ...t2.data, his: undefined }, { his: undefined, hisCaption: 'his', hisCaptionPos: 'middle', hisCardSide: 'left', hisCornerSide: 'left', hisCornerSize: 'large' });
  assert.equal(t2.data.his, '3');
  // saved while Readable captions was off: ash on fog, 14 px
  const bad = his({ ink: 'ash', glass: 'fog', layout: { ...PLAIN.layout, captionSize: 14 } });
  const on = S.tokens(bad, T, { floor: true }), off = S.tokens(bad, T, { floor: false });
  assert.equal(on.data.hisCaption, 'plain');
  assert.equal(on.props['--his-caption-size'], '19px');
  assert.equal(off.data.hisCaption, 'his');
  assert.equal(off.props['--his-caption-size'], '14px');
  // rooms
  assert.equal(S.tokens(his({ room: { ...PLAIN.room, kind: 'gradient', stops: ['tar', 'bone'], angle: 90 } }), T).props['--his-room'], 'linear-gradient(90deg, #121212, #e8dfcc)');
  for (const kind of ['stripes', 'gingham', 'houndstooth', 'leopard', 'toile']) {
    const r = S.tokens(his({ room: { ...PLAIN.room, kind: 'pattern', pattern: { kind, colors: ['tar', 'bone'], scale: 24, angle: 45 }, dim: 30 } }), T).props['--his-room'];
    assert.ok(r.startsWith('linear-gradient(rgba(0, 0, 0, 0.3)') && r.includes('#121212') && (r.includes('#e8dfcc') || r.includes('rgba(232, 223, 204, 0.5)')), r);
  }
  // nothing of his text reaches a token: an unknown value reads as plain's
  const odd = S.tokens(his({ wall: 'url(x)', ink: 'red;}', fonts: { caption: '../x', card: 'x', corner: 'y' }, finish: { radius: 'calc(1px)', border: '1px solid red' } }), T);
  assert.equal(odd.props['--his-wall'], '#c9c9cc');
  assert.equal(odd.props['--his-ink'], '#f3f4f6');
  assert.equal(odd.props['--his-font-caption'], S.tokens(PLAIN, T).props['--his-font-caption']);
  assert.equal(odd.props['--his-radius'], '16px');
  assert.equal(odd.props['--his-border'], '0 solid transparent');
});

test('the shared contrast vectors give the same answers here as in hands/style.py', () => {
  const fx = JSON.parse(read('tests/unit/hands/fixtures/style_contrast_vectors.json'));
  assert.equal(fx.glassAlpha, S.GLASS_ALPHA);
  assert.equal(fx.floor, S.FLOOR_RATIO);
  assert.ok(fx.vectors.length >= 50);
  for (const v of fx.vectors) {
    const ink = S.hexOf(v.ink, T), glass = S.hexOf(v.glass, T);
    assert.equal(S.over(glass, S.GLASS_ALPHA, '#ffffff'), v.overWhite);
    assert.equal(S.over(glass, S.GLASS_ALPHA, '#000000'), v.overBlack);
    assert.ok(Math.abs(S.captionContrast(ink, glass) - v.ratio) < 1e-3, JSON.stringify(v));
    assert.equal(S.captionReadable({ ink: v.ink, glass: v.glass }, T), v.readable, JSON.stringify(v));
  }
  assert.ok(Math.abs(S.contrast('#ffffff', '#000000') - 21) < 1e-9);
});

test('applyStyle sets his tokens and data-his; plainStyle takes all of it off and gives the top bar back', () => {
  const d = new Doc();
  const house = { switches: { hands: 'on', style: 'on' }, hands: { topTint: 'on' } };
  S.applyStyle(his({ wall: 'oxblood' }), { doc: d, tables: T, house });
  assert.equal(d.body.getAttribute('data-his'), '3');
  assert.equal(d.body.style.getPropertyValue('--his-wall'), '#4a0f17');
  assert.equal(d.meta.getAttribute('content'), '#4a0f17');
  assert.deepEqual(hisProps(d).sort(), [...S.TOKENS].sort());
  S.applyStyle(his({ wall: 'pine' }), { doc: d, tables: T, house: { ...house, hands: { topTint: 'off' } } });
  assert.equal(d.meta.getAttribute('content'), '#c9c9cc', 'top tint off: the bar keeps its own colour');
  S.applyStyle(his({ wall: 'pine' }), { doc: d, tables: T, house: { ...house, hands: {} } });
  assert.equal(d.meta.getAttribute('content'), '#c9c9cc', 'missing reads off');
  S.applyStyle(his({ wall: 'pine' }), { doc: d, tables: T, house });
  S.plainStyle(d);
  assert.ok(isPlain(d));
  // Readable captions on (missing reads ON) holds a bad pair back; the owner switched it off: his pair shows
  const bad = his({ ink: 'ash', glass: 'fog' });
  S.applyStyle(bad, { doc: d, tables: T, house });
  assert.equal(d.body.getAttribute('data-his-caption'), 'plain');
  S.applyStyle(bad, { doc: d, tables: T, house: { ...house, safety: { captionFloor: 'off' } } });
  assert.equal(d.body.getAttribute('data-his-caption'), 'his');
  S.plainStyle(d);
  assert.ok(isPlain(d));
});

test('his:switch: Hands off and His style off each plain the page in the same tick; a pause leaves it', async () => {
  for (const key of ['hands', 'style']) {
    const d = new Doc();
    const house = { switches: { hands: 'on', style: 'on', mind: 'awake' }, hands: { topTint: 'on' } };
    let loads = 0;
    const m = S.mountStyle({ doc: d, tables: T, house: () => house, load: async () => { loads++; return his({ wall: 'oxblood' }); } });
    await tick(); await tick();
    assert.equal(loads, 1);
    assert.equal(d.body.getAttribute('data-his'), '3');
    assert.ok(d.getElementById('room'), 'the room layer sits behind the canvas');
    assert.equal(d.body.children[0].id, 'room');
    flip(d, 'mind', 'paused');
    flip(d, 'screen', 'off');
    assert.equal(d.body.getAttribute('data-his'), '3', 'a pause or His screen off leaves his room as it is');
    flip(d, key, 'off');
    assert.ok(isPlain(d), `${key} off: plain in the same tick`);
    // an SSE style event while it is off changes nothing
    d.dispatchEvent(new CustomEvent('his:sse', { detail: { event: 'style', data: { current: his({ wall: 'pine' }) } } }));
    assert.ok(isPlain(d));
    house.switches[key] = 'off';
    flip(d, key, 'on');
    house.switches[key] = 'on';
    await tick(); await tick();
    assert.equal(loads, 2, 'back on: his current style from the server');
    assert.equal(d.body.style.getPropertyValue('--his-wall'), '#4a0f17');
    d.dispatchEvent(new CustomEvent('his:sse', { detail: { event: 'style', data: { current: his({ v: 4, wall: 'pine' }) } } }));
    assert.equal(d.body.style.getPropertyValue('--his-wall'), '#1f4a35', 'the SSE style event applies at once');
    assert.equal(d.body.getAttribute('data-his'), '4');
    m.stop();
    flip(d, key, 'off');
    assert.equal(d.body.getAttribute('data-his'), '4', 'stopped: no longer listening');
    S.plainStyle(d);
  }
});

test('a switch going off while his style is on its way keeps the page plain', async () => {
  const d = new Doc();
  const house = { switches: { hands: 'on', style: 'on' } };
  let release;
  const gate = new Promise(r => { release = r; });
  S.mountStyle({ doc: d, tables: T, house: () => house, load: () => gate.then(() => his({ wall: 'oxblood' })) });
  flip(d, 'hands', 'off');
  release();
  await tick(); await tick(); await tick();
  assert.ok(isPlain(d));
  // with only one of the two on, nothing is asked of the server
  const d2 = new Doc();
  let asked = 0;
  S.mountStyle({ doc: d2, tables: T, house: () => ({ switches: { hands: 'on' } }), load: async () => { asked++; return his({}); } });
  flip(d2, 'hands', 'on');
  await tick();
  assert.equal(asked, 0);
  assert.ok(isPlain(d2), 'missing His style reads off');
});

test('his tokens live only under body[data-his] and only his selectors read them', () => {
  const css = read('css/his.css').replace(/\/\*[\s\S]*?\*\//g, '');
  const rules = [...css.matchAll(/([^{}]+)\{([^}]*)\}/g)].map(m => ({ sel: m[1].trim(), body: m[2] }));
  assert.ok(rules.length >= 8);
  const allowedIds = new Set(['his-card', 'his-corner', 'room', 'his-caption']);
  const allowedClasses = new Set(['his-glass', 'his-caption']);
  for (const r of rules) {
    for (const sel of r.sel.split(/,(?![^(]*\))/).map(s => s.trim())) {
      if (sel === '#room') { assert.equal(r.body.trim(), 'display: none;'); continue; }
      assert.ok(sel.startsWith('body[data-his]'), sel);
      for (const [, id] of sel.matchAll(/#([\w-]+)/g)) assert.ok(allowedIds.has(id), `${sel}: #${id}`);
      for (const [, cl] of sel.matchAll(/\.([\w-]+)/g)) assert.ok(allowedClasses.has(cl), `${sel}: .${cl}`);
    }
    assert.ok(!/--his-[\w-]+\s*:/.test(r.body), 'his tokens are set by js/style.js, never declared here');
    for (const [, v] of r.body.matchAll(/var\((--[\w-]+)/g)) assert.ok(S.TOKENS.includes(v), v);
    assert.ok(!/url\(|@import|expression/i.test(r.body), r.body);
  }
  assert.ok(!/@import|@font-face/.test(css));
  // the owner's sheets never read his tokens
  for (const f of ['css/app.css', 'css/perms.css']) assert.ok(!read(f).includes('--his-'), f);
  // the owner's surfaces: no id of index.html other than his is named in his.css
  const ids = new Set([...read('index.html').matchAll(/\bid="([\w-]+)"/g)].map(m => m[1]));
  for (const id of ['top', 'bar', 'menu', 'mic', 'text', 'camBtn', 'caption']) assert.ok(ids.has(id), id);
  for (const id of ids) if (!allowedIds.has(id)) assert.ok(!new RegExp(`#${id}\\b`).test(css), `#${id} in his.css`);
  for (const word of ['settings', 'setup', 'halt', 'forget', 'builder', 'tray', 'toast', 'sheet']) assert.ok(!css.toLowerCase().includes(word), word);
});

test('js/style.js writes no markup and names no owner route', () => {
  const src = read('js/style.js');
  for (const bad of ['innerHTML', 'outerHTML', 'insertAdjacentHTML', 'document.write', 'eval(', 'new Function', '/api/style/owner', '/api/house']) {
    assert.ok(!src.includes(bad), bad);
  }
  assert.ok(!/^\s*(document|window)\./m.test(src.split('\n').filter(l => !l.trim().startsWith('//')).join('\n').replace(/function[\s\S]*$/, '')), 'no DOM at the top');
});
