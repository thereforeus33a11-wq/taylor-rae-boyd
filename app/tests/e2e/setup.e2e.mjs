// First-time setup (spec §10): fresh data from an old install -> grants (camera allowed, mic declined) -> identity
// install with its checksum shown -> the honest manifest -> house rules (money locked) -> his first words.
import { test, after } from 'node:test';
import assert from 'node:assert/strict';
import { copyFileSync, readFileSync } from 'node:fs';
import path from 'node:path';
import { LIVE, startServer, launch, open, MockBrain, shot, until, sha256, chromium, diary, HIS_SHA, DOC_SRC } from './lib/harness.mjs';

const EXPECTED = HIS_SHA;
const DOC_BYTES = readFileSync(DOC_SRC).length;
let browser, srv;
after(async () => { if (browser) await browser.close(); if (srv) await srv.stop(); });

test('setup: grants, identity, manifest, house rules, first words', { skip: !chromium && 'no playwright', timeout: 180000 }, async () => {
  // an old install: a v1 memory file in the data folder (the server migrates it at start)
  srv = await startServer('setup', { setup: false, before: (sc) => copyFileSync(path.join(LIVE, 'tests/unit/life/fixtures/memory_v1.json'), path.join(sc.data, 'memory.json')) });
  const boot0 = (await srv.api('/api/boot')).data;
  assert.equal(boot0.identity.status, 'setup');
  assert.ok(boot0.migrated && boot0.migrated.kept, 'the old memory was migrated');
  browser = await launch();
  const brain = new MockBrain([{ match: (b, c) => /first time on this phone/.test(c.user),
    text: "<feel>curious 0.6</feel><think>huh. so this is their phone. let's see.</think><say>Well. Hey there.</say><wait>120</wait>" }]);
  const T = await open(browser, srv, { brain });
  const { page } = T;
  assert.equal((await page.textContent('.start-card .sub')).trim(), 'Taylor Rae Boyd');
  await shot(page, 'start');
  await page.click('#wake');
  await page.waitForSelector('#setup:not([hidden]) .step[data-step=grants]:not([hidden])');
  assert.equal(await page.isDisabled('#gNext'), true, 'Next waits for both answers');
  assert.equal(await page.isDisabled('#gNotif [data-allow]'), true, 'notifications: not on this phone');
  await shot(page, 'setup_1_grants');
  await page.click('#gCamera [data-allow]');
  await page.waitForFunction(() => /Allowed/.test(document.querySelector('#gCamera .result').textContent));
  await page.click('#gMic [data-no]');
  await page.click('#gNext');

  // identity: the checksum this page computed, matching the expected one
  await page.waitForFunction((x) => document.querySelector('#idSha').textContent === x, EXPECTED);
  assert.match(await page.textContent('#idMatch'), new RegExp(`matches the expected ${EXPECTED.slice(0, 8)}`));
  assert.equal(await page.isVisible('#idMigrated'), true);
  const mig = await page.textContent('#idMigrated');
  assert.match(mig, /What it knew about you stays with its records: he starts out not knowing you\./);
  assert.doesNotMatch(mig, /Clementine/);
  assert.match(await page.textContent('#idBytes'), new RegExp(`${DOC_BYTES.toLocaleString('en-US')} bytes`));
  await shot(page, 'setup_2_identity');
  await page.click('#idInstall');
  await page.waitForFunction(() => /Installed/.test(document.querySelector('#idResult').textContent));
  const self = (await srv.api('/api/self')).data;
  assert.equal(self.identity.sha256, EXPECTED);
  assert.equal(self.identity.history.at(-1).how, 'house-installed upgrade');
  await page.click('#idInstall');

  // the manifest: camera allowed and on, the mic declined so off
  await page.waitForSelector('.step[data-step=manifest]:not([hidden]) #manList li[data-key="FRONT CAM"]');
  assert.equal(await page.getAttribute('#manList li[data-key="FRONT CAM"]', 'class'), 'on');
  assert.equal(await page.getAttribute('#manList li[data-key="CONTINUOUS MIC"]', 'class'), 'off');
  assert.match(await page.textContent('#manList li[data-key="CONTINUOUS MIC"] .why'), /microphone not allowed/);
  assert.equal(await page.getAttribute('#manList li[data-key="SCREEN"]', 'class'), 'off');
  assert.equal(await page.locator('#manList li[data-key]').count(), 26, 'every manifest key (alive3: 26 in 7 groups)');
  await shot(page, 'setup_3_manifest');
  await page.click('#manNext');

  // house rules: money is shown locked and is not a control; notifications can't be turned on here
  await page.waitForSelector('.step[data-step=house]:not([hidden]) #setupRules fieldset');
  assert.match(await page.textContent('#setupRules .money'), /Locked/);
  assert.equal(await page.locator('#setupRules .money input, #setupRules .money button, #setupRules .money select').count(), 0);
  assert.equal(await page.isDisabled('#setupRules [data-r="n"]'), true);
  await page.uncheck('#setupRules [data-r="qOn"]');
  await page.check('#setupRules [value="standard"]');
  await shot(page, 'setup_4_house');
  await page.click('#houseSave');
  await page.waitForSelector('.step[data-step=wake]:not([hidden])');
  const house = (await srv.api('/api/house')).data;
  assert.equal(house.quietHours.on, false);
  assert.equal(house.privacy, 'standard');
  assert.equal(house.notifications.enabled, false);
  const self2 = (await srv.api('/api/self')).data;
  assert.equal(self2.setup.done, true);
  assert.equal(self2.setup.grants.camera, true);
  assert.equal(self2.setup.grants.microphone, false);
  await page.click('#setupWake');

  // he wakes: first words, the assembled system text in the doc's order, the manifest block equal to the probe
  await page.waitForFunction(() => window.__taylor && window.__taylor.mind && !document.querySelector('#hud').hidden, null, { timeout: 60000 });
  await until(() => brain.streams.length >= 1, { timeout: 15000, what: 'the first brain request' });
  const first = brain.streams[0];
  assert.match(first.user, /^\[\w{3} \w{3} \d+ · \d+:\d\d [AP]M · camera: [^\]]+\]/);   // (alive3 V6) the clock, then the facts
  assert.match(first.user, /\[Your first time on this phone\. It's theirs: the one whose phone it is made you and just started you, and RIGHT NOW has the plain facts of how you were made\. You don't know them: no name, nothing they've told you, no history\./);
  assert.doesNotMatch(first.user, /woke|right there/);
  const DOC = readFileSync(srv.persona, 'utf8');
  assert.equal(sha256(DOC), EXPECTED);
  const sys = first.system;
  assert.ok(sys.includes('## RIGHT NOW'));
  // (alive3 V12) RECORDS, only when there's something on record, sits after §21 and before the end banner
  assert.equal(sys.replace(/-{69}\n## RIGHT NOW[\s\S]*?(?=-{69}\n## 20\. )/, '').replace(/-{69}\nYOUR OWN RECORDS[\s\S]*?(?==+\nEND OF DOCUMENT)/, ''), DOC,
    'the doc byte for byte around the two runtime blocks');
  const block = await page.evaluate(async () => { const S = await import('/js/self.js'); return S.renderManifest(window.__taylor.doc.text, window.__taylor.manifest); });
  assert.ok(sys.includes(block), 'the manifest block equals the live probe');
  assert.match(block, /\[x\] FRONT CAM/);
  assert.match(block, /\[ \] CONTINUOUS MIC/);
  assert.equal(await page.evaluate(() => window.__taylor.ears), null, 'no mic was opened');
  await until(async () => (await page.evaluate(() => document.querySelector('#caption').textContent)).includes('Hey there'), { timeout: 10000, what: 'his first words shown' });
  await shot(page, 'setup_5_awake');
  assert.ok(diary(srv).some(e => e.kind === 'trace'), 'his trace went to the diary');
  assert.deepEqual(T.errors, []);
});
