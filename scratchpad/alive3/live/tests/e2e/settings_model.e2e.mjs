// alive3 Part V, V1: an owner's older brain pick survives the update. The pick stays as it was, the server's copy
// (/api/settings) holds it for a mind running with the page closed, and a note under Brain says what changed with a
// "Use Main" button that only the owner presses. With no older pick there's no note. Mocked brain, no key.
import { test, after } from 'node:test';
import assert from 'node:assert/strict';
import { startServer, launch, open, wake, MockBrain, until, chromium, sleep, shot } from './lib/harness.mjs';
import { BRAIN, MODELS, OLDER_MODELS, modelLabel } from '../../js/config.js';

const skip = !chromium && 'no playwright';
const OLDER = [...OLDER_MODELS][0];
let browser;
const servers = [];
after(async () => { if (browser) await browser.close(); for (const s of servers) await s.stop(); });

const brain = () => new MockBrain([], { fallback: "<feel>bored 0.3</feel><think>quiet. fine.</think><say>Hey.</say><wait>200</wait>" });
const localPick = (T) => T.page.evaluate(() => JSON.parse(localStorage.getItem('taylor.settings') || '{}'));
async function openSettings(T) {
  await T.page.click('#menu');
  await T.page.waitForSelector('#settings:not([hidden])');
}

test('an older pick: unchanged after load, the note shows, the server holds it; "Use Main" sets the default', { skip, timeout: 120000 }, async () => {
  assert.ok(OLDER && MODELS.some(m => m.id === OLDER) && OLDER !== BRAIN.model, 'an older brain the owner could have picked');
  browser = browser || await launch();
  const srv = await startServer('settings_model_older');
  servers.push(srv);
  assert.equal((await srv.api('/api/settings')).data.settings, null, 'no server copy yet');
  const T = await open(browser, srv, { brain: brain(), settings: { model: OLDER, modelPicked: true } });
  await wake(T.page);
  await until(async () => ((await srv.api('/api/settings')).data.settings || {}).model === OLDER, { what: 'the server copy of the pick' });
  const local = await localPick(T);
  assert.equal(local.model, OLDER, 'the pick is unchanged in this browser');
  assert.equal(local.modelPicked, true);
  // his requests go to the pick
  await until(() => T.brain.streams.length >= 1, { what: 'his first request' });
  assert.equal(T.brain.streams[0].body.model, OLDER);

  await openSettings(T);
  assert.equal(await T.page.isVisible('#sModelNote'), true, 'the note is visible');
  const note = await T.page.textContent('#sModelNote');
  assert.match(note, new RegExp(`^You picked ${modelLabel(OLDER).replace(/[()]/g, '\\$&')} before this update\\.`));
  assert.match(note, /Your pick stays until you change it\.$/);
  assert.ok(!note.includes(OLDER), 'no model identifier in what the owner reads');
  assert.equal(await T.page.isVisible('#sModelUse'), true);
  assert.equal((await T.page.textContent('#sModelUse')).trim(), 'Use Main');
  await shot(T.page, 'settings_model_note');

  await T.page.click('#sModelUse');
  await until(async () => ((await srv.api('/api/settings')).data.settings || {}).model === '', { what: 'the server copy set to the default' });
  const after1 = await localPick(T);
  assert.equal(after1.model, '');
  assert.equal(after1.modelPicked, false);
  assert.equal((await srv.api('/api/settings')).data.settings.modelPicked, false);
  assert.equal(await T.page.isVisible('#sModelNote'), false, 'the note goes once the pick is the default');
  assert.equal(await T.page.isVisible('#sModelUse'), false);
  assert.equal(await T.page.inputValue('#sModel'), '');
  assert.match(await T.page.textContent('#sModelHint'), new RegExp(`Now thinking with ${modelLabel(BRAIN.model).replace(/[()]/g, '\\$&')} \\(the default\\)`));
  assert.deepEqual(T.errors, []);
  await T.context.close();
});

test('no older pick: no note', { skip, timeout: 120000 }, async () => {
  browser = browser || await launch();
  const srv = await startServer('settings_model_none');
  servers.push(srv);
  const T = await open(browser, srv, { brain: brain() });
  await wake(T.page);
  await until(async () => (await srv.api('/api/settings')).data.settings, { what: 'the server copy' });
  await sleep(300);
  await openSettings(T);
  assert.equal(await T.page.isVisible('#sModelNote'), false);
  assert.equal(await T.page.isVisible('#sModelUse'), false);
  assert.equal(await T.page.textContent('#sModelNote'), '');
  assert.equal(((await srv.api('/api/settings')).data.settings.model) || '', '');
  // a current brain picked by the owner: still no note
  const current = MODELS.find(m => !OLDER_MODELS.has(m.id) && m.id !== BRAIN.model);
  await T.page.selectOption('#sModel', current.id);
  await until(async () => (await srv.api('/api/settings')).data.settings.model === current.id, { what: 'the pick saved' });
  assert.equal(await T.page.isVisible('#sModelNote'), false);
  assert.equal(await T.page.isVisible('#sModelUse'), false);
  assert.deepEqual(T.errors, []);
  await T.context.close();
});
