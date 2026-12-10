// The owner's screens at phone width (412 px): settings (switches, forget, papers, house rules, brain) and the builder
// view. Screenshots go to LIVE2/shots/. Nothing scrolls sideways.
import { test, after, before } from 'node:test';
import assert from 'node:assert/strict';
import { startServer, launch, open, wake, MockBrain, until, chromium, sleep, shot, HIS_SHA } from './lib/harness.mjs';
import { MODELS, BRAIN, modelLabel } from '../../js/config.js';

const skip = !chromium && 'no playwright';
let browser, srv, T, brain;
before(async () => {
  if (!chromium) return;
  browser = await launch();
  srv = await startServer('views');
  brain = new MockBrain([
    { match: (b, c) => /You're back|first time/.test(c.user), text: "<feel>curious 0.5</feel><think>quiet. somebody's phone light on my face.</think><say>Well, hey.</say><wait>200</wait>" },
    { match: (b, c) => c.user.includes('They type: "what you doin"'), text: "<feel>smile 0.6</feel><think>not much. the ceiling fan, mostly.</think><say>Nothing. Watching the fan go round.</say><do>note fan counts as company</do><wait>120</wait>" },
    { match: (b, c) => c.user.includes('They type: "can you see me"'), text: "<think>hm. sure, why not.</think><say>I see you smiling over there.</say><say>Kidding. Can't see a thing.</say><wait>120</wait>" },
  ], { fallback: '<think>ok then.</think><wait>200</wait>' });
  T = await open(browser, srv, { brain });
  await wake(T.page);
  await until(() => brain.streams.length >= 1, { what: 'the wake request' });
  await sleep(800);
});
after(async () => { if (browser) await browser.close(); if (srv) await srv.stop(); });

const noSideScroll = () => T.page.evaluate(() => {
  const bad = [];
  if (document.scrollingElement.scrollWidth > window.innerWidth) bad.push('page ' + document.scrollingElement.scrollWidth);
  for (const el of document.querySelectorAll('.panel, .sheet-full, .card')) {
    if (el.offsetParent === null && getComputedStyle(el).position !== 'fixed') continue;
    if (el.scrollWidth > el.clientWidth + 1) bad.push((el.id || el.className) + ' ' + el.scrollWidth + '>' + el.clientWidth);
  }
  return bad;
});

test('settings: every switch, forget, papers, house rules and the brain picker', { skip, timeout: 60000 }, async () => {
  await T.page.click('#menu');
  await T.page.waitForSelector('#settings:not([hidden])');
  for (const id of ['#swEyes', '#swEars', '#swVoice', '#swMind']) assert.equal(await T.page.getAttribute(id, 'aria-checked'), 'true', id);
  // (alive3 A4) the Hands placeholder ("none in this version") became the group "His hands on your phone"; (hands slice 1)
  // it is "His hands" now, over his moves on your phone and his own phone in here, everything off by default
  assert.match(await T.page.textContent('#handsGroup h2'), /^His hands$/);
  assert.equal(await T.page.getAttribute('#swHands', 'aria-checked'), 'false');
  for (const id of ['#swScreen', '#swStyle', '#swAddons']) assert.equal(await T.page.getAttribute(id, 'aria-checked'), 'false', id);
  assert.equal(await T.page.isVisible('#his-pair'), false, 'this page is paired: no pairing field');
  // the brain picker lists the config models, default first
  const opts = await T.page.$$eval('#sModel option', os => os.map(o => [o.value, o.textContent]));
  assert.equal(opts[0][0], '');
  assert.deepEqual(opts.slice(1).map(o => o[0]), MODELS.map(m => m.id));
  const hint = await T.page.textContent('#sModelHint');
  assert.ok(hint.includes(modelLabel(BRAIN.model)), hint);
  for (const m of MODELS) assert.ok(!hint.includes(m.id), 'no model identifier in what the owner reads');
  for (const o of opts) assert.ok(!MODELS.some(m => o[1].includes(m.id)), o[1]);
  // money locked, notifications unavailable here
  assert.match(await T.page.textContent('#settingsRules .money'), /Locked/);
  assert.equal(await T.page.isDisabled('#settingsRules [data-r="n"]'), true);
  assert.match(await T.page.textContent('#papersInfo'), new RegExp(`identity ${HIS_SHA.slice(0, 8)}`));
  assert.equal(await T.page.getAttribute('#papersExport', 'href'), '/api/papers');
  assert.deepEqual(await noSideScroll(), []);
  await shot(T.page, 'settings_1');
  await T.page.evaluate(() => { const s = document.querySelector('#settings'); s.scrollTop = s.scrollHeight * 0.4; });
  await sleep(150);
  await shot(T.page, 'settings_2');
  await T.page.evaluate(() => { const s = document.querySelector('#settings'); s.scrollTop = s.scrollHeight; });
  await sleep(150);
  await shot(T.page, 'settings_3');
  // house rules saved from settings reach the server and him
  await T.page.check('#settingsRules [data-r="qOn"]');
  await T.page.fill('#settingsRules [data-r="qStart"]', '22:30');
  await T.page.click('#rulesSave');
  await until(async () => (await srv.api('/api/house')).data.quietHours.start === '22:30', { what: 'the rules saved' });
  // an owner pick of brain is kept in this browser and used for his next request
  await T.page.selectOption('#sModel', MODELS[1].id);
  assert.equal(await T.page.evaluate(() => JSON.parse(localStorage.getItem('taylor.settings')).model), MODELS[1].id);
  await T.page.selectOption('#sModel', '');
  await T.page.check('#sBuilder');
  await T.page.click('#sClose');
});

test('builder view: thoughts with check marks, dropped speech, actions, attention, schedule, drift, identity, records', { skip, timeout: 60000 }, async () => {
  await T.page.fill('#text', 'what you doin');
  await T.page.press('#text', 'Enter');
  await until(() => T.speech.some(s => /fan go round/.test(s.text)), { what: 'his reply' });
  await T.page.fill('#text', 'can you see me');
  await T.page.press('#text', 'Enter');
  await until(() => T.speech.some(s => /Can't see a thing/.test(s.text)), { what: 'his second reply' });
  await T.page.waitForFunction(() => document.querySelector('#bSpeech').textContent.includes('dropped'), null, { timeout: 5000 });
  await sleep(1200);
  const txt = await T.page.textContent('#builder');
  assert.match(txt, /✓ 1 restate/);
  assert.match(txt, /fan counts as company/);
  assert.match(txt, /dropped/);
  assert.match(txt, /FRONT CAM/);
  assert.match(txt, /focus: /);
  assert.match(txt, /next on his own: /);
  assert.match(txt, new RegExp(`identity ${HIS_SHA.slice(0, 8)}`));
  assert.match(txt, /memory log \(\d+\)/);
  assert.equal(await T.page.isVisible('#bNotifWrap'), false, 'notifications section only when they are on');
  await T.page.evaluate(() => { for (const d of document.querySelectorAll('#builder details')) d.open = true; });
  await sleep(200);
  assert.deepEqual(await noSideScroll(), []);
  await shot(T.page, 'builder_1');
  await T.page.evaluate(() => { const s = document.querySelector('#builder'); s.scrollTop = s.scrollHeight * 0.45; });
  await sleep(150);
  await shot(T.page, 'builder_2');
  await T.page.evaluate(() => { const s = document.querySelector('#builder'); s.scrollTop = s.scrollHeight; });
  await sleep(150);
  await shot(T.page, 'builder_3');
  assert.deepEqual(T.errors, []);
});
