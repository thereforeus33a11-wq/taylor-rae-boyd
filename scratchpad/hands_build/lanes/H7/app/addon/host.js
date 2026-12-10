// The add-on host (H7): runs one of his add-ons inside QuickJS, in this sandboxed frame (an opaque origin with no
// network, no storage, no page of its own). It takes the first `init` from the page that framed it, with one port, and
// from then on talks only over that port in a fixed vocabulary; anything else is dropped and counted.
//
//   page -> frame: load {code, kind, size, state, api} · draw {api} · tap {part, api} · stop
//   frame -> page: loaded {kind, size, every} · draw {tree} (a widget or tool) or draw {style} (a theme) ·
//                  state {json} · proposal {kind, def, id} · tell {text} · error {line, msg, why}
//
// One runtime per add-on: 4 MB of memory, a 256 KB stack, and an interrupt that stops any call after 15 ms. Inside it
// there is no fetch, no timers, no page, no storage and no clock: only what the page passes in with each call (his
// Texas time, his face word, his style, the add-on's own state, a tool's input). Whatever an add-on returns is data
// the page checks against the view-tree whitelist before it draws anything.
(function () {
  'use strict';
  var MEMORY = 4 * 1024 * 1024;
  var STACK = 256 * 1024;
  var CALL_MS = 15;
  var CODE_MAX = 16 * 1024;
  var MSG_MAX = 256 * 1024;       // the largest message this frame sends (a view tree past it is refused here)
  var STATE_MAX = 8 * 1024;
  var PROPOSAL_MAX = 16 * 1024;
  var IN = { load: 1, draw: 1, tap: 1, stop: 1 };

  var port = null;
  var dropped = 0;
  var engine = null;      // the QuickJS module, compiled once per frame
  var rt = null;
  var vm = null;
  var info = null;        // {kind, size, every}
  var stopped = false;
  var queue = Promise.resolve();

  // Inside QuickJS: widget(), tool(), theme() register the add-on; __run(op, json) calls it and answers one JSON text
  // with the result and what it asked for on the way (a state save, a proposal, a line for the owner). The clock is
  // taken away: his add-on reads Texas time from api.now(), nothing finer.
  var PRELUDE = [
    '(function (G) {',
    '  "use strict";',
    '  var def = null, out = [], seq = 0;',
    '  var STATE_MAX = ' + STATE_MAX + ', PROPOSAL_MAX = ' + PROPOSAL_MAX + ';',
    '  delete G.Date;',
    '  function reg(kind) { return function (d) {',
    '    if (def) throw new Error("one widget, tool or theme to an add-on");',
    '    if (!d || typeof d !== "object") throw new TypeError(kind + "() takes an object");',
    '    def = { kind: kind, d: d }; }; }',
    '  G.widget = reg("widget"); G.tool = reg("tool"); G.theme = reg("theme");',
    '  function plain(v, depth) {',
    '    if (depth > 32) return false;',
    '    if (v === null || typeof v === "boolean" || typeof v === "string") return true;',
    '    if (typeof v === "number") return isFinite(v);',
    '    if (Array.isArray(v)) { for (var i = 0; i < v.length; i++) if (!plain(v[i], depth + 1)) return false; return true; }',
    '    if (typeof v !== "object") return false;',
    '    var p = Object.getPrototypeOf(v); if (p !== Object.prototype && p !== null) return false;',
    '    for (var k in v) if (Object.prototype.hasOwnProperty.call(v, k) && !plain(v[k], depth + 1)) return false;',
    '    return true; }',
    '  function data(v, max, what) {',
    '    if (!plain(v, 0)) return { why: what + " isn\'t plain data (only words, numbers, true/false, lists and objects)" };',
    '    var s = JSON.stringify(v);',
    '    if (s.length > max) return { why: what + " is over " + Math.round(max / 1024) + " KB" };',
    '    return { s: s }; }',
    '  function copy(v) { return v === undefined ? undefined : JSON.parse(JSON.stringify(v)); }',
    '  function node(t, p, more) { var n = {}, k;',
    '    if (p && typeof p === "object") for (k in p) if (Object.prototype.hasOwnProperty.call(p, k)) n[k] = p[k];',
    '    for (k in more) n[k] = more[k]; n.t = t; return n; }',
    '  function propose(kind, v) {',
    '    var d = data(v, PROPOSAL_MAX, "the " + kind);',
    '    if (d.why) return { ok: false, why: d.why };',
    '    var id = kind + "-" + (++seq);',
    '    out.push({ type: "proposal", kind: kind, id: id, def: JSON.parse(d.s) });',
    '    return { ok: true, id: id }; }',
    '  function api(a) {',
    '    var o = {',
    '      now: function () { return copy(a.now); },',
    '      face: function () { return a.face == null ? null : String(a.face); },',
    '      style: function () { return copy(a.style); },',
    '      state: copy(a.state), input: copy(a.input),',
    '      rand: function () { return Math.random(); },',
    '      save: function (s) { var d = data(s, STATE_MAX, "its state"); if (d.why) throw new Error(d.why);',
    '        out.push({ type: "state", json: d.s }); o.state = JSON.parse(d.s); },',
    '      garment: function (v) { return propose("garment", v); },',
    '      print: function (v) { return propose("print", v); },',
    '      tell: function (t) { if (def.kind !== "widget") throw new Error("only a widget can tell");',
    '        out.push({ type: "tell", text: String(t).slice(0, 80) }); },',
    '      box: function (p, kids) { return node("box", p, { kids: kids || [] }); },',
    '      row: function (p, kids) { return node("row", p, { kids: kids || [] }); },',
    '      text: function (s, p) { return node("text", p, { text: String(s) }); },',
    '      rect: function (p) { return node("rect", p, {}); },',
    '      circle: function (p) { return node("circle", p, {}); },',
    '      line: function (p) { return node("line", p, {}); },',
    '      path: function (points, p) { return node("path", p, { points: points }); },',
    '      bar: function (value, p) { return node("bar", p, { value: value }); },',
    '      pattern: function (kind, p) { return node("pattern", p, { kind: kind }); }',
    '    };',
    '    return o; }',
    '  function size(kind, s) { var max = kind === "tool" ? [360, 600] : [160, 96];',
    '    if (!Array.isArray(s) || s.length !== 2) return max;',
    '    return [Math.max(8, Math.min(max[0], Math.floor(+s[0] || max[0]))), Math.max(8, Math.min(max[1], Math.floor(+s[1] || max[1])))]; }',
    '  function every(kind, e) { var lo = kind === "theme" ? 60 : 1; e = Math.floor(+e || 60);',
    '    return Math.max(lo, Math.min(3600, e)); }',
    '  G.__run = function (op, json) {',
    '    out = [];',
    '    if (!def) throw new Error("there is no widget(), tool() or theme() in it");',
    '    var d = def.d, kind = def.kind;',
    '    if (op === "load") return JSON.stringify({ kind: kind, size: kind === "theme" ? null : size(kind, d.size), every: every(kind, d.every) });',
    '    var a = JSON.parse(json), o = api(a), res = {};',
    '    if (kind === "theme") {',
    '      if (typeof d.style !== "function") throw new Error("a theme needs style(api)");',
    '      if (op === "draw") res.style = d.style(o);',
    '    } else {',
    '      if (typeof d.draw !== "function") throw new Error("a " + kind + " needs draw(api)");',
    '      if (op === "tap" && typeof d.tap === "function") d.tap(o, String(a.part));',
    '      res.tree = d.draw(o);',
    '      if (Array.isArray(res.tree)) res.tree = node("box", {}, { kids: res.tree });',
    '    }',
    '    res.out = out;',
    '    return JSON.stringify(res);',
    '  };',
    '})(globalThis);'
  ].join('\n');

  function send(msg) {
    if (!port || stopped) return;
    try { port.postMessage(msg); } catch (e) { /* the page went away */ }
  }

  function cut(s, n) {
    return String(s == null ? '' : s).replace(/[\u0000-\u001f\u007f-\u009f​-‏‪-‮⁦-⁩]/g, ' ').slice(0, n);
  }

  // an error as the page shows it: the line of his code, the engine's words cut short, and what kind of break it was
  function report(err) {
    var name = err && err.name ? String(err.name) : '';
    var msg = err && err.message != null ? String(err.message) : String(err);
    var stack = err && err.stack ? String(err.stack) : '';
    var m = /addon\.js:(\d+)/.exec(stack);
    var line = m ? +m[1] : err && typeof err.lineNumber === 'number' && /addon\.js/.test(stack) ? err.lineNumber : null;
    var why = /interrupted/i.test(msg) ? 'slow' : /out of memory/i.test(msg) ? 'memory'
      : /stack overflow/i.test(msg) ? 'stack' : name === 'SyntaxError' ? 'syntax'
      : name === 'ReferenceError' ? 'unset' : name === 'TypeError' ? 'type' : 'other';
    return { type: 'error', line: line, msg: cut((name ? name + ': ' : '') + msg, 200), why: why };
  }

  function deadline(ms) {
    rt.setInterruptHandler(QuickJSHost.shouldInterruptAfterDeadline(Date.now() + ms));
  }

  function text(h) {
    return vm.typeof(h) === 'string' ? vm.getString(h) : '';
  }

  // what was thrown, read as plain words under the same interrupt (a getter of his on the error runs no longer than
  // any call); never through JSON, so nothing of his runs without the deadline
  function thrown(h) {
    var t = vm.typeof(h);
    if (t !== 'object') {
      return { name: '', message: t === 'string' ? vm.getString(h) : t === 'number' ? String(vm.getNumber(h)) : t };
    }
    deadline(CALL_MS);
    try {
      var out = {};
      ['name', 'message', 'stack', 'lineNumber'].forEach(function (k) {
        var p = vm.getProp(h, k);
        out[k] = vm.typeof(p) === 'number' ? vm.getNumber(p) : text(p);
        p.dispose();
      });
      return out;
    } catch (e) {
      return { name: 'InternalError', message: 'interrupted' };
    } finally {
      rt.removeInterruptHandler();
    }
  }

  // run one piece of code inside the add-on's runtime with the 15 ms interrupt; -> {value: a string or null} or
  // {error}. Only a string comes back out (the house's __run answers one JSON text); any other value is dropped
  // unread, so nothing of his runs after the deadline.
  function run(src, file) {
    deadline(CALL_MS);
    var r;
    try {
      r = vm.evalCode(src, file);
    } catch (e) {
      rt.removeInterruptHandler();
      return { error: { name: 'InternalError', message: 'the engine broke: ' + cut(e && e.message, 80) }, broken: true };
    }
    rt.removeInterruptHandler();
    if (r.error) {
      var e = thrown(r.error);
      r.error.dispose();
      return { error: e };
    }
    var v = vm.typeof(r.value) === 'string' ? vm.getString(r.value) : null;
    r.value.dispose();
    return { value: v };
  }

  function dispose() {
    try { if (vm) vm.dispose(); } catch (e) { /* fine */ }
    try { if (rt) rt.dispose(); } catch (e) { /* fine */ }
    vm = null; rt = null; info = null;
  }

  function load(m) {
    var code = m.code;
    if (typeof code !== 'string' || code.length > CODE_MAX * 4 || new Blob([code]).size > CODE_MAX) {
      return send({ type: 'error', line: null, msg: 'the code is missing or over 16 KB', why: 'size' });
    }
    return engine.then(function (mod) {
      if (stopped) return;
      dispose();
      rt = mod.newRuntime();
      rt.setMemoryLimit(MEMORY);
      rt.setMaxStackSize(STACK);
      vm = rt.newContext();
      var p = vm.evalCode(PRELUDE, 'house.js');       // the house's own, no deadline
      if (p.error) { p.error.dispose(); dispose(); return send({ type: 'error', line: null, msg: 'the host broke', why: 'other' }); }
      p.value.dispose();
      var r = run(code, 'addon.js');
      if (r.error) return send(report(r.error));
      var d = run('__run("load", "{}")', 'house.js');
      if (d.error) return send(report(d.error));
      var got = null;
      try { got = JSON.parse(d.value); } catch (e) { got = null; }
      if (!got || typeof got !== 'object' || ['widget', 'tool', 'theme'].indexOf(got.kind) < 0) {
        return send({ type: 'error', line: null, msg: 'the house could not read what it is', why: 'other' });
      }
      if (m.kind && got.kind !== m.kind) {
        return send({ type: 'error', line: null, msg: 'it is a ' + got.kind + ', saved as a ' + cut(m.kind, 10), why: 'kind' });
      }
      info = got;
      send({ type: 'loaded', kind: got.kind, size: got.size, every: got.every });
    }, function () {
      send({ type: 'error', line: null, msg: 'the engine did not start', why: 'other' });
    });
  }

  function call(op, m) {
    if (!vm || !info) return send({ type: 'error', line: null, msg: 'nothing is loaded', why: 'other' });
    var a = m.api && typeof m.api === 'object' ? m.api : {};
    var arg;
    try {
      arg = JSON.stringify({ now: a.now || null, face: a.face == null ? null : a.face, style: a.style || null,
        state: a.state === undefined ? null : a.state, input: a.input === undefined ? null : a.input,
        part: op === 'tap' ? cut(m.part, 24) : null });
    } catch (e) {
      return send({ type: 'error', line: null, msg: 'the house could not pass that in', why: 'other' });
    }
    var r = run('__run(' + JSON.stringify(op) + ', ' + JSON.stringify(arg) + ')', 'house.js');
    if (r.error) {
      send(report(r.error));
      if (r.broken) { dispose(); }
      return;
    }
    if (typeof r.value !== 'string' || r.value.length > MSG_MAX) {
      return send({ type: 'error', line: null, msg: 'what it drew is over ' + (MSG_MAX / 1024) + ' KB', why: 'size' });
    }
    var res;
    try { res = JSON.parse(r.value); } catch (e) { return send({ type: 'error', line: null, msg: 'what it gave back is not plain data', why: 'type' }); }
    var outs = Array.isArray(res.out) ? res.out : [];
    for (var i = 0; i < outs.length && i < 16; i++) send(outs[i]);
    if (info.kind === 'theme') send({ type: 'draw', style: res.style === undefined ? null : res.style });
    else send({ type: 'draw', tree: res.tree === undefined ? null : res.tree });
  }

  function onPort(ev) {
    var m = ev.data;
    if (!m || typeof m !== 'object' || typeof m.type !== 'string' || !Object.prototype.hasOwnProperty.call(IN, m.type)) {
      dropped++;
      return;
    }
    if (m.type === 'stop') {
      stopped = true;
      dispose();
      try { port.close(); } catch (e) { /* fine */ }
      return;
    }
    if (stopped) return;
    queue = queue.then(function () {
      if (stopped) return;
      if (m.type === 'load') return load(m);
      return call(m.type, m);
    }).catch(function () { send({ type: 'error', line: null, msg: 'the host broke', why: 'other' }); });
  }

  window.addEventListener('message', function (ev) {
    if (port || ev.source !== window.parent || !ev.data || ev.data.type !== 'init' || !ev.ports || ev.ports.length !== 1) {
      dropped++;
      return;
    }
    port = ev.ports[0];
    port.onmessage = onPort;
    engine = QuickJSHost.load();
  });
})();
