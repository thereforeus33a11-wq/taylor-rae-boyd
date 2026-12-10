// The pieces of a page the headless runner (runner/runner.mjs) stands in for: his voice (nothing to play: what he says
// goes out as a notification), a body with no screen, no eyes, idle ears, a log of kinds (never what anyone said,
// never the key), and an EventSource over fetch for the house's pushes. Node 20 or later (fetch, web streams).
import fs from 'node:fs';
import path from 'node:path';

const sleep = (ms) => new Promise(r => setTimeout(r, ms));

// data/runner.log: one JSON line per event, kinds only; rotated at 1 MB (runner.log.1)
export function makeLog(dataDir, { max = 1024 * 1024 } = {}) {
  const file = path.join(dataDir, 'runner.log');
  return (kind, extra = {}) => {
    const clean = {};
    for (const [k, v] of Object.entries(extra || {})) {
      // numbers, booleans and short plain tokens only: no message text ever reaches this file
      if (typeof v === 'number' || typeof v === 'boolean' || v === null) clean[k] = v;
      else if (typeof v === 'string' && /^[\w .:\/-]{0,40}$/.test(v)) clean[k] = v;
    }
    const line = JSON.stringify({ ...clean, at: new Date().toISOString(), kind: String(kind).slice(0, 40) }) + '\n';
    try {
      try { if (fs.statSync(file).size > max) fs.renameSync(file, file + '.1'); } catch (e) { /* no file yet */ }
      fs.appendFileSync(file, line, { mode: 0o600 });
    } catch (e) { /* a log that can't be written is no reason to stop him */ }
  };
}

// his voice with the app closed: nothing plays here (alive/phonehands.py speaks a text out loud when the owner allows)
export function makeVoice({ muted = false } = {}) {
  const v = {
    speaking: false, muted, speedMul: 1, opts: {}, onPhrase: () => {},
    say(text, meta = {}) {
      if (meta && meta.part) { meta.part.finished = true; meta.part.played = !v.muted; }
      try { v.onPhrase(text, meta); } catch (e) { /* stubs */ }
      return Promise.resolve();
    },
    stop() { v.speaking = false; return { heard: '', rest: '', midWord: false, wasSpeaking: false, part: null }; },
    mouth() { return 0; },
    describe() { return 'closed: no speaker of his own'; },
  };
  return v;
}

// no screen: every body call is a no-op, and he has no new features to learn
export function makeBody() {
  const noop = () => undefined;
  return new Proxy({}, {
    get(_, k) {
      if (k === 'features') return () => [];
      if (k === 'then') return undefined;
      return noop;
    },
  });
}

// the ui the mind talks to: kinds only, into the log
export function makeUi(log) {
  const ui = {};
  for (const k of ['caption', 'heard', 'toast', 'error', 'thought', 'action', 'speech', 'alert', 'refresh', 'quiet']) {
    ui[k] = (...a) => {
      if (k === 'refresh' || k === 'caption') return undefined;
      log('ui.' + k, k === 'alert' && typeof a[0] === 'string' ? { what: a[0].slice(0, 20) } : {});
      return undefined;
    };
  }
  return ui;
}

// EventSource over fetch (the house's /api/stream): onopen, onerror, addEventListener; reconnects after 2 s
export class FetchEventSource {
  constructor(url, { fetch: f = (u, o) => globalThis.fetch(u, o), retryMs = 2000 } = {}) {
    this.url = url; this._f = f; this.retryMs = retryMs;
    this._ls = new Map(); this.onopen = null; this.onerror = null; this.onmessage = null;
    this.readyState = 0; this.closed = false; this._ac = null;
    this._run();
  }
  addEventListener(type, fn) { if (!this._ls.has(type)) this._ls.set(type, new Set()); this._ls.get(type).add(fn); }
  removeEventListener(type, fn) { const s = this._ls.get(type); if (s) s.delete(fn); }
  close() { this.closed = true; this.readyState = 2; try { if (this._ac) this._ac.abort(); } catch (e) { /* gone */ } }
  async _run() {
    while (!this.closed) {
      this._ac = new AbortController();
      try {
        const r = await this._f(this.url, { headers: { Accept: 'text/event-stream' }, signal: this._ac.signal });
        if (!r.ok || !r.body) throw new Error('stream ' + r.status);
        this.readyState = 1;
        if (this.onopen) { try { this.onopen({ type: 'open' }); } catch (e) { /* handler */ } }
        const reader = r.body.getReader(), dec = new TextDecoder();
        let buf = '';
        for (;;) {
          const { value, done } = await reader.read();
          if (done) break;
          buf += dec.decode(value, { stream: true }).replace(/\r\n/g, '\n');
          let i;
          while ((i = buf.indexOf('\n\n')) >= 0) { const block = buf.slice(0, i); buf = buf.slice(i + 2); this._dispatch(block); }
        }
      } catch (e) { if (this.closed) return; }
      this.readyState = 0;
      if (this.onerror) { try { this.onerror({ type: 'error' }); } catch (e) { /* handler */ } }
      if (this.closed) return;
      await sleep(this.retryMs);
    }
  }
  _dispatch(block) {
    let type = 'message';
    const data = [];
    for (const line of block.split('\n')) {
      if (!line || line.startsWith(':')) continue;
      const c = line.indexOf(':');
      const k = c < 0 ? line : line.slice(0, c), v = c < 0 ? '' : line.slice(c + 1).replace(/^ /, '');
      if (k === 'event') type = v; else if (k === 'data') data.push(v);
    }
    if (!data.length) return;
    const ev = { type, data: data.join('\n') };
    for (const fn of [...(this._ls.get(type) || [])]) { try { fn(ev); } catch (e) { /* handler */ } }
    if (type === 'message' && this.onmessage) { try { this.onmessage(ev); } catch (e) { /* handler */ } }
  }
}

// the turn's kind as his notification sees it (review, M8): only a reply to them or a text-desire turn is shown
export function notifyKind(rec) {
  if (!rec) return 'say';
  return rec.kind === 'addressed' ? 'reply' : rec.kind === 'text' ? 'text' : 'say';
}
