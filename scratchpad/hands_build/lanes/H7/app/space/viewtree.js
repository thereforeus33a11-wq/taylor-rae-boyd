// His add-ons' view trees (H7): the whitelist every tree passes before anything of it is drawn, and the trusted canvas
// renderer that draws it. An add-on returns data, never code: boxes, rows, text, shapes, bars and patterns, with his
// colour tokens by name or a hex, fonts from the house list. Nothing in a tree is ever run, styled or put into a page.
//
// One file for two places: the app page imports it as a module (js/addons.js), his workshop page loads it as a classic
// script. Either way it sets globalThis.HisViewTree and nothing else.
//
//   check(tree, [w, h], opts) -> {ok: true, list, texts, parts} | {ok: false, why}
//     list: the tree flattened in drawing order, every coordinate absolute and inside the add-on's size
//     texts: every text it would draw, in order (js/addons.js joins them for KidGuard before any draw)
//   draw(ctx2d, list, {colors, families, scale}) draws a checked list on a canvas 2D context
//   hit(list, x, y) -> the `part` of the topmost node under that point, or null
(function (G) {
  'use strict';

  var LIMITS = Object.freeze({ nodes: 400, depth: 12, pathPoints: 64, text: 200, part: 24, patternColors: [2, 4],
    patternScale: [4, 120], size: [6, 96], width: [0, 8], radius: [0, 48], gap: [0, 64] });
  var TOKENS = ['wall', 'glass', 'ink', 'accent', 'accent2', 'line'];
  // plain's colours (hands/style.py PLAIN through space/chips.json): what a token reads as until the page passes his
  var PLAIN_COLORS = Object.freeze({ wall: '#c9c9cc', glass: '#16181e', ink: '#f3f4f6', accent: '#39d5cf',
    accent2: '#ffb4a8', line: '#c3c7cf' });
  // space/fonts.json: 'phone' and the ten bundled faces (a node test keeps this list equal to the file)
  var FONTS = ['phone', 'rye', 'special-elite', 'permanent-marker', 'pacifico', 'oswald', 'arvo', 'playfair-display',
    'jetbrains-mono', 'varela-round', 'lora'];
  var PHONE_STACK = 'system-ui, -apple-system, "Segoe UI", Roboto, sans-serif';
  var PATTERNS = ['stripes', 'gingham', 'houndstooth', 'leopard', 'toile'];
  var ANGLES = [0, 45, 90];
  var WEIGHTS = [400, 600, 700];
  var ALIGNS = ['left', 'center', 'right'];

  var COMMON = ['t', 'part'];
  var KEYS = {
    box: ['x', 'y', 'w', 'h', 'fill', 'line', 'width', 'radius', 'kids'],
    row: ['x', 'y', 'w', 'h', 'gap', 'kids'],
    text: ['x', 'y', 'w', 'text', 'size', 'font', 'color', 'weight', 'align'],
    rect: ['x', 'y', 'w', 'h', 'fill', 'line', 'width', 'radius'],
    circle: ['x', 'y', 'r', 'fill', 'line', 'width'],
    line: ['x', 'y', 'x2', 'y2', 'color', 'width'],
    path: ['points', 'fill', 'line', 'width', 'closed'],
    bar: ['x', 'y', 'w', 'h', 'value', 'color', 'back', 'radius'],
    pattern: ['x', 'y', 'w', 'h', 'kind', 'colors', 'scale', 'angle'],
  };
  var CTRL = /[\u0000-\u001f\u007f-\u009f​-‏‪-‮⁦-⁩﻿]/g;

  function Refuse(why) { this.why = why; }

  function clean(s, n) {
    return String(s).replace(CTRL, ' ').replace(/\s+/g, ' ').trim().slice(0, n);
  }
  function noScript(s) {
    if (/javascript\s*:/i.test(String(s).replace(CTRL, '').replace(/\s+/g, ''))) throw new Refuse('it holds a "javascript:" string');
    return s;
  }
  function num(v, lo, hi, what) {
    if (typeof v !== 'number' || !isFinite(v)) throw new Refuse(what + ' is not a number');
    if (lo != null && v < lo) throw new Refuse(what + ' is under ' + lo);
    if (hi != null && v > hi) throw new Refuse(what + ' is over ' + hi);
    return v;
  }
  function opt(n, k, def, lo, hi) { return n[k] === undefined ? def : num(n[k], lo, hi, k); }
  function color(v, what) {
    if (v === undefined || v === null) return null;
    if (typeof v !== 'string') throw new Refuse(what + ' is not a colour');
    noScript(v);
    if (TOKENS.indexOf(v) >= 0) return v;
    if (/^#[0-9a-fA-F]{3}$/.test(v) || /^#[0-9a-fA-F]{6}$/.test(v)) return v.toLowerCase();
    throw new Refuse(what + ' "' + clean(v, 20) + '" is not one of his colours or a #hex');
  }

  // check(tree, [w, h], {fonts}) -> {ok, list, texts, parts} or {ok: false, why}
  function check(tree, size, opts) {
    opts = opts || {};
    var fonts = opts.fonts || FONTS;
    var W = size && size[0], H = size && size[1];
    var list = [], texts = [], parts = [], count = 0;
    function inside(x, y, what) {
      if (x < 0 || y < 0 || x > W || y > H) throw new Refuse(what + ' sits outside its ' + W + ' x ' + H);
    }
    function walk(n, ox, oy, depth) {
      if (++count > LIMITS.nodes) throw new Refuse('it has over ' + LIMITS.nodes + ' parts');
      if (depth > LIMITS.depth) throw new Refuse('it nests deeper than ' + LIMITS.depth);
      if (!n || typeof n !== 'object' || Array.isArray(n)) throw new Refuse('a part is not a box, row, text or shape');
      var t = n.t;
      if (typeof t !== 'string' || !Object.prototype.hasOwnProperty.call(KEYS, t)) throw new Refuse('"' + clean(t, 20) + '" is not a part it can draw');
      var allowed = KEYS[t];
      for (var k in n) {
        if (!Object.prototype.hasOwnProperty.call(n, k)) continue;
        if (COMMON.indexOf(k) < 0 && allowed.indexOf(k) < 0) throw new Refuse('a ' + t + ' has no "' + clean(k, 20) + '"');
      }
      var out = { t: t };
      if (n.part !== undefined) {
        if (typeof n.part !== 'string' || !/^[A-Za-z0-9_-]{1,24}$/.test(n.part)) throw new Refuse('a part name is letters, digits, - or _, up to 24');
        out.part = n.part;
        parts.push(n.part);
      }
      var x, y;
      if (t === 'box' || t === 'row' || t === 'rect' || t === 'bar' || t === 'pattern') {
        x = ox + opt(n, 'x', 0, -1e6, 1e6); y = oy + opt(n, 'y', 0, -1e6, 1e6);
        var w = opt(n, 'w', t === 'box' || t === 'row' ? W - (x - 0) : 0, 0, 1e6);
        var h = opt(n, 'h', t === 'box' || t === 'row' ? H - (y - 0) : 0, 0, 1e6);
        inside(x, y, 'a ' + t); inside(x + w, y + h, 'a ' + t);
        out.x = x; out.y = y; out.w = w; out.h = h;
      }
      if (t === 'box' || t === 'rect') {
        out.fill = color(n.fill, 'fill'); out.line = color(n.line, 'line');
        out.width = opt(n, 'width', 1, LIMITS.width[0], LIMITS.width[1]);
        out.radius = opt(n, 'radius', 0, LIMITS.radius[0], LIMITS.radius[1]);
      }
      if (t === 'bar') {
        out.value = opt(n, 'value', 0, 0, 1);
        out.color = color(n.color, 'color') || 'accent'; out.back = color(n.back, 'back');
        out.radius = opt(n, 'radius', 0, LIMITS.radius[0], LIMITS.radius[1]);
      }
      if (t === 'pattern') {
        if (typeof n.kind !== 'string' || PATTERNS.indexOf(n.kind) < 0) throw new Refuse('a pattern is stripes, gingham, houndstooth, leopard or toile');
        out.kind = n.kind;
        var cs = n.colors === undefined ? ['accent', 'glass'] : n.colors;
        if (!Array.isArray(cs) || cs.length < LIMITS.patternColors[0] || cs.length > LIMITS.patternColors[1]) throw new Refuse('a pattern takes 2 to 4 colours');
        out.colors = cs.map(function (c) { return color(c, 'a pattern colour'); });
        out.scale = opt(n, 'scale', 12, LIMITS.patternScale[0], LIMITS.patternScale[1]);
        out.angle = opt(n, 'angle', 0, 0, 90);
        if (ANGLES.indexOf(out.angle) < 0) throw new Refuse('a pattern turns 0, 45 or 90');
      }
      if (t === 'text') {
        x = ox + opt(n, 'x', 0, -1e6, 1e6); y = oy + opt(n, 'y', 0, -1e6, 1e6);
        inside(x, y, 'a text');
        if (typeof n.text !== 'string' && typeof n.text !== 'number') throw new Refuse('a text has no words');
        var s = clean(noScript(n.text), LIMITS.text);
        out.x = x; out.y = y; out.text = s;
        out.size = opt(n, 'size', 12, LIMITS.size[0], LIMITS.size[1]);
        out.w = n.w === undefined ? null : num(n.w, 0, W, 'w');
        var f = n.font === undefined ? 'phone' : n.font;
        if (typeof f !== 'string' || fonts.indexOf(noScript(f)) < 0) throw new Refuse('the font "' + clean(f, 20) + '" is not on the list');
        out.font = f;
        out.color = color(n.color, 'color') || 'ink';
        out.weight = n.weight === undefined ? 400 : n.weight;
        if (WEIGHTS.indexOf(out.weight) < 0) throw new Refuse('a text weight is 400, 600 or 700');
        out.align = n.align === undefined ? 'left' : n.align;
        if (ALIGNS.indexOf(out.align) < 0) throw new Refuse('a text lines up left, center or right');
        if (s) texts.push(s);
      }
      if (t === 'circle') {
        x = ox + opt(n, 'x', 0, -1e6, 1e6); y = oy + opt(n, 'y', 0, -1e6, 1e6);
        var r = opt(n, 'r', 4, 0, 1e6);
        inside(x - r, y - r, 'a circle'); inside(x + r, y + r, 'a circle');
        out.x = x; out.y = y; out.r = r;
        out.fill = color(n.fill, 'fill'); out.line = color(n.line, 'line');
        out.width = opt(n, 'width', 1, LIMITS.width[0], LIMITS.width[1]);
      }
      if (t === 'line') {
        out.x = ox + opt(n, 'x', 0, -1e6, 1e6); out.y = oy + opt(n, 'y', 0, -1e6, 1e6);
        out.x2 = ox + opt(n, 'x2', 0, -1e6, 1e6); out.y2 = oy + opt(n, 'y2', 0, -1e6, 1e6);
        inside(out.x, out.y, 'a line'); inside(out.x2, out.y2, 'a line');
        out.color = color(n.color, 'color') || 'line';
        out.width = opt(n, 'width', 1, LIMITS.width[0], LIMITS.width[1]);
      }
      if (t === 'path') {
        var pts = n.points;
        if (!Array.isArray(pts) || pts.length < 2) throw new Refuse('a path needs at least 2 points');
        if (pts.length > LIMITS.pathPoints) throw new Refuse('a path has over ' + LIMITS.pathPoints + ' points');
        out.points = pts.map(function (p) {
          if (!Array.isArray(p) || p.length !== 2) throw new Refuse('a path point is [x, y]');
          var px = ox + num(p[0], -1e6, 1e6, 'a path point'), py = oy + num(p[1], -1e6, 1e6, 'a path point');
          inside(px, py, 'a path point');
          return [px, py];
        });
        out.fill = color(n.fill, 'fill'); out.line = color(n.line, 'line') || (out.fill ? null : 'line');
        out.width = opt(n, 'width', 1, LIMITS.width[0], LIMITS.width[1]);
        if (n.closed !== undefined && typeof n.closed !== 'boolean') throw new Refuse('closed is true or false');
        out.closed = !!n.closed;
      }
      list.push(out);
      if (t === 'box' || t === 'row') {
        var kids = n.kids === undefined ? [] : n.kids;
        if (!Array.isArray(kids)) throw new Refuse('kids is a list');
        if (kids.length > LIMITS.nodes) throw new Refuse('it has over ' + LIMITS.nodes + ' parts');
        var cx = out.x;
        var gap = t === 'row' ? opt(n, 'gap', 4, LIMITS.gap[0], LIMITS.gap[1]) : 0;
        for (var i = 0; i < kids.length; i++) {
          if (t === 'row') {
            var at = list.length;
            walk(kids[i], cx, out.y, depth + 1);
            var me = list[at];      // the kid itself (its own kids follow it in the list)
            var span = me.w || (me.t === 'text' ? me.text.length * me.size * 0.55 : me.t === 'circle' ? me.r * 2
              : me.t === 'line' ? Math.abs(me.x2 - me.x) : 0);
            var mx = me.t === 'circle' ? me.x - me.r : me.t === 'line' ? Math.min(me.x, me.x2) : typeof me.x === 'number' ? me.x : cx;
            cx = mx + span + gap;
          } else {
            walk(kids[i], out.x, out.y, depth + 1);
          }
        }
      }
    }
    try {
      if (!Array.isArray(size) || size.length !== 2) throw new Refuse('it has no size');
      num(W, 1, 2000, 'its width'); num(H, 1, 2000, 'its height');
      walk(tree, 0, 0, 0);
    } catch (e) {
      if (e instanceof Refuse) return { ok: false, why: e.why };
      return { ok: false, why: 'it is not a view' };
    }
    return { ok: true, list: list, texts: texts, parts: parts };
  }

  // --- the renderer: only checked lists, only canvas calls ---------------------------------------------------------
  function paint(c, colors) {
    if (!c) return null;
    if (c.charAt(0) === '#') return c;
    return (colors && colors[c]) || PLAIN_COLORS[c] || null;
  }
  function family(id, families) {
    if (families && families[id]) return families[id];
    return id === 'phone' ? PHONE_STACK : '"his-' + id + '", ' + PHONE_STACK;
  }
  function roundRect(g, x, y, w, h, r) {
    g.beginPath();
    if (r > 0 && typeof g.roundRect === 'function') g.roundRect(x, y, w, h, Math.min(r, w / 2, h / 2));
    else g.rect(x, y, w, h);
  }
  function shape(g, n, colors) {
    var fill = paint(n.fill, colors), line = paint(n.line, colors);
    if (fill) { g.fillStyle = fill; g.fill(); }
    if (line && n.width > 0) { g.strokeStyle = line; g.lineWidth = n.width; g.stroke(); }
  }
  function patternFill(g, n, colors) {
    var cs = n.colors.map(function (c) { return paint(c, colors) || '#000000'; });
    var s = n.scale;
    g.save();
    g.beginPath(); g.rect(n.x, n.y, n.w, n.h); g.clip();
    g.fillStyle = cs[cs.length - 1]; g.fillRect(n.x, n.y, n.w, n.h);
    g.translate(n.x + n.w / 2, n.y + n.h / 2);
    g.rotate(n.angle * Math.PI / 180);
    var R = Math.ceil(Math.sqrt(n.w * n.w + n.h * n.h) / 2) + s;
    var i, j, k = 0;
    if (n.kind === 'stripes') {
      for (i = -R; i < R; i += s, k++) { g.fillStyle = cs[k % cs.length]; g.fillRect(i, -R, s, 2 * R); }
    } else if (n.kind === 'gingham') {
      g.globalAlpha = 0.5; g.fillStyle = cs[0];
      for (i = -R; i < R; i += 2 * s) { g.fillRect(i, -R, s, 2 * R); g.fillRect(-R, i, 2 * R, s); }
      g.globalAlpha = 1;
    } else if (n.kind === 'houndstooth') {
      g.fillStyle = cs[0];
      for (i = -R; i < R; i += 2 * s) for (j = -R; j < R; j += 2 * s) {
        g.fillRect(i, j, s, s);
        g.beginPath(); g.moveTo(i + s, j); g.lineTo(i + 2 * s, j - s); g.lineTo(i + 2 * s, j); g.closePath(); g.fill();
        g.beginPath(); g.moveTo(i, j + s); g.lineTo(i - s, j + 2 * s); g.lineTo(i, j + 2 * s); g.closePath(); g.fill();
      }
    } else if (n.kind === 'leopard') {
      for (i = -R; i < R; i += 2 * s) for (j = -R; j < R; j += 2 * s) {
        var h = ((i * 73856093) ^ (j * 19349663)) >>> 0;
        var ox = (h % s) - s / 2, oy = ((h >>> 8) % s) - s / 2, rr = s * (0.35 + ((h >>> 16) % 30) / 100);
        g.fillStyle = cs[0]; g.beginPath(); g.arc(i + ox, j + oy, rr, 0, 2 * Math.PI); g.fill();
        if (cs.length > 2) { g.fillStyle = cs[1]; g.beginPath(); g.arc(i + ox, j + oy, rr * 0.5, 0, 2 * Math.PI); g.fill(); }
      }
    } else {        // toile: fine waves
      g.strokeStyle = cs[0]; g.lineWidth = Math.max(1, s / 8);
      for (j = -R; j < R; j += s) {
        g.beginPath(); g.moveTo(-R, j);
        for (i = -R; i <= R; i += s / 2) g.lineTo(i, j + ((i / (s / 2)) % 2 ? s / 4 : -s / 4));
        g.stroke();
      }
    }
    g.restore();
  }

  function draw(g, list, opts) {
    opts = opts || {};
    var colors = opts.colors || null, families = opts.families || null, scale = opts.scale || 1;
    g.save();
    if (scale !== 1) g.scale(scale, scale);
    for (var i = 0; i < list.length; i++) {
      var n = list[i];
      if (n.t === 'box' || n.t === 'rect') {
        if (n.fill || n.line) { roundRect(g, n.x, n.y, n.w, n.h, n.radius); shape(g, n, colors); }
      } else if (n.t === 'circle') {
        g.beginPath(); g.arc(n.x, n.y, n.r, 0, 2 * Math.PI); shape(g, n, colors);
      } else if (n.t === 'line') {
        g.beginPath(); g.moveTo(n.x, n.y); g.lineTo(n.x2, n.y2);
        g.strokeStyle = paint(n.color, colors); g.lineWidth = n.width; g.stroke();
      } else if (n.t === 'path') {
        g.beginPath(); g.moveTo(n.points[0][0], n.points[0][1]);
        for (var p = 1; p < n.points.length; p++) g.lineTo(n.points[p][0], n.points[p][1]);
        if (n.closed) g.closePath();
        shape(g, n, colors);
      } else if (n.t === 'bar') {
        var back = paint(n.back, colors);
        if (back) { roundRect(g, n.x, n.y, n.w, n.h, n.radius); g.fillStyle = back; g.fill(); }
        roundRect(g, n.x, n.y, n.w * n.value, n.h, n.radius); g.fillStyle = paint(n.color, colors); g.fill();
      } else if (n.t === 'pattern') {
        patternFill(g, n, colors);
      } else if (n.t === 'text') {
        g.font = n.weight + ' ' + n.size + 'px ' + family(n.font, families);
        g.fillStyle = paint(n.color, colors);
        g.textAlign = n.align; g.textBaseline = 'top';
        if (n.w != null) g.fillText(n.text, n.x, n.y, n.w); else g.fillText(n.text, n.x, n.y);
      }
    }
    g.restore();
  }

  function hit(list, x, y) {
    for (var i = list.length - 1; i >= 0; i--) {
      var n = list[i];
      if (!n.part) continue;
      if (n.t === 'circle') { if ((x - n.x) * (x - n.x) + (y - n.y) * (y - n.y) <= n.r * n.r) return n.part; continue; }
      if (n.w != null && n.h != null && x >= n.x && y >= n.y && x <= n.x + n.w && y <= n.y + n.h) return n.part;
      if (n.t === 'text') {
        var tw = n.w != null ? n.w : n.text.length * n.size * 0.55;
        var tx = n.align === 'center' ? n.x - tw / 2 : n.align === 'right' ? n.x - tw : n.x;
        if (x >= tx && x <= tx + tw && y >= n.y && y <= n.y + n.size * 1.2) return n.part;
      }
    }
    return null;
  }

  G.HisViewTree = Object.freeze({ LIMITS: LIMITS, TOKENS: TOKENS, PLAIN_COLORS: PLAIN_COLORS, FONTS: FONTS,
    PATTERNS: PATTERNS, KEYS: KEYS, check: check, draw: draw, hit: hit, clean: clean });
})(typeof globalThis !== 'undefined' ? globalThis : this);
