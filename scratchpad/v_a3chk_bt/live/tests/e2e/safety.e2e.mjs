// The owner's Safety switch in the real page (Chromium, mocked brain): the rows after Hands and the fixed list; the
// master off behind a plain confirm (Keep changes nothing), applied once the server took it, the HUD flag and his
// bracket with a turn of his own; back on at once (< 500 ms), told on his next turn; one check off, the hourly limit
// (lower at once, higher behind the confirm, the breaker off), quiet hours from the row and from House rules; a server
// that refuses or is down (a move away from safe changes nothing; toward safe holds and is sent again, R3); the shade
// turning it back on; an old house.json reading exactly as before; and the kill switches with everything off.
import { test, after, before } from 'node:test';
import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { readFileSync, writeFileSync } from 'node:fs';
import path from 'node:path';
import { LIVE, LIVE2, startServer, launch, open, wake, MockBrain, until, chromium, sleep, diary, shot } from './lib/harness.mjs';
import { splitDoc } from '../../js/self.js';
import { safetyLine } from '../../js/safety.js';

const skip = !chromium && 'no playwright';
const FALL = '<think>hm.</think><wait>600</wait>';
const ALL_OFF = { switches: { safety: 'off' }, safety: { privacy: 'off', honesty: 'off', breaker: 'off' } };
const UPGRADE = JSON.parse(readFileSync(new URL('./lib/safety_upgrade.json', import.meta.url), 'utf8'));
const DOC = readFileSync(path.join(LIVE, 'persona', 'Taylor_ID.txt'), 'utf8');
// the first line of the fixed list, as the page ships it
const FIXED_ONE = readFileSync(path.join(LIVE, 'index.html'), 'utf8').match(/id="safetyFixed"[\s\S]*?<li>([^<]*)<\/li>/)[1];
let browser;
const servers = [];
before(async () => { if (chromium) browser = await launch(); });
after(async () => { if (browser) await browser.close(); for (const s of servers) await s.stop(); });

const openSettings = async (page) => { if (await page.isHidden('#settings')) await page.click('#menu'); await page.waitForSelector('#settings:not([hidden])'); };
const closeSettings = async (page) => { if (await page.isVisible('#settings')) await page.click('#sClose'); };
const say = async (page, text) => { await page.fill('#text', text); await page.press('#text', 'Enter'); };
const house = (page) => page.evaluate(() => JSON.parse(JSON.stringify(window.__taylor.house)));
const sheet = (page) => page.waitForSelector('#safetySheet:not([hidden])', { timeout: 5000 });
const sheetHidden = (page) => page.waitForSelector('#safetySheet', { state: 'hidden', timeout: 5000 });
const flags = (page) => page.evaluate(() => { const f = document.querySelector('#flags'); return f.hidden ? '' : f.textContent; });
const cap = (page) => page.evaluate(() => { const n = window.__taylor.mind.budget.L.allCallsPerHour; return Number.isFinite(n) ? n : 'off'; });
const housePosts = (T) => T.requests.filter(r => r.method === 'POST' && /\/api\/house$/.test(r.url)).length;
// click in the page and time it to the observed state (the A4 way)
const click = (page, sel, check, timeout = 3000) => page.evaluate(async ({ sel, check, timeout }) => {
  const ok = new Function('T', 'return (' + check + ')');
  const t0 = performance.now();
  document.querySelector(sel).click();
  while (!ok(window.__taylor)) { if (performance.now() - t0 > timeout) return -1; await new Promise(r => setTimeout(r, 1)); }
  return performance.now() - t0;
}, { sel, check, timeout });
const serverHouse = async (srv) => (await srv.api('/api/house')).data;
function restart(srv) {
  const proc = spawn('python3', ['-B', path.join(LIVE, 'serve.py'), '--port', String(srv.port), '--data', srv.data, '--persona', srv.persona],
    { env: { ...process.env, PYTHONPYCACHEPREFIX: path.join(LIVE2, 'pycache') }, stdio: 'ignore' });
  const h = { stop: () => new Promise(res => { if (proc.exitCode !== null) return res(); proc.once('exit', res); proc.kill('SIGTERM'); setTimeout(res, 2000); }) };
  servers.push(h);
  return h;
}

test('the rows and the fixed list; the master off behind a plain confirm, the HUD and his bracket; back on at once', { skip, timeout: 180000 }, async () => {
  const srv = await startServer('sf_master'); servers.push(srv);
  const brain = new MockBrain([
    { match: (b, c) => /switched its safety checks off/.test(c.user), text: '<think>huh. nobody minding the store.</think><say>Well, all right.</say><wait>600</wait>' },
    { match: (b, c) => /They type: "hey"/.test(c.user), text: '<think>them.</think><say>Hey.</say><wait>600</wait>' },
  ], { fallback: FALL });
  const T = await open(browser, srv, { brain });
  await wake(T.page);
  await until(() => brain.streams[0], { what: 'the wake request' });
  assert.doesNotMatch(brain.streams[0].user, /safety checks|one of its checks/, 'no bracket at wake');
  await openSettings(T.page);
  // 1. the rows: after Free will, the master then the checks that exist; the fixed list under them (alive3 A4: the Hands
  // placeholder that sat before it is now its own group, "His hands on your phone", after the senses)
  const ui = await T.page.evaluate(() => ({
    rows: [...document.querySelectorAll('#settings .sw .name')].map(n => n.textContent),
    master: document.querySelector('#swSafety').getAttribute('aria-checked'), why: document.querySelector('#swSafetyWhy').textContent,
    fixed: [...document.querySelectorAll('#safetyFixed li')].map(l => l.textContent),
    items: ['swSafetyPrivacy', 'swSafetyHonesty', 'swSafetyBreaker', 'swSafetyQuiet'].map(id => document.getElementById(id).getAttribute('aria-checked')),
    limit: document.querySelector('#sBreakerLimit').value }));
  const i = ui.rows.indexOf('Safety');
  assert.equal(i, ui.rows.indexOf('Free will') + 1, ui.rows.join(' | '));
  assert.ok(ui.rows.indexOf('Hands') > ui.rows.indexOf('Clipboard'), ui.rows.join(' | '));
  assert.deepEqual(ui.rows.slice(i, i + 5), ['Safety', 'Privacy guard', 'Honesty gates', 'Hourly cost breaker', 'Quiet hours']);
  assert.equal(ui.master, 'true');
  assert.equal(ui.why, 'on: every check below holds');
  assert.deepEqual(ui.items, ['true', 'true', 'true', 'false'], 'quiet hours are off in this house');
  assert.equal(ui.limit, '120');
  assert.equal(ui.fixed.length, 3);
  assert.equal(ui.fixed[0], FIXED_ONE);   // (the wording itself: tests/unit/mind/safety.test.mjs)
  assert.equal(await flags(T.page), '');
  await shot(T.page, 'safety_rows_on');
  // 2. off: the plain confirm; Keep changes nothing and sends nothing
  const p0 = housePosts(T);
  await T.page.click('#swSafety');
  await sheet(T.page);
  assert.equal(await T.page.textContent('#safetyTitle'), 'Turn Safety off?');
  const body = await T.page.textContent('#safetyBody');
  assert.ok(body.includes('Still on whatever you choose: ' + FIXED_ONE[0].toLowerCase() + FIXED_ONE.slice(1).replace(/, ever\..*$/, ';')));
  assert.match(body, /; your switches and Pause; your Venice key is only ever sent to Venice\. Money stays locked\./);
  assert.match(body, /No hourly cap/);
  assert.doesNotMatch(body, /No quiet hours/, 'quiet hours are not set here: not listed');
  await shot(T.page, 'safety_confirm');
  await T.page.click('#safetyKeep');
  await sheetHidden(T.page);
  await sleep(300);
  assert.equal((await house(T.page)).switches.safety, 'on');
  assert.equal(housePosts(T), p0, 'Keep sends nothing');
  assert.equal((await serverHouse(srv)).switches.safety, 'on');
  // Escape keeps too
  await T.page.click('#swSafety');
  await sheet(T.page);
  await T.page.keyboard.press('Escape');
  await sheetHidden(T.page);
  assert.equal((await house(T.page)).switches.safety, 'on');
  // 3. Turn it off: once the server took it, the page has it; the HUD, the rows held, the cap gone, his bracket and turn
  await T.page.click('#swSafety');
  await sheet(T.page);
  await T.page.click('#safetyGo');
  await T.page.waitForFunction(() => window.__taylor.house.switches.safety === 'off', null, { timeout: 5000 });
  const sh = await serverHouse(srv);
  assert.equal(sh.switches.safety, 'off');
  assert.ok(sh.safety.offAt.master > 0);
  assert.equal(await flags(T.page), 'safety off');
  assert.equal(await cap(T.page), 'off');
  assert.equal(await T.page.getAttribute('#swSafetyPrivacy', 'aria-disabled'), 'true');
  assert.match(await T.page.textContent('#swSafetyPrivacyWhy'), /held off: Safety is off/);
  await T.page.evaluate(() => document.querySelector('#swSafetyPrivacy').click());
  await sleep(200);
  assert.ok(await T.page.isHidden('#safetySheet'), 'a held row does nothing');
  assert.equal((await house(T.page)).safety.privacy || 'on', 'on');
  const r = await until(() => brain.streams.find(s => /switched its safety checks off/.test(s.user)), { what: 'his bracket and turn' });
  assert.ok(r.user.includes(safetyLine('house.safety_off', { items: ['privacy', 'honesty', 'breaker'] })));
  assert.doesNotMatch(r.system, /Quiet hours: off for now/, 'quiet hours were never set here');
  const d = diary(srv).filter(e => e.kind === 'safety');
  assert.deepEqual([d.at(-1).changed, d.at(-1).confirmed, d.at(-1).master], [['switches.safety'], true, 'off']);
  await shot(T.page, 'safety_off');
  // 4. on again: at once, here first (< 500 ms); he's told on his next turn, not with one of his own
  const n0 = brain.streams.length;
  const ms = await click(T.page, '#swSafety', "T.house.switches.safety === 'on' && T.mind.budget.L.allCallsPerHour === 120");
  assert.ok(ms >= 0 && ms < 500, `on took ${ms} ms`);
  assert.ok(await T.page.isHidden('#safetySheet'), 'no confirm toward safe');
  await until(async () => (await serverHouse(srv)).switches.safety === 'on', { what: 'the server on' });
  assert.equal(await flags(T.page), '');
  const k = await T.page.evaluate(() => window.__taylor.metrics.kill.at(-1));
  assert.equal(k.switch, 'safety_on');
  await sleep(1200);
  assert.equal(brain.streams.length, n0, 'back on: no turn of its own');
  await T.page.waitForFunction(() => !window.__taylor.mind.busy && !window.__taylor.voice.speaking, null, { timeout: 20000 });
  await closeSettings(T.page);
  await say(T.page, 'hey');
  const h = await until(() => brain.streams.find(s => /They type: "hey"/.test(s.user)), { what: 'their message' });
  assert.ok(h.user.includes(safetyLine('house.safety_on', { items: ['privacy', 'honesty', 'breaker'] })));
  assert.deepEqual(T.errors, []);
  await T.context.close();
});

test('one check off and on; the hourly limit lower at once, higher behind the confirm, the breaker off; quiet hours from the row and House rules', { skip, timeout: 180000 }, async () => {
  const srv = await startServer('sf_items'); servers.push(srv);
  const brain = new MockBrain([], { fallback: FALL });
  const T = await open(browser, srv, { brain });
  await wake(T.page);
  await until(() => brain.streams[0], { what: 'the wake request' });
  await openSettings(T.page);
  // privacy off: its own confirm, then the partly flag and his bracket
  await T.page.click('#swSafetyPrivacy');
  await sheet(T.page);
  assert.equal(await T.page.textContent('#safetyTitle'), 'Turn the privacy guard off?');
  await T.page.click('#safetyGo');
  await until(async () => (await serverHouse(srv)).safety.privacy === 'off', { what: 'privacy off on the server' });
  await T.page.waitForFunction(() => window.__taylor.house.safety.privacy === 'off');
  assert.equal(await flags(T.page), 'safety partly off');
  await until(() => brain.streams.find(s => s.user.includes(safetyLine('house.safety.privacy_off'))), { what: 'the privacy bracket and his turn' });
  const ms = await click(T.page, '#swSafetyPrivacy', "T.house.safety.privacy === 'on'");
  assert.ok(ms >= 0 && ms < 500, `privacy on took ${ms} ms`);
  await until(async () => (await serverHouse(srv)).safety.privacy === 'on', { what: 'privacy on on the server' });
  assert.equal(await flags(T.page), '');
  // a lower limit: no confirm, at once
  await T.page.fill('#sBreakerLimit', '60');
  await T.page.click('#sBreakerSet');
  await T.page.waitForFunction(() => window.__taylor.mind.budget.L.allCallsPerHour === 60, null, { timeout: 2000 });
  assert.ok(await T.page.isHidden('#safetySheet'));
  await until(async () => (await serverHouse(srv)).safety.breakerLimit === 60, { what: 'the limit on the server' });
  assert.equal(await T.page.textContent('#swSafetyBreakerWhy'), 'your limit: 60 an hour');
  assert.equal(await flags(T.page), '', 'a tighter cap is no flag');
  // a higher one: the confirm, then only once the server has it
  await T.page.fill('#sBreakerLimit', '300');
  await T.page.click('#sBreakerSet');
  await sheet(T.page);
  assert.equal(await T.page.textContent('#safetyTitle'), 'Raise the hourly cap?');
  assert.match(await T.page.textContent('#safetyBody'), /from 60 to 300 brain calls an hour\? \(Up to 450 while you're talking to him\.\)/);
  assert.equal(await cap(T.page), 60, 'nothing moved before the server took it');
  await T.page.click('#safetyGo');
  await T.page.waitForFunction(() => window.__taylor.mind.budget.L.allCallsPerHour === 300, null, { timeout: 5000 });
  assert.equal((await serverHouse(srv)).safety.breakerLimit, 300);
  assert.equal(await flags(T.page), 'safety partly off');
  // the breaker: the confirm offers a limit instead
  await T.page.click('#swSafetyBreaker');
  await sheet(T.page);
  assert.ok(await T.page.isVisible('#safetyLimitBtn'));
  await T.page.click('#safetyLimitBtn');
  await sheetHidden(T.page);
  assert.equal(await T.page.evaluate(() => document.activeElement && document.activeElement.id), 'sBreakerLimit');
  assert.equal((await serverHouse(srv)).safety.breaker, 'on');
  await T.page.click('#swSafetyBreaker');
  await sheet(T.page);
  await T.page.click('#safetyGo');
  await T.page.waitForFunction(() => window.__taylor.mind.budget.L.allCallsPerHour === Infinity, null, { timeout: 5000 });
  assert.equal((await serverHouse(srv)).safety.breaker, 'off');
  assert.match(await T.page.textContent('#swSafetyBreakerWhy'), /^off: no cap/);
  const ms2 = await click(T.page, '#swSafetyBreaker', 'T.mind.budget.L.allCallsPerHour === 300');
  assert.ok(ms2 >= 0 && ms2 < 500, `breaker on took ${ms2} ms`);
  // quiet hours: on from the row at once; off from House rules behind the same confirm, applied once the server has it
  const ms3 = await click(T.page, '#swSafetyQuiet', 'T.house.quietHours.on === true');
  assert.ok(ms3 >= 0 && ms3 < 500, `quiet on took ${ms3} ms`);
  await until(async () => (await serverHouse(srv)).quietHours.on === true, { what: 'quiet hours on the server' });
  await T.page.evaluate(() => { document.querySelector('#settingsRules [data-r="qOn"]').checked = false; document.querySelector('#rulesSave').click(); });
  await sheet(T.page);
  assert.equal(await T.page.textContent('#safetyTitle'), 'Turn quiet hours off?');
  await T.page.click('#safetyKeep');
  await sheetHidden(T.page);
  assert.equal((await serverHouse(srv)).quietHours.on, true);
  assert.equal((await house(T.page)).quietHours.on, true);
  await T.page.evaluate(() => { document.querySelector('#settingsRules [data-r="qOn"]').checked = false; document.querySelector('#rulesSave').click(); });
  await sheet(T.page);
  await T.page.click('#safetyGo');
  await T.page.waitForFunction(() => window.__taylor.house.quietHours.on === false, null, { timeout: 5000 });
  assert.equal((await serverHouse(srv)).quietHours.on, false);
  // he's told once (a turn of its own unless he had one for the house in the last minute: then on his next)
  const told = async () => { const p = await T.page.evaluate(() => window.__taylor.mind.pending.map(x => x.live));
    return [...p, ...brain.streams.map(s => s.user)].join('\n').split('[The house turned its quiet hours off.]').length - 1; };
  await until(async () => (await told()) >= 1, { what: 'the quiet-off bracket' });
  await sleep(800);
  assert.equal(await told(), 1, 'once, not twice (the server echo and the page)');
  const q = diary(srv).filter(e => e.kind === 'safety' && e.changed.includes('quietHours.on'));
  assert.deepEqual(q.map(e => [e.quiet, e.confirmed]), [['on', false], ['off', true]]);
  assert.deepEqual(T.errors, []);
  await T.context.close();
});

test('a server that refuses or is down: a move away from safe changes nothing; toward safe holds and is sent again (R3)', { skip, timeout: 180000 }, async () => {
  const srv = await startServer('sf_down'); servers.push(srv);
  const T = await open(browser, srv, { brain: new MockBrain([], { fallback: FALL }) });
  await wake(T.page);
  await openSettings(T.page);
  // the server says no (a 400): nothing changes here
  await T.page.route('**/api/house', (route) => {
    const b = route.request().postData() || '';
    if (route.request().method() === 'POST' && /"confirm"/.test(b)) return route.fulfill({ status: 400, contentType: 'application/json', body: '{"error":"confirm needed"}' });
    return route.continue();
  });
  await T.page.click('#swSafety');
  await sheet(T.page);
  await T.page.click('#safetyGo');
  await until(async () => /Nothing changed\. The house didn't take that/.test(await T.page.textContent('#toast')), { what: 'the refusal toast' });
  await sleep(300);
  assert.equal((await house(T.page)).switches.safety, 'on');
  assert.equal(await T.page.getAttribute('#swSafety', 'aria-checked'), 'true');
  assert.equal(await cap(T.page), 120);
  await T.page.unroute('**/api/house');
  // privacy off for real, then the server goes down
  await T.page.click('#swSafetyPrivacy');
  await sheet(T.page);
  await T.page.click('#safetyGo');
  await until(async () => (await serverHouse(srv)).safety.privacy === 'off', { what: 'privacy off' });
  await srv.stop();
  // away from safe with the server down: nothing changes
  await T.page.click('#swSafetyHonesty');
  await sheet(T.page);
  await T.page.click('#safetyGo');
  await until(async () => /The server didn't answer, so nothing changed/.test(await T.page.textContent('#toast')), { what: 'the down toast' });
  assert.equal((await house(T.page)).safety.honesty || 'on', 'on');
  assert.equal(await T.page.getAttribute('#swSafetyHonesty', 'aria-checked'), 'true');
  // toward safe with the server down: here at once, held, sent again once it's back
  const ms = await click(T.page, '#swSafetyPrivacy', "T.house.safety.privacy === 'on'");
  assert.ok(ms >= 0 && ms < 500, `privacy on (server down) took ${ms} ms`);
  await until(async () => /sent again once the server is back/.test(await T.page.textContent('#toast')), { what: 'the hold toast' });
  restart(srv);
  let got = false;
  for (let t = Date.now(); Date.now() - t < 20000 && !got;) {
    try { got = (await serverHouse(srv)).safety.privacy === 'on'; } catch (e) { /* not up yet */ }
    if (!got) await sleep(100);
  }
  assert.ok(got, 'the server got privacy back on after it came back');
  await sleep(1500);
  const h = await house(T.page);
  assert.equal(h.safety.privacy, 'on', 'never back off by itself');
  assert.equal((await serverHouse(srv)).safety.honesty, 'on');
  await T.context.close();
});

test('an old house.json reads exactly as before; the shade turns it back on; the kill switches with everything off', { skip, timeout: 180000 }, async () => {
  const srv = await startServer('sf_upgrade'); servers.push(srv);
  const hp = path.join(srv.data, 'house.json');
  const old = JSON.parse(readFileSync(hp, 'utf8'));
  delete old.switches.safety; delete old.safety;
  writeFileSync(hp, JSON.stringify(old));
  const brain = new MockBrain([
    { match: (b, c) => /switched its safety checks off/.test(c.user), keep: true, text: '<think>huh.</think><wait>600</wait>' },
  ], { fallback: FALL });
  const T = await open(browser, srv, { brain, timezoneId: UPGRADE.tz, clock: { time: new Date(UPGRADE.clock) } });
  await wake(T.page);
  const w = await until(() => brain.streams[0], { what: 'the wake request' });
  // his first system text, the doc parts taken out: what the build before the switch sent
  const { banner, body, mem, closing } = splitDoc(DOC);
  // (alive3 V12) RECORDS, when there are any, sits after §21 and before the end banner; a fresh install has none
  const recM = w.system.match(/-{69}\nYOUR OWN RECORDS[\s\S]*?(?==+\nEND OF DOCUMENT)/);
  const sys = recM ? w.system.replace(recM[0], '') : w.system;
  assert.ok(sys.startsWith(banner + body) && sys.endsWith(closing));
  const rest = sys.slice((banner + body).length, sys.length - closing.length);
  const sha8 = (await srv.api('/api/boot')).data.identity.recorded.sha256.slice(0, 8);
  const at = rest.indexOf(mem);
  assert.equal(at + mem.length, rest.length, 'nothing between §20 and §21');
  // (the day his identity went on record is the server's real day, not the page's pretend clock)
  const runtime = rest.slice(0, at).split(sha8).join('<DOC8>').replace(/on record since [A-Z][a-z]{2} \d{1,2}\)/, 'on record since <DAY>)');
  // ON YOU and the dress line are his body's (ON YOU when rig/rig.json has layers; the dress line when a piece of his
  // can come off, an underlayer passed), not the house's: the rest is the text from before
  const ONYOU = /\nON YOU \(now;[^\n]*\)\n(?:- [^\n]*\n)+/;
  const DRESS = /\n- dress: off ITEM, on ITEM[^\n]*\n/;
  const L = JSON.parse(readFileSync(path.join(LIVE, 'rig', 'rig.json'), 'utf8')).layers;
  const layered = !!L, unlocked = !!L && Object.values(L.under || {}).some(u => u && u.status === 'passed');
  assert.equal(ONYOU.test(runtime), layered, 'ON YOU when his body is drawn as layers');
  assert.equal(DRESS.test(runtime), unlocked, 'the dress line when something of his can come off');
  // VERIFIER ONLY (private copy): this sandbox is online, so the page ticks BROWSING; put back the offline wording
  const offline = (x) => x.replace('[x] BROWSING\n', "[ ] BROWSING  (the web isn't hooked up on this phone yet)\n")
    .replace('You can look things up and read pages through it.', "The web isn't hooked up here right now.");
  assert.equal(offline(runtime.replace(ONYOU, '').replace(DRESS, '\n')), UPGRADE.runtime);
  assert.equal((recM ? recM[0] : '').split(sha8).join('<DOC8>'), UPGRADE.records);
  assert.doesNotMatch(w.user, /safety|checks/i);
  await openSettings(T.page);
  assert.equal(await T.page.getAttribute('#swSafety', 'aria-checked'), 'true');
  // everything off from elsewhere (another tab): the page follows, he's told
  assert.equal((await srv.api('/api/house', { patch: ALL_OFF, confirm: 'safety' })).status, 200);
  await T.page.waitForFunction(() => window.__taylor.house.switches.safety === 'off', null, { timeout: 5000 });
  await until(() => brain.streams.find(s => /switched its safety checks off/.test(s.user)), { what: 'the bracket' });
  // the shade turns it back on: the page has it in well under a second
  const t0 = Date.now();
  await srv.api('/api/house', { patch: { switches: { safety: 'on' } } });
  await T.page.waitForFunction(() => window.__taylor.house.switches.safety === 'on', null, { timeout: 5000 });
  assert.ok(Date.now() - t0 < 1000, `the shade reached the page in ${Date.now() - t0} ms`);
  assert.equal((await house(T.page)).safety.privacy, 'off', 'the owner\'s own choices come back as they were');
  // everything off again; the owner's kill switches still act at once
  await srv.api('/api/house', { patch: { switches: { safety: 'off' } }, confirm: 'safety' });
  await T.page.waitForFunction(() => window.__taylor.house.switches.safety === 'off', null, { timeout: 5000 });
  await T.page.waitForFunction(() => !window.__taylor.mind.busy && !window.__taylor.voice.speaking, null, { timeout: 20000 });
  for (const [sel, check] of [['#swVoice', "T.voice.muted && T.house.switches.voice === 'off'"], ['#swEyes', "T.house.switches.eyes === 'off'"],
    ['#swEars', "T.house.switches.ears === 'off'"], ['#swMind', "T.mind.paused && T.house.switches.mind === 'paused'"]]) {
    const ms = await click(T.page, sel, check);
    assert.ok(ms >= 0 && ms < 500, `${sel} with Safety off took ${ms} ms`);
  }
  await until(async () => (await serverHouse(srv)).switches.mind === 'paused', { what: 'the pause on the server' });
  const n = brain.streams.length;
  await closeSettings(T.page);
  await say(T.page, 'you there?');
  await sleep(1500);
  assert.equal(brain.streams.length, n, 'paused: nothing goes to his brain, Safety off or not');
  assert.equal((await srv.api('/api/chat', { model: 'x', messages: [{ role: 'user', content: 'hi' }] })).status, 423);
  assert.deepEqual(T.errors, []);
  await T.context.close();
});
