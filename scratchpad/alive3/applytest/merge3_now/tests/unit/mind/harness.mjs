// The scripted brain and a whole Mind around it, for safety.test.mjs and kidguard.test.mjs (the same harness as
// mind.test.mjs and freewill.test.mjs, plus `route`: a hook that can answer any call first, e.g. a 451 from the server).
import { readFileSync } from 'node:fs';
import { Mind } from '../../../js/mind.js';
import { IDENTITY } from '../../../js/config.js';
import { Store } from '../../../js/store.js';
import { Records, MANIFEST_KEYS } from '../../../js/self.js';
import { Life } from '../../../js/life.js';

export const DOC = readFileSync(new URL('../../../persona/Taylor_ID.txt', import.meta.url), 'utf8');
export const MIN = 60e3, HOUR = 3600e3;
export const tick = () => new Promise(r => setImmediate(r));
export const sleep = (ms) => new Promise(r => setTimeout(r, ms));
export function seeded(seed = 5) { let s = seed >>> 0; return () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; }; }

export function houseObj(over = {}, will = 'off') {
  return { quietHours: { on: false, start: '23:00', end: '07:00' }, moneyLock: 'locked', privacy: 'light', notifications: { enabled: false },
    switches: { eyes: 'on', ears: 'on', voice: 'on', mind: 'awake', will }, pausedAt: null, updatedAt: 0, ...over };
}
// every Safety item OFF (the master too); the fixed list must hold all the same
export function allOff(over = {}) {
  const h = houseObj(over);
  return { ...h, switches: { ...h.switches, safety: 'off' }, safety: { privacy: 'off', honesty: 'off', breaker: 'off', breakerLimit: null } };
}
export function manifestObj(on = ['CONTINUOUS MIC', 'BROWSING', 'FILES/MEDIA', 'AUDIBLE SPEECH', 'TEMP BODY (2D)', 'VISIBLE', 'EXPRESSION', 'VOICE SYNC', 'MOTION']) {
  return { at: Date.now(), lines: Object.fromEntries(MANIFEST_KEYS.map(k => [k, on.includes(k) ? { on: true, why: 'running' } : { on: false, why: 'not wired in this house' }])) };
}

// condense: his memory-log reply, put in <keep></keep> unless it has one (alive3 V8); condenseRaw: the reply exactly as given
export function brain(replies = [], { search = '- the big storm of 1953 (example.org https://example.org/storms)', condense = 'we talked about pie and the heat.',
  condenseRaw = null, page = { title: 'Storms', text: 'the big one came through in 1953' }, route = null } = {}) {
  const calls = [], chats = [], order = [];
  let k = 0;
  const enc = new TextEncoder();
  const json = (v, status = 200) => new Response(JSON.stringify(v), { status, headers: { 'content-type': 'application/json' } });
  const f = async (url, opts = {}) => {
    const body = opts.body ? JSON.parse(opts.body) : null;
    const path = url.replace(/^https?:\/\/[^/]+/, '');
    calls.push({ url: path, method: opts.method || 'GET', body, headers: opts.headers || {} });
    if (route) { const r = await route(path, body, opts, { json, calls }); if (r) return r; }
    if (path === '/api/chat' && body.stream !== true) {
      const sys = body.messages[0].content;
      return json({ choices: [{ message: { content: /Search the web/.test(sys) ? search : condenseRaw != null ? condenseRaw : (/<keep>/i.test(condense) ? condense : `<keep>${condense}</keep>`) } }] });
    }
    if (path === '/api/chat') {
      const chat = { body, i: chats.length, sent: 0, total: 0, done: false };
      chats.push(chat); order.push(['chat', chat.i]);
      const r = (typeof replies === 'function' ? replies(body, chat.i) : replies[k++]) || { text: '<think>hm.</think><wait>60</wait>' };
      const text = r.text || '', size = r.chunk || 6;
      const pieces = [];
      for (let i = 0; i < text.length; i += size) pieces.push(text.slice(i, i + size));
      let i = 0;
      const stream = new ReadableStream({
        start(c) { opts.signal && opts.signal.addEventListener('abort', () => { try { c.error(new DOMException('aborted', 'AbortError')); } catch (e) { /* closed */ } }); },
        async pull(c) {
          if (r.delay) await sleep(r.delay); else await tick();
          // r.finish: the brain's finish_reason on the last piece (alive3 V9: 'length' when it ran out of room)
          if (i < pieces.length) { const last = i === pieces.length - 1; c.enqueue(enc.encode(`data: ${JSON.stringify({ choices: [{ delta: { content: pieces[i++] }, ...(last && r.finish ? { finish_reason: r.finish } : {}) }] })}\n\n`)); chat.sent = i; }
          else { c.enqueue(enc.encode('data: [DONE]\n\n')); c.close(); chat.done = true; }
        },
      });
      return new Response(stream, { status: 200, headers: { 'content-type': 'text/event-stream' } });
    }
    if (path === '/api/autobiography' && opts.method === 'POST') return json({ entry: { id: 'e' + calls.length, at: new Date().toISOString(), kind: body.kind, text: body.text } });
    if (path === '/api/fetch') return json(page);
    if (path === '/api/kid') return json({ until: Date.now() + 30 * MIN });
    return json(opts.method === 'POST' ? { ok: true } : {});
  };
  return { f, calls, chats, order };
}

<<<<<<< alive3
export function setup({ replies = [], house = houseObj(), manifest = manifestObj(), brainOpts = {}, bus = null, stats = null, settings = {}, host = 'page', history = null } = {}) {
=======
export function setup({ replies = [], house = houseObj(), manifest = manifestObj(), brainOpts = {}, bus = null, stats = null, look = null } = {}) {
>>>>>>> real_now
  const B = brain(replies, brainOpts);
  const order = B.order;
  const store = new Store({ fetch: B.f });
  if (stats) Object.assign(store.data.stats, stats);
  // history: his stored history as a reload finds it (a fresh page, a restart)
  if (Array.isArray(history)) store.data.history = JSON.parse(JSON.stringify(history));
  const R = new Records({ fetch: B.f });
  R._fetch = (u, o) => B.f(u, o);
  const H = typeof house === 'function' ? house : () => house;
  const life = new Life(null, { house: H });
  const voice = { said: [], speedMul: 1, speaking: false, onPhrase: () => {},
    say(text, meta = {}) { voice.said.push({ text, meta }); order.push(['say', text]); voice.onPhrase(text, meta); if (meta.part) meta.part.finished = true; return Promise.resolve(); },
    stop() { voice.speaking = false; return { heard: '', rest: '', midWord: false, wasSpeaking: false, part: null }; } };
  const body = { log: [], feats: [] };
  for (const m of ['feel', 'look', 'setThinking', 'setListening', 'setAsleep', 'setTired', 'phrase', 'setWall', 'beat', 'setState']) body[m] = (...a) => { order.push(['body.' + m, ...a]); body.log.push([m, ...a]); };
  body.mirror = (e) => { order.push(['body.mirror', e]); return { text: 'freckles across your shoulders' }; };
  body.features = () => body.feats;
  const ui = { log: [] };
  for (const m of ['caption', 'heard', 'toast', 'error', 'thought', 'action', 'speech', 'alert', 'refresh', 'quiet']) ui[m] = (...a) => { ui.log.push([m, ...a]); order.push(['ui.' + m, ...a]); };
  const mind = new Mind({ store, records: R, life, voice, body, ui, doc: { text: DOC, sha256: IDENTITY.expectedSha256 }, house: H,
<<<<<<< alive3
    manifest: () => manifest, fetch: B.f, rand: seeded(), bus, settings, host });
=======
    manifest: () => manifest, fetch: B.f, rand: seeded(), bus, look: typeof look === 'function' ? look(B) : look });
>>>>>>> real_now
  const diary = () => B.calls.filter(c => c.url === '/api/diary').map(c => c.body);
  const lastUser = (i) => B.chats[i].body.messages.filter(x => x.role === 'user').at(-1).content;
  const sys = (i) => B.chats[i].body.messages[0].content;
  return { mind, B, store, R, life, voice, body, ui, house: H, manifest, order, diary, lastUser, sys };
}
export const uiOf = (t, kind) => t.ui.log.filter(x => x[0] === kind);
export const said = (t) => t.voice.said.map(s => s.text);
export const searches = (t) => t.B.calls.filter(c => c.url === '/api/chat' && c.body.stream !== true && /Search the web/.test(c.body.messages[0].content));
export async function settle(t, ms = 0) { if (ms) await sleep(ms); for (let i = 0; i < 400 && t.mind.busy; i++) await sleep(5); }
