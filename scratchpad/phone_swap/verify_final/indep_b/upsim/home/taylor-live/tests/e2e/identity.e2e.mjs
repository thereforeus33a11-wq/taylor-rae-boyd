// The identity gate: a changed or missing file halts her before any sense or brain call, and the owner gets a plain
// choice (accept the new file as a house-installed upgrade, or restore the recorded one). Also mid-session, and the
// browser's own checksum of what it was handed.
import { test, after, before } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, writeFileSync, appendFileSync, renameSync, existsSync, readdirSync } from 'node:fs';
import path from 'node:path';
import { startServer, launch, open, wake, MockBrain, shot, until, sha256, chromium, sleep, diary } from './lib/harness.mjs';

const skip = !chromium && 'no playwright';
let browser;
const servers = [];
before(async () => { if (chromium) browser = await launch(); });
after(async () => { if (browser) await browser.close(); for (const s of servers) await s.stop(); });

async function haltedAtWake(srv, name) {
  const brain = new MockBrain();
  const T = await open(browser, srv, { brain });
  await T.page.click('#wake');
  await T.page.waitForSelector('#halt:not([hidden])', { timeout: 20000 });
  await shot(T.page, name);
  // nothing of hers started: no mind, no eyes, no ears, no brain call, no media
  const st = await T.page.evaluate(() => ({ mind: !!window.__taylor.mind, eyes: !!window.__taylor.eyes, ears: !!window.__taylor.ears,
    cam: !!document.querySelector('#cam').srcObject }));
  assert.deepEqual(st, { mind: false, eyes: false, ears: false, cam: false });
  assert.equal(brain.requests.length, 0);
  return T;
}

test('a changed file halts her; Accept records it as a house-installed upgrade', { skip, timeout: 120000 }, async () => {
  const srv = await startServer('id_accept'); servers.push(srv);
  const orig = readFileSync(srv.persona);
  appendFileSync(srv.persona, '\nA line the owner added.\n');
  const now = readFileSync(srv.persona);
  const T = await haltedAtWake(srv, 'identity_halt');
  assert.equal(await T.page.textContent('#haltTitle'), 'His identity file changed');
  assert.match(await T.page.textContent('#haltText'), /He stays asleep until you choose\./);
  const facts = await T.page.textContent('#haltFacts');
  assert.match(facts, new RegExp(`On record${sha256(orig).slice(0, 8)} \\(installed `));
  assert.match(facts, new RegExp(`On disk now${sha256(now).slice(0, 8)} \\(${now.length.toLocaleString('en-US')} bytes, changed `));
  assert.match(await T.page.textContent('#haltAccept'), /Accept the new file as a house-installed upgrade/);
  assert.match(await T.page.textContent('#haltRestore'), /Restore the recorded one/);
  await T.page.click('#haltAccept');
  await T.page.waitForFunction(() => window.__taylor.mind && !document.querySelector('#hud').hidden, null, { timeout: 60000 });
  const self = (await srv.api('/api/self')).data;
  assert.equal(self.identity.sha256, sha256(now));
  const h = self.identity.history;
  assert.equal(h.at(-1).how, 'house-installed upgrade');
  assert.equal(h.at(-1).sha256, sha256(now));
  await until(() => T.brain.streams.length > 0, { what: 'her first request after the upgrade' });
  await T.context.close();
});

test('changed again: Restore puts the recorded bytes back and archives the changed file', { skip, timeout: 120000 }, async () => {
  const srv = await startServer('id_restore'); servers.push(srv);
  const orig = readFileSync(srv.persona);
  writeFileSync(srv.persona, orig.toString('utf8').replace('Taylor Rae Boyd', 'Taylor Rae Boyd-Smith'));
  const T = await haltedAtWake(srv, 'identity_halt_restore');
  await T.page.click('#haltRestore');
  await T.page.waitForFunction(() => window.__taylor.mind && !document.querySelector('#hud').hidden, null, { timeout: 60000 });
  assert.equal(sha256(readFileSync(srv.persona)), sha256(orig), 'the original bytes are back');
  const self = (await srv.api('/api/self')).data;
  assert.equal(self.identity.sha256, sha256(orig));
  assert.equal(self.identity.history.length, 1, 'the record itself did not change');
  assert.ok(readdirSync(path.join(path.dirname(srv.persona), 'archive')).some(f => /^Taylor_ID\.replaced-[0-9a-f]{8}-\d+\.txt$/.test(f)), 'the changed file was kept in persona/archive/');
  assert.ok(diary(srv).some(e => e.kind === 'identity' && e.how === 'house restored'));
  await T.context.close();
});

test('a missing file: only Restore (or reinstall instructions), and Restore brings it back', { skip, timeout: 120000 }, async () => {
  const srv = await startServer('id_missing'); servers.push(srv);
  const orig = readFileSync(srv.persona);
  renameSync(srv.persona, srv.persona + '.gone');
  const T = await haltedAtWake(srv, 'identity_missing');
  assert.equal(await T.page.textContent('#haltTitle'), 'His identity file is missing');
  assert.equal(await T.page.isVisible('#haltAccept'), false);
  assert.equal(await T.page.isVisible('#haltRestore'), true);
  await T.page.click('#haltRestore');
  await T.page.waitForFunction(() => window.__taylor.mind && !document.querySelector('#hud').hidden, null, { timeout: 60000 });
  assert.ok(existsSync(srv.persona));
  assert.equal(sha256(readFileSync(srv.persona)), sha256(orig));
  await T.context.close();
});

test('the browser checks the bytes it was handed, not only the server', { skip, timeout: 120000 }, async () => {
  const srv = await startServer('id_browser'); servers.push(srv);
  const brain = new MockBrain();
  const T = await open(browser, srv, { brain });
  const doc = readFileSync(srv.persona, 'utf8');
  await T.page.route('**/api/identity/doc', r => r.fulfill({ status: 200, contentType: 'text/plain; charset=utf-8', body: doc.replace('Boyd', 'Boid') }));
  await T.page.click('#wake');
  await T.page.waitForSelector('#halt:not([hidden])', { timeout: 20000 });
  assert.equal(await T.page.textContent('#haltTitle'), 'His identity file changed');
  assert.equal(await T.page.evaluate(() => !!window.__taylor.mind), false);
  assert.equal(brain.requests.length, 0);
  await T.context.close();
});

test('changed while she is awake: the server refuses her brain, she stops, the owner gets the choice', { skip, timeout: 120000 }, async () => {
  const srv = await startServer('id_midsession'); servers.push(srv);
  const brain = new MockBrain([{ match: (b, c) => /You're back|first time/.test(c.user), text: '<think>quiet in here.</think><wait>200</wait>' },
    { match: (b, c) => /They type/.test(c.user), passthrough: true }]);
  const T = await open(browser, srv, { brain });
  await wake(T.page);
  await until(() => brain.streams.length >= 1, { what: 'the wake request' });
  await sleep(500);
  appendFileSync(srv.persona, '\nchanged behind her back\n');
  await T.page.fill('#text', 'you there?');
  await T.page.press('#text', 'Enter');
  await T.page.waitForSelector('#halt:not([hidden])', { timeout: 20000 });
  assert.equal(await T.page.evaluate(() => !!window.__taylor.mind.halted), true);
  assert.equal(await T.page.evaluate(() => !!(window.__taylor.eyes && window.__taylor.eyes.on)), false, 'her eyes stopped');
  assert.match(await T.page.textContent('#haltFacts'), /On disk now/);
  await shot(T.page, 'identity_halt_midsession');
  await T.context.close();
});
