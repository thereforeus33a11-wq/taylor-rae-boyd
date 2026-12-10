// node --test tests/unit/mind/mind.test.mjs -- the Mind with stub voice/body/ui and a scripted brain on a fake
// fetch: the request, the gate, regeneration (nothing of an aborted attempt is said or done), the speech pass in the
// pipeline, the wall and the snap, cut-off accounting, notification redaction, owner control (pause, switches, no
// owner routes), the brain fallback, prefill when a brain takes it, her hands, first words, the scheduler hookup.
import { readFileSync } from 'node:fs';
import { Mind } from '/home/user/kyoko-agent/taylor/live/js/mind.js';
import { BRAIN, BUDGET, IDENTITY, SNAP_WORDS, MACHINERY } from '/home/user/kyoko-agent/taylor/live/js/config.js';
import { Store } from '/home/user/kyoko-agent/taylor/live/js/store.js';
import { Records, parseChecklist, CHECKLIST_REACH } from '/home/user/kyoko-agent/taylor/live/js/self.js';
import { Life } from '/home/user/kyoko-agent/taylor/live/js/life.js';

const DOC = readFileSync(new URL('/home/user/kyoko-agent/taylor/live/persona/Taylor_ID.txt', import.meta.url), 'utf8');
const OWNER_ROUTES = /\/api\/(house|forget|identity|setup|papers)/;
const tick = () => new Promise(r => setImmediate(r));
const sleep = (ms) => new Promise(r => setTimeout(r, ms));

function seeded(seed = 5) { let s = seed >>> 0; return () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; }; }

function houseObj(over = {}) {
  return { quietHours: { on: false, start: '23:00', end: '07:00' }, moneyLock: 'locked', privacy: 'light', notifications: { enabled: false },
    switches: { eyes: 'on', ears: 'on', voice: 'on', mind: 'awake' }, pausedAt: null, updatedAt: 0, ...over };
}
const KEYS = ['FRONT CAM', 'REAR CAM', 'SCREEN', 'CONTINUOUS MIC', 'SUMMONED ONLY', 'APP LAUNCHING', 'TAP/SWIPE/TYPE', 'BROWSING',
  'SOCIAL MEDIA ACCOUNTS', 'ACCOUNT MAKING', 'FILES/MEDIA', 'TEXT ONLY', 'AUDIBLE SPEECH', 'TEMP BODY (2D)', 'TRUE BODY (3D)',
  'VISIBLE', 'EXPRESSION', 'VOICE SYNC', 'MOTION', 'SPACE'];
function manifestObj(on = ['CONTINUOUS MIC', 'BROWSING', 'FILES/MEDIA', 'AUDIBLE SPEECH', 'TEMP BODY (2D)', 'VISIBLE', 'EXPRESSION', 'VOICE SYNC', 'MOTION']) {
  return { at: Date.now(), lines: Object.fromEntries(KEYS.map(k => [k, on.includes(k) ? { on: true, why: 'running' } : { on: false, why: 'not wired in this house' }])) };
}

// a scripted brain behind a fake fetch: main replies stream as SSE, side calls answer as JSON
function brain(replies = [], { search = '- the big storm of 1953 (example.org https://example.org/storms)', condense = 'we talked about pie and the heat.' } = {}) {
  const calls = [], chats = [], order = [];
  let k = 0;
  const enc = new TextEncoder();
  const json = (v, status = 200) => new Response(JSON.stringify(v), { status, headers: { 'content-type': 'application/json' } });
  const f = async (url, opts = {}) => {
    const body = opts.body ? JSON.parse(opts.body) : null;
    const path = url.replace(/^https?:\/\/[^/]+/, '');
    calls.push({ url: path, method: opts.method || 'GET', body });
    if (path === '/api/chat' && body.stream !== true) {
      const sys = body.messages[0].content;
      return json({ choices: [{ message: { content: /Search the web/.test(sys) ? search : condense } }] });
    }
    if (path === '/api/chat') {
      const chat = { body, i: chats.length, sent: 0, total: 0, done: false };
      chats.push(chat); order.push(['chat', chat.i]);
      const r = (typeof replies === 'function' ? replies(body, chat.i) : replies[k++]) || { text: '<think>hm.</think><wait>60</wait>' };
      if (r.hangFetch) {
        return new Promise((_, rej) => opts.signal.addEventListener('abort', () => rej(new DOMException('aborted', 'AbortError'))));
      }
      if (r.status && r.status !== 200) return new Response(r.body || 'nope', { status: r.status });
      const text = r.text || '', size = r.chunk || 6;
      const pieces = [];
      for (let i = 0; i < text.length; i += size) pieces.push(text.slice(i, i + size));
      chat.total = pieces.length;
      let i = 0;
      const stream = new ReadableStream({
        start(c) { opts.signal && opts.signal.addEventListener('abort', () => { try { c.error(new DOMException('aborted', 'AbortError')); } catch (e) { /* closed */ } }); },
        async pull(c) {
          if (r.hang) return new Promise(() => {});
          if (r.delay) await sleep(r.delay); else await tick();
          if (i < pieces.length) { c.enqueue(enc.encode(`data: ${JSON.stringify({ choices: [{ delta: { content: pieces[i++] } }] })}\n\n`)); chat.sent = i; }
          else { c.enqueue(enc.encode('data: [DONE]\n\n')); c.close(); chat.done = true; }
        },
      });
      return new Response(stream, { status: 200, headers: { 'content-type': 'text/event-stream' } });
    }
    if (path === '/api/autobiography' && opts.method === 'POST') return json({ entry: { id: 'e' + calls.length, at: new Date().toISOString(), kind: body.kind, text: body.text, corrects: body.corrects } });
    if (path === '/api/project' && opts.method === 'POST') return json({ entry: { kind: body.kind, text: body.text } });
    if (path === '/api/fetch') return json({ title: 'Storms', text: 'the big one came through in 1953' });
    return json(opts.method === 'POST' ? { ok: true } : {});
  };
  return { f, calls, chats, order };
}

function setup({ replies = [], house = houseObj(), manifest = manifestObj(), brainOpts = {}, records = null, voice: voiceOver = {} } = {}) {
  const B = brain(replies, brainOpts);
  const order = B.order;
  const store = new Store({ fetch: B.f });
  const R = records || new Records({ fetch: B.f });
  R._fetch = (u, o) => B.f(u, o);
  const life = new Life(null, { house: () => house });
  const voice = { said: [], speedMul: 1, speaking: false, autoFinish: true, stopResult: null, onPhrase: () => {},
    say(text, meta = {}) { voice.said.push({ text, speedMul: voice.speedMul, meta }); order.push(['say', text]); voice.onPhrase(text, meta); if (voice.autoFinish && meta.part) meta.part.finished = true; return Promise.resolve(); },
    stop() { const r = voice.stopResult || { heard: '', rest: '', midWord: false, wasSpeaking: false, part: null }; voice.stopResult = null; voice.speaking = false; return r; },
    ...voiceOver };
  const calls = (name) => (...a) => { order.push([name, ...a]); body.log.push([name, ...a]); };
  const body = { log: [], feats: [] };
  for (const m of ['feel', 'look', 'setThinking', 'setListening', 'setAsleep', 'setTired', 'phrase', 'setWall', 'beat', 'setState']) body[m] = calls('body.' + m);
  body.mirror = (e) => { order.push(['body.mirror', e]); return { text: 'freckles across your shoulders, tan line at the strap' }; };
  body.features = () => body.feats;
  const ui = { log: [] };
  for (const m of ['caption', 'heard', 'toast', 'error', 'thought', 'action', 'speech', 'alert', 'refresh']) ui[m] = (...a) => { ui.log.push([m, ...a]); order.push(['ui.' + m, ...a]); };
  const mind = new Mind({ store, records: R, life, voice, body, ui, doc: { text: DOC, sha256: IDENTITY.expectedSha256 }, house: () => house,
    manifest: () => manifest, fetch: B.f, rand: seeded() });
  const diary = () => B.calls.filter(c => c.url === '/api/diary').map(c => c.body);
  const lastUser = (i) => { const m = B.chats[i].body.messages; return m.filter(x => x.role === 'user').at(-1).content; };
  return { mind, B, store, R, life, voice, body, ui, house, manifest, order, diary, lastUser };
}
const ui = (t, kind) => t.ui.log.filter(x => x[0] === kind);
const said = (t) => t.voice.said.map(s => s.text);
const lastAssistant = (t) => t.store.data.history.filter(m => m.role === 'assistant').at(-1).content;


const u = setup({ replies: [{ text: "<think>somebody should've stopped them at the door.</think><say>That sweater is a crime.</say><wait>60</wait>" }] });
await u.mind.hear("I'm in my green sweater");
console.log('chats', u.B.chats.length, 'said', JSON.stringify(said(u)));
console.log(JSON.stringify(ui(u, 'speech').map(x => x[1]), null, 0).slice(0, 800));
console.log(JSON.stringify(ui(u, 'thought').map(x => [x[1].raw, x[1].aborted, x[1].flags]), null, 0).slice(0, 800));
process.exit(0);
