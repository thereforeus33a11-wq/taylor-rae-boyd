// The house script in every one of his pages (/space/*.html). Classic script, loaded with defer.
//
// It is the page host (plan section 3.4): the app page hands it one MessagePort with `init`; after that it answers
// `look {mode}` with one screenful (section 3.5), plays `act {plan}` (section 3.6) on its own house controls and
// answers `result`, takes `state` (switches, his style, his lists) and drops everything else, counted. Links send
// `nav {page}`; the frame never navigates itself.
//
// House controls take the plan directly: button, chip, slider, toggle, field (one line and many), editor, list item and
// link. They listen to no DOM events at all, so a scripted event or a click from outside changes nothing: only a played
// plan moves them. While a field has focus the house keyboard covers the bottom 40% and lights each key as it goes in.
//
// Every string from outside is shown with textContent, cut to a length, control and direction-override characters out.
(function () {
  'use strict';

  // The settle before a look: the layout still this long, or this long at most, whichever comes first. The same two
  // numbers as hands/motor.py SETTLE_STILL_MS and SETTLE_MAX_MS (tests/unit/hands/space_static.test.mjs checks).
  const SETTLE_STILL_MS = 300;
  const SETTLE_MAX_MS = 1500;
  const SETTLE_TICK_MS = 25;

  const MAX_TOUCHABLES = 40;
  const MAX_WORDS = 3000;
  const MAX_ALLTEXT = 200 * 1024;          // bytes, UTF-8
  const MIN_PX = 6;                        // smaller type isn't read
  const MIN_OPACITY = 0.1;                 // on itself or any ancestor
  const MIN_CONTRAST = 1.2;
  const LABEL_MAX = 80;
  const FIELD_MAX = 2000;                  // a one-line or many-line field
  const EDITOR_MAX = 16 * 1024;            // an add-on's size
  const EDITOR_LINE_PX = 24;               // about 22 lines a screen above the keyboard
  const KEYBOARD_SHARE = 0.4;
  const KEY_LIT_MS = 110;
  const TAP_SLOP_PX = 10;
  const FLING_END = 0.02;                  // the fling has lost all but 2% of its speed when it settles
  const LOCK_WHY = ['held', 'notyours', 'page'];

  const MODES = ['glance', 'skim', 'read', 'look closer', 'closer'];
  const IN_TYPES = ['state', 'look', 'act', 'stop'];
  const VALUED = ['slider', 'toggle', 'field', 'editor'];    // labelled by the label next to them first
  const KINDS = ['button', 'chip', 'slider', 'toggle', 'field', 'editor', 'item', 'link'];
  const PAGE_RE = /^(?:start|history|phone|(?:closet|workshop)(?:\/[a-z0-9][a-z0-9-]{0,31})?)$/;
  const SKIP_TAGS = { SCRIPT: 1, STYLE: 1, NOSCRIPT: 1, TEMPLATE: 1, HEAD: 1, TITLE: 1 };
  const UNSEEN = '[data-unseen]';
  // the house's own drawing (the keyboard, a slider's fill and knob): out of allText too; other unseen text is in it
  const HOUSE_DRAWN = ['space-kb', 'space-knob', 'space-fill'];
  // control characters and direction overrides out (keeps \n and \t only where asked)
  const CTRL_RE = /[\u0000-\u0008\u000b-\u001f\u007f-\u009f\u061c\u200b-\u200f\u2028\u2029\u202a-\u202e\u2066-\u2069\ufeff]/g;

  const now = () => performance.now();

  function clean(s, max, keepLines) {
    let t = String(s == null ? '' : s).replace(CTRL_RE, '');
    t = keepLines ? t.replace(/\r\n?/g, '\n') : t.replace(/[\n\t\r]+/g, ' ');
    const n = max || 200;
    return t.length > n ? t.slice(0, n) : t;
  }

  // ---------------------------------------------------------------- the port

  let port = null;
  let dropped = 0;
  let busy = null;                 // the plan being played
  let lastState = null;
  const stateFns = [];

  function drop() { dropped += 1; }

  const early = [];               // errors from before the port came, sent once it does (at most 20)

  function send(type, body) {
    if (!port) { if (type === 'error' && early.length < 20) early.push(body); return; }
    try { port.postMessage(Object.assign({ type }, body || {})); } catch (e) { drop(); }
  }

  function plainObject(x) {
    return !!x && typeof x === 'object' && !Array.isArray(x) && Object.getPrototypeOf(x) === Object.prototype;
  }

  window.addEventListener('message', (e) => {
    // only the first init from the page that framed us; everything after it comes over the port
    if (port || window.parent === window || e.source !== window.parent) { drop(); return; }
    const d = e.data;
    if (!plainObject(d) || d.type !== 'init' || !e.ports || e.ports.length !== 1) { drop(); return; }
    port = e.ports[0];
    port.onmessage = onPort;
    port.onmessageerror = drop;
    for (const b of early.splice(0)) send('error', b);
  });

  function onPort(e) {
    const d = e.data;
    if (!plainObject(d) || IN_TYPES.indexOf(d.type) < 0) { drop(); return; }
    if (d.type === 'state') {
      if (!plainObject(d.state)) { drop(); return; }
      setState(d.state);
    } else if (d.type === 'look') {
      const mode = typeof d.mode === 'string' && MODES.indexOf(d.mode) >= 0 ? d.mode : null;
      if (!mode) { drop(); return; }
      look(mode).then((ans) => send('look', ans), (err) => send('error', { msg: clean(err && err.message, 200) }));
    } else if (d.type === 'act') {
      if (!plainObject(d.plan) || typeof d.plan.kind !== 'string') { drop(); return; }
      if (busy) { send('error', { msg: 'busy' }); return; }
      const step = Number.isFinite(d.step) ? d.step : (Number.isFinite(d.plan.step) ? d.plan.step : null);
      play(d.plan, step).then((res) => {
        send('result', res);
        if (res.nav) send('nav', { page: res.nav });
      }, (err) => send('error', { msg: clean(err && err.message, 200) }));
    } else if (d.type === 'stop') {
      stopAll();
    }
  }

  window.addEventListener('error', (e) => send('error', { msg: clean(e && e.message, 200) }));
  window.addEventListener('securitypolicyviolation', (e) => send('error', { msg: clean('csp ' + e.effectiveDirective + ' ' + (e.blockedURI || ''), 200) }));
  // anchors and forms never take the frame anywhere: links send nav
  document.addEventListener('click', (e) => { if (e.target && e.target.closest && e.target.closest('a,[data-nav]')) e.preventDefault(); }, true);
  document.addEventListener('submit', (e) => e.preventDefault(), true);

  // ---------------------------------------------------------------- state and his style

  const HEX = /^#[0-9a-fA-F]{6}$/;
  const COLOR_KEYS = ['wall', 'glass', 'ink', 'accent', 'accent2', 'line'];
  const FONT_KEYS = ['caption', 'card', 'corner'];
  // A font token is a family stack the way js/style.js tokens() writes it ('"his-lora", serif'; the phone's own
  // 'system-ui, -apple-system, "Segoe UI", Roboto, sans-serif'), set as it comes, or one bare family name, set quoted.
  // Each name is letters, digits, spaces and hyphens, quoted, or a bare word; at most six names. Nothing else (no url(),
  // no ; or braces, no stray quote) reaches the page.
  const FONT_NAME = /^(?:"[A-Za-z0-9 \-]{1,40}"|-?[A-Za-z][A-Za-z0-9\-]{0,39})$/;
  const FONT_BARE = /^[A-Za-z0-9\-](?:[A-Za-z0-9 \-]{0,38}[A-Za-z0-9\-])?$/;

  const CSS_WIDE = new Set(['inherit', 'initial', 'unset', 'revert', 'revert-layer', 'default']);

  function fontOf(v) {
    if (typeof v !== 'string' || v.length > 200) return null;
    if (FONT_BARE.test(v)) return '"' + v + '"';
    const names = v.split(',').map((x) => x.trim());
    if (names.length > 6 || !names.every((x) => FONT_NAME.test(x))) return null;
    // CSS-wide words would make the whole stack fail and fall back to the inherited font.
    if (names.some((x) => CSS_WIDE.has(x.toLowerCase()))) return null;
    return names.join(', ');
  }

  function colorOf(v, chips) {
    if (typeof v !== 'string') return null;
    if (HEX.test(v)) return v;
    if (chips && typeof chips[v] === 'string' && HEX.test(chips[v])) return chips[v];
    return null;
  }

  function applyStyle(style, chips) {
    const root = document.documentElement.style;
    const s = plainObject(style) ? style : {};
    for (const k of COLOR_KEYS) {
      const c = colorOf(s[k], chips);
      if (c) root.setProperty('--his-' + k, c); else root.removeProperty('--his-' + k);
    }
    const fonts = plainObject(s.fonts) ? s.fonts : {};
    for (const k of FONT_KEYS) {
      const f = fontOf(fonts[k]);
      if (f) root.setProperty('--his-font-' + k, f); else root.removeProperty('--his-font-' + k);
    }
    const fin = plainObject(s.finish) ? s.finish : {};
    const r = Number(fin.radius);
    if (Number.isFinite(r) && r >= 0 && r <= 40) root.setProperty('--his-radius', r + 'px'); else root.removeProperty('--his-radius');
    const room = plainObject(s.room) ? s.room : {};
    const rc = room.kind === 'solid' && Array.isArray(room.stops) ? colorOf(room.stops[0], chips) : null;
    if (rc) root.setProperty('--his-room', rc); else root.removeProperty('--his-room');
    const ph = plainObject(s.phone) ? s.phone : {};
    const kb = typeof ph.keyboard === 'string' && /^[a-z0-9-]{1,24}$/.test(ph.keyboard) ? ph.keyboard : 'plain';
    document.documentElement.dataset.keyboard = kb;
  }

  function setState(st) {
    lastState = st;
    applyStyle(st.style, plainObject(st.chips) ? st.chips : null);
    const page = pageId();
    if (page === 'start') renderStart(st);
    else if (page === 'history') renderHistory(st);
    for (const fn of stateFns.slice()) {
      try { fn(st); } catch (err) { send('error', { msg: clean(err && err.message, 200) }); }
    }
  }

  function pageId() {
    const p = document.body && document.body.dataset.page;
    return typeof p === 'string' && PAGE_RE.test(p) ? p : null;
  }

  // ---------------------------------------------------------------- seeing: helpers

  function parseColor(s) {
    const m = /rgba?\(([^)]+)\)/.exec(s || '');
    if (!m) return null;
    const p = m[1].split(/[ ,/]+/).filter(Boolean).map(Number);
    return { r: p[0], g: p[1], b: p[2], a: p.length > 3 ? p[3] : 1 };
  }

  function lum(c) {
    const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
    return 0.2126 * f(c.r) + 0.7152 * f(c.g) + 0.0722 * f(c.b);
  }

  function over(top, under) {
    const a = top.a + under.a * (1 - top.a);
    if (a <= 0) return { r: 255, g: 255, b: 255, a: 0 };
    const mix = (k) => (top[k] * top.a + under[k] * under.a * (1 - top.a)) / a;
    return { r: mix('r'), g: mix('g'), b: mix('b'), a };
  }

  // A look's own caches: computed style and the per-element answers, thrown away after the look.
  function lookCache() {
    const cs = new Map();
    const style = (el) => { let s = cs.get(el); if (!s) { s = getComputedStyle(el); cs.set(el, s); } return s; };
    return { style, shown: new Map(), back: new Map(), clip: new Map(), block: new Map() };
  }

  // shown: not display:none, not hidden, at least 0.1 opacity counting every ancestor's
  function shown(el, C) {
    if (C.shown.has(el)) return C.shown.get(el);
    let ok = true;
    const s = C.style(el);
    if (s.display === 'none' || s.visibility === 'hidden' || s.visibility === 'collapse') ok = false;
    else {
      let op = 1;
      for (let n = el; n && n.nodeType === 1; n = n.parentElement) {
        const ns = C.style(n);
        if (ns.display === 'none') { ok = false; break; }
        op *= parseFloat(ns.opacity);
        if (!(op >= MIN_OPACITY)) { ok = false; break; }
      }
    }
    C.shown.set(el, ok);
    return ok;
  }

  // the colour behind el: its ancestors' backgrounds laid over white; null under a picture or gradient (unknowable)
  function backOf(el, C) {
    if (C.back.has(el)) return C.back.get(el);
    const layers = [];
    let unknown = false;
    for (let n = el; n && n.nodeType === 1; n = n.parentElement) {
      const s = C.style(n);
      if (s.backgroundImage && s.backgroundImage !== 'none') { unknown = true; break; }
      const c = parseColor(s.backgroundColor);
      if (c && c.a > 0) { layers.push(c); if (c.a >= 1) break; }
    }
    let out = null;
    if (!unknown) {
      out = { r: 255, g: 255, b: 255, a: 1 };
      for (let i = layers.length - 1; i >= 0; i--) out = over(layers[i], out);
    }
    C.back.set(el, out);
    return out;
  }

  function contrastOk(el, C) {
    const back = backOf(el, C);
    if (!back) return true;
    const fg = parseColor(C.style(el).color);
    if (!fg) return true;
    const ink = over(fg, back);
    const a = lum(ink), b = lum(back);
    return (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05) >= MIN_CONTRAST;
  }

  // the boxes that clip el: ancestors with overflow other than visible, or a clip or clip-path
  function clipBoxes(el, C) {
    if (C.clip.has(el)) return C.clip.get(el);
    const out = [];
    let gone = false;
    for (let n = el; n && n.nodeType === 1 && n !== document.documentElement; n = n.parentElement) {
      const s = C.style(n);
      if ((s.clip && s.clip !== 'auto') || (s.clipPath && s.clipPath !== 'none')) { gone = true; break; }
      if (n !== document.body && (s.overflowX !== 'visible' || s.overflowY !== 'visible')) out.push(n.getBoundingClientRect());
    }
    const ans = gone ? null : out;
    C.clip.set(el, ans);
    return ans;
  }

  function inBoxes(x, y, boxes) {
    for (const b of boxes) if (x < b.left || x > b.right || y < b.top || y > b.bottom) return false;
    return true;
  }

  function inView(x, y) { return x >= 0 && y >= 0 && x <= innerWidth && y <= innerHeight; }

  function ours(hit, el) { return !!hit && (hit === el || el.contains(hit) || hit.contains(el)); }

  // five points: the middle and four inset; covered when most of them land on something else
  function uncovered(r, el) {
    const pts = [[0.5, 0.5], [0.25, 0.3], [0.75, 0.3], [0.25, 0.7], [0.75, 0.7]];
    let mine = 0, tried = 0;
    for (const [fx, fy] of pts) {
      const x = r.left + r.width * fx, y = r.top + r.height * fy;
      if (!inView(x, y)) continue;
      tried += 1;
      if (ours(document.elementFromPoint(x, y), el)) mine += 1;
    }
    return tried > 0 && mine * 2 > tried;
  }

  const BLOCKISH = /^(block|flex|grid|list-item|table|table-row|table-cell|flow-root|inline-block)$/;

  function blockOf(el, C) {
    for (let n = el; n && n.nodeType === 1; n = n.parentElement) {
      if (n === document.body) return n;
      if (n.hasAttribute('data-touch') || BLOCKISH.test(C.style(n).display)) return n;
    }
    return document.body;
  }

  // skip 'unseen': every [data-unseen] subtree (the words he sees); 'house': only the house's own drawing (allText)
  function textNodes(root, skip) {
    const out = [];
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT | NodeFilter.SHOW_ELEMENT, {
      acceptNode(n) {
        if (n.nodeType === 1) {
          if (SKIP_TAGS[n.tagName]) return NodeFilter.FILTER_REJECT;
          if (skip === 'unseen' && n.hasAttribute('data-unseen')) return NodeFilter.FILTER_REJECT;
          if (skip === 'house' && HOUSE_DRAWN.some((c) => n.classList.contains(c))) return NodeFilter.FILTER_REJECT;
          return NodeFilter.FILTER_SKIP;
        }
        return /\S/.test(n.nodeValue) ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_SKIP;
      },
    });
    for (let n = walker.nextNode(); n; n = walker.nextNode()) out.push(n);
    return out;
  }

  // ---------------------------------------------------------------- seeing: one screenful

  function wordsNow(C) {
    const found = [];
    const range = document.createRange();
    for (const node of textNodes(document.body, 'unseen')) {
      const el = node.parentElement;
      if (!el || !shown(el, C)) continue;
      const s = C.style(el);
      const size = parseFloat(s.fontSize);
      if (!(size >= MIN_PX)) continue;
      if (!contrastOk(el, C)) continue;
      const boxes = clipBoxes(el, C);
      if (!boxes) continue;
      const weight = parseInt(s.fontWeight, 10) || 400;
      const re = /\S+/g;
      const text = node.nodeValue;
      let m;
      while ((m = re.exec(text))) {
        if (found.length >= MAX_WORDS) break;
        range.setStart(node, m.index);
        range.setEnd(node, m.index + m[0].length);
        const r = range.getBoundingClientRect();
        if (!(r.width > 0 && r.height > 0)) continue;
        const cx = r.left + r.width / 2, cy = r.top + r.height / 2;
        if (!inView(cx, cy) || r.top < -1 || r.bottom > innerHeight + 1) continue;   // cut at the edges
        if (!inBoxes(cx, cy, boxes)) continue;
        if (!uncovered(r, el)) continue;
        found.push({ t: clean(m[0], 80), x: Math.round(r.left), y: Math.round(r.top), w: Math.round(r.width),
          h: Math.round(r.height), size: Math.round(size * 10) / 10, weight, el, blockEl: blockOf(el, C) });
      }
    }
    // reading order: blocks by where they start (top, then left), each block's words in the page's own order
    const firsts = new Map();
    for (const w of found) if (!firsts.has(w.blockEl)) firsts.set(w.blockEl, w);
    const order = Array.from(firsts.keys()).sort((a, b) => {
      const wa = firsts.get(a), wb = firsts.get(b);
      return Math.abs(wa.y - wb.y) > Math.min(wa.h, wb.h) / 2 ? wa.y - wb.y : wa.x - wb.x;
    });
    const index = new Map(order.map((b, i) => [b, i]));
    const sorted = found.map((w, i) => [w, i]).sort((p, q) => (index.get(p[0].blockEl) - index.get(q[0].blockEl)) || (p[1] - q[1]));
    return sorted.map(([w]) => Object.assign(w, { block: index.get(w.blockEl) }));
  }

  // every text of the page for the server's checks: the page's <title> first, then the body (unseen parts too)
  function allTextNow() {
    const parts = [];
    let lastBlock = null;
    const C = lookCache();
    const title = document.title.replace(/\s+/g, ' ').trim();
    if (title) { parts.push(title); lastBlock = 'title'; }
    for (const node of textNodes(document.body, 'house')) {
      const b = node.parentElement ? blockOf(node.parentElement, C) : null;
      parts.push(b !== lastBlock && parts.length ? '\n' : ' ');
      parts.push(node.nodeValue.replace(/\s+/g, ' ').trim());
      lastBlock = b;
    }
    let text = clean(parts.join(''), MAX_ALLTEXT, true).replace(/ ?\n ?/g, '\n').trim();
    const enc = new TextEncoder();
    if (enc.encode(text).length > MAX_ALLTEXT) {
      let lo = 0, hi = text.length;
      while (lo < hi) { const mid = (lo + hi + 1) >> 1; if (enc.encode(text.slice(0, mid)).length <= MAX_ALLTEXT) lo = mid; else hi = mid - 1; }
      text = text.slice(0, lo);
    }
    return text;
  }

  // ---------------------------------------------------------------- house controls

  const ctl = new WeakMap();       // element -> {opts, state}
  let tidNext = 1;

  function tid(el) {
    if (!el.dataset.tid) el.dataset.tid = (el.id && /^[A-Za-z][\w-]{0,31}$/.test(el.id)) ? el.id : 't' + (tidNext++);
    return el.dataset.tid;
  }

  function kindOf(el) {
    const k = el.dataset.touch;
    return KINDS.indexOf(k) >= 0 ? k : 'button';
  }

  function rec(el) {
    let r = ctl.get(el);
    if (!r) { r = { opts: {}, value: null, caret: null }; ctl.set(el, r); setup(el, r); }
    return r;
  }

  function num(v, d) { const n = Number(v); return Number.isFinite(n) ? n : d; }

  function setup(el, r) {
    const kind = kindOf(el);
    tid(el);
    if (kind === 'slider') {
      if (!el.querySelector('.space-knob')) {
        const fill = document.createElement('span'); fill.className = 'space-fill'; fill.dataset.unseen = '';
        const knob = document.createElement('span'); knob.className = 'space-knob'; knob.dataset.unseen = '';
        el.append(fill, knob);
      }
      const min = num(el.dataset.min, 0), max = num(el.dataset.max, 100);
      r.value = Math.min(max, Math.max(min, num(el.dataset.value, min)));
      drawSlider(el, r);
    } else if (kind === 'toggle') {
      r.value = el.getAttribute('aria-checked') === 'true';
      el.setAttribute('aria-checked', String(r.value));
    } else if (kind === 'chip') {
      r.value = el.getAttribute('aria-pressed') === 'true';
      el.setAttribute('aria-pressed', String(r.value));
    } else if (kind === 'field') {
      let t = el.querySelector('.space-text');
      const start = clean(el.dataset.text || '', FIELD_MAX, el.dataset.lines === 'many');
      if (!t) { t = document.createElement('span'); t.className = 'space-text'; el.replaceChildren(t); }
      r.value = start;
      t.textContent = start;
    } else if (kind === 'editor') {
      const start = clean(el.dataset.text || '', EDITOR_MAX, true);
      r.value = start.split('\n');
      r.caret = { line: r.value.length - 1, col: r.value[r.value.length - 1].length };
      drawEditor(el, r);
    }
  }

  function control(el, opts) {
    if (!el || el.nodeType !== 1) return null;
    if (!el.hasAttribute('data-touch')) el.dataset.touch = (opts && opts.kind) || 'button';
    const r = rec(el);
    r.opts = Object.assign({}, r.opts, opts || {});
    return api(el, r);
  }

  function api(el, r) {
    return {
      id: tid(el),
      get value() { return valueOf(el, r); },
      set(v) { setValue(el, r, v); },
      lock(why) { if (why && LOCK_WHY.indexOf(why) >= 0) el.dataset.locked = why; else delete el.dataset.locked; },
    };
  }

  function valueOf(el, r) {
    const kind = kindOf(el);
    if (kind === 'editor') return r.value.join('\n');
    if (kind === 'field' || kind === 'slider' || kind === 'toggle') return r.value;
    if (kind === 'chip') return el.dataset.value != null ? clean(el.dataset.value, 120) : clean(el.textContent, 120);
    return el.dataset.value != null ? clean(el.dataset.value, 120) : null;
  }

  function setValue(el, r, v) {
    const kind = kindOf(el);
    if (kind === 'slider') { r.value = clampSlider(el, num(v, r.value)); drawSlider(el, r); }
    else if (kind === 'toggle' || kind === 'chip') {
      r.value = !!v;
      el.setAttribute(kind === 'toggle' ? 'aria-checked' : 'aria-pressed', String(r.value));
    } else if (kind === 'field') { r.value = clean(v, FIELD_MAX, el.dataset.lines === 'many'); el.querySelector('.space-text').textContent = r.value; }
    else if (kind === 'editor') {
      r.value = clean(v, EDITOR_MAX, true).split('\n');
      r.caret = { line: r.value.length - 1, col: r.value[r.value.length - 1].length };
      drawEditor(el, r);
    }
  }

  function clampSlider(el, v) {
    const min = num(el.dataset.min, 0), max = num(el.dataset.max, 100), step = num(el.dataset.step, 1);
    let x = Math.min(max, Math.max(min, v));
    if (step > 0) x = min + Math.round((x - min) / step) * step;
    return Math.round(Math.min(max, Math.max(min, x)) * 1e6) / 1e6;
  }

  function sliderFrac(el, r) {
    const min = num(el.dataset.min, 0), max = num(el.dataset.max, 100);
    return max > min ? (r.value - min) / (max - min) : 0;
  }

  function drawSlider(el, r) {
    const f = Math.min(1, Math.max(0, sliderFrac(el, r)));
    const knob = el.querySelector('.space-knob'), fill = el.querySelector('.space-fill');
    if (knob) knob.style.left = (f * 100) + '%';
    if (fill) fill.style.width = (f * 100) + '%';
    el.setAttribute('aria-valuenow', String(r.value));
  }

  function drawEditor(el, r) {
    const rows = [];
    r.value.forEach((line, i) => {
      const row = document.createElement('div'); row.className = 'space-line';
      const n = document.createElement('span'); n.className = 'space-ln'; n.textContent = String(i + 1);
      const t = document.createElement('span'); t.className = 'space-lt'; t.textContent = line;
      if (r.caret && r.caret.line === i && focused === el) row.classList.add('space-caret-line');
      row.append(n, t);
      rows.push(row);
    });
    el.replaceChildren(...rows);
  }

  function drawField(el, r) {
    if (kindOf(el) === 'editor') drawEditor(el, r);
    else el.querySelector('.space-text').textContent = r.value;
  }

  // ---------------------------------------------------------------- the house keyboard

  const KEY_ROWS = ['1234567890', 'qwertyuiop', 'asdfghjkl', 'zxcvbnm'];
  let keyboard = null;
  let focused = null;

  function buildKeyboard() {
    const kb = document.createElement('div');
    kb.className = 'space-kb';
    kb.dataset.unseen = '';
    const row = (keys) => { const r = document.createElement('div'); r.className = 'space-kb-row'; r.append(...keys); return r; };
    const key = (label, name) => { const k = document.createElement('span'); k.className = 'space-key'; k.dataset.key = name; k.textContent = label; return k; };
    for (const [i, chars] of KEY_ROWS.entries()) {
      const keys = Array.from(chars).map((c) => key(c, c));
      if (i === 3) keys.push(key('⌫', 'Backspace'));
      kb.append(row(keys));
    }
    kb.append(row([key('?123', 'symbol'), key(' ', ' '), key('⏎', 'Enter')]));
    document.body.append(kb);
    return kb;
  }

  function keyboardUp() { return !!(focused && keyboard && keyboard.classList.contains('up')); }

  function focus(el) {
    if (focused && focused !== el) blur();
    focused = el;
    if (!keyboard) keyboard = buildKeyboard();
    keyboard.classList.add('up');
    document.documentElement.classList.add('space-kb-up');
    el.classList.add('space-focus');
    const r = rec(el);
    if (kindOf(el) === 'editor') drawEditor(el, r);
    // a field under the keyboard comes up above it
    const b = el.getBoundingClientRect();
    const room = innerHeight * (1 - KEYBOARD_SHARE);
    const caretY = kindOf(el) === 'editor' && r.caret ? b.top + (r.caret.line + 1) * EDITOR_LINE_PX : b.bottom;
    if (caretY > room - 8) scroller().scrollTop += caretY - room + 24;
  }

  function blur() {
    if (!focused) return;
    const el = focused;
    focused = null;
    el.classList.remove('space-focus');
    if (keyboard) keyboard.classList.remove('up');
    document.documentElement.classList.remove('space-kb-up');
    if (kindOf(el) === 'editor') drawEditor(el, rec(el));
  }

  function lightKey(k) {
    if (!keyboard) return;
    let name = k.length === 1 ? k.toLowerCase() : k;
    if (k === 'Tab') name = ' ';
    let el = null, sym = null;
    for (const k2 of keyboard.querySelectorAll('.space-key')) {
      if (k2.dataset.key === name) el = k2;
      if (k2.dataset.key === 'symbol') sym = k2;
    }
    el = el || sym;
    el.classList.add('lit');
    setTimeout(() => el.classList.remove('lit'), KEY_LIT_MS);
  }

  // one key into the field with focus; returns what it did to the text
  function typeKey(k, acc) {
    const el = focused;
    if (!el) { acc.nofield = true; return; }
    const r = rec(el);
    lightKey(k);
    const kind = kindOf(el);
    if (kind === 'editor') {
      const c = r.caret;
      const line = r.value[c.line];
      if (k === 'Backspace') {
        if (c.col > 0) { r.value[c.line] = line.slice(0, c.col - 1) + line.slice(c.col); c.col -= 1; acc.text = acc.text.slice(0, -1); }
        else if (c.line > 0) { const prev = r.value[c.line - 1]; r.value.splice(c.line - 1, 2, prev + line); c.line -= 1; c.col = prev.length; acc.text = acc.text.slice(0, -1); }
      } else {
        const ch = k === 'Enter' ? '\n' : (k === 'Tab' ? '  ' : (k.length === 1 ? clean(k, 1) : ''));
        if (!ch || r.value.join('\n').length + ch.length > EDITOR_MAX) return;
        if (ch === '\n') { r.value.splice(c.line, 1, line.slice(0, c.col), line.slice(c.col)); c.line += 1; c.col = 0; }
        else { r.value[c.line] = line.slice(0, c.col) + ch + line.slice(c.col); c.col += ch.length; }
        acc.text += ch;
      }
      drawEditor(el, r);
    } else {
      const many = el.dataset.lines === 'many';
      if (k === 'Backspace') { if (r.value.length) { r.value = r.value.slice(0, -1); acc.text = acc.text.slice(0, -1); } }
      else if (k === 'Enter' && !many) { acc.enter = tid(el); }
      else {
        const ch = k === 'Enter' ? '\n' : (k === 'Tab' ? ' ' : (k.length === 1 ? clean(k, 1) : ''));
        if (!ch || r.value.length + ch.length > num(el.dataset.max, FIELD_MAX) || r.value.length + ch.length > FIELD_MAX) return;
        r.value += ch;
        acc.text += ch;
      }
      drawField(el, r);
    }
    acc.changed = true;
  }

  // ---------------------------------------------------------------- the scroller

  function scroller() { return document.scrollingElement || document.documentElement; }

  function scrollerAt(el) {
    for (let n = el; n && n.nodeType === 1 && n !== document.body; n = n.parentElement) {
      if (n.hasAttribute('data-scroller')) return n;
    }
    return scroller();
  }

  let fling = null;

  function stopFling() { if (fling) { clearTimeout(fling.timer); const f = fling; fling = null; f.done(); } }

  // let go while moving: the page keeps going and slows to a stop over settleMs
  function startFling(target, vy, vx, settleMs) {
    stopFling();
    return new Promise((done) => {
      const dt = 16;
      const decay = Math.pow(FLING_END, dt / Math.max(120, settleMs || 600));
      const f = { vy, vx, done, timer: 0 };
      fling = f;
      const step = () => {
        if (fling !== f) return;
        target.scrollTop += f.vy * dt;
        target.scrollLeft += f.vx * dt;
        f.vy *= decay; f.vx *= decay;
        if (Math.abs(f.vy) < 0.02 && Math.abs(f.vx) < 0.02) { fling = null; done(); return; }
        f.timer = setTimeout(step, dt);
      };
      f.timer = setTimeout(step, dt);
    });
  }

  // ---------------------------------------------------------------- playing a plan

  let timers = [];
  let stopped = null;

  function later(ms, fn) {
    return new Promise((res) => {
      const cur = stopped;
      const id = setTimeout(() => {
        timers = timers.filter((x) => x !== id);
        if (stopped === cur) res(fn()); else res();
      }, Math.max(0, ms));
      timers.push(id);
    });
  }

  function stopAll() {
    stopped = {};
    for (const id of timers) clearTimeout(id);
    timers = [];
    stopFling();
    if (busy) { const b = busy; busy = null; b.abort(); }
  }

  function touchAt(x, y) {
    const hit = document.elementFromPoint(x, y);
    if (!hit) return { hit: null, el: null, onKeyboard: false };
    const onKeyboard = !!(keyboard && keyboard.contains(hit));
    const el = onKeyboard ? null : hit.closest('[data-touch]');
    return { hit, el: el && !el.closest(UNSEEN) ? el : null, onKeyboard };
  }

  function backPage() {
    const b = document.body && document.body.dataset.back;
    if (typeof b === 'string' && PAGE_RE.test(b)) return b;
    return pageId() === 'start' ? null : 'start';
  }

  function writeOf(el, r) {
    const w = el.dataset.write;
    if (!w || !/^[a-z][a-z.]{0,31}$/.test(w)) return null;
    let value = valueOf(el, r);
    if (typeof r.opts.value === 'function') {
      try { value = r.opts.value(value); } catch (e) { value = null; }
    }
    return { kind: w, value };
  }

  // a press that completed on el (a tap or a hold); x, y where the thumb landed
  function press(el, x, y, hold, res) {
    const r = rec(el);
    const id = tid(el);
    res.landed = id;
    if (el.dataset.locked) { res.locked = LOCK_WHY.indexOf(el.dataset.locked) >= 0 ? el.dataset.locked : 'held'; return; }
    const kind = kindOf(el);
    const pressed = () => (kind === 'chip' ? el.getAttribute('aria-pressed') === 'true' : valueOf(el, r));
    const before = pressed();
    if (kind === 'field' || kind === 'editor') {
      if (kind === 'editor') {
        const b = el.getBoundingClientRect();
        const line = Math.max(0, Math.min(r.value.length - 1, Math.floor((y - b.top + el.scrollTop) / EDITOR_LINE_PX)));
        r.caret = { line, col: r.value[line].length };
      }
      focus(el);
      res.focus = id;
      return;
    }
    if (focused) blur();
    if (kind === 'toggle') setValue(el, r, !r.value);
    else if (kind === 'slider') {
      const b = el.getBoundingClientRect();
      const min = num(el.dataset.min, 0), max = num(el.dataset.max, 100);
      setValue(el, r, min + Math.min(1, Math.max(0, (x - b.left) / b.width)) * (max - min));
    } else if (kind === 'chip') {
      const group = el.closest('[data-chips]');
      if (group && group.dataset.chips !== 'many') {
        for (const c of group.querySelectorAll('[data-touch="chip"]')) if (c !== el) setValue(c, rec(c), false);
        setValue(el, r, true);
      } else setValue(el, r, !r.value);
    }
    const after = pressed();
    if ((kind === 'toggle' || kind === 'slider' || kind === 'chip') && after !== before) res.changed.push({ id, value: after });
    const nav = el.dataset.nav;
    if (nav && PAGE_RE.test(nav)) res.nav = nav;
    const w = writeOf(el, r);
    if (w) res.writes.push(w);
    const fn = hold ? (r.opts.onHold || r.opts.onPress) : r.opts.onPress;
    if (typeof fn === 'function') {
      try { fn(valueOf(el, r)); } catch (e) { send('error', { msg: clean(e && e.message, 200) }); }
    }
  }

  function slideTo(el, x) {
    const r = rec(el);
    const b = el.getBoundingClientRect();
    const min = num(el.dataset.min, 0), max = num(el.dataset.max, 100);
    setValue(el, r, min + Math.min(1, Math.max(0, (x - b.left) / b.width)) * (max - min));
  }

  function hScroller(el) {
    for (let n = el; n && n.nodeType === 1 && n !== document.body; n = n.parentElement) {
      if (n.scrollWidth > n.clientWidth + 1 && /(auto|scroll)/.test(getComputedStyle(n).overflowX)) return n;
    }
    return null;
  }

  function play(plan, step) {
    const res = { step, kind: clean(plan.kind, 16), landed: null, missed: false, shifted: false, moved: 0, typed: '',
      slips: 0, changed: [], writes: [], locked: null, keyboard: false, page: pageId() };
    const main = scroller();
    const y0 = main.scrollTop;
    const target = typeof plan.target === 'string' ? document.querySelector('[data-tid="' + CSS.escape(plan.target) + '"]') : null;
    const targetBox = target ? target.getBoundingClientRect() : null;
    const lead = Math.max(0, num(plan.latencyMs, 0)) + Math.max(0, num(plan.hesitateMs, 0));
    const points = Array.isArray(plan.points) ? plan.points.filter((p) => plainObject(p) && Number.isFinite(p.t) && Number.isFinite(p.x) && Number.isFinite(p.y)) : [];
    const keys = Array.isArray(plan.keys) ? plan.keys.filter((k) => plainObject(k) && Number.isFinite(k.t) && typeof k.key === 'string') : [];
    const acc = { text: '', changed: false, enter: null, nofield: false };
    let g = null;              // the stroke in progress
    let ups = 0;
    const flings = [];

    const onPoint = (p) => {
      if (p.phase === 'down') {
        stopFling();
        const at = touchAt(p.x, p.y);
        g = { x0: p.x, y0: p.y, x: p.x, y: p.y, t: p.t, lastT: p.t, vx: 0, vy: 0, at, mode: null, scrollEl: null };
        if (at.el && targetBox && target === at.el) {
          const b = at.el.getBoundingClientRect();
          if (Math.abs(b.top - targetBox.top) > 12 || Math.abs(b.left - targetBox.left) > 12) res.shifted = true;
        } else if (targetBox && target && !at.el) {
          const b = target.getBoundingClientRect();
          if (Math.abs(b.top - targetBox.top) > 12 || Math.abs(b.left - targetBox.left) > 12) res.shifted = true;
        }
        return;
      }
      if (!g) return;
      const dx = p.x - g.x, dy = p.y - g.y;
      const dt = Math.max(1, p.t - g.lastT);
      if (dx || dy) { g.vx = dx / dt; g.vy = dy / dt; }
      if (!g.mode && Math.hypot(p.x - g.x0, p.y - g.y0) > TAP_SLOP_PX) {
        const el = g.at.el;
        if (plan.kind === 'back' || (g.x0 <= 8 && p.x > g.x0)) g.mode = 'back';
        else if (el && kindOf(el) === 'slider' && !el.dataset.locked) g.mode = 'slide';
        else if (Math.abs(p.x - g.x0) > Math.abs(p.y - g.y0) && g.at.hit && hScroller(g.at.hit)) { g.mode = 'hscroll'; g.scrollEl = hScroller(g.at.hit); }
        else { g.mode = 'scroll'; g.scrollEl = scrollerAt(g.at.hit); }
      }
      if (g.mode === 'scroll') g.scrollEl.scrollTop -= dy;
      else if (g.mode === 'hscroll') g.scrollEl.scrollLeft -= dx;
      else if (g.mode === 'slide') slideTo(g.at.el, p.x);
      g.x = p.x; g.y = p.y; g.lastT = p.t;
      if (p.phase !== 'up') return;
      ups += 1;
      if (!g.mode) {
        if (g.at.el) press(g.at.el, p.x, p.y, plan.kind === 'hold', res);
        else if (!g.at.onKeyboard) { res.missed = true; if (focused) blur(); }
      } else if (g.mode === 'slide') {
        const el = g.at.el, r = rec(el);
        res.landed = tid(el);
        res.changed.push({ id: tid(el), value: r.value });
        const w = writeOf(el, r);
        if (w) res.writes.push(w);
        if (typeof r.opts.onChange === 'function') { try { r.opts.onChange(r.value); } catch (e) { send('error', { msg: clean(e && e.message, 200) }); } }
      } else if (g.mode === 'scroll' || g.mode === 'hscroll') {
        // a release while moving flings; the plan's own release speed for its first stroke
        let v = [g.vx, g.vy];
        if (ups === 1 && Array.isArray(plan.releaseV) && plan.releaseV.length === 2) v = plan.releaseV.map((n) => num(n, 0));
        const resting = ups === 1 && num(plan.restMs, 0) > 0;
        if (!resting && (Math.abs(v[0]) > 0.05 || Math.abs(v[1]) > 0.05)) {
          const vy = g.mode === 'scroll' ? -v[1] : 0, vx = g.mode === 'hscroll' ? -v[0] : 0;
          flings.push(startFling(g.scrollEl, vy, vx, num(plan.settleMs, 600)));
        }
      }
      if (plan.kind === 'back' || g.mode === 'back') {
        if (focused) { blur(); res.back = 'keyboard'; }
        else { const b = backPage(); if (b) res.nav = b; res.back = b ? 'page' : 'none'; }
      }
      g = null;
    };

    const onKey = (k) => {
      const before = acc.text.length;
      typeKey(k.key, acc);
      if (k.slip) res.slips += 1;
      return before;
    };

    const work = [];
    for (const p of points) work.push(later(lead + p.t, () => onPoint(p)));
    for (const k of keys) work.push(later(lead + k.t, () => onKey(k)));

    return new Promise((resolve) => {
      let finished = false;
      const finish = (extra) => {
        if (finished) return;
        finished = true;
        if (busy === me) busy = null;
        res.moved = Math.round(main.scrollTop - y0);
        res.typed = acc.text;
        res.keyboard = keyboardUp();
        if (acc.enter) {
          const el = document.querySelector('[data-tid="' + CSS.escape(acc.enter) + '"]');
          if (el) { const w = writeOf(el, rec(el)); if (w) res.writes.push(w); const fn = rec(el).opts.onEnter; if (typeof fn === 'function') { try { fn(valueOf(el, rec(el))); } catch (e) { /* page's own */ } } }
        }
        if (acc.nofield && keys.length) res.nofield = true;
        if (plan.missed === true && !res.landed) res.missed = true;
        if (target && res.landed && res.landed !== tid(target)) res.missed = true;
        resolve(Object.assign(res, extra || {}));
      };
      const me = { abort: () => finish({ stopped: true }) };
      busy = me;
      if (!points.length && !keys.length) { setTimeout(() => finish(), 0); return; }
      Promise.all(work).then(() => Promise.all(flings)).then(() => finish());
    });
  }

  // ---------------------------------------------------------------- a look

  function signature(state) {
    const s = scroller();
    let running = 0;
    try { running = document.getAnimations().filter((a) => a.playState === 'running').length; } catch (e) { running = 0; }
    return [s.scrollTop, s.scrollLeft, s.scrollHeight, innerWidth, innerHeight, state.mutations, running, fling ? 1 : 0].join(',');
  }

  const watch = { mutations: 0 };
  new MutationObserver(() => { watch.mutations += 1; }).observe(document, { subtree: true, childList: true, attributes: true, characterData: true });

  function settle() {
    return new Promise((resolve) => {
      const t0 = now();
      let last = signature(watch), stillSince = t0;
      const tick = () => {
        const t = now();
        const sig = signature(watch);
        if (sig !== last) { last = sig; stillSince = t; }
        if (t - stillSince >= SETTLE_STILL_MS || t - t0 >= SETTLE_MAX_MS) resolve(Math.round(t - t0));
        else setTimeout(tick, SETTLE_TICK_MS);
      };
      setTimeout(tick, SETTLE_TICK_MS);
    });
  }

  function touchablesNow(C, words) {
    const byEl = new Map();
    for (const w of words) {
      const t = w.el.closest('[data-touch]');
      if (t) { if (!byEl.has(t)) byEl.set(t, []); byEl.get(t).push(w.t); }
    }
    const wordsIn = (el) => words.filter((w) => el.contains(w.el)).map((w) => w.t);
    const out = [];
    for (const el of document.querySelectorAll('[data-touch]')) {
      if (el.closest(UNSEEN)) continue;
      const r = el.getBoundingClientRect();
      const left = Math.max(0, r.left), top = Math.max(0, r.top);
      const right = Math.min(innerWidth, r.right), bottom = Math.min(innerHeight, r.bottom);
      if (right - left < 2 || bottom - top < 2) continue;
      if (!shown(el, C)) continue;
      const boxes = clipBoxes(el, C);
      if (!boxes) continue;
      const vis = { left, top, width: right - left, height: bottom - top };
      const cx = left + vis.width / 2, cy = top + vis.height / 2;
      if (!inBoxes(cx, cy, boxes)) continue;
      if (!uncovered(vis, el)) continue;
      const rr = rec(el);
      const kind = kindOf(el);
      // labelled only by what is visible: the visible label it names (a field's words are its contents, not its
      // name), or its own words
      const named = el.dataset.labelBy ? document.getElementById(el.dataset.labelBy) : null;
      const byName = named ? wordsIn(named).join(' ') : '';
      const own = (byEl.get(el) || wordsIn(el)).join(' ');
      let label = VALUED.indexOf(kind) >= 0 ? (byName || own) : (own || byName);
      const item = { id: tid(el), kind, label: clean(label, LABEL_MAX), x: Math.round(left), y: Math.round(top),
        w: Math.round(vis.width), h: Math.round(vis.height), write: el.dataset.write || null,
        locked: el.dataset.locked ? (LOCK_WHY.indexOf(el.dataset.locked) >= 0 ? el.dataset.locked : 'held') : null };
      if (kind === 'slider') { item.value = Math.round(sliderFrac(el, rr) * 1e4) / 1e4; item.x = Math.round(r.left); item.w = Math.round(r.width); }
      else if (kind === 'toggle') item.on = !!rr.value;
      else if (kind === 'chip') item.on = !!rr.value;
      else if (kind === 'field' || kind === 'editor') { item.field = clean(el.dataset.kind || (kind === 'editor' ? 'code' : 'casual'), 16); item.focus = focused === el; }
      if (el.dataset.nav && PAGE_RE.test(el.dataset.nav)) item.nav = el.dataset.nav;
      out.push(item);
    }
    out.sort((a, b) => (Math.abs(a.y - b.y) > Math.min(a.h, b.h) / 2 ? a.y - b.y : a.x - b.x));
    return out.slice(0, MAX_TOUCHABLES);
  }

  async function look(mode) {
    const settledMs = await settle();
    const C = lookCache();
    const found = wordsNow(C);
    const touchables = touchablesNow(C, found);
    const words = found.map((w) => ({ t: w.t, x: w.x, y: w.y, w: w.w, h: w.h, size: w.size, weight: w.weight, block: w.block }));
    const s = scroller();
    const below = s.scrollTop + s.clientHeight < s.scrollHeight - 2;
    const above = s.scrollTop > 2;
    const title = document.querySelector('h1');
    return {
      mode,
      viewport: { w: innerWidth, h: innerHeight, scrollY: Math.round(s.scrollTop), pageH: s.scrollHeight },
      words,
      touchables,
      furniture: { page: pageId(), title: clean((title && title.textContent) || document.title, LABEL_MAX), keyboard: keyboardUp(),
        screensDown: Math.round(s.scrollTop / Math.max(1, innerHeight)), more: below && above ? 'both' : (below ? 'below' : (above ? 'above' : null)) },
      allText: allTextNow(),
      settledMs,
      dropped,
    };
  }

  // ---------------------------------------------------------------- his start page and history

  const TILES = [
    ['closet', 'Closet', 'art/stickers/sewing-machine.svg'],
    ['workshop', 'Workshop', 'art/stickers/wrench.svg'],
    ['phone', 'Phone', 'art/stickers/window-unit.svg'],
    ['history', 'History', 'art/stickers/radio.svg'],
  ];
  const PHONESET_TICKS = ['wallpaper', 'lockScreen', 'brightness', 'volume'];

  function on(sw, k) { return !!sw && sw[k] === 'on'; }

  // which tiles show: only those whose switches are on (there is no phone switch: Hands and any phone tick)
  function tilesOn(st) {
    const sw = plainObject(st.switches) ? st.switches : {};
    if (!on(sw, 'hands')) return [];
    const pa = plainObject(st.phoneAllowed) ? st.phoneAllowed : {};
    const out = [];
    if (on(sw, 'style')) out.push('closet');
    if (on(sw, 'addons')) out.push('workshop');
    if (PHONESET_TICKS.some((k) => pa[k] === true)) out.push('phone');
    out.push('history');
    return out;
  }

  function namesOf(st) {
    const style = plainObject(st.style) ? st.style : {};
    return plainObject(style.names) ? style.names : {};
  }

  function renderStart(st) {
    const names = namesOf(st);
    const h = document.getElementById('title');
    if (h) h.textContent = clean(names.start, 40) || 'Start';
    const box = document.getElementById('tiles');
    if (!box) return;
    const showing = tilesOn(st);
    const tiles = [];
    for (const [id, plain, art] of TILES) {
      if (showing.indexOf(id) < 0) continue;
      const t = document.createElement('div');
      t.className = 'space-tile';
      t.dataset.touch = 'link';
      t.dataset.nav = id;
      t.id = 'tile-' + id;
      const img = document.createElement('img'); img.src = art; img.alt = ''; img.className = 'space-tile-art';
      const name = document.createElement('span'); name.textContent = clean(names[id], 40) || plain;
      t.append(img, name);
      tiles.push(t);
    }
    box.replaceChildren(...tiles);
    for (const t of tiles) rec(t);
  }

  const DAY = { weekday: 'short', day: 'numeric', month: 'short' };
  const TIME = { hour: 'numeric', minute: '2-digit' };

  function when(ms) {
    const d = new Date(ms);
    if (!Number.isFinite(d.getTime())) return '';
    return d.toLocaleDateString(undefined, DAY) + ', ' + d.toLocaleTimeString(undefined, TIME);
  }

  // his phone time: sessions {at, minutes, pages: [names]} or single pages {at, page, title}, newest first
  function renderHistory(st) {
    const box = document.getElementById('history');
    if (!box) return;
    const list = Array.isArray(st.history) ? st.history.filter(plainObject).slice(-200) : [];
    list.sort((a, b) => num(b.at, 0) - num(a.at, 0));
    const rows = [];
    for (const e of list) {
      const row = document.createElement('div');
      row.className = 'space-row';
      row.dataset.touch = 'item';
      const top = document.createElement('div'); top.className = 'space-row-head';
      const mins = Number.isFinite(e.minutes) ? ' · ' + Math.max(0, Math.round(e.minutes)) + ' min' : '';
      top.textContent = when(num(e.at, 0)) + mins;
      const pages = Array.isArray(e.pages) ? e.pages.map((p) => clean(p, 40)).filter(Boolean).slice(0, 20) : [];
      if (!pages.length && (e.title || e.page)) pages.push(clean(e.title || e.page, 40));
      const sub = document.createElement('div'); sub.className = 'space-row-sub';
      sub.textContent = pages.join(' · ');
      row.append(top, sub);
      rows.push(row);
    }
    if (!rows.length) {
      const none = document.createElement('p'); none.className = 'space-quiet'; none.textContent = 'Nothing yet.';
      rows.push(none);
    }
    box.replaceChildren(...rows);
    for (const r of rows) if (r.dataset.touch) rec(r);
  }

  // ---------------------------------------------------------------- start up

  function wire() {
    for (const el of document.querySelectorAll('[data-touch]')) rec(el);
    const page = pageId();
    if (page === 'start' && !lastState) renderStart({});
    if (page === 'history' && !lastState) renderHistory({});
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', wire); else wire();

  window.Space = Object.freeze({
    control,
    clean: (s, max) => clean(s, max),
    onState(fn) { if (typeof fn === 'function') { stateFns.push(fn); if (lastState) fn(lastState); } },
    get state() { return lastState; },
    get page() { return pageId(); },
    nav(page) { if (typeof page === 'string' && PAGE_RE.test(page)) send('nav', { page }); },
    wire,
  });
})();
