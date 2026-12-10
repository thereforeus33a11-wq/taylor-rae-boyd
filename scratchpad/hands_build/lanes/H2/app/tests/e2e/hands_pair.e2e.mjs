// (H2) The owner's pairing on the page: an unpaired page turning Hands on gets Pair this page (nothing changes, here or
// on the server); wrong words are told plainly; the six words from Termux pair it, through Settings, His hands; then
// Hands and his own phone's switches go on, and the pairing sticks after a reload. Off always works, paired or not.
import { test, after, before } from 'node:test';
import assert from 'node:assert/strict';
import { startServer, launch, open, wake, MockBrain, until, chromium, sleep, shot, pairUi } from './lib/harness.mjs';

const skip = !chromium && 'no playwright';
let browser;
const servers = [];
before(async () => { if (chromium) browser = await launch(); });
after(async () => { if (browser) await browser.close(); for (const s of servers) await s.stop(); });

const quiet = () => new MockBrain([], { fallback: '<think>quiet in here.</think><wait>300</wait>' });
const openSettings = async (page) => { if (await page.isHidden('#settings')) await page.click('#menu'); await page.waitForSelector('#settings:not([hidden])'); };
const aria = (page, id) => page.getAttribute(id, 'aria-checked');
const sw = async (srv, k) => (await srv.api('/api/house')).data.switches[k];
const paired = (page) => page.evaluate(async () => (await (await fetch('/api/pair')).json()).paired);
// the his:switch events the page fires, kept in the page
const LISTEN = () => { window.__his = []; document.addEventListener('his:switch', (e) => window.__his.push(e.detail)); };

test('an unpaired page: Hands on shows Pair this page and changes nothing; the six words pair it; it sticks after a reload', { skip, timeout: 180000 }, async () => {
  const srv = await startServer('hp_pair', { pair: false }); servers.push(srv);
  const T = await open(browser, srv, { brain: quiet() });
  await T.context.addInitScript(LISTEN);
  await T.page.reload();
  await wake(T.page);
  assert.equal(await paired(T.page), false);
  await openSettings(T.page);
  await T.page.waitForSelector('#his-pair:not([hidden])', { timeout: 10000 });
  assert.match(await T.page.textContent('#his-pair'), /six words are in the Termux window/);
  assert.match(await T.page.textContent('#handsGroup h2'), /^His hands$/);
  // 1. Hands on from an unpaired page: refused by the house, so nothing changes here or there; the page says how to pair
  await T.page.click('#swHands');
  await until(async () => /Pair this page first/.test(await T.page.textContent('#hisPairMsg')), { what: 'the pairing line' });
  await sleep(300);
  assert.equal(await aria(T.page, '#swHands'), 'false');
  assert.equal(await T.page.evaluate(() => window.__taylor.house.switches.hands || 'off'), 'off');
  assert.equal(await sw(srv, 'hands'), 'off');
  assert.deepEqual(await T.page.evaluate(() => window.__his.filter(d => d.key === 'hands')), [], 'no switch fired for a refused move');
  // the same for His screen, and for a Safety check off (the plain confirm, then the house refuses): it stays on
  await T.page.click('#swScreen');
  await sleep(500);
  assert.equal(await aria(T.page, '#swScreen'), 'false');
  assert.equal(await sw(srv, 'screen'), 'off');
  await T.page.click('#swSafetyHonesty');
  await T.page.waitForSelector('#safetySheet:not([hidden])');
  await T.page.click('#safetyGo');
  await sleep(600);
  assert.equal((await srv.api('/api/house')).data.safety.honesty, 'on');
  assert.equal(await aria(T.page, '#swSafetyHonesty'), 'true');
  assert.equal(await T.page.isVisible('#his-pair'), true);
  // an unpaired setup with a hands switch on is refused, and the house is unchanged
  const st = await srv.api('/api/setup', { grants: {}, house: { switches: { hands: 'on' } }, manifest: {} });
  assert.equal(st.status, 403);
  assert.equal(st.data.error, 'pair');
  assert.equal(await sw(srv, 'hands'), 'off');
  await shot(T.page, 'hands_pair_unpaired');
  // 2. wrong words: told plainly, nothing paired
  await T.page.fill('#hisPairCode', 'one two three four five six');
  await T.page.click('#hisPairGo');
  await until(async () => /don't match\. 4 more tries/.test(await T.page.textContent('#hisPairMsg')), { what: 'the wrong-words line' });
  assert.equal(await T.page.inputValue('#hisPairCode'), '', 'the words are never kept in the field');
  assert.equal(await paired(T.page), false);
  // 3. the six words, typed in Settings, His hands
  await pairUi(srv, T.page);
  assert.equal(await paired(T.page), true);
  assert.equal(await T.page.isVisible('#his-pair'), false);
  // now Hands goes on: here once the server took it, and his:switch fires once for it
  await T.page.click('#swHands');
  await until(async () => (await aria(T.page, '#swHands')) === 'true', { what: 'Hands on' });
  assert.equal(await sw(srv, 'hands'), 'on');
  await sleep(500);   // the server's echo
  assert.deepEqual(await T.page.evaluate(() => window.__his.filter(d => d.key === 'hands')), [{ key: 'hands', value: 'on' }]);
  await T.page.click('#swScreen');
  await until(async () => (await aria(T.page, '#swScreen')) === 'true', { what: 'His screen on' });
  assert.equal(await sw(srv, 'screen'), 'on');
  // 4. a reload: still paired, no pairing field, and the switches as the house has them
  await T.page.reload();
  await wake(T.page);
  await openSettings(T.page);
  await sleep(600);
  assert.equal(await paired(T.page), true);
  assert.equal(await T.page.isVisible('#his-pair'), false);
  assert.equal(await aria(T.page, '#swHands'), 'true');
  assert.equal(await aria(T.page, '#swScreen'), 'true');
  await T.page.click('#swStyle');
  await until(async () => (await sw(srv, 'style')) === 'on', { what: 'His style on after the reload' });
  await shot(T.page, 'hands_pair_paired');
  await T.context.close();
});

test('off always works from a page that isn\'t paired: Hands off at once, here and on the server, and his:switch fires in the same tick', { skip, timeout: 120000 }, async () => {
  const srv = await startServer('hp_off', { pair: true }); servers.push(srv);
  // the owner turned his hands and his screen on from a paired page earlier
  assert.equal((await srv.api('/api/house', { patch: { switches: { hands: 'on', screen: 'on' } } })).status, 200);
  const T = await open(browser, srv, { brain: quiet(), pair: false });
  await T.context.addInitScript(LISTEN);
  await T.page.reload();
  await wake(T.page);
  assert.equal(await paired(T.page), false);
  await openSettings(T.page);
  assert.equal(await aria(T.page, '#swHands'), 'true');
  const same = await T.page.evaluate(() => {
    const n = window.__his.length;
    document.querySelector('#swHands').click();
    // synchronously, before anything else ran: the house here is off and the event is out
    return { sw: window.__taylor.house.switches.hands, his: window.__his.slice(n) };
  });
  assert.deepEqual(same, { sw: 'off', his: [{ key: 'hands', value: 'off' }] });
  await until(async () => (await sw(srv, 'hands')) === 'off', { what: 'the server has Hands off' });
  // His screen off too, though Hands already holds it: off is always open
  await T.page.click('#swScreen');
  await until(async () => (await sw(srv, 'screen')) === 'off', { what: 'the server has His screen off' });
  assert.equal(await T.page.isVisible('#his-pair'), true, 'and the page still offers to pair');
  await T.context.close();
});
