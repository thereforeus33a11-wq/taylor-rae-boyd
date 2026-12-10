// Clean: nothing of the old persona left in the app (archives, old data, vendor code and the tests that guard against
// it excepted), nothing of the earlier Taylor (she/her) in the files he runs on, the page talks only to its own
// server, and the start card names him.
import { test, after } from 'node:test';
import assert from 'node:assert/strict';
import { readdirSync, readFileSync, statSync } from 'node:fs';
import path from 'node:path';
import { LIVE, startServer, launch, open, wake, MockBrain, until, chromium, sleep } from './lib/harness.mjs';

// (Central time / America/Chicago left this list: Texas time is his canon now, D13)
const OLD = /Clementine|Jim's|ROUTE_SPOTS|courier|registerFor|blue thing|\bstress\b/i;
// the earlier Taylor's own lines and machinery, checked over the app files only (not tests/, which spell them out)
const OLD_HER = /now what'?s makin' ye say that|FINISHING SCHOOL|chipper-busy|porch-mode|girl knows curfew|RUNS IN HER VOICE|snowcone|THE PROJECT LOG|Wake her|Install as her|ol' Taylor|itchin'/i;
const APP = ['index.html', 'js', 'css', 'persona/Taylor_ID.txt', 'serve.py', 'setup.py', 'README.md'];
// archives and her data, third-party code, and the test files that spell these words out to check they are gone
const SKIP_DIRS = new Set(['persona/archive', 'data', 'vendor', 'tests/unit/life/fixtures', 'node_modules', '.git']);
const SKIP_FILES = new Set(['tests/unit/life/life.test.mjs', 'tests/e2e/clean.e2e.mjs', 'tests/e2e/setup.e2e.mjs',
  'tests/e2e/lib/her_era.json', 'tests/unit/mind/him.test.mjs']);
const TEXT = /\.(js|mjs|cjs|py|html|css|json|md|txt|webmanifest|sh)$/;

function* walk(dir, rel = '') {
  for (const name of readdirSync(dir)) {
    const r = rel ? rel + '/' + name : name;
    if (SKIP_DIRS.has(r)) continue;
    const p = path.join(dir, name);
    const st = statSync(p);
    if (st.isDirectory()) yield* walk(p, r);
    else if (TEXT.test(name) && !SKIP_FILES.has(r)) yield [r, p];
  }
}

test('no old-identity strings anywhere in the app', () => {
  const hits = [];
  let n = 0;
  for (const [r, p] of walk(LIVE)) {
    n++;
    readFileSync(p, 'utf8').split('\n').forEach((line, i) => { if (OLD.test(line)) hits.push(`${r}:${i + 1}: ${line.trim().slice(0, 120)}`); });
  }
  assert.ok(n > 30, `${n} files checked`);
  assert.deepEqual(hits, []);
});

test('nothing of the earlier Taylor in the files he runs on', () => {
  const hits = [];
  let n = 0;
  for (const [r, p] of walk(LIVE)) {
    if (!APP.some(a => r === a || r.startsWith(a + '/'))) continue;
    n++;
    readFileSync(p, 'utf8').split('\n').forEach((line, i) => { if (OLD_HER.test(line)) hits.push(`${r}:${i + 1}: ${line.trim().slice(0, 120)}`); });
  }
  assert.ok(n > 15, `${n} app files checked`);
  assert.deepEqual(hits, []);
});

let browser, srv;
after(async () => { if (browser) await browser.close(); if (srv) await srv.stop(); });

test('the page only talks to its own origin, with his own on-phone voice and ears loading', { skip: !chromium && 'no playwright', timeout: 120000 }, async () => {
  srv = await startServer('clean');
  browser = await launch();
  const brain = new MockBrain([{ text: '<think>quiet in here.</think><say>Hey.</say><wait>200</wait>' }]);
  // default settings: voice and ears made on this phone (their model files come from vendor/)
  const T = await open(browser, srv, { brain, settings: { engine: 'phone', ears: 'phone' }, routeSpeech: false });
  assert.equal((await T.page.textContent('.start-card .sub')).trim(), 'Taylor Rae Boyd');
  assert.equal(await T.page.title(), 'Taylor');
  await wake(T.page);
  await until(() => brain.streams.length >= 1, { what: 'the wake request' });
  await sleep(12000);   // let the voice and ear models load in their workers
  const origin = new URL(srv.url).origin;
  const outside = T.requests.map(r => r.url).filter(u => !u.startsWith(origin + '/') && !/^(data|blob):/.test(u));
  assert.deepEqual(outside, [], 'no request leaves the page origin');
  assert.ok(T.requests.some(r => /\/vendor\//.test(r.url)), 'vendor files came from this server');
  assert.deepEqual(T.errors, []);
});
