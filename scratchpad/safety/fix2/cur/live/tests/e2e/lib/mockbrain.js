// A scripted brain for the e2e tests: page.route('**/api/chat') answers with scripted SSE and records every request.
// Script entries are tried in order; an entry is { match?(req, ctx), text, chunk, delayMs, status, body, once } or a
// function (req, ctx) -> entry. Side calls (stream !== true: condensing, search) answer as plain JSON.
// Nothing here reaches the network: every chat request is fulfilled in the page.
'use strict';

const sleep = (ms) => new Promise(r => setTimeout(r, ms));

class MockBrain {
  constructor(script = [], { fallback = '<feel>neutral 0.3</feel><think>hm. quiet one.</think><wait>120</wait>', side = 'we talked a bit.' } = {}) {
    this.script = script.slice();
    this.fallback = fallback;
    this.side = side;
    this.requests = [];   // { at, body, kind: 'stream' | 'side', user, system }
    this.aborted = 0;
  }

  // the last user message of a request (the bracket head + the event)
  static user(body) { const m = (body.messages || []).filter(x => x.role === 'user'); return m.length ? String(m[m.length - 1].content) : ''; }
  static system(body) { return body.messages && body.messages[0] && body.messages[0].role === 'system' ? String(body.messages[0].content) : ''; }

  get streams() { return this.requests.filter(r => r.kind === 'stream'); }
  last() { const s = this.streams; return s[s.length - 1] || null; }

  push(...entries) { this.script.push(...entries); return this; }

  _pick(body) {
    const ctx = { n: this.streams.length - 1, user: MockBrain.user(body), system: MockBrain.system(body) };
    for (let i = 0; i < this.script.length; i++) {
      let e = this.script[i];
      if (typeof e === 'function') e = e(body, ctx);
      if (!e) continue;
      if (e.match && !e.match(body, ctx)) continue;
      if (e.keep !== true) this.script.splice(i, 1);
      return e;
    }
    return { text: this.fallback };
  }

  async attach(page) {
    await page.route('**/api/chat', async (route) => {
      let body = {};
      try { body = JSON.parse(route.request().postData() || '{}'); } catch (e) { /* not json */ }
      const rec = { at: Date.now(), body, kind: body.stream === true ? 'stream' : 'side', user: MockBrain.user(body), system: MockBrain.system(body) };
      this.requests.push(rec);
      if (body.stream !== true) {
        return route.fulfill({ status: 200, contentType: 'application/json',
          body: JSON.stringify({ choices: [{ message: { content: this.side } }] }) });
      }
      const e = this._pick(body);
      rec.entry = e;
      if (e.delayMs) await sleep(e.delayMs);
      if (e.passthrough) return route.continue().catch(() => { this.aborted++; });   // to serve.py (it refuses on its own)
      if (e.status && e.status !== 200) {
        return route.fulfill({ status: e.status, contentType: 'application/json', body: e.body || JSON.stringify({ error: 'scripted' }) }).catch(() => { this.aborted++; });
      }
      const text = e.text || '', size = e.chunk || 8;
      let sse = '';
      for (let i = 0; i < text.length; i += size) sse += `data: ${JSON.stringify({ choices: [{ delta: { content: text.slice(i, i + size) } }] })}\n\n`;
      if (e.usage) sse += `data: ${JSON.stringify({ choices: [], usage: e.usage })}\n\n`;
      sse += 'data: [DONE]\n\n';
      return route.fulfill({ status: 200, headers: { 'content-type': 'text/event-stream' }, body: sse }).catch(() => { this.aborted++; });
    });
    return this;
  }
}

module.exports = { MockBrain, sleep };
