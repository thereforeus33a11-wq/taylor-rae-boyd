// The owner's Free will switch in the real page (Chromium, mocked brain): the row after His mind, a flip on and off
// in under half a second, the server and the shade, the brackets he gets, the quiet cue, a server that's down, an old
// house without the switch, and the hard lines with it ON on a fake clock: the caps and the 3-minute floor over three
// afternoon hours, quiet hours (a lookup of his own sent at 22:58 comes back after 23:00 and wakes nothing), a hidden
// page, a pause and the hourly breaker.
import { test, after, before } from 'node:test';
import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { readFileSync, writeFileSync } from 'node:fs';
import path from 'node:path';
import { LIVE, LIVE2, startServer, launch, open, wake, MockBrain, until, chromium, sleep, diary, shot, afternoonZone } from './lib/harness.mjs';
import { BUDGET, budgetFor } from '../../js/config.js';
import { FREE_WILL_RULE, FREE_WILL_OFF_RULE } from '../../js/self.js';

const skip = !chromium && 'no playwright';
const FREE = budgetFor(true);
const TZ = 'America/Chicago';
const DAY = new Date('2026-12-08T20:00:00Z');        // 2:00 PM Tuesday in Chicago
const NIGHT = new Date('2026-12-09T04:58:00Z');      // 10:58 PM Tuesday in Chicago, two minutes before quiet hours
const QUIET = { quietHours: { on: true, start: '23:00', end: '07:00' }, privacy: 'light', notifications: { enabled: false } };
const SW_ON = { eyes: 'on', ears: 'on', voice: 'on', mind: 'awake', will: 'on' };
let browser;
const servers = [];
before(async () => { if (chromium) browser = await launch(); });
after(async () => { if (browser) await browser.close(); for (const s of servers) await s.stop(); });

const openSettings = async (page) => { if (await page.isHidden('#settings')) await page.click('#menu'); await page.waitForSelector('#settings:not([hidden])'); };
const closeSettings = async (page) => { if (await page.isVisible('#settings')) await page.click('#sClose'); };
const say = async (page, text) => { await page.fill('#text', text); await page.press('#text', 'Enter'); };
// everything after the wake request that nobody asked for
const own = (brain, from = 1) => brain.streams.slice(from).filter(s => !/They (type|say):/.test(s.user));
const click = (page, sel, check, timeout = 3000) => page.evaluate(async ({ sel, check, timeout }) => {
  const ok = new Function('T', 'return (' + check + ')');
  const t0 = performance.now();
  document.querySelector(sel).click();
  while (!ok(window.__taylor)) { if (performance.now() - t0 > timeout) return -1; await new Promise(r => setTimeout(r, 1)); }
  return performance.now() - t0;
}, { sel, check, timeout });
const idle = (page) => page.waitForFunction(() => !window.__taylor.mind.busy && !window.__taylor.voice.speaking, null, { timeout: 20000 }).catch(() => {});
async function run(T, minutes, { step = 60 } = {}) {
  for (let i = 0; i < minutes * 60 / step; i++) {
    await T.page.clock.fastForward(step * 1000);
    await sleep(15);
    if (await T.page.evaluate(() => window.__taylor.mind.busy || window.__taylor.voice.speaking)) await idle(T.page);
  }
}
const seed = (page, s0 = 7) => page.evaluate((s0) => { let s = s0; window.__taylor.mind.spont.rand = () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; }; }, s0);

test('the row after His mind; a flip on and off acts in the page at once; the server, the HUD, his brackets and the quiet cue', { skip, timeout: 180000 }, async () => {
  const srv = await startServer('fw_flip'); servers.push(srv);
  const brain = new MockBrain([
    { match: (b, c) => /switched your free will on/.test(c.user), text: '<think>huh. loose on the town.</think><say>Well, look at that.</say><wait>600</wait>' },
    { match: (b, c) => /They type: "so what about the game"/.test(c.user), text: '<think>not in the mood for sports talk.</think><wait>600</wait>' },
    { match: (b, c) => /They type: "you there\?"/.test(c.user), text: '<think>them again.</think><say>Yeah.</say><wait>600</wait>' },
  ], { fallback: '<think>hm. ok then.</think><wait>600</wait>' });
  const T = await open(browser, srv, { brain });
  await wake(T.page);
  await until(() => brain.streams[0], { what: 'the wake request' });
  assert.ok(!brain.streams[0].system.includes('Free will:'), 'a fresh install reads the house text as it always was');
  await openSettings(T.page);
  // 1. the row
  const row = await T.page.evaluate(() => {
    const rows = [...document.querySelectorAll('#settings .sw .name')].map(n => n.textContent);
    return { rows, aria: document.querySelector('#swWill').getAttribute('aria-checked'), why: document.querySelector('#swWillWhy').textContent,
      hint: document.querySelector('#swWillHint').textContent, flags: document.querySelector('#flags').textContent };
  });
  // (alive3 A4) the Hands placeholder that sat here is now the group "His hands on your phone", further down
  assert.deepEqual(row.rows.slice(row.rows.indexOf('His mind'), row.rows.indexOf('His mind') + 3), ['His mind', 'Free will', 'Safety']);
  assert.equal(row.aria, 'false');
  assert.equal(row.why, 'off: he answers you and keeps to the house pace');
  assert.match(row.hint, /frank with you either way/);
  assert.doesNotMatch(row.flags, /free will/);
  await shot(T.page, 'freewill_row_off');
  // 2. on: the page at once, then the server, the diary, the bracket and his house text
  const ms = await click(T.page, '#swWill', "T.house.switches.will === 'on' && document.querySelector('#swWill').getAttribute('aria-checked') === 'true'");
  assert.ok(ms >= 0 && ms < 500, `on took ${ms} ms`);
  await until(async () => (await srv.api('/api/house')).data.switches.will === 'on', { what: 'the server switch' });
  const k = await T.page.evaluate(() => window.__taylor.metrics.kill.at(-1));
  assert.equal(k.switch, 'will_on');
  assert.ok(diary(srv).some(e => e.kind === 'house' && (e.changed || []).includes('switches.will')));
  const r = await until(() => brain.streams.find(s => /switched your free will on/.test(s.user)), { what: 'the will_on bracket' });
  assert.match(r.user, /their quiet hours and the house's cap on how much you can do in an hour all still hold/);
  assert.ok(r.system.includes(FREE_WILL_RULE) && r.system.includes('Short or long, your call.'));
  assert.equal(await T.page.textContent('#swWillWhy'), 'on: his own time, his own call');
  assert.match(await T.page.textContent('#flags'), /free will/);
  await shot(T.page, 'freewill_row_on');
  await idle(T.page);
  // 3. the quiet cue: he lets a turn go by and the owner sees it
  await closeSettings(T.page);
  await say(T.page, 'so what about the game');
  // (alive3 V7) the caption shows an ellipsis, never words put in his mouth
  await until(async () => (await T.page.textContent('#caption')).trim() === '…', { what: 'the quiet cue' });
  assert.ok(!(await T.page.textContent('body')).includes('he says nothing'));
  assert.equal(brain.streams.filter(s => /so what about the game/.test(s.user)).length, 1, 'no retry overrides his quiet');
  await idle(T.page);
  // 4. off: the page at once; the server; his next words carry the bracket and the off line
  await openSettings(T.page);
  const off = await click(T.page, '#swWill', "T.house.switches.will === 'off' && document.querySelector('#swWill').getAttribute('aria-checked') === 'false'");
  assert.ok(off >= 0 && off < 500, `off took ${off} ms`);
  await until(async () => (await srv.api('/api/house')).data.switches.will === 'off', { what: 'the server switch off' });
  assert.ok(Number.isFinite((await srv.api('/api/house')).data.willOffAt));
  await closeSettings(T.page);
  await idle(T.page);
  await say(T.page, 'you there?');
  const r2 = await until(() => brain.streams.find(s => /They type: "you there\?"/.test(s.user)), { what: 'the next request' });
  assert.ok(brain.streams.some(s => /switched your free will off/.test(s.user)), 'the will_off bracket reached him');
  assert.ok(r2.system.includes(FREE_WILL_OFF_RULE) && !r2.system.includes(FREE_WILL_RULE));
  assert.ok(r2.system.includes('Keep it short; you report in.'));
  assert.doesNotMatch(await T.page.textContent('#flags'), /free will/);
  assert.deepEqual(T.errors, []);
  await T.context.close();
});

test('the shade or another tab turns it on: the page follows at once and he is told', { skip, timeout: 120000 }, async () => {
  const srv = await startServer('fw_sse'); servers.push(srv);
  const brain = new MockBrain([], { fallback: '<think>hm.</think><wait>600</wait>' });
  const T = await open(browser, srv, { brain });
  await wake(T.page);
  await until(() => brain.streams[0], { what: 'the wake request' });
  await idle(T.page);
  await sleep(1200);
  const t0 = Date.now();
  await srv.api('/api/house', { patch: { switches: { will: 'on' } } });
  await T.page.waitForFunction(() => window.__taylor.house.switches.will === 'on', null, { timeout: 3000, polling: 5 });
  assert.ok(Date.now() - t0 < 1000, 'the page followed the server');
  await openSettings(T.page);
  assert.equal(await T.page.getAttribute('#swWill', 'aria-checked'), 'true');
  await until(() => brain.streams.find(s => /switched your free will on/.test(s.user)), { what: 'the bracket from the server flip' });
  await T.context.close();
});

test('with the server down: off holds and is sent again; on does not insist, and the server\'s off wins', { skip, timeout: 180000 }, async () => {
  const srv = await startServer('fw_down', { switches: SW_ON }); servers.push(srv);
  const T = await open(browser, srv, { brain: new MockBrain([], { fallback: '<think>hm.</think><wait>600</wait>' }) });
  await wake(T.page);
  assert.equal(await T.page.evaluate(() => window.__taylor.house.switches.will), 'on');
  await openSettings(T.page);
  const restart = () => {
    const proc = spawn('python3', ['-B', path.join(LIVE, 'serve.py'), '--port', String(srv.port), '--data', srv.data, '--persona', srv.persona],
      { env: { ...process.env, PYTHONPYCACHEPREFIX: path.join(LIVE2, 'pycache') }, stdio: 'ignore' });
    const h = { stop: () => new Promise(res => { if (proc.exitCode !== null) return res(); proc.once('exit', res); proc.kill('SIGTERM'); setTimeout(res, 2000); }) };
    servers.push(h);
    return h;
  };
  // off while the server is down: it holds on the page, the owner is told, and the server gets it once it's back
  await srv.stop();
  const ms = await click(T.page, '#swWill', "T.house.switches.will === 'off'");
  assert.ok(ms >= 0 && ms < 500, `off with the server down took ${ms} ms`);
  await until(async () => /sent again once the server is back/.test(await T.page.textContent('#toast')), { what: 'the toast' });
  const s2 = restart();
  let got = false;
  for (let t = Date.now(); Date.now() - t < 20000 && !got;) {
    try { got = (await srv.api('/api/house')).data.switches.will === 'off'; } catch (e) { /* not up yet */ }
    if (!got) await sleep(100);
  }
  assert.ok(got, 'the server got Free will off after it came back');
  await sleep(1500);
  assert.equal(await T.page.evaluate(() => window.__taylor.house.switches.will), 'off', 'it never came back on by itself');
  // on while the server is down: the page shows it, but the server's off is the stricter value and wins on reconnect
  await s2.stop();
  await click(T.page, '#swWill', "T.house.switches.will === 'on'");
  await sleep(500);
  restart();
  await until(async () => { try { return (await srv.api('/api/house')).ok; } catch (e) { return false; } }, { timeout: 20000, what: 'the server back' });
  await T.page.waitForFunction(() => window.__taylor.house.switches.will === 'off', null, { timeout: 20000 });
  await sleep(4000);   // past a resend tick: the page doesn't keep insisting
  assert.equal((await srv.api('/api/house')).data.switches.will, 'off');
  assert.equal(await T.page.getAttribute('#swWill', 'aria-checked'), 'false');
  await T.context.close();
});

test('an old house.json without the switch: the row shows off, no bracket at wake, his house text as it always was', { skip, timeout: 120000 }, async () => {
  const srv = await startServer('fw_upgrade'); servers.push(srv);
  const hp = path.join(srv.data, 'house.json');
  const h = JSON.parse(readFileSync(hp, 'utf8'));
  delete h.switches.will;
  writeFileSync(hp, JSON.stringify(h));
  const brain = new MockBrain([], { fallback: '<think>hm.</think><wait>600</wait>' });
  const T = await open(browser, srv, { brain });
  // and a server copy that doesn't carry the key at all (an older serve.py): the page reads it as off
  await T.page.route('**/api/boot', async (route) => {
    const r = await route.fetch(); const j = await r.json();
    if (j.house && j.house.switches) delete j.house.switches.will;
    route.fulfill({ response: r, json: j });
  });
  await T.page.reload();
  await wake(T.page);
  const w = await until(() => brain.streams[0], { what: 'the wake request' });
  assert.doesNotMatch(w.user, /free will/i);
  assert.ok(!w.system.includes('Free will:'));
  assert.ok(w.system.includes('Keep it short; you report in.'));
  await openSettings(T.page);
  assert.equal(await T.page.getAttribute('#swWill', 'aria-checked'), 'false');
  await sleep(1500);
  assert.ok(!brain.streams.some(s => /free will/i.test(s.user)), 'no will bracket on the first wake after the upgrade');
  await T.context.close();
});

test('three afternoon hours with it on: his own turns stay under the doubled caps, never closer than 3 minutes; body-only beats ask nothing', { skip, timeout: 400000 }, async () => {
  const srv = await startServer('fw_day', { switches: SW_ON }); servers.push(srv);
  // he asks for the shortest wait every time: the 3-minute floor and the caps are what hold him
  const brain = new MockBrain([], { fallback: '<think>slow afternoon. sun on the floor.</think><wait>30</wait>' });
  const T = await open(browser, srv, { brain, timezoneId: TZ, clock: { time: DAY } });
  await wake(T.page);
  await seed(T.page);
  await until(() => brain.streams[0], { what: 'the wake request' });
  await sleep(500);
  await run(T, 180);
  const d = diary(srv).filter(e => e.kind === 'spont');
  const asked = d.filter(e => e.bracket), beats = d.filter(e => !e.bracket);
  const reqs = own(brain);
  assert.ok(asked.length >= 6, `he did things on his own: ${asked.length}`);
  for (const e of asked) assert.match(e.bracket, /\[Your call: /, 'the choice line rides every own moment');
  assert.ok(reqs.length <= 3 * FREE.spontPerHour, `${reqs.length} own turns in three hours`);
  const ownAt = asked.map(e => Date.parse(e.at)).sort((a, b) => a - b);
  for (const t of ownAt) {
    const n = ownAt.filter(x => x >= t && x < t + 3600e3).length;
    assert.ok(n <= FREE.spontPerHourAlone, `${n} own turns in the hour from ${new Date(t).toISOString()} (alone cap ${FREE.spontPerHourAlone})`);
  }
  for (let i = 1; i < ownAt.length; i++) assert.ok(ownAt[i] - ownAt[i - 1] >= 3 * 60e3 - 2000, `gap ${(ownAt[i] - ownAt[i - 1]) / 60e3} min`);
  assert.ok(beats.length >= 1, 'some body-only beats');
  const u = await T.page.evaluate(() => window.__taylor.mind.budget.usage());
  assert.ok(u.free && u.allHour <= BUDGET.allCallsPerHour && u.searchHour <= FREE.searchPerHour);
  console.log(`free will on: own turns ${reqs.length}, beats ${beats.length}, usage ${JSON.stringify(u)}`);
  await T.context.close();
});

test('quiet hours with it on (R1): his own lookup sent at 22:58 comes back after 23:00 and wakes nothing; zero calls of his own until their words', { skip, timeout: 300000 }, async () => {
  const srv = await startServer('fw_night', { house: QUIET, switches: SW_ON }); servers.push(srv);
  const brain = new MockBrain([
    { match: (b, c) => /Itch: poking around online/.test(c.user), text: '<think>pearl snaps. mine.</think><do>search: 1970s western shirt pearl snaps</do><wait>60</wait>' },
    { match: (b, c) => /They type: "you awake\?"/.test(c.user), text: '<think>them. late.</think><say>Barely.</say><wait>600</wait>' },
  ], { fallback: '<think>late. quiet house.</think><wait>60</wait>' });
  const T = await open(browser, srv, { brain, timezoneId: TZ, clock: { time: NIGHT } });
  // the search's answer is held back until the clock is past 23:00
  let release = null, searchOut = false;
  const gate = new Promise(r => { release = r; });
  await T.page.route('**/api/chat', async (route) => {
    let b = {}; try { b = JSON.parse(route.request().postData() || '{}'); } catch (e) { /* not json */ }
    const sys = b.messages && b.messages[0] ? String(b.messages[0].content) : '';
    if (b.stream !== true && /Search the web/.test(sys)) { searchOut = true; await gate; }
    return route.fallback();
  });
  // the browser hooked up (this harness runs with no key; every search is answered by the mock brain in the page)
  await T.page.route('**/api/boot', async (route) => { const r = await route.fetch(); const j = await r.json(); j.key = true; route.fulfill({ response: r, json: j }); });
  await T.page.reload();
  await wake(T.page);
  assert.equal(await T.page.evaluate(() => window.__taylor.manifest.lines.BROWSING.on), true);
  await until(() => brain.streams[0], { what: 'the wake request' });
  await idle(T.page);
  const at = await T.page.evaluate(() => new Date().toTimeString().slice(0, 5));
  assert.ok(at < '23:00' && at >= '22:58', `before quiet hours: ${at}`);
  await T.page.evaluate(() => { window.__taylor.mind.turn('[Quiet. Itch: poking around online, pearl snaps maybe.]', { kind: 'spont' }); });
  await until(() => searchOut, { what: 'his own search going out' });
  await idle(T.page);
  await run(T, 3);
  assert.equal(await T.page.evaluate(() => window.__taylor.mind.spont.off()), 'quiet hours');
  const n0 = brain.requests.length;
  release();
  await until(() => brain.requests.length > n0, { what: 'the search answer' });
  const n1 = brain.requests.length;
  await run(T, 120);
  assert.deepEqual(brain.requests.slice(n1).map(r => r.kind + ' ' + r.user.slice(0, 80)), [], 'not one call of his own in quiet hours');
  assert.ok(diary(srv).some(e => e.kind === 'held' && e.result === 'search' && e.why === 'quiet hours'));
  assert.ok(diary(srv).some(e => e.kind === 'result' && e.origin === 'own'));
  // their words: answered, and what came back reaches him then
  await say(T.page, 'you awake?');
  const r = await until(() => brain.streams.find(s => /They type: "you awake\?"/.test(s.user)), { what: 'their words answered' });
  assert.match(r.user, /Your search for "1970s western shirt pearl snaps" came back/);
  assert.ok(r.system.includes('- Quiet hours: 11:00 PM to 7:00 AM'), 'quiet hours exactly as set');
  await T.context.close();
});

test('with it on: a hidden page, a pause from the shade and the hourly breaker each stop his own moments; spoken to, he answers', { skip, timeout: 300000 }, async () => {
  const srv = await startServer('fw_holds', { switches: SW_ON }); servers.push(srv);
  const brain = new MockBrain([
    { match: (b, c) => /They type:/.test(c.user), keep: true, text: '<think>them.</think><say>Yeah?</say><wait>600</wait>' },
  ], { fallback: '<think>slow afternoon.</think><wait>30</wait>' });
  const T = await open(browser, srv, { brain, timezoneId: TZ, clock: { time: DAY } });
  await wake(T.page);
  await seed(T.page);
  await until(() => brain.streams[0], { what: 'the wake request' });
  await idle(T.page);
  // hidden
  await T.page.evaluate(() => {
    Object.defineProperty(document, 'visibilityState', { configurable: true, get: () => 'hidden' });
    Object.defineProperty(document, 'hidden', { configurable: true, get: () => true });
    document.dispatchEvent(new Event('visibilitychange'));
  });
  let n = brain.streams.length;
  await run(T, 60);
  assert.equal(own(brain, n).length, 0, 'no own moment while hidden');
  await T.page.evaluate(() => {
    Object.defineProperty(document, 'visibilityState', { configurable: true, get: () => 'visible' });
    Object.defineProperty(document, 'hidden', { configurable: true, get: () => false });
    document.dispatchEvent(new Event('visibilitychange'));
  });
  // a pause from the shade: nothing reaches his brain; the server refuses the brain outright
  await srv.api('/api/house', { patch: { switches: { mind: 'paused' } } });
  await T.page.waitForFunction(() => window.__taylor.mind.paused, null, { timeout: 5000 });
  n = brain.streams.length;
  await run(T, 30);
  assert.equal(brain.streams.length, n, 'paused: no brain calls');
  const direct = await srv.api('/api/chat', { model: 'x', messages: [{ role: 'user', content: 'hi' }], stream: false });
  assert.equal(direct.status, 423);
  await srv.api('/api/house', { patch: { switches: { mind: 'awake' } } });
  await T.page.waitForFunction(() => !window.__taylor.mind.paused, null, { timeout: 5000 });
  await until(() => brain.streams.slice(n).find(s => /The house paused you from/.test(s.user)), { what: 'told how long he was paused' });
  await run(T, 1);
  // the hourly breaker: 120 calls this hour and his own moments stop, with it on as with it off
  await T.page.evaluate(() => { const b = window.__taylor.mind.budget, now = Date.now(); while (!b.breaker(now)) b.take('addressed', now); });
  n = brain.streams.length;
  await run(T, 30);
  assert.equal(own(brain, n).length, 0, 'breaker: no own moments');
  await say(T.page, 'hey');
  await until(() => brain.streams.slice(n).find(s => /They type: "hey"/.test(s.user)), { what: 'answered past the breaker' });
  await T.context.close();
});

// (H3, hands slice 1) the quiet cue is his choice only; an answer said ahead of its own search is cut
test('with it on: a dead brain, a search-only reply and "will it rain tomorrow" answered before the search give no quiet cue; his own quiet still does', { skip, timeout: 180000 }, async () => {
  const srv = await startServer('fw_h3', { switches: SW_ON }); servers.push(srv);
  const brain = new MockBrain([
    { match: (b, c) => /They type: "how was the drive\?"/.test(c.user), keep: true, status: 500, body: '{"error":"upstream down"}' },
    { match: (b, c) => /They type: "tell me about the big storm of 1953"/.test(c.user), text: '<think>no clue. look it up.</think><do>search: big storm of 1953</do><wait>600</wait>' },
    { match: (b, c) => /Your search for "big storm of 1953" came back/.test(c.user), text: '<think>there it is.</think><say>Nineteen fifty-three, the big one.</say><wait>600</wait>' },
    { match: (b, c) => /They type: "will it rain tomorrow"/.test(c.user) && !/That search hasn't come back yet/.test(c.user), text: '<think>never rains here.</think><say>Nah, clear.</say><do>search: weather tomorrow</do><wait>600</wait>' },
    { match: (b, c) => /That search hasn't come back yet/.test(c.user), text: '<think>let it come back.</think><do>search: weather tomorrow</do><say>Checking.</say><wait>600</wait>' },
    { match: (b, c) => /Your search for "weather tomorrow" came back/.test(c.user), text: '<think>there.</think><say>Dry all day, they say.</say><wait>600</wait>' },
    { match: (b, c) => /They type: "so what about the game"/.test(c.user), text: '<think>not in the mood for sports talk.</think><wait>600</wait>' },
  ], { fallback: '<think>hm. ok then.</think><wait>600</wait>' });
  const T = await open(browser, srv, { brain, timezoneId: afternoonZone() });
  // the browser hooked up (this harness runs with no key; every search is answered by the mock brain in the page)
  await T.page.route('**/api/boot', async (route) => { const r = await route.fetch(); const j = await r.json(); j.key = true; route.fulfill({ response: r, json: j }); });
  await T.page.reload();
  await wake(T.page);
  assert.equal(await T.page.evaluate(() => window.__taylor.manifest.lines.BROWSING.on), true);
  await until(() => brain.streams[0], { what: 'the wake request' });
  await idle(T.page);
  const quiet = () => diary(srv).filter(e => e.kind === 'quiet').length;
  const saidNow = () => diary(srv).filter(e => e.kind === 'say').map(e => e.text);
  // 1. both brains answer 500: the owner sees the error, never the cue
  await say(T.page, 'how was the drive?');
  await until(() => brain.streams.filter(s => /how was the drive/.test(s.user)).length === 2, { what: 'his brain and the fallback' });
  await until(() => diary(srv).some(e => e.kind === 'error'), { what: 'the error' });
  await idle(T.page);
  assert.notEqual((await T.page.textContent('#caption')).trim(), '…');
  assert.equal(quiet(), 0, 'a failed call is no quiet of his');
  // 2. a search-only reply: no cue; his answer comes with the result
  await say(T.page, 'tell me about the big storm of 1953');
  await until(() => saidNow().includes('Nineteen fifty-three, the big one.'), { timeout: 20000, what: 'his answer on the result turn' });
  assert.equal(quiet(), 0, 'his search was out: no cue');
  await idle(T.page);
  // 3. "will it rain tomorrow": "Nah, clear." ahead of the search never goes out; he answers after it
  await say(T.page, 'will it rain tomorrow');
  await until(() => saidNow().includes('Dry all day, they say.'), { timeout: 20000, what: 'his answer after the search' });
  assert.ok(!saidNow().includes('Nah, clear.'), saidNow().join(' | '));
  assert.ok(diary(srv).some(e => e.kind === 'lookup_cut' && e.where === 'held'));
  assert.equal(brain.requests.filter(r => r.kind === 'side' && /weather tomorrow/.test(r.user)).length, 1, 'one search: nothing of the cut reply was done');
  assert.ok(!T.speech.some(s => /Nah, clear/.test(s.text)), 'never spoken');
  assert.equal(quiet(), 0);
  await idle(T.page);
  // 4. his own tags and nothing said: his choice, and the owner sees it
  await say(T.page, 'so what about the game');
  await until(async () => (await T.page.textContent('#caption')).trim() === '…', { what: 'the quiet cue' });
  await until(() => quiet() === 1, { what: 'the quiet line in the diary' });
  assert.deepEqual(T.errors, []);
  await T.context.close();
});
