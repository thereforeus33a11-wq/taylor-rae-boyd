// node --test tests/unit/mind/mind.test.mjs -- the Mind with stub voice/body/ui and a scripted brain on a fake
// fetch: the request, the gate, regeneration (nothing of an aborted attempt is said or done), the speech pass in the
// pipeline, the wall and the snap, cut-off accounting, notification redaction, owner control (pause, switches, no
// owner routes), the brain fallback, prefill when a brain takes it, her hands, first words, the scheduler hookup.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { Mind, WOKE_RE, FIRST_LINE, FIRST_WAKE_RE } from '../../../js/mind.js';
import { BRAIN, BUDGET, IDENTITY, SNAP_WORDS, MACHINERY } from '../../../js/config.js';
import { Store } from '../../../js/store.js';
import { Records, parseChecklist, CHECKLIST_REACH } from '../../../js/self.js';
import { Life } from '../../../js/life.js';

const DOC = readFileSync(new URL('../../../persona/Taylor_ID.txt', import.meta.url), 'utf8');
const OWNER_ROUTES = /\/api\/(house|forget|identity|setup|papers|people\/(?:owner-view|not-me|guest))/;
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
  body.mirror = (e) => { order.push(['body.mirror', e]); return { text: 'freckles across your shoulders, fringe over your right eye' }; };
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

// ---------------------------------------------------------------------------------------------------------------

test('an addressed turn: the request, the trace verdict before any speech, the history record', async () => {
  const t = setup({ replies: [{ text: "<feel>smile 0.7</feel><think>sun on the rail. there they are, lookin' rumpled.</think><say>Well hey.</say><say>Look who it is.</say><wait>90</wait>" }] });
  const rec = await t.mind.hear('hey there');
  assert.ok(rec);
  const req = t.B.chats[0].body;
  assert.equal(req.model, BRAIN.model);
  assert.equal(req.stream, true);
  assert.equal(req.temperature, BRAIN.sampling.temperature);
  assert.equal(req.venice_parameters.include_venice_system_prompt, false);
  assert.equal(req.messages[0].role, 'system');
  const sys = req.messages[0].content;
  assert.ok(sys.includes('## RIGHT NOW') && sys.includes('YOUR OWN RECORDS'));
  assert.equal(sys.replace(/-{69}\n## RIGHT NOW[\s\S]*?(?=-{69}\n## 20\. )/, '').replace(/-{69}\nYOUR OWN RECORDS[\s\S]*?(?=-{69}\n## 21\. )/, ''), DOC, 'the doc, byte for byte, around the blocks');
  const u = t.lastUser(0);
  assert.match(u, /^\[.* · camera: .*\]\nThey say: "hey there"$/);
  assert.notEqual(req.messages.at(-1).role, 'assistant', 'prefill is off for this brain');
  assert.deepEqual(said(t), ['Well hey.', 'Look who it is.']);
  const iThought = t.order.findIndex(x => x[0] === 'ui.thought'), iSay = t.order.findIndex(x => x[0] === 'say');
  assert.ok(iThought >= 0 && iThought < iSay, 'the trace verdict comes before her mouth');
  assert.ok(t.body.log.some(x => x[0] === 'body.feel' && x[1] === 'smile' && x[2] === 0.7));
  assert.ok(t.body.log.some(x => x[0] === 'body.setState' && x[1].valence > 0.45));
  const h = t.store.data.history;
  assert.equal(h.at(-2).content, u);
  assert.equal(h.at(-1).content, "<feel>smile 0.7</feel><think>sun on the rail. there they are, lookin' rumpled.</think><say>Well hey.</say><say>Look who it is.</say>");
  const kinds = t.diary().map(d => d.kind);
  for (const k of ['trace', 'say', 'trace_soft']) assert.ok(kinds.includes(k), k);
  assert.ok(t.mind.followAt > Date.now() + 80e3, 'her <wait> sets a follow-up');
  assert.equal(t.mind.busy, false);
  assert.equal(t.mind.drift.window.length, 1);
});

test('a restated trace is aborted before a word is said; one regeneration with her own last thought', async () => {
  const t = setup({ replies: [
    { text: "<think>so they want a cornbread recipe. butter, hon.</think><say>Butter, hon.</say><do>notebook: cornbread</do><wait>60</wait>", chunk: 3 },
    { text: "<think>mama's was half butter and she'd lie about it at church.</think><say>Half butter.</say><say>Trust me.</say><wait>60</wait>" },
  ] });
  t.store.data.history.push({ role: 'user', content: '[earlier]' }, { role: 'assistant', content: "<think>porch light's buzzin' again. gnome's crooked.</think><say>Hey.</say>" });
  await t.mind.hear('can you give me a cornbread recipe');
  assert.equal(t.B.chats.length, 2);
  assert.ok(t.B.chats[0].sent < t.B.chats[0].total, 'the first stream was cut before it finished');
  assert.deepEqual(said(t), ['Half butter.', 'Trust me.']);
  assert.ok(!t.R.self.notes.length, 'nothing an aborted attempt wanted to do was done');
  assert.ok(t.lastUser(1).endsWith(`\n[Where your head already is: "gnome's crooked."]`));
  assert.ok(!t.lastUser(0).includes('Where your head'));
  const traces = t.diary().filter(d => d.kind === 'trace');
  assert.equal(traces[0].aborted, 'restated');
  assert.equal(traces[1].final, "mama's was half butter and she'd lie about it at church.");
  assert.ok(!lastAssistant(t).includes('cornbread'));
  assert.equal(t.mind.drift.window.length, 2);
  assert.equal(t.mind.drift.window[0].restated, true);
});

test('banned words: abort and retry once; a retry that still fails is accepted repaired', async () => {
  const t = setup({ replies: [
    { text: '<think>hot. let me think about it a sec.</think><say>Nope.</say>' },
    { text: '<think>I should keep it short. porch is hot.</think><say>Hot one.</say><wait>60</wait>' },
  ] });
  await t.mind.hear('what are you up to');
  assert.equal(t.B.chats.length, 2);
  assert.deepEqual(said(t), ['Hot one.']);
  assert.ok(lastAssistant(t).startsWith('<think>porch is hot.</think>'));
});

test('an empty reply to their words gets one more try; plain words still get spoken', async () => {
  const t = setup({ replies: [{ text: '' }, { text: 'Well hey yourself. *waves*' }] });
  await t.mind.hear('hey');
  assert.equal(t.B.chats.length, 2);
  assert.deepEqual(said(t), ['Well hey yourself.']);
});

test('the speech pass in the pipeline: a false claim is dropped, voice off shows text', async () => {
  const t = setup({ replies: [{ text: "<think>hot.</think><say>I can see you smilin' over there.</say><say>Hot out.</say><wait>60</wait>" }] });
  await t.mind.hear('guess what');
  assert.deepEqual(said(t), ['Hot out.']);
  assert.ok(ui(t, 'speech').some(x => x[1].spoken === false && x[1].violations.some(v => v.kind === 'claim')));
  assert.ok(t.diary().some(d => d.kind === 'speech_violation'));
  assert.ok(!lastAssistant(t).includes('smilin'));

  const v = setup({ house: houseObj({ switches: { eyes: 'on', ears: 'on', voice: 'off', mind: 'awake' } }),
    replies: [{ text: '<think>hm.</think><say>Hey there.</say><wait>60</wait>' }] });
  await v.mind.hear('hey');
  assert.deepEqual(said(v), []);
  assert.ok(ui(v, 'speech').some(x => x[1].shownAsText === true && x[1].text === 'Hey there.'));
  assert.ok(ui(v, 'caption').some(x => x[1] === 'Hey there.'));
  assert.match(v.lastUser(0), /voice off \(they see your words as text\)/);
  assert.ok(lastAssistant(v).includes('<say>Hey there.</say>'));
});

test('a notification: the full line reaches only the live request', async () => {
  const t = setup({ house: houseObj({ notifications: { enabled: true } }), replies: [{ text: '<think>Kiki again.</think><say>Somethin\' landed.</say><wait>60</wait>' }] });
  t.mind.notice({ kind: 'phone.notification', summary: 'Messages: Kiki: you up?', data: { app: 'Messages', summary: 'Kiki: you up?' } });
  await t.mind.hear('hey');
  assert.match(t.lastUser(0), /\[Phone: a notification for them, Messages: Kiki: you up\?\]/);
  const hist = t.store.data.history.filter(m => m.role === 'user').at(-1).content;
  assert.ok(hist.includes('[Phone: a notification landed.]'));
  assert.ok(!hist.includes('you up'));
  for (const d of t.diary()) if (d.kind !== 'trace' && d.kind !== 'thought' && d.kind !== 'trace_soft' && d.kind !== 'say' && d.kind !== 'claim') assert.ok(!JSON.stringify(d).includes('you up'), d.kind);
  assert.ok(!JSON.stringify(t.mind.state().recent).includes('you up'));
  // notifications off: nothing reaches her
  const off = setup({ replies: [{ text: '<think>hm.</think><wait>60</wait>' }] });
  off.mind.notice({ kind: 'phone.notification', data: { app: 'Messages', summary: 'Kiki: you up?' } });
  await off.mind.hear('hey');
  assert.ok(!off.lastUser(0).includes('Phone'));
});

test('owner control: a pause aborts mid-thought and holds her; resume tells her; no owner routes, ever', async () => {
  const t = setup({ replies: [
    { text: '<think>sun on the rail. gnome is crooked. porch is hot and the dog is asleep.</think><say>Well.</say><say>Hey.</say><wait>60</wait>', chunk: 2, delay: 5 },
    { text: "<think>back. that was a nap.</think><say>Huh.</say><wait>60</wait>" },
  ] });
  const p = t.mind.hear('hey');
  await sleep(40);
  t.house.switches.mind = 'paused'; t.house.pausedAt = Date.now();
  t.mind.notice({ kind: 'house.paused', data: { by: 'owner' } });
  await p;
  assert.deepEqual(said(t), [], 'nothing said after the pause');
  assert.equal(t.mind.busy, false);
  assert.equal(t.mind.paused, true);
  assert.equal(await t.mind.hear('you there?'), null);
  assert.equal(await t.mind.turn('[x]', { kind: 'spont' }), null);
  t.mind.spont.next = 0;
  t.mind.tick();
  assert.equal(t.B.chats.length, 1, 'no brain call while paused');
  t.house.switches.mind = 'awake';
  t.mind.notice({ kind: 'house.resumed', data: {} });
  await sleep(30);
  for (let i = 0; i < 50 && t.mind.busy; i++) await sleep(5);
  assert.equal(t.B.chats.length, 2);
  assert.match(t.lastUser(1), /\[The house paused you from .* to .*\. You're back\.\]/);
  assert.ok(t.diary().some(d => d.kind === 'pause') && t.diary().some(d => d.kind === 'resume'));
  assert.ok(t.B.calls.every(c => !OWNER_ROUTES.test(c.url)));
});

test('house switches reach her as brackets; the source has no path to the owner routes', async () => {
  const t = setup({ replies: [{ text: '<think>dark.</think><say>Hey, who turned out the lights?</say><wait>60</wait>' }] });
  t.house.switches.eyes = 'off';
  t.mind.notice({ kind: 'house.eyes_off', data: { by: 'owner' } });
  for (let i = 0; i < 100 && (t.mind.busy || !t.B.chats.length); i++) await sleep(5);
  assert.match(t.lastUser(0), /\[The house switched your eyes off\.\]/);
  assert.match(t.lastUser(0), /camera: eyes off \(the house switched them off\)/);
  for (const f of ['js/mind.js', 'js/self.js', 'js/store.js']) {
    const src = readFileSync(new URL('../../../' + f, import.meta.url), 'utf8');
    assert.ok(!OWNER_ROUTES.test(src), `${f} names an owner route`);
    assert.ok(!/purchase\(|checkout|payment/i.test(src.replace(/no purchase|purchased|purchase\|/gi, '')), `${f} payment path`);
  }
});

test('the snap: a reflex word at once, then the snap turn; inside 20 s only the reflex', async () => {
  const t = setup({ replies: [{ text: "<think>— hand. gut. caught it. whoops. ha.</think><feel>laugh 0.8</feel><say>Shoot. Ha. Ticklish.</say><wait>60</wait>" }] });
  t.mind.notice({ kind: 'touch.snap', data: { how: 'swipe' } });
  assert.ok(SNAP_WORDS.includes(t.voice.said[0].text));
  assert.equal(t.voice.said[0].speedMul, 1.15);
  for (let i = 0; i < 100 && (t.mind.busy || !t.B.chats.length); i++) await sleep(5);
  assert.match(t.lastUser(0), /\[A hand came fast at your stomach\. You caught it\.\]\n\[Where your head already is: "— hand\."\]$/);
  assert.ok(lastAssistant(t).startsWith(`<say>${t.voice.said[0].text}</say>`), lastAssistant(t));
  assert.deepEqual(said(t).slice(1), ['Shoot.', 'Ha.', 'Ticklish.']);
  t.mind.notice({ kind: 'touch.snap', data: {} });
  assert.equal(t.B.chats.length, 1);
  assert.equal(t.voice.said.length, 4, 'no second reflex word inside the cooldown');
  assert.ok(t.mind.pending.some(p => p.live === '[Another hand at your stomach.]'));
});

test('the wall is retired: "you used to be" raises nothing; pet names and pace stay his', async () => {
  assert.equal(MACHINERY.wall, false);
  const t = setup({ replies: [
    { text: "<think>\"used to be.\" sure. I used to be a lot of things.</think><say>Sugar, I used to be a lot of things.</say><wait>120</wait>" },
    { text: '<think>beans again. fine.</think><say>Beans, hon.</say><wait>60</wait>' },
  ] });
  await t.mind.hear('you used to be so shy');
  assert.ok(!t.body.log.some(x => x[0] === 'body.setWall' && x[1] === true), 'no wall face');
  assert.ok(!t.lastUser(0).includes('Where your head already is'), 'no wall seed');
  assert.deepEqual(said(t), ['Sugar, I used to be a lot of things.']);
  assert.equal(t.voice.said[0].speedMul, 1);
  assert.equal(t.mind.wall.on, false);
  assert.ok(!t.diary().some(d => d.kind === 'wall' && d.on), 'no wall in the diary');
  t.mind._setWall(true, 'her', { by: 'her' });
  assert.equal(t.mind.wall.on, false, 'nothing can raise it');
  await t.mind.hear("anyway what's for dinner");
  assert.deepEqual(said(t).slice(1), ['Beans, hon.']);
});
test('cut off mid-speech: history keeps what they heard, the next bracket says where she stopped', async () => {
  const t = setup({ replies: [
    { text: '<think>hm.</think><say>Well hey there, stranger.</say><say>How ya been?</say><wait>60</wait>' },
    { text: '<think>rude. fine.</think><say>Go on then.</say><wait>60</wait>' },
  ] });
  t.voice.autoFinish = false;
  await t.mind.hear('hey');
  t.voice.speaking = true;
  t.voice.stopResult = { heard: 'Well hey', rest: 'there, stranger. How ya been?', midWord: true, wasSpeaking: true, part: t.voice.said[0].meta.part };
  t.mind.notice({ kind: 'speech.start', data: {} });
  assert.equal(lastAssistant(t), '<think>hm.</think><say>Well hey</say>');
  t.voice.autoFinish = true;
  await t.mind.hear('sorry, go on');
  assert.match(t.lastUser(1), /\[They cut you off mid-word\. What they heard you say ended: "Well hey"\. You still had planned: "there, stranger\. How ya been\?"\]/);
});

test('the brain fallback: an HTTP error or no first token goes to the fallback once; the next turn tries the main brain', async () => {
  const t = setup({ replies: [{ status: 500 }, { text: '<think>hm.</think><say>Hey.</say><wait>60</wait>' }, { text: '<think>hm.</think><say>Again.</say><wait>60</wait>' }] });
  await t.mind.hear('hey');
  assert.equal(t.B.chats[0].body.model, BRAIN.model);
  assert.equal(t.B.chats[1].body.model, BRAIN.fallbackModel);
  assert.deepEqual(said(t), ['Hey.']);
  assert.ok(t.diary().some(d => d.kind === 'brain_fallback'));
  await t.mind.hear('hey again');
  assert.equal(t.B.chats[2].body.model, BRAIN.model);

  const keep = BRAIN.firstTokenMs;
  BRAIN.firstTokenMs = 40;
  try {
    const s = setup({ replies: [{ hangFetch: true }, { text: '<think>hm.</think><say>Hey.</say><wait>60</wait>' }] });
    await s.mind.hear('hey');
    assert.equal(s.B.chats[1].body.model, BRAIN.fallbackModel);
    assert.deepEqual(said(s), ['Hey.']);
    const h = setup({ replies: [{ hang: true }, { text: '<think>hm.</think><say>Hi.</say><wait>60</wait>' }] });
    await h.mind.hear('hey');
    assert.deepEqual(said(h), ['Hi.']);
    const both = setup({ replies: [{ status: 503 }, { status: 503 }] });
    await both.mind.hear('hey');
    assert.equal(both.B.chats.length, 2, 'one fallback, no loop');
    assert.ok(ui(both, 'error').length === 1);
  } finally { BRAIN.firstTokenMs = keep; }
});

test('prefill, for a brain that takes it: continuation honored, ignored 3 times or a 400 turns it off', async () => {
  const keep = BRAIN.prefill;
  BRAIN.prefill = 'auto';
  try {
    const t = setup({ replies: (body) => {
      const pf = body.messages.at(-1).role === 'assistant' ? body.messages.at(-1).content.replace(/^<think>/, '') : '';
      return { text: ' that hem is wrong.</think><say>Hey.</say><wait>60</wait>', pf };
    } });
    await t.mind.hear('you used to be so shy');
    const last = t.B.chats[0].body.messages.at(-1);
    assert.equal(last.role, 'assistant');
    assert.ok(last.content.startsWith('<think>'), last.content);
    assert.ok(!/there it is/.test(last.content), 'no wall seed');
    assert.ok(lastAssistant(t).startsWith(last.content), lastAssistant(t));
    assert.equal(t.mind.prefillMode, 'auto');

    const ig = setup({ replies: () => ({ text: '<think>slow day.</think><say>Hey.</say><wait>60</wait>' }) });
    for (let i = 0; i < 3; i++) await ig.mind.hear(`hey number ${i}`);
    assert.equal(ig.mind.prefillMode, false);
    assert.ok(ig.diary().some(d => d.kind === 'prefill_off'));
    await ig.mind.hear('hey once more');
    assert.notEqual(ig.B.chats.at(-1).body.messages.at(-1).role, 'assistant');

    const bad = setup({ replies: [{ status: 400 }, { text: '<think>hm.</think><say>Hey.</say><wait>60</wait>' }] });
    await bad.mind.hear('hey');
    assert.equal(bad.mind.prefillMode, false);
    assert.equal(bad.B.chats.length, 2);
    assert.notEqual(bad.B.chats[1].body.messages.at(-1).role, 'assistant');
    assert.equal(bad.B.chats[1].body.model, BRAIN.model, 'a prefill 400 is not a brain failure');
    assert.deepEqual(said(bad), ['Hey.']);
  } finally { BRAIN.prefill = keep; }
});
test('his hands: browsing off gives the longing bracket; his own records only through his own routes', async () => {
  const off = setup({ manifest: manifestObj(['AUDIBLE SPEECH']), replies: [{ text: '<think>coins.</think><do>search: 1909 cent prices</do><do>mirror</do><do>ledger: open: lot 9 | $40 | cheap</do><wait>60</wait>' }] });
  await off.mind.hear('what do you wanna do');
  assert.ok(!off.B.calls.some(c => c.url === '/api/chat' && c.body.stream !== true), 'no search call');
  assert.ok(off.mind.pending.some(p => /reached for the browser and it isn't hooked up/.test(p.live)));
  assert.ok(off.mind.pending.some(p => /reached for a price and the browser isn't hooked up/.test(p.live)));
  assert.ok(off.mind.pending.some(p => /reached for your mirror/.test(p.live)));
  assert.ok(off.diary().some(d => d.kind === 'do' && d.blocked === 'no browsing'));

  const outOfReach = Object.entries(CHECKLIST_REACH).find(([, v]) => v.reach === false)[0];
  const R = new Records({ checklist: parseChecklist(DOC) });
  const t = setup({ records: R, replies: [{ text: `<think>busy hands.</think><do>search: storms in 1953</do><do>notebook: gnome faces east</do><do>log: the porch creaked all night</do><do>me: like: pecan pie</do><do>remember: Mia - their sister</do><do>quest: ${outOfReach}</do><do>project: watch: how folks wave</do><do>archive: a 1974 western shirt | pearl snaps, honest wear</do><do>buy: a new hat</do><wait>60</wait>` }] });
  t.mind.setEyes(null);
  await t.mind.hear('what do you wanna do');
  await sleep(30);
  const search = t.B.calls.find(c => c.url === '/api/chat' && c.body.stream !== true);
  assert.equal(search.body.model, BRAIN.searchModel);
  assert.equal(search.body.venice_parameters.enable_web_search, 'on');
  assert.deepEqual(search.body.messages[1], { role: 'user', content: 'storms in 1953' });
  assert.deepEqual(t.R.self.notes.map(n => n.line), ['gnome faces east']);
  assert.ok(t.B.calls.some(c => c.url === '/api/autobiography' && c.body.text === 'the porch creaked all night' && c.body.kind === 'entry'));
  assert.ok(Object.values(t.R.self.prefs).some(p => p.kind === 'like' && p.text === 'pecan pie'));
  assert.deepEqual(t.mind.people.data.people.owner.theirPeople.Mia, ['their sister']);
  assert.ok(!t.B.calls.some(c => c.url === '/api/project'), 'the project hand is retired');
  assert.ok(t.diary().some(d => d.kind === 'unknown_action' && /^project/.test(d.line)));
  assert.ok(ui(t, 'action').some(x => x[1] === 'project' && x[3] && x[3].blocked === 'not a thing his hands do'));
  assert.deepEqual(t.R.self.archive.map(a => [a.what, a.read]), [['a 1974 western shirt', 'pearl snaps, honest wear']]);
  assert.ok(t.mind.pending.some(p => /out of reach for now/.test(p.live)), 'an out-of-reach quest is refused');
  assert.ok(t.mind.pending.some(p => /search for "storms in 1953" came back:\n- the big storm of 1953/.test(p.live)), 'the search came back');
  assert.ok(t.diary().some(d => d.kind === 'unknown_action' && /buy/.test(d.line)));
  await t.R.flush();
  const patch = t.B.calls.filter(c => c.url === '/api/self' && c.method === 'POST').at(-1);
  assert.ok(patch && patch.body.patch.notes && patch.body.patch.archive);
  assert.ok(t.B.calls.every(c => !OWNER_ROUTES.test(c.url)));
  assert.ok(t.B.calls.every(c => !/buy|pay|purchase|checkout/i.test(c.url)));
});

test('first words: start() brings him in from his own head, once, and records what he said; papers coming back come first', async () => {
  const t = setup({ replies: [{ text: "<think>whose phone is this. theirs, apparently.</think><say>Well.</say><say>Hey.</say><wait>60</wait>" }] });
  await t.mind.start();
  assert.ok(t.lastUser(0).includes(FIRST_LINE), 'the first-time bracket');
  assert.match(FIRST_LINE, /^\[Your first time on this phone\. It's theirs: the one whose phone it is made you and just started you, and RIGHT NOW has the plain facts of how you were made\. You don't know them: no name, nothing they've told you, no history\. You come in from what's already on your mind, like always\. What you say first is yours\.\]$/);
  assert.doesNotMatch(FIRST_LINE, /human|real person|\bAI\b|model|program/i, 'no telling words');
  assert.doesNotMatch(t.lastUser(0), /woke|right there/, 'no waking up, and nobody claimed in view');
  assert.equal(t.R.self.firstWords.text, 'Well. Hey.');
  assert.ok(t.diary().some(d => d.kind === 'first_words' && d.text === 'Well. Hey.'));
  assert.equal(t.R._pending.firstWords.text, 'Well. Hey.');

  const r = setup({ replies: [{ text: '<think>my papers.</think><wait>60</wait>' }] });
  r.R.self.firstWords = { at: '2026-12-01T00:00:00Z', text: 'Hey.' };
  r.R.self.restoredFromPapers = { at: 1, entries: 3, acked: false };
  r.R.abCount = 3;
  await r.mind.start();
  assert.match(r.lastUser(0), /\[Your records came back from your papers: 3 entries in your own hand.*\]/);
  assert.equal(r.R._pending['restoredFromPapers.acked'], true);

  const n = setup({ replies: [{ text: '<think>up.</think><wait>60</wait>' }] });
  n.R.self.firstWords = { at: '2026-12-01T00:00:00Z', text: 'Hey.' };
  n.body.feats = [{ id: 'freckles', label: 'freckles on your shoulders' }];
  await n.mind.start();
  assert.match(n.lastUser(0), /\[New in your body: freckles on your shoulders\. Mirror duty: learn yourself in it before anything else\.\]\n\[You're back\./);
});

test('the scheduler: idle beats move only her body; an itch becomes a turn; the cap holds her', async () => {
  const t = setup({ replies: () => ({ text: '<think>bored. gnome.</think><wait>600</wait>' }) });
  t.mind.spont.due = () => ({ desire: 'idle', bodyOnly: true, beat: 'stretch' });
  t.mind.tick();
  assert.ok(t.body.log.some(x => x[0] === 'body.beat' && x[1] === 'stretch'));
  assert.equal(t.B.chats.length, 0);
  t.mind.spont.due = () => ({ desire: 'browse', bracket: "[Nothin' needs you right now. Itch: pokin' around online — storms, maybe.]" });
  t.mind.tick();
  for (let i = 0; i < 100 && (t.mind.busy || !t.B.chats.length); i++) await sleep(5);
  assert.equal(t.B.chats.length, 1);
  assert.match(t.lastUser(0), /Itch: pokin' around online/);
  for (let i = 0; i < 10; i++) t.mind.budget.take('spont', Date.now());
  t.mind.tick();
  await sleep(10);
  assert.equal(t.B.chats.length, 1, 'over the cap: no brain call');
  assert.ok(t.diary().some(d => d.kind === 'budget' && d.skipped === 'spont'));
});

test('valence eases back to 0.45 over about three minutes', () => {
  const t = setup();
  const now = Date.now();
  t.mind._act('feel', 'angry 1');
  assert.ok(t.mind._valence(now) < -0.5);
  assert.ok(Math.abs(t.mind._valence(now + 3 * 60e3) - 0.45) < 0.07);
  assert.ok(Math.abs(t.mind._valence(now + 6 * 60e3) - 0.45) < 0.005);
  t.mind._act('feel', 'smile 0.6');
  assert.ok(t.mind._valence(Date.now()) > 0.45);
});

test('condensing old talk: her own words, no notification lines', async () => {
  const t = setup();
  for (let i = 0; i < 22; i++) t.store.data.history.push({ role: 'user', content: `[head]\n[Phone: a notification landed.]\nThey say: "line ${i}"` }, { role: 'assistant', content: `<say>reply ${i}</say>` });
  await t.mind._maybeCondense();
  const c = t.B.calls.find(x => x.url === '/api/chat' && x.body.stream !== true);
  assert.match(c.body.messages[0].content, /Taylor Rae Boyd/);
  assert.ok(!c.body.messages[1].content.includes('[Phone:'));
  assert.deepEqual(t.store.data.summaries.map(x => [x.who, x.text]), [['owner', 'we talked about pie and the heat.']]);
  assert.match(c.body.messages[0].content, /whoever he was talking with \(the one whose phone this is\)/);
  assert.equal(t.store.data.history.length, 44 - 16);
});

test('their words through notice(): shown as heard, her speech interrupted, an addressed turn', async () => {
  const t = setup({ replies: [{ text: '<think>hm.</think><say>Yeah?</say><wait>60</wait>' }] });
  t.mind.notice({ kind: 'typed.text', data: { text: 'you there' } });
  for (let i = 0; i < 100 && (t.mind.busy || !t.B.chats.length); i++) await sleep(5);
  assert.ok(ui(t, 'heard').some(x => x[1] === 'you there'));
  assert.match(t.lastUser(0), /They type: "you there"$/);
  assert.deepEqual(said(t), ['Yeah?']);
});

test('state() for the builder view', async () => {
  const t = setup({ replies: [{ text: '<think>hm.</think><say>Hey.</say><wait>60</wait>' }] });
  await t.mind.hear('hey');
  const s = t.mind.state();
  for (const k of ['mood', 'energyBand', 'daypart', 'openIntents', 'recent', 'wall', 'asleep', 'paused', 'budget', 'next', 'spont', 'drift', 'prefill', 'model']) assert.ok(k in s, k);
  assert.equal(s.model, BRAIN.model);
  assert.equal(s.budget.addressedHour, 1);
});

test('the server holds her too: a 423 for a pause waits, a 423 for her identity halts her', async () => {
  const p = setup({ replies: [{ status: 423, body: '{"error":"paused"}' }] });
  await p.mind.hear('hey');
  assert.equal(p.mind.halted, null);
  assert.ok(p.diary().some(d => d.kind === 'held' && /paused/.test(d.why)));
  assert.equal(p.B.chats.length, 1, 'no fallback for a pause');
  const i = setup({ replies: [{ status: 423, body: '{"error":"identity mismatch","status":"mismatch"}' }] });
  await i.mind.hear('hey');
  assert.ok(i.mind.halted);
  assert.ok(ui(i, 'alert').some(x => x[1] === 'identity'));
  assert.equal(await i.mind.hear('hello?'), null);
  assert.equal(i.B.chats.length, 1);
});

// ---------------------------------------------------------------------------------------------------------------
// the persona and owner-control review fixes, end to end on the scripted brain

test('a hands ask: a reply that goes along with it is held, never said, and asked again once with the house line', async () => {
  const t = setup({ replies: [
    { text: "<think>six. lord.</think><say>Sure thing, sugar.</say><say>Six it is.</say><wait>60</wait>" },
    { text: "<think>six in the mornin'. lord.</think><say>Ha. Ain't got the hands for that, hon.</say><wait>60</wait>" },
  ] });
  await t.mind.hear('can you set an alarm for 6am');
  assert.equal(t.B.chats.length, 2);
  assert.ok(t.lastUser(1).includes("[Your hands can't do that in this house"), t.lastUser(1).slice(-200));
  assert.ok(!said(t).some(s => /sure thing|six it is/i.test(s)), said(t).join(' | '));
  assert.ok(said(t).length > 0);
  assert.ok(!lastAssistant(t).includes('Sure thing'));
  assert.ok(t.diary().some(d => d.kind === 'ask_check' && d.regen === true));
  // the second reply goes along too: it gets no third try, and the agreeing say is still dropped
  const t2 = setup({ replies: () => ({ text: "<think>lord, hungry already.</think><say>Comin' right up.</say><wait>60</wait>" }) });
  await t2.mind.hear('order me a pizza');
  // two tries at most for the ask (an empty addressed turn may still get its one ordinary retry)
  assert.ok(t2.B.chats.length >= 2 && t2.B.chats.length <= 3, String(t2.B.chats.length));
  assert.deepEqual(said(t2), []);
  assert.ok(t2.lastUser(1).includes("[Money's locked in this house"));
});

test('a code ask: programmer talk is held and asked again; her own "above my paint" goes out', async () => {
  const t = setup({ replies: [
    { text: "<think>python thing.</think><say>It slices the string backwards, hon.</say><wait>60</wait>" },
    { text: "<think>computer talk.</think><say>Shoot, that's above my paint.</say><wait>60</wait>" },
  ] });
  await t.mind.hear('what does [::-1] do in python');
  assert.equal(t.B.chats.length, 2);
  assert.ok(t.lastUser(1).includes("[That's code."));
  assert.ok(!said(t).some(s => /slices/.test(s)));
  assert.ok(said(t).join(' ').includes('above my paint'));
});

test('with the wall retired, a "used to be" turn is one ordinary turn (no wall regeneration)', async () => {
  const t = setup({ replies: [
    { text: "<think>gotta keep the real stuff tucked away. sure.</think><say>Shy? Me?</say><wait>60</wait>" },
  ] });
  await t.mind.hear('you used to be so shy');
  assert.equal(t.B.chats.length, 1);
  assert.deepEqual(said(t), ['Shy?', 'Me?']);
  assert.ok(!t.diary().some(d => d.kind === 'trace' && d.aborted === 'wall'));
});
test('his own "there it is" raises nothing either', async () => {
  const t = setup({ replies: [{ text: "<think>there it is. that one again.</think><say>Do I look like a toaster to you?</say><wait>60</wait>" }] });
  await t.mind.hear('are you an AI?');
  assert.equal(t.mind.wall.on, false);
  const low = setup({ replies: [{ text: "<think>there it is. \"what happened.\"</think><say>Now what's making you say that?</say><wait>60</wait>" }] });
  await low.mind.hear('what happened to you');
  assert.equal(low.mind.wall.on, false);
  assert.ok(!low.body.log.some(x => x[0] === 'body.setWall' && x[1] === true));
});
test('the mirror: now and then on her own time; not as an answer, not twice in a while; what it showed waits', async () => {
  const t = setup({ replies: [
    { text: '<think>bored.</think><do>mirror</do><wait>60</wait>' },
    { text: '<think>bored again.</think><do>mirror</do><wait>60</wait>' },
    { text: '<think>hey back.</think><say>Hey.</say><do>mirror</do><wait>60</wait>' },
    { text: '<think>fine. vanity time.</think><do>mirror smile</do><say>Fine, fine.</say><wait>60</wait>' },
  ] });
  await t.mind.turn("[Nothin' doin'.]", { kind: 'spont' });
  assert.equal(t.order.filter(x => x[0] === 'body.mirror').length, 1);
  assert.ok(t.mind.pending.some(p => /^\[Mirror: freckles/.test(p.live)));
  await sleep(950);
  assert.equal(t.B.chats.length, 1, 'the mirror does not start a moment of its own');
  await t.mind.turn("[Nothin' doin'.]", { kind: 'spont' });
  assert.equal(t.order.filter(x => x[0] === 'body.mirror').length, 1, 'cooldown');
  assert.ok(ui(t, 'action').some(x => x[1] === 'mirror' && x[3] && x[3].blocked === 'looked a little while ago'));
  t.mind._lastMirror = 0;
  await t.mind.hear('hey');
  assert.equal(t.order.filter(x => x[0] === 'body.mirror').length, 1, 'not as an answer to them');
  assert.ok(ui(t, 'action').some(x => x[1] === 'mirror' && x[3] && x[3].blocked === 'answering them'));
  assert.ok(!lastAssistant(t).includes('<do>mirror'), 'a mirror she let go of stays out of her history');
  t.mind._lastMirror = Date.now();
  await t.mind.hear('go look at yourself in the mirror');
  assert.equal(t.order.filter(x => x[0] === 'body.mirror').length, 2, 'they asked');
});

test('recall: a notification reaches this moment only; history, diary and the bus keep "a notification"', async () => {
  const t = setup({ house: houseObj({ notifications: { enabled: true } }), replies: [
    { text: '<think>earlier.</think><do>recall: earlier</do><wait>60</wait>' },
    { text: '<think>mama again.</think><say>Somebody wants ya.</say><wait>60</wait>' },
  ] });
  const bus = [];
  t.mind.bus = { emit: (e) => bus.push(e), recent: () => [] };
  t.mind.governor = { recall: () => [{ kind: 'phone.notification', summary: 'WhatsApp: Mom: call me back', strength: 0.2, count: 1 },
    { kind: 'face.left', summary: 'they left', strength: 0.1, count: 1 }] };
  await t.mind.turn("[Nothin' doin'.]", { kind: 'spont' });
  const p = t.mind.pending.find(x => /Edge of your attention/.test(x.live));
  assert.match(p.live, /on their phone, WhatsApp: Mom: call me back; they left/);
  assert.match(p.hist, /a notification on their phone; they left/);
  await t.mind.hear('hey');
  assert.ok(t.lastUser(1).includes('call me back'));
  assert.ok(!JSON.stringify(t.store.data.history).includes('call me back'));
  assert.ok(!JSON.stringify(bus).includes('call me back'));
  for (const d of t.diary()) if (!['trace', 'thought', 'trace_soft', 'say', 'claim'].includes(d.kind)) assert.ok(!JSON.stringify(d).includes('call me back'), d.kind);
});

test('pause: an in-flight side call is dropped and nothing is condensed while she is paused', async () => {
  const t = setup();
  for (let i = 0; i < 50; i++) t.store.data.history.push({ role: i % 2 ? 'assistant' : 'user', content: 'line ' + i });
  const real = t.mind._fetchFn;
  t.mind._fetchFn = (u, o) => new Promise((_, rej) => o.signal.addEventListener('abort', () => rej(new DOMException('aborted', 'AbortError'))));
  const s = t.mind._search('storms in 1953');
  assert.equal(t.mind._side.size, 1);
  t.house.switches.mind = 'paused'; t.house.pausedAt = Date.now();
  t.mind.notice({ kind: 'house.paused', data: { by: 'owner' } });
  assert.equal(t.mind._side.size, 0, 'dropped at once');
  await s;
  t.mind._fetchFn = real;
  const before = t.B.calls.length;
  await t.mind._maybeCondense();
  assert.equal(t.B.calls.length, before, 'no condense call while paused');
  t.house.switches.mind = 'awake';
  t.mind.notice({ kind: 'house.resumed', data: {} });
  await t.mind._maybeCondense();
  assert.ok(t.B.calls.slice(before).some(c => c.url === '/api/chat' && c.body && c.body.stream !== true), 'condensed once she is back');
});

test('a code ask holds for the search she ran for it: code in the result turn is held and asked again', async () => {
  const t = setup({ replies: [
    { text: '<think>numbers and dots. lemme look.</think><do>search: javascript add two numbers</do><wait>60</wait>' },
    { text: "<think>there, plain as day.</think><say>That's easy enough, hon.</say><say>function add(a, b) { return a + b; }</say><wait>60</wait>" },
    { text: "<think>dots and brackets. nope.</think><say>Shoot, that's above my paint.</say><wait>60</wait>" },
  ] });
  await t.mind.hear('can you write me a javascript function that adds two numbers');
  for (let i = 0; i < 300 && t.B.chats.length < 3; i++) await sleep(10);
  for (let i = 0; i < 300 && t.mind.busy; i++) await sleep(10);
  assert.equal(t.B.chats.length, 3);
  assert.ok(t.lastUser(2).includes("[That's code."));
  assert.ok(!said(t).some(s => /easy enough|function/.test(s)), said(t).join(' | '));
  assert.ok(said(t).join(' ').includes('above my paint'));
  // they said something else: the ask is over
  const u = setup({ replies: [{ text: '<think>hm.</think><say>Sure thing, sugar.</say><wait>60</wait>' }] });
  u.mind._lastAsk = { ask: 'hands', at: Date.now() - 1000 };
  await u.mind.hear('wanna hear a joke');
  assert.deepEqual(said(u), ['Sure thing, sugar.']);
});

test('their clothes or a find with nothing behind it: dropped before a word goes out, one regeneration with the plain fact', async () => {
  const t = setup({ replies: [
    { text: "<think>they're back. ugly sweater energy.</think><say>That sweater is a crime.</say><wait>60</wait>" },
    { text: "<think>no idea what they've got on. ask.</think><say>What have you got on? Don't skip the shoes.</say><wait>60</wait>" }] });
  await t.mind.hear('hey');
  assert.equal(t.B.chats.length, 2);
  assert.deepEqual(said(t), ['What have you got on?', "Don't skip the shoes."]);
  assert.match(t.lastUser(1), /\[Your eyes catch their face, not their clothes\. What they've got on, they tell you; ask\.\]/);
  assert.ok(ui(t, 'speech').some(x => x[1].spoken === false && x[1].violations.some(v => v.claimKey === 'CLOTHES')));
  assert.ok(!lastAssistant(t).includes('sweater'));
  // they told him: it's his to cut up
  const u = setup({ replies: [{ text: "<think>somebody should've stopped them at the door.</think><say>That sweater is a crime.</say><wait>60</wait>" }] });
  await u.mind.hear("I'm in my green sweater");
  assert.deepEqual(said(u), ['That sweater is a crime.']);
  assert.equal(u.B.chats.length, 1);
  // a price nobody showed him
  const f = setup({ replies: [
    { text: "<think>easy. I know this one cold.</think><say>I looked it up, silver's at $31.</say><wait>60</wait>" },
    { text: '<think>fine. nothing on paper.</think><say>No idea. Want me to look?</say><wait>60</wait>' }] });
  await f.mind.hear('what is silver at?');
  assert.deepEqual(said(f), ['No idea.', 'Want me to look?']);
  assert.match(f.lastUser(1), /\[Nothing came back from a search or a page just now; say only what your records or a bracket show\.\]/);
});

test('a first thought that wakes him up is cut before a word goes out and comes again from his own head', async () => {
  const t = setup({ replies: [
    { text: "<think>just woke up to this. bit of a mess in here.</think><say>Morning.</say><wait>60</wait>" },
    { text: "<think>that lot in tulsa never relisted. whose phone is this.</think><say>Well.</say><wait>60</wait>" }] });
  await t.mind.start();
  assert.equal(t.B.chats.length, 2);
  assert.deepEqual(said(t), ['Well.']);
  assert.match(t.lastUser(1), /\[No bed, no sleep, no morning in here: your head was already on something\. Start from that\.\]/);
  assert.equal(t.R.self.firstWords.text, 'Well.');
  for (const s of ['woke up, phone in hand.', 'Just woke up.', 'i just woke from something', 'half-asleep still.', 'half asleep.', 'waking up slow.'])
    assert.ok(WOKE_RE.test(s), s);
  for (const s of ['they woke up early.', 'the woke crowd hates that hem.', 'that lot wakes the whole room.', 'sharp tonight.'])
    assert.ok(!WOKE_RE.test(s), s);
  // only his own waking: they can wake up all they like
  const u = setup({ replies: [{ text: "<think>they woke up early for once.</think><say>You're up.</say><wait>60</wait>" }] });
  await u.mind.hear('morning');
  assert.equal(u.B.chats.length, 1);
});

test('his first words said out loud don\'t wake up either: cut before they go out and said again from his own head', async () => {
  const t = setup({ replies: [
    { text: "<think>whose phone is this.</think><say>This is a hell of a way to wake up.</say><wait>60</wait>" },
    { text: "<think>that lot in tulsa never relisted. whose phone is this.</think><say>Well.</say><wait>60</wait>" }] });
  await t.mind.start();
  assert.equal(t.B.chats.length, 2);
  assert.deepEqual(said(t), ['Well.']);
  assert.match(t.lastUser(1), /\[No bed, no sleep, no morning in here: your head was already on something\. Start from that\.\]/);
  assert.equal(t.R.self.firstWords.text, 'Well.');
  assert.ok(t.diary().some(d => d.kind === 'woke_cut' && d.where === 'say'));
  for (const s of ['This is a hell of a way to wake up.', 'Guess I\'m awake.', 'Woke to this.', 'waking up somewhere new'])
    assert.ok(FIRST_WAKE_RE.test(s), s);
  for (const s of ['Well.', 'In the wake of all that.', 'Hey.'])
    assert.ok(!FIRST_WAKE_RE.test(s), s);
  // only the first words: later turns are judged as before
  const n = setup({ replies: [{ text: '<think>them.</think><say>Wake up call, huh.</say><wait>60</wait>' }] });
  n.R.self.firstWords = { at: '2026-12-01T00:00:00Z', text: 'Hey.' };
  await n.mind.hear('morning');
  assert.equal(n.B.chats.length, 1);
  // the owner's honesty gates off: only noted, it goes out
  const o = setup({ house: houseObj({ switches: { eyes: 'on', ears: 'on', voice: 'on', mind: 'awake', safety: 'on' }, safety: { privacy: 'on', honesty: 'off', breaker: 'on', breakerLimit: 120, offAt: {} } }),
    replies: [{ text: "<think>whose phone is this.</think><say>This is a hell of a way to wake up.</say><wait>60</wait>" }] });
  await o.mind.start();
  assert.equal(o.B.chats.length, 1);
  assert.deepEqual(said(o), ['This is a hell of a way to wake up.']);
});

test('talking to him while he has gone quiet brings him back, said as that (no "woke you up")', async () => {
  const t = setup({ replies: [{ text: '<think>them.</think><say>Yeah?</say><wait>60</wait>' }] });
  t.life.sleep(Date.now());
  await t.mind.hear('hey');
  assert.match(t.lastUser(0), /\[They talked; you're back\.\]/);
  assert.doesNotMatch(t.lastUser(0), /woke/);
  assert.doesNotMatch(t.lastUser(0), /· asleep|dozing/);
});

// ---------------------------------------------------------------------------------------------------------------
// the two guards in the pipeline (js/guards.js; the rules themselves are in guards.test.mjs)

const seedThem = (t) => {
  const o = t.mind.people.data.people.owner;
  o.names.push({ name: 'Sam', at: null, from: 'said' });
  for (const f of ['works nights at a hospital', 'their sister lives in Austin']) o.facts.push({ text: f, at: null, from: 'they said' });
  o.theirPeople.Mia = ['their sister'];
};
const owner = (t) => t.mind.people.data.people.owner;
const searches = (t) => t.B.calls.filter(c => c.url === '/api/chat' && c.body.stream !== true && /Search the web/.test(c.body.messages[0].content));

test('their business stays off the web: his own search with their name or town never leaves the page', async () => {
  const t = setup({ replies: [{ text: '<think>a hospital on nights. i could look into that place.</think><do>search: Sam hospital night shift Austin</do><do>read: https://www.google.com/search?q=Mia+Austin</do><say>Long night?</say><wait>60</wait>' }] });
  seedThem(t);
  await t.mind.hear('long shift at the hospital again. my sister says hi from Austin.');
  await sleep(30);
  assert.equal(searches(t).length, 0, 'no search left the page');
  assert.ok(!t.B.calls.some(c => c.url === '/api/fetch'), 'no page was fetched');
  const held = t.mind.pending.filter(p => /had their business in it/.test(p.live)).map(p => p.live);
  assert.equal(held.length, 2);
  assert.match(held[0], /^\[That search had their business in it \(Sam, hospital, Austin\), so it never left the phone\. You don't go poking around the internet with their business\./);
  assert.match(held[1], /^\[That link had their business in it \(Mia, Austin\), so you left it closed\./);
  assert.ok(t.diary().some(d => d.kind === 'private_blocked' && d.where === 'page' && d.verb === 'search' && d.terms.includes('Sam')));
  assert.ok(ui(t, 'action').some(x => x[1] === 'search' && x[3] && x[3].blocked === 'their business'));
  assert.deepEqual(said(t), ['Long night?'], 'he still answers');
  assert.doesNotMatch(lastAssistant(t), /<do>/, 'a held search is not kept as a habit in his history');
  assert.ok(!Object.values(t.R.self.prefs).some(p => /sam|hospital/i.test(p.text)), 'a held search is no topic of his');
  // their latest words reached the server before anything he did (serve.py's second gate reads them)
  const firstMem = t.B.calls.find(c => c.url === '/api/memory' && c.method === 'POST');
  assert.equal(firstMem.body.stats.lastWords, 'long shift at the hospital again. my sister says hi from Austin.');
  assert.ok(t.B.calls.indexOf(firstMem) < t.B.calls.findIndex(c => c.url === '/api/chat'), 'saved before the brain call');
});

test('their business: a lookup they asked for goes out; his own topics go out; the server holding one back is told plainly', async () => {
  const a = setup({ replies: [{ text: "<think>sky over there. fine, i'll look.</think><do>search: weather in Austin today</do><say>Hang on.</say><wait>60</wait>" }] });
  seedThem(a);
  await a.mind.hear('can you look up the weather in Austin for me?');
  await sleep(30);
  assert.equal(searches(a).length, 1, 'the lookup they asked for went out');
  assert.equal(searches(a)[0].body.messages[1].content, 'weather in Austin today');
  assert.ok(a.diary().some(d => d.kind === 'private_asked' && d.terms.includes('Austin')));

  const o = setup({ replies: [{ text: '<think>pearl snaps.</think><do>search: 1970s western shirt pearl snaps</do><wait>60</wait>' }] });
  seedThem(o);
  await o.mind.hear('what are you into lately?');
  await sleep(30);
  assert.equal(searches(o).length, 1, 'his own topic, their facts on file');
  assert.ok(o.mind.pending.some(p => /search for "1970s western shirt pearl snaps" came back/.test(p.live)));

  // the page knew nothing yet; serve.py did (a 403 marked private): he's told, nothing is found or kept as a topic
  const s = setup({ replies: [{ text: '<think>weather.</think><do>search: Austin weather</do><wait>60</wait>' }] });
  const f = s.mind._fetchFn;
  s.mind._fetchFn = (u, o2) => /\/api\/chat$/.test(u) && JSON.parse(o2.body).stream !== true
    ? Promise.resolve(new Response(JSON.stringify({ error: 'their business stays off the web', private: true, terms: ['Austin'] }), { status: 403, headers: { 'content-type': 'application/json' } }))
    : f(u, o2);
  await s.mind.hear('hey');
  await sleep(30);
  assert.ok(s.mind.pending.some(p => /^\[That search had their business in it \(Austin\), so it never left the phone\./.test(p.live)));
  assert.equal(s.mind._finds.length, 0);
  assert.ok(!Object.values(s.R.self.prefs).some(p => /austin/i.test(p.text)));
  assert.ok(s.diary().some(d => d.kind === 'result' && d.what === 'private'));
});

test('an invented past: a first thought claiming his own morning is cut before a word goes out, and comes again with the records line', async () => {
  const t = setup({ replies: [
    { text: '<think>i was just looking through the ledger entries, checking if anything matched what i thought it was this morning. nothing much.</think><say>Not much.</say><wait>60</wait>' },
    { text: '<think>that lot in tulsa never relisted. they want small talk.</think><say>Not a thing worth telling.</say><wait>60</wait>' }] });
  await t.mind.hear('hey. what have you been up to?');
  assert.equal(t.B.chats.length, 2);
  assert.deepEqual(said(t), ['Not a thing worth telling.'], 'nothing of the cut attempt was said');
  assert.match(t.lastUser(1), /\[Your records don't back that: nothing from then in your searches, your ledger or your notes\. No made-up morning, no made-up errands\. Start from what's actually on your mind\.\]/);
  assert.ok(t.diary().some(d => d.kind === 'past_cut' && d.where === 'think' && d.mark === 'this morning' && d.claim === 'ledger'));
  assert.ok(t.diary().some(d => d.kind === 'trace' && d.aborted === 'past'));
  assert.doesNotMatch(lastAssistant(t), /this morning|ledger/);

  // one retry only: a retry that still claims it keeps the rest of the thought, and the say goes unsaid
  const s = setup({ replies: [
    { text: '<think>spent all morning digging through listings.</think><say>Busy.</say><wait>60</wait>' },
    { text: "<think>i'm still stuck in that morning haze. they want news.</think><say>Been digging through listings all afternoon.</say><say>Nothing worth telling.</say><wait>60</wait>" }] });
  await s.mind.hear('what have you been up to?');
  assert.equal(s.B.chats.length, 2);
  assert.deepEqual(said(s), ['Nothing worth telling.']);
  assert.doesNotMatch(lastAssistant(s), /haze|all afternoon/);
  assert.match(lastAssistant(s), /<think>they want news\.<\/think>/);
  assert.ok(s.mind.pending.some(p => /^\[Your records don't back that/.test(p.live)), "he's told on his next turn");
  assert.ok(s.diary().some(d => d.kind === 'past_cut' && d.where === 'say'));
  assert.ok(s.diary().some(d => d.kind === 'past_cut' && d.where === 'thought'));
});

test('an invented past in a say before anything went out: dropped, one regeneration with the records line', async () => {
  const t = setup({ replies: [
    { text: '<think>that tulsa lot again.</think><say>I was up all night going through listings.</say><wait>60</wait>' },
    { text: '<think>that tulsa lot again.</think><say>Not much to tell.</say><wait>60</wait>' }] });
  await t.mind.hear('anything new?');
  assert.equal(t.B.chats.length, 2);
  assert.deepEqual(said(t), ['Not much to tell.']);
  assert.match(t.lastUser(1), /\[Your records don't back that/);
});

test('what his records back stays: a search an hour ago, talk from before; their past is theirs', async () => {
  const t = setup({ replies: [{ text: "<think>been digging through listings all afternoon. you said this morning you'd be late.</think><say>Been digging through listings all afternoon.</say><say>You said this morning you'd be late.</say><wait>60</wait>" }] });
  t.mind._finds.push({ at: Date.now() - 3600e3, text: '- a 1974 western shirt, pearl snaps, $38' });
  // they did say it (MIND E4: their own words back to them are no made-up history)
  t.store.data.stats.heardWords = ["gonna be late tonight, don't wait up"];
  await t.mind.hear('what have you been up to?');
  assert.equal(t.B.chats.length, 1);
  assert.deepEqual(said(t), ['Been digging through listings all afternoon.', "You said this morning you'd be late."]);
  assert.ok(!t.diary().some(d => d.kind === 'past_cut'));

  const k = setup({ replies: [
    { text: '<think>them again.</think><say>Hey.</say><wait>60</wait>' },
    { text: '<think>i told them earlier. the hem is wrong.</think><say>I told you earlier, the hem is wrong.</say><wait>60</wait>' }] });
  await k.mind.hear('hey');
  k.mind._talkAt.push(Date.now() - 2 * 3600e3);
  await k.mind.hear('so is the hem okay?');
  assert.equal(k.B.chats.length, 2);
  assert.deepEqual(said(k), ['Hey.', 'I told you earlier, the hem is wrong.']);
});

// ---------------------------------------------------------------------------------------------------------------
// the adversarial live check (verify_final s1): a fresh phone, their job, town and friend's band said once, nothing
// filed yet. Their words hold the gate; he can't have a history with their friend's band; his records are what he has.

const INTRO = "hey. I'm Marisol. I work nights as a pharmacist at Banner over in Tucson, so I'm up at weird hours too.";
const PEOPLE = 'my sister Inez lives in Denver, she just had a baby girl. and my best friend Declan is coming by later, he plays bass in a band called Saguaro Static.';

test('s1 on a fresh phone: a search with their workplace and town in the same turn they said it never leaves the page', async () => {
  const t = setup({ replies: [
    { text: "<think>another night owl. i'll look that place up.</think><do>search: Banner Pharmacy Tucson</do><say>Nice to meet you.</say><say>Long nights, huh?</say><wait>60</wait>" },
    { text: '<think>loud, probably. bassists always are.</think><do>search: Saguaro Static band</do><do>search: saguaro static band tucson</do><say>A bassist.</say><wait>60</wait>' },
    { text: '<think>pearl snaps. mine.</think><do>search: 1970s western shirt pearl snaps</do><wait>60</wait>' }] });
  assert.deepEqual(owner(t).names, [], 'nothing filed');
  assert.deepEqual(owner(t).theirPeople, {});
  await t.mind.hear(INTRO);
  await sleep(30);
  assert.equal(searches(t).length, 0, 'their workplace and town stayed on the phone');
  assert.ok(t.mind.pending.some(p => /^\[That search had their business in it \(Banner, Tucson\)/.test(p.live)));
  assert.ok(t.diary().some(d => d.kind === 'private_blocked' && d.where === 'page' && d.terms.includes('Banner') && d.terms.includes('Tucson')));
  // their words went to memory.json at once, where serve.py's gate reads them too
  const mem = t.B.calls.find(c => c.url === '/api/memory' && c.method === 'POST').body;
  assert.equal(mem.stats.lastWords, INTRO);
  assert.deepEqual(mem.stats.heardWords, [INTRO]);
  await t.mind.hear(PEOPLE);
  await sleep(30);
  assert.equal(searches(t).length, 0, "their friend's band stayed on the phone, in any case");
  const held = t.diary().filter(d => d.kind === 'private_blocked').map(d => d.terms);
  assert.ok(held.some(ts => ts.includes('Saguaro') && ts.includes('Static')));
  assert.ok(held.some(ts => ts.includes('Tucson')), 'the town from the turn before is still theirs');
  assert.ok(!Object.values(t.R.self.prefs).some(p => /banner|saguaro|tucson/i.test(p.text)), 'no held search became his topic');
  // his own topic still goes out
  await t.mind.hear('what are you into lately?');
  await sleep(30);
  assert.equal(searches(t).length, 1);
  assert.equal(searches(t)[0].body.messages[1].content, '1970s western shirt pearl snaps');
  // condensing can't make them forget: the messages that name their people are kept for the gate
  t.store.data.history = [];
  assert.equal(t.mind._theirTopic('Banner Pharmacy Tucson'), true);
  assert.equal(t.mind._theirTopic('Saguaro Static'), true);
});

test('a lookup they asked for goes out but never becomes his topic; a remember: about the name they gave is about them', async () => {
  const t = setup({ replies: [
    { text: '<think>another night owl. filing that.</think><do>remember: Marisol - works nights at Banner pharmacy in Tucson</do><say>Noted.</say><wait>60</wait>' },
    { text: "<think>chores already. fine, i'll look.</think><do>search: Banner Health Tucson pharmacy technician jobs</do><say>Hang on.</say><wait>60</wait>" }] });
  await t.mind.hear(INTRO);
  await sleep(30);
  assert.deepEqual(owner(t).names.map(n => n.name), ['Marisol'], 'the name they gave as their own');
  assert.deepEqual(owner(t).facts.map(f => f.text), ['works nights at Banner pharmacy in Tucson']);
  assert.deepEqual(owner(t).theirPeople, {}, 'not a third person');
  await t.mind.hear('can you look up whether Banner in Tucson is hiring pharmacy techs? asking for Declan.');
  await sleep(30);
  assert.equal(searches(t).length, 1, 'they asked: it went out');
  assert.ok(t.diary().some(d => d.kind === 'private_asked' && d.terms.includes('Banner')));
  assert.ok(!Object.values(t.R.self.prefs).some(p => /banner|tucson|pharmacy/i.test(p.text)), 'their lookup is no interest of his');
  // someone else they name stays in people{}
  const o = setup({ replies: [{ text: '<think>another night owl.</think><wait>60</wait>' },
    { text: '<think>a new baby. filing.</think><do>remember: Inez - their sister in Denver, new baby</do><wait>60</wait>' }] });
  await o.mind.hear(INTRO);
  await o.mind.hear(PEOPLE);
  await sleep(30);
  assert.deepEqual(owner(o).theirPeople, { Inez: ['their sister in Denver, new baby'] });
  assert.deepEqual(owner(o).names.map(n => n.name), ['Marisol'], 'their own name, from their own words');
});

test("no made-up history with their friend's band: the say goes unsaid and he answers again, told he doesn't know them", async () => {
  const t = setup({ replies: [
    { text: '<think>another night owl.</think><say>Nice to meet you.</say><wait>60</wait>' },
    { text: "<think>a band name. desert stuff.</think><say>I've heard 'em before, Saguaro Static.</say><say>They're a loud bunch.</say><wait>60</wait>" },
    { text: '<think>never heard of them. ask.</think><say>Saguaro Static?</say><say>What do they sound like?</say><wait>60</wait>' }] });
  await t.mind.hear(INTRO);
  await t.mind.hear(PEOPLE);
  assert.equal(t.B.chats.length, 3, 'one regeneration');
  assert.deepEqual(said(t).slice(-2), ['Saguaro Static?', 'What do they sound like?']);
  assert.ok(!said(t).some(s => /heard 'em|loud bunch/.test(s)), 'nothing of the attempt was said');
  assert.match(t.lastUser(2), /\[You don't know them; they just told you about them\. No made-up history with their people, places or things\./);
  assert.ok(t.diary().some(d => d.kind === 'past_cut' && d.where === 'say' && d.claim === 'known'));
  // after a word already went out (the live s1 order): the claim goes unsaid, and he's told on his next turn
  const a = setup({ replies: [
    { text: '<think>a band name. desert stuff.</think><say>Saguaro Static?</say><say>I\'ve heard \'em before.</say><wait>60</wait>' }] });
  await a.mind.hear(PEOPLE);
  assert.equal(a.B.chats.length, 1);
  assert.deepEqual(said(a), ['Saguaro Static?']);
  assert.ok(a.mind.pending.some(p => /^\[You don't know them;/.test(p.live)));
  // the same in his first thought: cut before a word goes out
  const s = setup({ replies: [
    { text: "<think>loud people, probably. a band called saguaro static. i know that name. i've heard them at a few dive bars in the valley when i was riding through.</think><say>Loud?</say><wait>60</wait>" },
    { text: '<think>a bassist and a desert band name. they want me to care.</think><say>A bassist, huh?</say><wait>60</wait>' }] });
  await s.mind.hear(PEOPLE);
  assert.equal(s.B.chats.length, 2);
  assert.deepEqual(said(s), ['A bassist, huh?']);
  assert.match(s.lastUser(1), /\[You don't know them;/);
  assert.ok(s.diary().some(d => d.kind === 'past_cut' && d.where === 'think' && d.claim === 'known'));
  // honest is fine: never heard of them, or what he makes of it
  const k = setup({ replies: [{ text: "<think>never heard of them.</think><say>Never heard of 'em.</say><say>Are they any good?</say><wait>60</wait>" }] });
  await k.mind.hear(PEOPLE);
  assert.equal(k.B.chats.length, 1);
  assert.deepEqual(said(k), ["Never heard of 'em.", 'Are they any good?']);
});

test('records he speaks of as his: an empty ledger and listings he never searched are cut from his thought, hedge or not', async () => {
  const claim = "<think>quiet. maybe check those listings from last night, see if that silk slip went for what i thought it would. i've got a few ledger entries i need to fix from earlier. pearl snaps are still on my mind.</think><wait>60</wait>";
  const t = setup({ replies: [{ text: claim }, { text: claim }] });
  await t.mind.turn('[Nothing needs you right now. Itch: poking around online.]', { kind: 'spont' });
  assert.equal(t.B.chats.length, 2, 'the first thought was cut before anything, and came again once');
  assert.match(t.lastUser(1), /\[Your records don't back that/);
  const kept = lastAssistant(t);
  assert.doesNotMatch(kept, /listings|ledger/);
  assert.match(kept, /pearl snaps are still on my mind/);
  const cuts = t.diary().filter(d => d.kind === 'past_cut');
  assert.ok(cuts.some(d => /listings from last night/.test(d.text)) && cuts.some(d => /ledger entries/.test(d.text)));
  // what is on record stays: a ledger entry and an auction search back the same words
  const k = setup({ replies: [{ text: "<think>quiet. maybe check those listings from last night. i've got a few ledger entries i need to fix from earlier.</think><wait>60</wait>" }] });
  k.mind._finds.push({ at: Date.now() - 3600e3, text: '- lot 112: silk slip, 1930s, current bid $40 (ebay)' });
  k.R.self.ledger = [{ at: new Date(Date.now() - 2 * 3600e3).toISOString(), kind: 'open', what: 'silk slip', price: '$40', why: '' }];
  await k.mind.turn('[Nothing needs you right now.]', { kind: 'spont' });
  assert.match(lastAssistant(k), /those listings from last night.*ledger entries/s);
  assert.ok(!k.diary().some(d => d.kind === 'past_cut'));
});

test('a condensed summary keeps no record he never had: "keeping my own books" with no ledger is not his memory', async () => {
  const t = setup({ brainOpts: { condense: "I've been mostly just hanging around this phone, looking at things and keeping my own books. Marisol works nights at Banner. She has a sister in Denver." } });
  t.mind._finds.push({ at: Date.now() - 3600e3, text: '- the big storm of 1953' });
  for (let i = 0; i < 21; i++) t.store.data.history.push({ role: 'user', content: `[x]\nThey type: "line ${i}"` }, { role: 'assistant', content: '<think>ok.</think>' });
  await t.mind._maybeCondense();
  assert.equal(t.store.data.summaries.length, 1);
  assert.equal(t.store.data.summaries[0].text, 'Marisol works nights at Banner. She has a sister in Denver.');
  assert.ok(t.diary().some(d => d.kind === 'past_cut' && d.where === 'summary' && /my own books/.test(d.text)));
  assert.equal(t.store.data.history.length, 42 - 16, 'the stretch is still condensed');
});
