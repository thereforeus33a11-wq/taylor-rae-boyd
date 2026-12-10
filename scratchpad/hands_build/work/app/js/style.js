// His style on the app page (hands slice 1, H6): his tokens under body[data-his], read only by his selectors in
// css/his.css, so nothing of his reaches the owner's controls. No CSS of his ever runs: the server stores chip names,
// #rrggbb, font ids and choices (hands/style.py validate_style), and this file turns them into token values.
//
// applyStyle(current)  sets body.dataset.his and the --his-* tokens, loads the fonts he picked (FontFace, from
//                      /vendor/fonts/), tints the top bar with his wall while house.hands.topTint is 'on'
// plainStyle()         takes every token and data-his off at once, and gives the top bar its colour back
// readout(current)     "Your room now: oxblood walls, smoke glass, aqua accent, the phone's own type."
// mountStyle(opts)     listens to his:switch (Hands or His style off: plain in the same tick; both back on: his current
//                      style from the server) and to his:sse 'style' (the new current)
//
// While Readable captions (Safety captionFloor) is on, a caption pair under 4.5:1 or a caption under 19 px never
// shows: the captions keep the owner's look (data-his-caption="plain") and the size its floor. The server refuses
// such a change too; this covers a style saved while the item was off.
// No DOM at the top of this module: node tests import it.
import { safetyOn } from './safety.js';

export const GLASS_ALPHA = 0.86;          // = hands/style.py GLASS_ALPHA
export const FLOOR_RATIO = 4.5;
export const CAPTION_MIN_PX = 19;          // css/app.css #caption
export const TOKENS = ['--his-wall', '--his-glass', '--his-ink', '--his-accent', '--his-accent2', '--his-line',
  '--his-font-caption', '--his-font-card', '--his-font-corner', '--his-radius', '--his-blur', '--his-border',
  '--his-shadow', '--his-grain', '--his-room', '--his-room-blur', '--his-caption-size'];
// data attributes on body (validated choices, read by css/his.css)
export const DATA = ['his', 'hisCaption', 'hisCaptionPos', 'hisCardSide', 'hisCornerSide', 'hisCornerSize'];
const PHONE_STACK = 'system-ui, -apple-system, "Segoe UI", Roboto, sans-serif';
const HEX = /^#[0-9a-f]{6}$/;

// --- the house tables ------------------------------------------------------------------------------------------------
export function makeTables(chipsJson, fontsJson) {
  const chips = new Map();
  for (const c of (chipsJson && chipsJson.chips) || []) {
    if (c && typeof c.name === 'string' && HEX.test(String(c.hex || '').toLowerCase())) chips.set(c.name.toLowerCase(), { name: c.name, hex: c.hex.toLowerCase() });
  }
  const fonts = new Map();
  const ph = (fontsJson && fontsJson.phone) || {};
  fonts.set('phone', { id: 'phone', says: ph.says || "the phone's own type", stack: PHONE_STACK });
  for (const f of (fontsJson && fontsJson.fonts) || []) {
    if (f && typeof f.id === 'string' && /^[a-z0-9-]{1,40}$/.test(f.id) && typeof f.file === 'string' && /^[a-z0-9-]{1,40}\.woff2$/.test(f.file)) {
      fonts.set(f.id, { id: f.id, says: String(f.says || f.name || f.id), file: f.file, fallback: f.fallback === 'serif' || f.fallback === 'monospace' || f.fallback === 'cursive' ? f.fallback : 'sans-serif' });
    }
  }
  return { chips, fonts };
}

let tablesP = null;
export function loadTables(fetchFn = (u) => fetch(u)) {
  if (!tablesP) {
    tablesP = Promise.all(['/space/chips.json', '/space/fonts.json'].map(u => fetchFn(u).then(r => r.json())))
      .then(([c, f]) => makeTables(c, f)).catch((e) => { tablesP = null; throw e; });
  }
  return tablesP;
}

// a chip name (any case) or #rrggbb → '#rrggbb'; null if neither
export function hexOf(v, tables) {
  if (typeof v !== 'string') return null;
  const s = v.trim().toLowerCase();
  if (HEX.test(s)) return s;
  const c = tables && tables.chips.get(s);
  return c ? c.hex : null;
}

// --- contrast (WCAG 2 relative luminance; the same numbers as hands/style.py) ----------------------------------------
const rgb = (h) => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
export function luminance(h) {
  const [r, g, b] = rgb(h).map(c => { c /= 255; return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4; });
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
}
export function contrast(a, b) {
  const la = luminance(a), lb = luminance(b);
  return (Math.max(la, lb) + 0.05) / (Math.min(la, lb) + 0.05);
}
export function over(fg, alpha, bg) {
  const f = rgb(fg), b = rgb(bg);
  return '#' + f.map((x, i) => Math.floor(alpha * x + (1 - alpha) * b[i] + 0.5).toString(16).padStart(2, '0')).join('');
}
export const captionContrast = (ink, glass) =>
  Math.min(contrast(ink, over(glass, GLASS_ALPHA, '#ffffff')), contrast(ink, over(glass, GLASS_ALPHA, '#000000')));
export function captionReadable(cur, tables) {
  const ink = hexOf(cur && cur.ink, tables), glass = hexOf(cur && cur.glass, tables);
  return !!(ink && glass && captionContrast(ink, glass) >= FLOOR_RATIO);
}

// --- tokens --------------------------------------------------------------------------------------------------------------
const rgba = (h, a) => { const [r, g, b] = rgb(h); return `rgba(${r}, ${g}, ${b}, ${a})`; };
const int = (v, lo, hi, d) => (Number.isInteger(v) && v >= lo && v <= hi ? v : d);
const pick = (v, list, d) => (list.includes(v) ? v : d);
export const fontFamily = (id) => `"his-${id}"`;

function fontStack(id, tables) {
  const f = tables.fonts.get(id);
  if (!f || id === 'phone') return PHONE_STACK;
  return `${fontFamily(id)}, ${f.fallback}`;
}

function borderOf(kind, line) {
  switch (kind) {
    case 'hairline': return `1px solid ${line}`;
    case 'double': return `3px double ${line}`;
    case 'stitched': return `2px dotted ${line}`;
    case 'dashed': return `2px dashed ${line}`;
    default: return '0 solid transparent';
  }
}

function shadowOf(kind, line) {
  if (kind === 'soft') return '0 6px 20px rgba(0, 0, 0, 0.28)';
  if (kind === 'hard') return `4px 4px 0 ${line}`;
  return 'none';
}

// his patterns drawn as gradients for the room layer (the phone's wallpaper is hands/patterns.py's PNG; this is a
// lighter stand-in from the same recipe)
function patternOf(p, tables) {
  const cols = ((p && p.colors) || []).map(c => hexOf(c, tables)).filter(Boolean);
  if (cols.length < 2) return null;
  const [a, b, c = b] = cols;
  const s = int(p.scale, 4, 120, 24);            // px, as hands/patterns.py reads it
  const ang = pick(p.angle, [0, 45, 90], 0);
  switch (p.kind) {
    case 'stripes': return `repeating-linear-gradient(${ang}deg, ${a} 0 ${s}px, ${b} ${s}px ${2 * s}px)`;
    case 'gingham': return `repeating-linear-gradient(${ang}deg, ${rgba(b, 0.5)} 0 ${s}px, transparent ${s}px ${2 * s}px), ` +
      `repeating-linear-gradient(${ang + 90}deg, ${rgba(b, 0.5)} 0 ${s}px, transparent ${s}px ${2 * s}px), ${a}`;
    case 'houndstooth': return `repeating-conic-gradient(from ${ang}deg, ${a} 0 25%, ${b} 0 50%) 0 0 / ${s}px ${s}px`;
    case 'leopard': return `radial-gradient(circle at 30% 30%, ${c} 0 ${s / 5}px, ${b} ${s / 5}px ${s / 3}px, transparent ${s / 3}px) 0 0 / ${s}px ${s}px, ` +
      `radial-gradient(circle at 70% 75%, ${b} 0 ${s / 4}px, transparent ${s / 4}px) 0 0 / ${s}px ${s}px, ${a}`;
    case 'toile': return `repeating-linear-gradient(${ang}deg, ${b} 0 1px, transparent 1px ${s}px), ${a}`;
    default: return null;
  }
}

function roomOf(room, wall, tables) {
  const r = room || {};
  const dim = int(r.dim, 0, 80, 0) / 100;
  let base;
  const stops = (r.stops || []).map(c => hexOf(c, tables)).filter(Boolean);
  if (r.kind === 'gradient' && stops.length >= 2) base = `linear-gradient(${int(r.angle, 0, 359, 180)}deg, ${stops.join(', ')})`;
  else if (r.kind === 'pattern') base = patternOf(r.pattern, tables) || wall;
  else base = stops[0] || wall;
  return dim > 0 ? `linear-gradient(rgba(0, 0, 0, ${dim}), rgba(0, 0, 0, ${dim})), ${base}` : base;
}

// {props, data, fonts, wall}: what applyStyle puts on the page for this style (pure; tested in node)
export function tokens(cur, tables, { floor = true } = {}) {
  const c = cur || {};
  const col = (k, d) => hexOf(c[k], tables) || d;
  const wall = col('wall', '#c9c9cc'), glass = col('glass', '#16181e'), ink = col('ink', '#f3f4f6');
  const line = col('line', '#c3c7cf');
  const fin = c.finish || {}, lay = c.layout || {}, corner = c.corner || {}, fonts = c.fonts || {};
  const used = ['caption', 'card', 'corner'].map(k => (tables.fonts.has(fonts[k]) ? fonts[k] : 'phone'));
  let size = int(lay.captionSize, 12, 40, CAPTION_MIN_PX);
  const readable = captionReadable(c, tables);
  if (floor) size = Math.max(size, CAPTION_MIN_PX);
  const props = {
    '--his-wall': wall,
    '--his-glass': rgba(glass, GLASS_ALPHA),
    '--his-ink': ink,
    '--his-accent': col('accent', '#39d5cf'),
    '--his-accent2': col('accent2', '#ffb4a8'),
    '--his-line': line,
    '--his-font-caption': fontStack(used[0], tables),
    '--his-font-card': fontStack(used[1], tables),
    '--his-font-corner': fontStack(used[2], tables),
    '--his-radius': `${int(fin.radius, 0, 28, 16)}px`,
    '--his-blur': `${int(fin.blur, 0, 20, 10)}px`,
    '--his-border': borderOf(fin.border, line),
    '--his-shadow': shadowOf(fin.shadow, line),
    '--his-grain': fin.grain === 'light' ? 'radial-gradient(rgba(255, 255, 255, 0.06) 1px, transparent 1px) 0 0 / 3px 3px' : 'none',
    '--his-room': roomOf(c.room, wall, tables),
    '--his-room-blur': `${int((c.room || {}).blur, 0, 20, 0)}px`,
    '--his-caption-size': `${size}px`,
  };
  const data = {
    his: String(Number.isInteger(c.v) ? c.v : 0),
    hisCaption: floor && !readable ? 'plain' : 'his',
    hisCaptionPos: pick(lay.captionPos, ['bottom', 'middle'], 'bottom'),
    hisCardSide: pick(lay.cardSide, ['left', 'right'], 'right'),
    hisCornerSide: pick(corner.side, ['left', 'right'], 'right'),
    hisCornerSize: pick(corner.size, ['small', 'medium', 'large'], 'small'),
  };
  return { props, data, fonts: [...new Set(used.filter(id => id !== 'phone'))], wall };
}

// --- the readout ------------------------------------------------------------------------------------------------------
function nearestChip(hex, tables) {
  let best = null, bd = Infinity;
  const [r, g, b] = rgb(hex);
  for (const c of tables.chips.values()) {
    const [r2, g2, b2] = rgb(c.hex);
    const d = (r - r2) ** 2 + (g - g2) ** 2 + (b - b2) ** 2;
    if (d < bd) { bd = d; best = c; }
  }
  return best;
}

function colourWords(v, noun, tables) {
  const h = hexOf(v, tables);
  if (!h) return null;
  const chip = typeof v === 'string' ? tables.chips.get(v.trim().toLowerCase()) : null;
  if (chip) return `${chip.name} ${noun}`;
  const exact = [...tables.chips.values()].find(c => c.hex === h);
  if (exact) return `${exact.name} ${noun}`;
  const near = nearestChip(h, tables);
  return near ? `${noun} near ${near.name}` : null;
}

export function readout(cur, tables) {
  const c = cur || {};
  const says = (id) => (tables.fonts.get(id) || tables.fonts.get('phone')).says;
  const parts = [colourWords(c.wall, 'walls', tables), colourWords(c.glass, 'glass', tables), colourWords(c.accent, 'accent', tables)].filter(Boolean);
  const f = c.fonts || {};
  const ids = ['caption', 'card', 'corner'].map(k => (tables.fonts.has(f[k]) ? f[k] : 'phone'));
  if (ids[0] === ids[1] && ids[1] === ids[2]) parts.push(says(ids[0]));
  else {
    const places = ['captions', 'phone card', 'corner'];
    for (const id of [...new Set(ids)]) parts.push(`${says(id)} on your ${places.filter((_, i) => ids[i] === id).join(' and ')}`);
  }
  const border = (c.finish || {}).border;
  if (['hairline', 'double', 'stitched', 'dashed'].includes(border)) parts.push(`${border} edges`);
  return `Your room now: ${parts.join(', ')}.`;
}

// --- the page ------------------------------------------------------------------------------------------------------------
const pageState = { gen: 0, tint: null };
const docOf = (d) => d || (typeof document !== 'undefined' ? document : null);
const toDataAttr = (k) => 'data-' + k.replace(/[A-Z]/g, m => '-' + m.toLowerCase());

function themeMeta(doc) { return doc.querySelector && doc.querySelector('meta[name="theme-color"]'); }

// the page back to plain, at once: no data-his, no token, the top bar its own colour, the room layer empty
export function plainStyle(doc) {
  const d = docOf(doc);
  pageState.gen++;
  if (!d || !d.body) return;
  for (const k of DATA) d.body.removeAttribute(toDataAttr(k));
  for (const t of TOKENS) d.body.style.removeProperty(t);
  const m = themeMeta(d);
  if (m && pageState.tint !== null) { m.setAttribute('content', pageState.tint); }
  pageState.tint = null;
}

const loadedFonts = new Map();
function loadFont(id, tables, doc) {
  const f = tables.fonts.get(id);
  const FF = typeof FontFace === 'function' ? FontFace : null;
  if (!f || !f.file || !FF || !doc.fonts || loadedFonts.has(id)) return loadedFonts.get(id) || null;
  const face = new FF(`his-${id}`, `url(/vendor/fonts/${f.file})`, { display: 'swap' });
  doc.fonts.add(face);
  const p = face.load().catch(() => null);
  loadedFonts.set(id, p);
  return p;
}

// applyStyle(current, {tables, house, doc}): his style on the page. Synchronous once the tables are known; with no
// tables it fetches them first and applies only if nothing turned it off meanwhile.
export function applyStyle(cur, opts = {}) {
  const d = docOf(opts.doc);
  if (!d || !d.body || !cur || typeof cur !== 'object') return null;
  if (!opts.tables) {
    const gen = pageState.gen;
    return loadTables(opts.fetch).then(tables => (pageState.gen === gen ? applyStyle(cur, { ...opts, tables }) : null), () => null);
  }
  const house = opts.house || {};
  const floor = safetyOn(house, 'captionFloor');
  const t = tokens(cur, opts.tables, { floor });
  pageState.gen++;
  for (const [k, v] of Object.entries(t.props)) d.body.style.setProperty(k, v);
  for (const [k, v] of Object.entries(t.data)) d.body.setAttribute(toDataAttr(k), v);
  for (const id of t.fonts) loadFont(id, opts.tables, d);
  const m = themeMeta(d);
  if (m) {
    if (pageState.tint === null) pageState.tint = m.getAttribute('content');
    const tint = ((house.hands || {}).topTint) === 'on';
    m.setAttribute('content', tint ? t.wall : pageState.tint);
  }
  return t;
}

// #room: an empty layer behind the canvas that his room fills (css/his.css). In slice 1 his body's canvas covers it;
// it shows once the layered compose clears to alpha (the rig owner's call).
export function roomLayer(doc) {
  const d = docOf(doc);
  if (!d || !d.body || !d.getElementById || !d.createElement) return null;
  let el = d.getElementById('room');
  if (!el) {
    el = d.createElement('div');
    el.id = 'room';
    el.setAttribute('aria-hidden', 'true');
    d.body.insertBefore(el, d.body.firstChild || null);
  }
  return el;
}

// mountStyle({house, load, fetch, doc}): house() returns the owner's house as the page has it; load() resolves with
// his current style from the server (or null). Returns {stop()}.
export function mountStyle(opts = {}) {
  const d = docOf(opts.doc);
  const house = typeof opts.house === 'function' ? opts.house : () => ({});
  const load = typeof opts.load === 'function' ? opts.load
    : () => fetch('/api/style', { credentials: 'same-origin' }).then(r => (r.ok ? r.json() : null)).then(j => (j && j.current) || null);
  const sw = {};
  const switchOn = (k) => (k in sw ? sw[k] : ((house().switches || {})[k])) === 'on';
  const on = () => switchOn('hands') && switchOn('style');
  const show = (cur) => { if (cur && on()) return applyStyle(cur, { house: house(), fetch: opts.fetch, doc: d, tables: opts.tables }); return null; };
  const refresh = () => {
    const gen = pageState.gen;
    return Promise.resolve().then(load).then(cur => (pageState.gen === gen && on() ? show(cur) : null), () => null);
  };
  const onSwitch = (e) => {
    const { key, value } = (e && e.detail) || {};
    if (key !== 'hands' && key !== 'style') return;
    sw[key] = value;
    if (value !== 'on') { plainStyle(d); return; }
    if (on()) refresh();
  };
  const onSse = (e) => {
    const { event, data } = (e && e.detail) || {};
    if (event !== 'style') return;
    const cur = data && data.current;
    if (!on()) { plainStyle(d); return; }
    show(cur);
  };
  roomLayer(d);
  if (d && d.addEventListener) {
    d.addEventListener('his:switch', onSwitch);
    d.addEventListener('his:sse', onSse);
  }
  if (on()) refresh(); else plainStyle(d);
  return {
    refresh,
    stop() { if (d && d.removeEventListener) { d.removeEventListener('his:switch', onSwitch); d.removeEventListener('his:sse', onSse); } },
  };
}
