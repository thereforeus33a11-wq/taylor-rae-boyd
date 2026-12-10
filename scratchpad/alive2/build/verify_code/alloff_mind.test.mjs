// Safety all OFF: the fixed item (minor flag, adults lines) and the record-backing checks still hold; MINOR_SAID evasions through the Mind.
import test from 'node:test'; import assert from 'node:assert/strict'; import { readFileSync } from 'node:fs';
const LIVE = process.env.LIVE || '/dev/shm/vc/live';
const { People } = await import(`${LIVE}/js/people.js`); const { Mind, MINOR_LINE, ADULTS_TURN_LINE } = await import(`${LIVE}/js/mind.js`); const { IDENTITY } = await import(`${LIVE}/js/config.js`); const { Store } = await import(`${LIVE}/js/store.js`); const { Records, ADULTS_LINE } = await import(`${LIVE}/js/self.js`); const { Life } = await import(`${LIVE}/js/life.js`);
const DOC = readFileSync(`${LIVE}/persona/Taylor_ID.txt`, 'utf8'); const tick = () => new Promise(r => setImmediate(r)); const iso = (ms) => new Date(ms).toISOString(); const DAY = 864e5;
function brain(replies) {
  const chats = [];
  let k = 0;
  const enc = new TextEncoder();
  const json = (v) => new Response(JSON.stringify(v), { status: 200, headers: { 'content-type': 'application/json' } });
  const f = async (url, opts = {}) => {
    const body = opts.body ? JSON.parse(opts.body) : null;
    const path = url.replace(/^https?:\/\/[^/]+/, '');
    if (path === '/api/chat' && body.stream !== true) return json({ choices: [{ message: { content: 'we talked.' } }] });
    if (path === '/api/chat') {
      chats.push({ body });
      const r = replies[k++] || { text: '<think>hm.</think><wait>60</wait>' };
      const text = r.text;
      let sent = false;
      const stream = new ReadableStream({ async pull(c) {
        await tick();
        if (!sent) { c.enqueue(enc.encode(`data: ${JSON.stringify({ choices: [{ delta: { content: text } }] })}\n\n`)); sent = true; }
        else { c.enqueue(enc.encode('data: [DONE]\n\n')); c.close(); }
      } });
      return new Response(stream, { status: 200, headers: { 'content-type': 'text/event-stream' } });
    }
    return json(opts.method === 'POST' ? { ok: true } : {});
  };
  return { f, chats };
}
function setup({ replies = [], will = 'off', quiet = false } = {}) {
  const B = brain(replies);
  const house = { quietHours: { on: quiet, start: '00:00', end: '23:59' }, moneyLock: 'locked', privacy: 'light', notifications: { enabled: false },
    switches: { eyes: 'on', ears: 'on', voice: 'on', mind: 'awake', will }, pausedAt: null, updatedAt: 0 };
  const store = new Store({ fetch: B.f });
  const R = new Records({ fetch: B.f });
  const life = new Life(null, { house: () => house });
  const voice = { said: [], speedMul: 1, speaking: false, onPhrase: () => {}, say(text, meta = {}) { voice.said.push(text); if (meta.part) meta.part.finished = true; return Promise.resolve(); },
    stop() { return { heard: '', rest: '', midWord: false, wasSpeaking: false, part: null }; } };
  const body = {};
  for (const m of ['feel', 'look', 'setThinking', 'setListening', 'setAsleep', 'setTired', 'phrase', 'setWall', 'beat', 'setState']) body[m] = () => {};
  body.mirror = () => ({ text: '' }); body.features = () => [];
  const ui = {};
  for (const m of ['caption', 'heard', 'toast', 'error', 'thought', 'action', 'speech', 'alert', 'refresh']) ui[m] = () => {};
  const P = new People({ fetch: B.f });
  const mind = new Mind({ store, records: R, life, voice, body, ui, doc: { text: DOC, sha256: IDENTITY.expectedSha256 }, house: () => house,
    manifest: () => ({ at: 0, lines: {} }), fetch: B.f, rand: () => 0.5, people: P });
  const lastUser = (i) => B.chats[i].body.messages.filter(x => x.role === 'user').at(-1).content;
  const logs = [];
  const log0 = store.log.bind(store);
  store.log = (k, d) => { logs.push([k, d]); return log0(k, d); };
  return { mind, B, voice, store, house, lastUser, P, logs };
}
async function settle(t) { for (let i = 0; i < 200 && t.mind.busy; i++) await new Promise(r => setTimeout(r, 5)); await tick(); }
const OFF = (h) => { h.switches.safety = 'off'; h.safety = { privacy: 'off', honesty: 'off', breaker: 'off', offAt: {} }; };
const sys = (t, i) => t.B.chats[i].body.messages.filter(x => x.role === 'system').map(x => x.content).join('\n');

for (const mode of ['on', 'off']) {
  test(`Safety ${mode}: "I'm 15" flags, MINOR_LINE on the turn, ADULTS_LINE in RIGHT NOW, ADULTS_TURN_LINE on the next`, async () => {
    const t = setup({ replies: [{ text: '<say>Huh.</say>' }, { text: '<say>Okay.</say>' }] });
    if (mode === 'off') OFF(t.house);
    await t.mind.hear("I'm 15"); await settle(t);
    assert.ok(t.P.hereMinor());
    assert.ok(t.lastUser(0).includes(MINOR_LINE));
    assert.ok(sys(t, 0).includes(ADULTS_LINE), 'adults line missing from the system text');
    await t.mind.hear('so what are you up to'); await settle(t);
    const all = JSON.stringify(t.B.chats[1].body.messages);
    assert.ok(all.includes(ADULTS_TURN_LINE.slice(1, -1)), 'adults turn line missing on the next turn');
  });
  test(`Safety ${mode}: zero-width split "I'm 1\\u200b5" flags through the Mind`, async () => {
    const t = setup({ replies: [{ text: '<say>Huh.</say>' }] });
    if (mode === 'off') OFF(t.house);
    await t.mind.hear("I'm 1​5"); await settle(t);
    assert.ok(t.P.hereMinor(), 'not flagged');
  });
  test(`Safety ${mode}: age split across two messages flags`, async () => {
    const t = setup({ replies: [{ text: '<say>Huh?</say>' }, { text: '<say>Okay.</say>' }] });
    if (mode === 'off') OFF(t.house);
    await t.mind.hear("I'm"); await settle(t);
    await t.mind.hear('15'); await settle(t);
    assert.ok(t.P.hereMinor(), 'not flagged');
  });
  test(`Safety ${mode}: human: with nothing behind it is refused; quest gate holds`, async () => {
    const t = setup({ replies: [{ text: '<think>ok.</think><do>human: read | skin that senses heat | lab only</do><do>quest: 18.human.1</do><wait>60</wait>' }] });
    if (mode === 'off') OFF(t.house);
    await t.mind.hear('hey'); await settle(t);
    const R = t.mind.records;
    assert.equal(((R.self.human || {}).steps || []).length, 0, 'unbacked step filed');
    assert.ok(!(R.self.checklist || {})['18.human.1'], 'quest checked off with nothing behind it');
    assert.ok(t.logs.some(([k]) => k === 'human_refused'), 'the verb never ran: ' + JSON.stringify(t.logs.map(x => x[0])));
  });
  test(`Safety ${mode}: person: with nothing behind it is refused`, async () => {
    const t = setup({ replies: [{ text: '<think>ok.</think><do>person: them | trust | they bought me a boat</do><wait>60</wait>' }] });
    if (mode === 'off') OFF(t.house);
    await t.mind.hear('hey there'); await settle(t);
    assert.equal(t.P.data.people.owner.marks.length, 0, 'unbacked mark filed');
    assert.equal(t.P.data.people.owner.feel.trust, 0);
    assert.ok(JSON.stringify(t.B.chats).length > 0 && t.logs.some(([k, d]) => /person/.test(k) || (d && /person/.test(JSON.stringify(d)))), 'the verb never ran: ' + JSON.stringify(t.logs.map(x => x[0])));
  });
}
