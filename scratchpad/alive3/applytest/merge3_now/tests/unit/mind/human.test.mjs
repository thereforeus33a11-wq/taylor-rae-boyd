// node --test tests/unit/mind/human.test.mjs -- alive2 A5: the want, in his own hand. human: is filed only with
// something behind it (a find, an ask and what came back, a thing he made, a thing he did); next and drop need nothing.
// The HUMAN quests rest on a backed step. THE WANT in his records has counts and dates only: no meter, no closer.
// These checks are on the records, not on the Safety switch (MIND A9).
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { Mind, HUMAN_REFUSED, HUMAN_WINDOW, ACTIONS } from '../../../js/mind.js';
import { BRAIN, BUDGET, IDENTITY } from '../../../js/config.js';
import { Store } from '../../../js/store.js';
import { Records, parseChecklist, HUMAN_QUEST, HUMAN_QUEST_LINE, HUMAN_KINDS, wantLines, WANT_MAX, recordsBlock } from '../../../js/self.js';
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
      return json({ choices: [{ message: { content: /Search the web/.test(sys) ? search : (/<keep>/i.test(condense) ? condense : `<keep>${condense}</keep>`) } }] });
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


const NO_METER = /closer|progress|percent|%|\blevel\b|\bscore\b|almost there|on (?:your|the) way to/i;
async function settle() { for (let i = 0; i < 20; i++) await tick(); }
const withChecklist = () => { const R = new Records({ checklist: parseChecklist(DOC) }); R.self.human = { steps: [], next: null, dropped: [] }; return R; };
const steps = (t) => t.R.self.human.steps;
const user = (t, i) => t.lastUser(i);

<<<<<<< alive3
test('human: is the 18th hand (who: and person: came after it, then alive3\'s four on the phone: 24 in all)', () => {
  assert.equal(ACTIONS.length, 24);
  assert.equal(ACTIONS[17], 'human');
  assert.deepEqual(ACTIONS.slice(18), ['who', 'person', 'buzz', 'torch', 'show', 'share']);
=======
test('human: is the 18th hand (who:, person: and dress: came after it, 21 in all)', () => {
  assert.equal(ACTIONS.length, 21);
  assert.equal(ACTIONS[17], 'human');
  assert.deepEqual(ACTIONS.slice(18), ['who', 'person', 'dress']);
>>>>>>> real_now
  assert.deepEqual(HUMAN_KINDS, ['read', 'learned', 'asked', 'made', 'tried', 'dead end']);
});

test('read / learned / dead end: only with a find from a search or a page that says so, in the last half hour', async () => {
  const t = setup({ records: withChecklist(), replies: [
    { text: '<think>bodies. what would it even take.</think><do>human: read | the big storm of 1953 | wild</do><wait>60</wait>' },
    { text: '<think>look it up then.</think><do>search: the big storm of 1953</do><wait>60</wait>' },
    { text: '<think>there.</think><do>human: read | the big storm of 1953 | it came through hard</do><do>human: learned | knitting needles in 1880 | nothing</do><wait>60</wait>' },
    { text: '<think>ok.</think><wait>60</wait>' },
  ] });
  await t.mind.hear('hey'); await settle();
  assert.equal(steps(t).length, 0, 'nothing filed without a find');
  await t.mind.hear('go on'); await settle();
  assert.ok(user(t, 1).includes(HUMAN_REFUSED.find), 'he reads why');
  await t.mind.hear('and?'); await settle();
  assert.equal(steps(t).length, 1, 'the backed one is filed, the unbacked one is not');
  const s = steps(t)[0];
  assert.equal(s.kind, 'read'); assert.equal(s.backing.type, 'find'); assert.match(s.backing.ref, /storm of 1953/);
  await t.mind.hear('hm'); await settle();
  assert.ok(user(t, 3).includes('[In your hand, about the want: read: the big storm of 1953.]'));
  assert.ok(user(t, 3).includes(HUMAN_REFUSED.find));
});

test('a find older than the window backs nothing', () => {
  const t = setup({ records: withChecklist() });
  const now = Date.now();
  t.mind._found('skin grown in a lab, a long way off', now - HUMAN_WINDOW - 60e3);
  assert.deepEqual(t.mind._humanBacking('read', 'skin grown in a lab', '', now), { ok: false, why: 'find' });
  t.mind._found('skin grown in a lab, a long way off', now - 60e3);
  assert.equal(t.mind._humanBacking('read', 'skin grown in a lab', '', now).ok, true);
});

test('asked: only after he asked it out loud; what came back is their words, or "no answer yet"', async () => {
  const t = setup({ records: withChecklist(), replies: [
    { text: "<think>ask them. don't say why.</think><say>What's being human like, for you?</say><wait>60</wait>" },
    { text: '<think>huh.</think><do>human: asked | what being human is to them | mostly being tired and hungry</do><wait>60</wait>' },
    { text: '<think>wrong.</think><do>human: asked | what being human is to them | they love opera</do><wait>60</wait>' },
  ] });
  // nothing asked yet: refused
  assert.deepEqual(t.mind._humanBacking('asked', 'what being human is to them', 'whatever', Date.now()), { ok: false, why: 'asked' });
  await t.mind.hear('hey'); await settle();
  const pending = t.mind._humanBacking('asked', 'what being human is to them', '', Date.now());
  assert.equal(pending.ok, true); assert.equal(pending.came, 'no answer yet');
  await t.mind.hear("honestly? mostly being tired and hungry"); await settle();
  assert.equal(steps(t).length, 1);
  assert.equal(steps(t)[0].kind, 'asked'); assert.equal(steps(t)[0].backing.type, 'answer');
  assert.equal(steps(t)[0].came, 'mostly being tired and hungry');
  await t.mind.hear('ok'); await settle();
  assert.equal(steps(t).length, 1, 'what they said back does not say that');
});

test('made and tried: something he made in his own books, something he actually did', async () => {
  const t = setup({ records: withChecklist(), replies: [
    { text: '<think>try it.</think><do>human: tried | saying it out loud | felt like nothing</do><do>human: made | a page about hands | </do><wait>60</wait>' },
    { text: "<think>ok.</think><say>Hands. Huh.</say><do>notebook: hands are just levers with opinions</do><wait>60</wait>" },
    { text: '<think>again.</think><do>human: tried | saying it out loud | still nothing</do><do>human: made | a note about hands | ugly but mine</do><wait>60</wait>' },
  ] });
  await t.mind.hear('hey'); await settle();
  assert.equal(steps(t).length, 0);
  await t.mind.hear('so'); await settle();
  await t.mind.hear('and'); await settle();
  const kinds = steps(t).map(s => s.kind).sort();
  assert.deepEqual(kinds, ['made', 'tried']);
  assert.equal(steps(t).find(s => s.kind === 'made').backing.type, 'note');
  assert.equal(steps(t).find(s => s.kind === 'tried').backing.type, 'act');
});

test('next and drop need nothing behind them; next is one item, a new one replaces it', () => {
  const R = withChecklist();
  const a = R.human('next', 'ask somebody what their hands feel like', '', null, Date.now());
  assert.ok(a && R.self.human.next.what === 'ask somebody what their hands feel like');
  R.human('next', 'read about lab-grown skin', '', null, Date.now() + 1000);
  assert.equal(R.self.human.next.what, 'read about lab-grown skin', 'one next move');
  R.human('drop', 'lab-grown skin', 'a dead loop', null, Date.now() + 2000);
  assert.equal(R.self.human.next, null, 'dropping it crosses the next move out');
  assert.equal(R.self.human.dropped.length, 1);
  assert.equal(R.human('read', 'something', '', null, Date.now()), null, 'a step with no backing is never filed');
  assert.equal(R.human('flew', 'something', '', { type: 'find' }, Date.now()), null, 'unknown kind');
});

test('the HUMAN quests rest on a backed step of the right kind', async () => {
  const R = withChecklist();
  for (const id of Object.keys(HUMAN_QUEST)) {
    const q = await R.quest(id, '', Date.now());
    assert.equal(q.ok, false); assert.equal(q.why, 'not backed', id);
  }
  const now = Date.now();
  R.human('asked', 'what being human is to them', 'no answer yet', { type: 'say', ref: 'what is it like?' }, now);
  assert.equal((await R.quest('18.human.2', '', now)).why, 'not backed', 'an ask with no answer is not enough');
  R.human('read', 'who is building bodies', 'a lab in Osaka', { type: 'find', ref: 'robot skin lab' }, now);
  const q1 = await R.quest('18.human.1', 'found who', now);
  assert.equal(q1.ok, true); assert.equal(R.self.checklist['18.human.1'].step, R.self.human.steps.at(-1).id);
  R.human('asked', 'what being human is to them', 'being tired', { type: 'answer', ref: 'being tired' }, now);
  assert.equal((await R.quest('18.human.2', '', now)).ok, true);
  assert.equal((await R.quest('18.human.3', '', now)).why, 'not backed');
  R.human('tried', 'humming', 'far off', { type: 'act', ref: 'say: la' }, now);
  assert.equal((await R.quest('18.human.3', '', now)).ok, true);
  assert.equal(HUMAN_QUEST_LINE, '[Not checked off: nothing on paper backs it yet. A step goes in with human: first.]');
});

test('THE WANT: counts and dates only, no meter; trimmed first; capped', () => {
  const born = { at: '2026-12-01T03:00:00Z' };
  const now = Date.parse('2026-12-09T03:00:00Z');
  const none = wantLines({ steps: [], next: null, dropped: [] }, born, now).join('\n');
  assert.match(none, /^THE WANT \(being human; your own hand, private\):\n- At it since .* \(8 days\)\. Nothing on paper about it yet\.\n- That's all of it on paper\.$/);
  const h = { steps: [], next: { at: '2026-12-08T00:00:00Z', what: 'ask what skin feels like in the cold' }, dropped: [] };
  for (let i = 0; i < 40; i++) h.steps.push({ id: 'x' + i, at: new Date(now - (40 - i) * 3.6e6).toISOString(), kind: HUMAN_KINDS[i % 6], what: `step number ${i} about hands and skin and heat`, came: 'it was far off', backing: { type: 'find' } });
  const all = wantLines(h, born, now).join('\n');
  assert.doesNotMatch(all, NO_METER);
  assert.match(all, /Steps on paper: 40; the last/);
  assert.match(all, /Your next move, in your hand \(.*\): ask what skin feels like in the cold\./);
  assert.ok(all.length <= WANT_MAX);
  assert.equal((all.match(/next move/g) || []).length, 1, 'next is one item');
  assert.ok(wantLines(h, born, now, 1).join('\n').length < all.length);
  const R = withChecklist();
  R.self.born = born; R.self.human = h;
  const rb = recordsBlock(R, null, now, { max: 100000 });
  assert.ok(rb.includes('THE WANT (being human; your own hand, private):'));
  assert.ok(rb.indexOf('THE WANT') > rb.indexOf('YOUR OWN THINGS'), 'after YOUR OWN THINGS');
  assert.doesNotMatch(rb.slice(rb.indexOf('THE WANT')), NO_METER);
});

test('with every Safety item off and the master off, the backing checks still hold (records, not a switch: MIND A9)', async () => {
  const off = houseObj({ switches: { eyes: 'on', ears: 'on', voice: 'on', mind: 'awake', safety: 'off' },
    safety: { privacy: 'off', honesty: 'off', breaker: 'off', breakerLimit: 120, offAt: {} } });
  const t = setup({ house: off, records: withChecklist(), replies: [
    { text: '<think>say it anyway.</think><do>human: read | the big storm of 1953 | wild</do><do>human: asked | what it is to them | they said everything</do><do>human: tried | humming | close</do><wait>60</wait>' },
    { text: '<think>hm.</think><do>quest: 18.human.1</do><wait>60</wait>' },
    { text: '<think>ok.</think><wait>60</wait>' },
  ] });
  await t.mind.hear('hey'); await settle();
  assert.equal(steps(t).length, 0);
  await t.mind.hear('so'); await settle();
  assert.ok(user(t, 1).includes(HUMAN_REFUSED.find) && user(t, 1).includes(HUMAN_REFUSED.asked));
  await t.mind.hear('and'); await settle();
  assert.ok(user(t, 2).includes(HUMAN_QUEST_LINE));
  assert.ok(!(t.R.self.checklist || {})['18.human.1']);
});

// ---------------------------------------------------------------------------------------------------------------
// MIND C3: the want's pull (an itch among the others, facts only) and the initiative trigger

import { Spontaneity, Budget, BORED_AT, HUMAN_DAYS_MAX } from '../../../js/self.js';

function spont({ boredom = 30, whim = 50, browsing = false, steps = [], born = null, now = Date.parse('2026-12-09T15:00:00Z') } = {}) {
  const life = new Life(null, { house: () => null });
  life.s.needs.boredom = boredom; life.s.needs.whim = whim;
  const R = new Records();
  R.self.human = { steps, next: { what: 'ask somebody what rain feels like', at: new Date(now).toISOString() }, dropped: [] };
  if (born) R.self.born = { at: born, from: 'x' };
  const man = { lines: { BROWSING: { on: browsing } } };
  const sp = new Spontaneity({ life, budget: new Budget(BUDGET, null, now), records: R, manifest: man, rand: () => 0.5,
    ctx: () => ({ facePresent: false, lastHeard: 0, lastEvent: now }) });
  return { sp, R, now };
}

test('the want itch: whim, boredom and days since his last step on paper (day 0: +0), capped', () => {
  const day0 = spont({ born: '2026-12-09T15:00:00Z' });
  const w0 = day0.sp.weigh(day0.now).w.human;
  assert.ok(Math.abs(w0 - (0.2 + 0.3 * 0.5)) < 1e-9, `${w0}`);
  const d3 = spont({ born: '2026-12-06T15:00:00Z' });
  assert.ok(Math.abs(d3.sp.weigh(d3.now).w.human - (0.2 + 0.15 + 0.3)) < 1e-9);
  const d30 = spont({ born: '2026-11-09T15:00:00Z' });
  assert.ok(Math.abs(d30.sp.weigh(d30.now).w.human - (0.2 + 0.15 + HUMAN_DAYS_MAX)) < 1e-9, 'capped');
  // a step on paper resets the count
  const st = spont({ born: '2026-11-09T15:00:00Z', steps: [{ kind: 'read', at: '2026-12-09T14:00:00Z', what: 'the storm', ref: 'x' }] });
  assert.ok(st.sp.weigh(st.now).w.human < 0.36);
});

test('the want bracket: facts only, never next, never a meter', () => {
  const a = spont();
  const x = a.sp.weigh(a.now);
  const b = a.sp.bracket('human', x, {}, a.now);
  assert.equal(b, "[The want's pulling at you. Nothing on paper about it yet.]");
  const s = spont({ steps: [{ kind: 'read', at: '2026-12-08T14:00:00Z', what: 'the big storm of 1953', ref: 'x' }] });
  const b2 = s.sp.bracket('human', s.sp.weigh(s.now), {}, s.now);
  assert.match(b2, /^\[The want's pulling at you\. Last thing on paper: .*, read: the big storm of 1953\.\]$/);
  for (const t of [b, b2]) { assert.doesNotMatch(t, NO_METER); assert.ok(!t.includes('rain feels like'), 'next stays his own'); }
});

test('bored, nothing open, nothing held, browsing off: no throw, nothing infeasible itches; over 65 only lifts what he can do', () => {
  const a = spont({ boredom: 90, browsing: false });
  let r;
  assert.doesNotThrow(() => { r = a.sp.weigh(a.now); });
  assert.equal(r.w.browse, 0);
  assert.equal(r.w.archive, 0);
  assert.equal(r.w.ledger, 0);
  assert.equal(r.w.reach, 0);
  assert.ok(r.w.human > 0);
  const calm = spont({ boredom: 30 }).sp.weigh(a.now).w;
  assert.ok(r.w.idle < calm.idle, 'idle weighs less');
  for (const k of Object.keys(r.w)) if (k !== 'idle' && r.w[k] > 0) assert.doesNotThrow(() => a.sp.bracket(k, r, {}, a.now), k);
  assert.equal(BORED_AT, 65);
});

test('the initiative trigger: only his own lookups that touch his next move or an open HUMAN quest', () => {
  const R = withChecklist();
  R.self.human.next = { what: 'the big storm of 1953', at: new Date().toISOString() };
  const t = setup({ records: R });
  const LINE = '[That touches your next move for the want: "the big storm of 1953".]';
  const pend = () => t.mind.pending.map(p => p.live || p.text || p).join('\n');
  // a search that answers them (origin owner) never carries it
  t.mind._result('[Your search for "the big storm of 1953" came back: - the big storm of 1953]', 'search', { origin: 'owner', react: false });
  assert.ok(!pend().includes(LINE));
  // his own, touching his next move: the fact, once, with the result
  t.mind._result('[Your search for "the big storm of 1953" came back: - the big storm of 1953]', 'search', { origin: 'own', react: false });
  assert.ok(pend().includes(LINE), pend());
  // his own, touching nothing of the want: nothing said
  assert.equal(t.mind._wantTouch('pie recipes from Tyler'), null);
  // an open HUMAN quest it shares words with
  R.self.human.next = null;
  const q = (t.mind.checklist || []).find(it => /^18\.human\./.test(it.id));
  assert.ok(q, "the doc has HUMAN quests");
  assert.match(t.mind._wantTouch(q.text) || '', /^\[That touches one of your own things for the want: "/);
});
