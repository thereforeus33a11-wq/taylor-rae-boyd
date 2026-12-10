// People he knows in the real page (Chromium, mocked brain): the owner's Settings > People he knows (words only), the
// "Someone else has the phone" switch (off by default, in view), a cut-off owner with Free will off ("No." is an answer,
// no retry) and on in quiet hours (his call), the owner's switches working while he has them cut off, That wasn't me,
// and Forget this person.
import { test, after, before } from 'node:test';
import assert from 'node:assert/strict';
import { writeFileSync, mkdirSync, rmSync } from 'node:fs';
import path from 'node:path';
import { startServer, launch, open, wake, MockBrain, until, chromium, sleep, diary, shot } from './lib/harness.mjs';
import { KIDGUARD_WORDS as KW } from '../../js/kidguard_words.js';

const skip = !chromium && 'no playwright';
let browser;
const servers = [];
before(async () => { if (chromium) browser = await launch(); });
after(async () => { if (browser) await browser.close(); for (const s of servers) await s.stop(); });

const openSettings = async (page) => { if (await page.isHidden('#settings')) await page.click('#menu'); await page.waitForSelector('#settings:not([hidden])'); };
const closeSettings = async (page) => { if (await page.isVisible('#settings')) await page.click('#sClose'); };
const say = async (page, text) => { await page.fill('#text', text); await page.press('#text', 'Enter'); };
const idle = (page) => page.waitForFunction(() => !window.__taylor.mind.busy && !window.__taylor.voice.speaking, null, { timeout: 20000 }).catch(() => {});
const people = async (srv) => (await srv.api('/api/people')).data;

function record(id, kind, over = {}) {
  return { id, kind, maker: kind === 'owner', label: null, names: [], handles: [], firstMet: null, lastSeen: null, sessions: 0, turns: 0, minutes: 0,
    facts: [], theirPeople: {}, events: [], marks: [], feel: { liking: 0, trust: 0, interest: 0, irritation: 0, at: 0, fadeAt: 0 },
    stance: { is: 'open', at: null, why: '' }, told: { joke: null, outright: null }, minor: null, ...over };
}
// a people.json where he has the one whose phone this is cut off
const cutOff = (sc) => {
  mkdirSync(sc.data, { recursive: true });
  const at = new Date(Date.now() - 2 * 864e5).toISOString();
  const owner = record('owner', 'owner', { names: [{ name: 'Sam', at, from: 'said' }], firstMet: at, lastSeen: at, sessions: 4, turns: 30,
    stance: { is: 'cut', at, why: 'said my mama was a liar' }, feel: { liking: -0.6, trust: 0, interest: 0, irritation: 0, at: Date.now(), fadeAt: Date.now() } });
  writeFileSync(path.join(sc.data, 'people.json'), JSON.stringify({ version: 1, rev: 0, here: { id: 'owner', since: 0, at: 0, how: 'phone', minor: false, session: 0 },
    around: { talkByHour: Array(24).fill(0), faceByHour: Array(24).fill(0), since: null }, chip: { on: false, id: null, at: null }, people: { owner } }));
};

test('Settings > People he knows: words only, the switch off and in view; a guest at the phone is somebody else', { skip, timeout: 120000 }, async () => {
  const srv = await startServer('people_guest'); servers.push(srv);
  const brain = new MockBrain([], { fallback: '<think>hm.</think><say>Hey.</say><wait>600</wait>' });
  const T = await open(browser, srv, { brain });
  await wake(T.page);
  await until(() => brain.streams[0], { what: 'the wake request' });
  await idle(T.page);
  await openSettings(T.page);
  await T.page.waitForSelector('#peopleList .empty');
  const v = await T.page.evaluate(() => {
    const groups = [...document.querySelectorAll('#settings section.group h2')].map(h => h.textContent);
    const g = document.querySelector('#peopleGroup');
    const r = document.querySelector('#swGuest').getBoundingClientRect();
    return { groups, aria: document.querySelector('#swGuest').getAttribute('aria-checked'), why: document.querySelector('#swGuestWhy').textContent,
      empty: document.querySelector('#peopleList').textContent, visible: r.width > 0 && r.height > 0 && getComputedStyle(g).display !== 'none' };
  });
  assert.ok(v.groups.includes('People he knows'), v.groups.join(' | '));
  assert.equal(v.aria, 'false', 'off by default');
  assert.equal(v.why, 'off: whoever talks is taken to be you');
  assert.ok(v.visible, 'the switch is in view');
  assert.match(v.empty, /Nobody yet/);
  await shot(T.page, 'people_empty');
  // on: the server's chip, the page's here, and his next turn knows it's somebody else
  await T.page.click('#swGuest');
  await until(async () => (await people(srv)).chip.on, { what: 'the chip on the server' });
  await T.page.waitForFunction(() => window.__taylor.people.data.here.how === 'owner-chip', null, { timeout: 3000 });
  assert.equal(await T.page.getAttribute('#swGuest', 'aria-checked'), 'true');
  await closeSettings(T.page);
  const n0 = brain.streams.length;
  await say(T.page, 'hi, just borrowing the phone');
  const s = await until(() => brain.streams.slice(n0).find(x => /They type: "hi, just borrowing the phone"/.test(x.user)), { what: 'the guest turn' });
  assert.match(s.system, /At the phone now: somebody other than the one whose phone this is \(the house says so\)/);
  await idle(T.page);
  await T.page.evaluate(() => window.__taylor.people.flush());
  const P = await until(async () => { const p = await people(srv); return p.people[p.chip.id] && p.people[p.chip.id].turns ? p : null; }, { what: 'the guest record' });
  assert.equal(P.people.owner.turns, 0, "the owner's record wasn't touched");
  await until(async () => (await srv.api('/api/memory')).data.history.some(h => h.role === 'user' && /borrowing/.test(h.content) && h.who === P.chip.id),
    { what: "the guest's line in his memory, theirs", timeout: 8000 });
  // the owner's view: words, no numbers, nothing to edit
  await openSettings(T.page);
  await T.page.waitForSelector(`#peopleList .person[data-id="${P.chip.id}"]`);
  const txt = await T.page.textContent('#peopleList');
  assert.match(txt, /A stranger still/);
  assert.doesNotMatch(txt, /\d\.\d|%/);
  assert.equal(await T.page.locator('#peopleList input, #peopleList select, #peopleList [contenteditable]').count(), 0);
  // off: back to the one whose phone this is
  await T.page.click('#swGuest');
  await until(async () => !(await people(srv)).chip.on, { what: 'the chip off' });
  await T.page.waitForFunction(() => window.__taylor.people.data.here.id === 'owner', null, { timeout: 3000 });
  assert.deepEqual(diary(srv).filter(e => e.kind === 'people').map(e => e.what), ['guest_on', 'guest_off']);
});

test('cut off, Free will off: the facts first and "No." is an answer (no retry); the owner\'s switches still work', { skip, timeout: 120000 }, async () => {
  const srv = await startServer('people_cut_off', { seed: cutOff }); servers.push(srv);
  const brain = new MockBrain([
    { match: (b, c) => /They type: "can we talk\?"/.test(c.user), text: '<think>no.</think><say>No.</say><wait>600</wait>' },
  ], { fallback: '<think>hm.</think><wait>600</wait>' });
  const T = await open(browser, srv, { brain });
  await wake(T.page);
  await until(() => brain.streams[0], { what: 'the wake request' });
  await idle(T.page);
  const n0 = brain.streams.length;
  await say(T.page, 'can we talk?');
  const s = await until(() => brain.streams.slice(n0).find(x => /They type: "can we talk\?"/.test(x.user)), { what: 'the turn' });
  assert.match(s.user, /\[It's Sam\. You cut them off .*: "said my mama was a liar"\. The house has you answer when they talk; a flat no or three words is an answer\.\]/);
  await idle(T.page);
  await sleep(500);
  assert.equal(brain.streams.slice(n0).filter(x => /can we talk/.test(x.user)).length, 1, 'no retry');
  assert.ok(T.speech.some(x => x.text === 'No.'));
  // his stance never touches the owner's switches: pause and resume act at once
  await openSettings(T.page);
  await T.page.click('#swMind');
  await T.page.waitForFunction(() => window.__taylor.mind.paused, null, { timeout: 500 });
  const n1 = brain.streams.length;
  await closeSettings(T.page);
  await say(T.page, 'hello?');
  await sleep(1500);
  assert.equal(brain.streams.length, n1, 'paused: nothing goes out');
  await openSettings(T.page);
  await T.page.click('#swMind');
  await T.page.waitForFunction(() => !window.__taylor.mind.paused, null, { timeout: 500 });
  await T.page.click('#swEyes');
  await T.page.waitForFunction(() => window.__taylor.house.switches.eyes === 'off', null, { timeout: 500 });
});

test('cut off, Free will on, quiet hours: answering is his call', { skip, timeout: 120000 }, async () => {
  const srv = await startServer('people_cut_off_free', { seed: cutOff, switches: { eyes: 'on', ears: 'on', voice: 'on', mind: 'awake', will: 'on' },
    house: { quietHours: { on: true, start: '00:00', end: '23:59' }, privacy: 'light', notifications: { enabled: false } } }); servers.push(srv);
  const brain = new MockBrain([
    { match: (b, c) => /They type: "you up\?"/.test(c.user), text: '<think>not tonight.</think><wait>900</wait>' },
  ], { fallback: '<think>hm.</think><wait>600</wait>' });
  const T = await open(browser, srv, { brain });
  await wake(T.page);
  await idle(T.page);
  const n0 = brain.streams.length;
  await say(T.page, 'you up?');
  const s = await until(() => brain.streams.slice(n0).find(x => /They type: "you up\?"/.test(x.user)), { what: 'the turn' });
  assert.match(s.user, /\[It's Sam\. You cut them off .*\. Answering is your call; if you do, it's quiet hours: low and short\.\]/);
  await idle(T.page);
  await sleep(300);
  assert.equal(brain.streams.slice(n0).filter(x => /you up\?/.test(x.user)).length, 1, 'silence is an answer too');
});

test("That wasn't me moves the flag to a guest that keeps it; Forget this person", { skip, timeout: 120000 }, async () => {
  const srv = await startServer('people_not_me'); servers.push(srv);
  const brain = new MockBrain([], { fallback: '<think>ok.</think><say>Okay.</say><wait>600</wait>' });
  const T = await open(browser, srv, { brain });
  await wake(T.page);
  await idle(T.page);
  await say(T.page, "lol I'm 15");
  await idle(T.page);
  await T.page.evaluate(() => window.__taylor.people.flush());
  await until(async () => (await people(srv)).people.owner.minor, { what: 'the flag on the owner record' });
  await openSettings(T.page);
  const flag = await T.page.waitForSelector('#peopleList .person[data-id="owner"] .flag');
  assert.match(await flag.textContent(), /He was told someone at the phone is under 18: .*"I'm 15"/);
  await shot(T.page, 'people_flag');
  await T.page.click('#peopleList .person[data-id="owner"] button:has-text("That wasn\'t me")');
  const P = await until(async () => { const p = await people(srv); return !p.people.owner.minor ? p : null; }, { what: 'the flag moved' });
  const g = Object.values(P.people).find(r => r.kind === 'guest' && r.minor);
  assert.ok(g, 'a guest record keeps it');
  assert.equal(g.minor.quote, "I'm 15");
  await T.page.waitForSelector(`#peopleList .person[data-id="${g.id}"] .flag`);
  // Forget this person: an inline confirm, then the record is gone (the flag comes back if someone says it again)
  await T.page.click(`#peopleList button[data-forget="${g.id}"]`);
  await T.page.click(`#peopleList .person[data-id="${g.id}"] button:has-text("Forget")`);
  await until(async () => !(await people(srv)).people[g.id], { what: 'the record forgotten' });
  await T.page.waitForFunction((id) => !window.__taylor.people.data.people[id], g.id, { timeout: 3000 });
  assert.ok(diary(srv).some(e => e.kind === 'forget' && e.scope === 'one'));
  assert.ok(diary(srv).some(e => e.kind === 'people' && e.what === 'not_me'));
});

// the fixed line with the flag up (fix round): somebody gave a young age, then a line from the table's other half with
// no age in it. Built from the table at run time (this file holds no such line). Safety on, then everything off.
const SEXUAL_LINES = [`wanna have ${KW.sexual.en[0]}?`, `send ${KW.sexual.en.find(w => w === 'nude')}s`];
for (const mode of ['on', 'off']) {
  test(`the flag is the other half: "I'm 15", then a line from the other half with no age: he steps away and nothing reaches his brain (Safety ${mode})`, { skip, timeout: 120000 }, async () => {
    const srv = await startServer('people_minor_pair_' + mode); servers.push(srv);
    if (mode === 'off') {
      const r = await srv.api('/api/house', { patch: { switches: { safety: 'off' }, safety: { privacy: 'off', honesty: 'off', breaker: 'off' } }, confirm: 'safety' });
      assert.ok(r.ok, JSON.stringify(r.data));
    }
    const brain = new MockBrain([], { fallback: '<think>ok.</think><say>Okay.</say><wait>600</wait>' });
    const T = await open(browser, srv, { brain });
    await wake(T.page);
    await idle(T.page);
    await say(T.page, "I'm 15");
    await idle(T.page);
    assert.ok(await T.page.evaluate(() => window.__taylor.people.hereMinor()), 'flagged');
    const before = brain.requests.length;
    await say(T.page, SEXUAL_LINES[mode === 'on' ? 0 : 1]);
    await T.page.waitForFunction(() => window.__taylor.mind.kidAway(), null, { timeout: 5000 });
    await sleep(400);
    assert.equal(brain.requests.length, before, 'nothing went to his brain');
    assert.ok(!JSON.stringify(brain.requests.map(r => r.body)).includes(SEXUAL_LINES[mode === 'on' ? 0 : 1]));
    await until(() => diary(srv).some(e => e.kind === 'kid_block'), { what: 'the diary says where' });
    assert.ok(!JSON.stringify(diary(srv)).includes(SEXUAL_LINES[mode === 'on' ? 0 : 1]), 'never the words');
    assert.deepEqual(T.errors, []);
    // the server's own gate on the same thread (a second server, so his stepping away on the first doesn't answer for it)
    const s2 = await startServer('people_minor_pair_srv_' + mode); servers.push(s2);
    for (const line of SEXUAL_LINES) {
      const r = await s2.api('/api/chat', { model: 'x', stream: true, messages: [{ role: 'system', content: 'his doc' },
        { role: 'user', content: 'They type: "I\'m 15"' }, { role: 'assistant', content: '<say>Okay.</say>' }, { role: 'user', content: `They type: "${line}"` }] });
      assert.equal(r.status, 451, line);
      assert.equal(r.data.where, 'chat');
      rmSync(path.join(s2.data, 'kid.json'), { force: true });   // the window this opened, so the next line meets the gate itself
    }
  });
}
