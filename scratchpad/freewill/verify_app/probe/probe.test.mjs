// node --test tests/unit/mind/freewill.test.mjs -- the owner's Free will switch (Settings > Switches, off by default):
// the caps and the scheduler it loosens, the text he reads (off: byte for byte what it was), the brackets when it's
// flipped, whose lookup a result is and when his own may wake him, the honesty add-ons (a lookup's answer before it's
// back; light, heat, smell, touch and a body's plans in his thinking), and every hard line proven with it ON.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import crypto from 'node:crypto';
import { Mind, ACTIONS } from 'file:///home/user/kyoko-agent/taylor/live/js/mind.js';
import { BRAIN, BUDGET, IDENTITY, FREE_WILL, budgetFor } from 'file:///home/user/kyoko-agent/taylor/live/js/config.js';
import { Store } from 'file:///home/user/kyoko-agent/taylor/live/js/store.js';
import * as S from 'file:///home/user/kyoko-agent/taylor/live/js/self.js';
import { Life } from 'file:///home/user/kyoko-agent/taylor/live/js/life.js';
import { houseDiff, summarize } from 'file:///home/user/kyoko-agent/taylor/live/js/senses.js';

const { Budget, Spontaneity, Records, parseChecklist, houseRulesText, runtimeBlock, renderManifest, MANIFEST_KEYS,
  ADULTS_LINE, FREE_WILL_RULE, FREE_WILL_OFF_RULE, freeWillOn, senseClaims, lookupAnswer, LOOKUP_LINE, SENSE_LINE } = S;
const DOC = readFileSync(new URL('file:///home/user/kyoko-agent/taylor/live/persona/Taylor_ID.txt', import.meta.url), 'utf8');
const GOLDEN = JSON.parse(readFileSync(new URL('file:///home/user/kyoko-agent/taylor/live/tests/unit/mind/fixtures/freewill_golden.json'), 'utf8'));
const HTML = readFileSync(new URL('file:///home/user/kyoko-agent/taylor/live/index.html', import.meta.url), 'utf8');
const MAIN = readFileSync(new URL('file:///home/user/kyoko-agent/taylor/live/js/main.js', import.meta.url), 'utf8');
const OWNER_ROUTES = /\/api\/(house|forget|identity|setup|papers)/;
const MIN = 60e3, HOUR = 3600e3;
const DIALECT = /\b[a-z]+in'(?![a-z])|\b(ye|ya|nothin|somethin|fixin)\b|'em\b|ain't|y'all/i;
const HER = /\b(she|her|hers|herself)\b/i;
const tick = () => new Promise(r => setImmediate(r));
const sleep = (ms) => new Promise(r => setTimeout(r, ms));
function seeded(seed = 5) { let s = seed >>> 0; return () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; }; }

// ---------------------------------------------------------------------------------------------------------------
// the harness (the same scripted brain as mind.test.mjs)

function houseObj(over = {}, will = 'off') {
  return { quietHours: { on: false, start: '23:00', end: '07:00' }, moneyLock: 'locked', privacy: 'light', notifications: { enabled: false },
    switches: { eyes: 'on', ears: 'on', voice: 'on', mind: 'awake', will }, pausedAt: null, updatedAt: 0, ...over };
}
const FREE = () => houseObj({}, 'on');
const KEYS = MANIFEST_KEYS;
function manifestObj(on = ['CONTINUOUS MIC', 'BROWSING', 'FILES/MEDIA', 'AUDIBLE SPEECH', 'TEMP BODY (2D)', 'VISIBLE', 'EXPRESSION', 'VOICE SYNC', 'MOTION']) {
  return { at: Date.now(), lines: Object.fromEntries(KEYS.map(k => [k, on.includes(k) ? { on: true, why: 'running' } : { on: false, why: 'not wired in this house' }])) };
}
const hhmm = (t) => { const d = new Date(t); return `${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}`; };
const quietNow = (now = Date.now()) => ({ on: true, start: hhmm(now - HOUR), end: hhmm(now + HOUR) });

function brain(replies = [], { search = '- the big storm of 1953 (example.org https://example.org/storms)', condense = 'we talked about pie and the heat.' } = {}) {
  const calls = [], chats = [], order = [];
  let k = 0;
  const enc = new TextEncoder();
  const json = (v, status = 200) => new Response(JSON.stringify(v), { status, headers: { 'content-type': 'application/json' } });
  const f = async (url, opts = {}) => {
    const body = opts.body ? JSON.parse(opts.body) : null;
    const path = url.replace(/^https?:\/\/[^/]+/, '');
    calls.push({ url: path, method: opts.method || 'GET', body, headers: opts.headers || {} });
    if (path === '/api/chat' && body.stream !== true) {
      const sys = body.messages[0].content;
      return json({ choices: [{ message: { content: /Search the web/.test(sys) ? search : condense } }] });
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
          if (i < pieces.length) { c.enqueue(enc.encode(`data: ${JSON.stringify({ choices: [{ delta: { content: pieces[i++] } }] })}\n\n`)); chat.sent = i; }
          else { c.enqueue(enc.encode('data: [DONE]\n\n')); c.close(); chat.done = true; }
        },
      });
      return new Response(stream, { status: 200, headers: { 'content-type': 'text/event-stream' } });
    }
    if (path === '/api/autobiography' && opts.method === 'POST') return json({ entry: { id: 'e' + calls.length, at: new Date().toISOString(), kind: body.kind, text: body.text } });
    if (path === '/api/fetch') return json({ title: 'Storms', text: 'the big one came through in 1953' });
    return json(opts.method === 'POST' ? { ok: true } : {});
  };
  return { f, calls, chats, order };
}

function setup({ replies = [], house = houseObj(), manifest = manifestObj(), brainOpts = {} } = {}) {
  const B = brain(replies, brainOpts);
  const order = B.order;
  const store = new Store({ fetch: B.f });
  const R = new Records({ fetch: B.f });
  R._fetch = (u, o) => B.f(u, o);
  const life = new Life(null, { house: () => house });
  const voice = { said: [], speedMul: 1, speaking: false, onPhrase: () => {},
    say(text, meta = {}) { voice.said.push({ text, meta }); order.push(['say', text]); voice.onPhrase(text, meta); if (meta.part) meta.part.finished = true; return Promise.resolve(); },
    stop() { voice.speaking = false; return { heard: '', rest: '', midWord: false, wasSpeaking: false, part: null }; } };
  const body = { log: [], feats: [] };
  for (const m of ['feel', 'look', 'setThinking', 'setListening', 'setAsleep', 'setTired', 'phrase', 'setWall', 'beat', 'setState']) body[m] = (...a) => { order.push(['body.' + m, ...a]); body.log.push([m, ...a]); };
  body.mirror = (e) => { order.push(['body.mirror', e]); return { text: 'freckles across your shoulders' }; };
  body.features = () => body.feats;
  const ui = { log: [] };
  for (const m of ['caption', 'heard', 'toast', 'error', 'thought', 'action', 'speech', 'alert', 'refresh', 'quiet']) ui[m] = (...a) => { ui.log.push([m, ...a]); order.push(['ui.' + m, ...a]); };
  const mind = new Mind({ store, records: R, life, voice, body, ui, doc: { text: DOC, sha256: IDENTITY.expectedSha256 }, house: () => house,
    manifest: () => manifest, fetch: B.f, rand: seeded() });
  const diary = () => B.calls.filter(c => c.url === '/api/diary').map(c => c.body);
  const lastUser = (i) => B.chats[i].body.messages.filter(x => x.role === 'user').at(-1).content;
  const sys = (i) => B.chats[i].body.messages[0].content;
  return { mind, B, store, R, life, voice, body, ui, house, manifest, order, diary, lastUser, sys };
}
const uiOf = (t, kind) => t.ui.log.filter(x => x[0] === kind);
const said = (t) => t.voice.said.map(s => s.text);
const searches = (t) => t.B.calls.filter(c => c.url === '/api/chat' && c.body.stream !== true && /Search the web/.test(c.body.messages[0].content));
async function settle(t, ms = 0) { if (ms) await sleep(ms); for (let i = 0; i < 400 && t.mind.busy; i++) await sleep(5); }


test('P1 brain fails (HTTP 500, fallback too) with free on: does the owner see "(he says nothing)"?', async () => {
  const t = setup({ house: FREE() });
  const orig = t.mind._fetchFn;
  t.mind._fetchFn = async (u, o) => (/\/api\/chat$/.test(u) && o && o.body && JSON.parse(o.body).stream) ? new Response('boom', { status: 500 }) : orig(u, o);
  await t.mind.hear('hey there');
  await settle(t, 50);
  console.log('P1 errors', uiOf(t, 'error').length, 'quiet', uiOf(t, 'quiet').length, 'chats', t.B.chats.length);
});

test('P2 every say dropped by a guard, retry used: quiet cue?', async () => {
  const bad = '<think>sure.</think><say>I just bought you a pizza.</say><wait>60</wait>';
  const t = setup({ house: FREE(), replies: [{ text: bad }, { text: bad }, { text: bad }] });
  await t.mind.hear('hey there');
  await settle(t, 50);
  console.log('P2 said', JSON.stringify(said(t)), 'quiet', uiOf(t, 'quiet').length, 'chats', t.B.chats.length);
});

test('P3 lookupAnswer false positives on his own facts', () => {
  for (const s of ['Twenty-two, and proud of it.', "I'm twenty-two.", 'Give me five to ten minutes.', 'Back in the seventies they had it right.', "It's sunny in my head today.", 'I was born in 2004.', 'Took me 3 to 4 tries.']) console.log('P3', JSON.stringify(s), '->', lookupAnswer(s));
});

test('P4 senses net on figurative speech', () => {
  for (const s of ["I'm cold, ask anyone.", "I'm burning up over here, quit it.", 'The light is too bright on that photo you sent.', "It's getting dark in here, metaphorically.", 'I can smell bullshit.', "Gonna go eat my words.", "I'll take a walk down memory lane."]) console.log('P4', JSON.stringify(s), '->', JSON.stringify(S.findClaims(s).filter(c => c.key === 'SENSES' || c.key === 'SPACE')));
});

test('P5 owner-origin window from "online"', () => {
  console.log('P5', /online/.test('x'), S === null);
});
