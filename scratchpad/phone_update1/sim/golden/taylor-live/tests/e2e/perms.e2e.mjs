// His permissions page (A5): the sheet lists every row the house has, in its order, each with its state chip; Check
// again re-probes (a newer Node shows granted at once); "I did this" is kept in data/perms.json and shown as "granted
// (you said)"; nothing is built with innerHTML: a version string or any field carrying markup shows as plain text and
// no element is made from it.
import { test, after, before } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { startServer, launch, open, wake, until, chromium, LIVE, LIVE2, HOUSE, MockBrain } from './lib/harness.mjs';
import { startVenice } from './lib/venice.mjs';

const skip = (!chromium && 'no playwright') || (!(process.env.PATH || '').includes('tests/stubs/bin') && 'the stub Termux:API set is not on PATH (tests/run.sh puts it there)');
let browser;
const servers = [], venices = [];
before(async () => { if (chromium && !skip) browser = await launch(); });
after(async () => { if (browser) await browser.close(); for (const s of servers) await s.stop(); for (const v of venices) await v.close(); });

const MARK = '<b id="permsmark">x</b>';
function fakeNode(dir, version) {
  fs.mkdirSync(dir, { recursive: true });
  fs.writeFileSync(path.join(dir, 'node'), `#!/bin/sh\nprintf '%s\\n' '${version}'\n`, { mode: 0o755 });
}
const chips = (page) => page.$$eval('#permsList .perm-row', rows => rows.map(r => ({ id: r.dataset.id,
  chip: r.querySelector('.perm-chip').textContent, text: r.textContent, did: [...r.querySelectorAll('button')].some(b => b.textContent === 'I did this') })));

test('his permissions: every row and its chip; Check again re-probes; I did this persists; markup stays text', { skip, timeout: 180000 }, async () => {
  const base = path.join(LIVE2, 'testdata', 'stubs-e2e', `perms-${Date.now().toString(36)}-${process.pid}`);
  const stubs = path.join(base, 'stubs'), nodeDir = path.join(base, 'bin');
  fs.mkdirSync(stubs, { recursive: true });
  fakeNode(nodeDir, `v18.0.0${MARK}`);
  // any brain call serve.py makes goes to the pretend Venice on this machine, never out
  const V = await startVenice();
  venices.push(V);
  const srv = await startServer('perms', { house: HOUSE,
    env: { TAYLOR_STUB_DIR: stubs, TAYLOR_PROBE_TIMEOUT_S: '2', PATH: `${nodeDir}:${process.env.PATH}`, TAYLOR_TEST_VENICE_URL: V.url } });
  servers.push(srv);
  const items = (await srv.api('/api/permissions')).data.items;
  assert.ok(items.length >= 20, `${items.length} rows`);

  const T = await open(browser, srv, { brain: new MockBrain() });
  await wake(T.page);
  await T.page.click('#menu');
  await T.page.click('#sPerms');
  await T.page.waitForSelector('#perms:not([hidden])');
  await until(async () => (await chips(T.page)).length === items.length, { timeout: 15000, what: 'every row' });
  // every row, in the house's order, with its state chip
  const rows = await chips(T.page);
  assert.deepEqual(rows.map(r => r.id), items.map(i => i.id));
  for (const [i, r] of rows.entries()) {
    const want = items[i].confirmed && items[i].state === 'granted' ? 'granted (you said)' : items[i].state;
    assert.equal(r.chip, want, r.id);
    assert.ok(['granted', 'missing', 'off', 'granted (you said)'].includes(r.chip), r.chip);
  }
  // the groups are headings
  assert.deepEqual(await T.page.$$eval('#permsList h3.perm-group', hs => hs.map(h => h.textContent)), [...new Set(items.map(i => i.group))]);
  // an old Node (and its markup) is a missing row with the version as plain text; no element was made from it
  const node = rows.find(r => r.id === 'node');
  assert.equal(node.chip, 'missing');
  assert.ok(node.text.includes(`v18.0.0${MARK}`), node.text);
  assert.equal(await T.page.$('#permsmark'), null);

  // Check again: the house probes again (a newer Node now shows granted)
  fakeNode(nodeDir, 'v22.11.0');
  const before0 = fs.existsSync(path.join(stubs, 'calls.jsonl')) ? fs.readFileSync(path.join(stubs, 'calls.jsonl'), 'utf8').split('\n').length : 0;
  await T.page.click('#permsCheck');
  await until(async () => (await chips(T.page)).find(r => r.id === 'node').chip === 'granted', { timeout: 15000, what: 'node granted after Check again' });
  assert.ok((await chips(T.page)).find(r => r.id === 'node').text.includes('v22.11.0'));
  const after0 = fs.readFileSync(path.join(stubs, 'calls.jsonl'), 'utf8').split('\n').length;
  assert.ok(after0 > before0, 'the Termux:API commands were asked again');
  assert.equal(await T.page.textContent('#permsNote'), '');

  // I did this: kept by the house, shown as "granted (you said)", and still so when the sheet opens again
  const did = (await chips(T.page)).find(r => r.did);
  assert.ok(did, 'a row the owner can confirm');
  await T.page.click(`#permsList .perm-row[data-id="${did.id}"] button:text-is("I did this")`);
  await until(async () => (await chips(T.page)).find(r => r.id === did.id).chip === 'granted (you said)', { timeout: 10000, what: 'the row confirmed' });
  assert.ok(Number.isFinite(JSON.parse(fs.readFileSync(path.join(srv.data, 'perms.json'), 'utf8')).confirmed[did.id]));
  await T.page.click('#permsClose');
  assert.equal(await T.page.isHidden('#perms'), true);
  await T.page.click('#sPerms').catch(async () => { await T.page.click('#menu'); await T.page.click('#sPerms'); });
  await until(async () => { const r = (await chips(T.page)).find(x => x.id === did.id); return r && r.chip === 'granted (you said)'; }, { timeout: 10000, what: 'still confirmed' });
  assert.ok(!(await chips(T.page)).find(r => r.id === did.id).did, 'no second "I did this"');

  // markup in any field the house sends stays text: a DOM scan finds no element made from it
  await T.page.click('#permsClose');
  const evil = (s) => `${s}<img id="permsmark2" src="x" onerror="window.__pwned=1">${MARK.replace('permsmark', 'permsmark3')}`;
  await T.page.route('**/api/permissions', route => route.fulfill({ status: 200, contentType: 'application/json',
    body: JSON.stringify({ items: [{ id: 'x1', group: evil('Basics'), name: evil('Termux'), gives: evil('gives'), state: 'missing', detail: evil('detail'),
      fix: evil('pkg install x'), fixKind: 'command', confirm: true, confirmed: false },
    { id: 'x2', group: evil('Senses'), name: evil('Place'), gives: evil('PLACE'), state: 'off', detail: evil('d'), fix: evil('Android Settings'), fixKind: 'android' }] }) }));
  await T.page.click('#sPerms').catch(async () => { await T.page.click('#menu'); await T.page.click('#sPerms'); });
  await until(async () => (await chips(T.page)).length === 2, { timeout: 10000, what: 'the two rows' });
  const scan = await T.page.evaluate(() => ({ els: document.querySelectorAll('#permsmark2, #permsmark3, #perms img, #perms b').length,
    pwned: !!window.__pwned, text: document.querySelector('#permsList').textContent }));
  assert.equal(scan.els, 0);
  assert.equal(scan.pwned, false);
  assert.ok(scan.text.includes('<img id="permsmark2"'));
  // and the module itself never reaches for innerHTML
  const code = fs.readFileSync(path.join(LIVE, 'js', 'perms.js'), 'utf8').replace(/\/\*[\s\S]*?\*\//g, '').replace(/^\s*\/\/.*$/gm, '').replace(/\s\/\/ .*$/gm, '');
  assert.ok(!/innerHTML|outerHTML|insertAdjacentHTML|document\.write/.test(code));
  assert.deepEqual(T.errors, []);
  await T.context.close();
});
