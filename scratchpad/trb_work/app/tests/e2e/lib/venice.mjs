// A pretend Venice on this machine for the part A e2e (TAYLOR_TEST_VENICE_URL): serve.py's proxy sends the page's and
// the runner's brain calls here, with the lease epoch and host they ran under (X-Taylor-Epoch, X-Taylor-Host, added by
// serve.py only for a mock on 127.0.0.1). Every call is recorded with when it started and when it ended, so a test can
// check that calls from two epochs never overlap. Nothing here reaches the network.
//   reply(body, rec) -> { text, chunk?, delayMs?, status?, usage? } | null (the fallback)
import http from 'node:http';
import { dummyKey } from './harness.mjs';

export const SAY = (t) => `<think>yeah.</think><say>${t}</say><wait>60</wait>`;
const lastUser = (b) => { const m = (b.messages || []).filter(x => x.role === 'user'); return m.length ? String(m[m.length - 1].content) : ''; };

export async function startVenice({ reply = null, fallback = '<feel>neutral 0.3</feel><think>hm. quiet one.</think><wait>120</wait>',
  side = '<keep>we talked a bit.</keep>' } = {}) {
  const V = { calls: [], reply, url: null };
  const srv = http.createServer(async (req, res) => {
    let raw = '';
    for await (const c of req) raw += c;
    let body = {};
    try { body = JSON.parse(raw); } catch (e) { /* not json */ }
    const rec = { path: req.url, start: Date.now(), end: null, epoch: String(req.headers['x-taylor-epoch'] || ''),
      host: String(req.headers['x-taylor-host'] || ''), stream: body.stream === true, user: lastUser(body),
      system: body.messages && body.messages[0] && body.messages[0].role === 'system' ? String(body.messages[0].content) : '',
      auth: req.headers.authorization ? 'bearer' : 'none', input: String(req.headers['x-taylor-input'] || '') };
    V.calls.push(rec);
    res.on('close', () => { if (!rec.end) rec.end = Date.now(); });
    if (!req.url.startsWith('/chat/completions')) {
      res.writeHead(404, { 'Content-Type': 'application/json' });
      return res.end('{"error":"not here"}');
    }
    if (body.stream !== true) {
      res.writeHead(200, { 'Content-Type': 'application/json' });
      res.end(JSON.stringify({ choices: [{ message: { content: side } }], usage: { prompt_tokens: 100, completion_tokens: 10 } }));
      rec.end = Date.now();
      return;
    }
    const e = (V.reply && V.reply(body, rec)) || { text: fallback };
    rec.text = e.text;
    if (e.status && e.status !== 200) {
      res.writeHead(e.status, { 'Content-Type': 'application/json' });
      res.end(JSON.stringify({ error: 'scripted' }));
      rec.end = Date.now();
      return;
    }
    res.writeHead(200, { 'Content-Type': 'text/event-stream' });
    const text = String(e.text || ''), size = e.chunk || 12;
    for (let i = 0; i < text.length; i += size) {
      if (res.destroyed) break;
      res.write(`data: ${JSON.stringify({ choices: [{ delta: { content: text.slice(i, i + size) } }] })}\n\n`);
      if (e.delayMs) await new Promise(r => setTimeout(r, e.delayMs));
    }
    if (!res.destroyed) {
      res.write(`data: ${JSON.stringify({ choices: [], usage: e.usage || { prompt_tokens: 1000, completion_tokens: 40 } })}\n\n`);
      res.write('data: [DONE]\n\n');
      res.end();
    }
    rec.end = Date.now();
  });
  await new Promise(r => srv.listen(0, '127.0.0.1', r));
  V.url = `http://127.0.0.1:${srv.address().port}`;
  V.streams = () => V.calls.filter(c => c.stream);
  V.close = () => new Promise(r => { srv.closeAllConnections && srv.closeAllConnections(); srv.close(() => r()); });
  // any two calls from different epochs whose times overlap (the first such pair, or null)
  V.overlap = () => {
    const cs = V.calls.filter(c => c.epoch);
    for (let i = 0; i < cs.length; i++) {
      for (let j = i + 1; j < cs.length; j++) {
        const a = cs[i], b = cs[j];
        if (a.epoch === b.epoch) continue;
        const ae = a.end || Date.now(), be = b.end || Date.now();
        if (a.start < be && b.start < ae) return [a, b];
      }
    }
    return null;
  };
  return V;
}

// the env a part A serve.py runs with: the stubs on PATH, its own stub folder, the pretend Venice, a scratch dummy key
// (the runner won't start without a key; never the app folder's venice_key.txt) and the runner on
export function aliveEnv(venice, stubDir, more = {}) {
  return { TAYLOR_NO_RUNNER: null, TAYLOR_RUNNER_FREE_S: '0.5', TAYLOR_SUPERVISE_S: '0.3', TAYLOR_TEST_VENICE_URL: venice.url,
    TAYLOR_TEST_KEY_FILE: dummyKey(),
    TAYLOR_STUB_DIR: stubDir, TAYLOR_NO_SENSES: '1', TAYLOR_PROBE_TIMEOUT_S: '2', ...more };
}
