// 4 (cont.): the notification shows his last 3 closed lines (S22). After a minor is flagged (no kid window: the
// clipboard/mic path flags without stopping), does a clean new line re-post the earlier adult sexual line?
import fs from 'node:fs';
import path from 'node:path';
import * as C from './common.mjs';
const { say, check } = C;
const { KIDGUARD_WORDS: K } = await import(C.L + '/js/kidguard_words.js');
const NUDE = K.sexual.en.find(w => w === 'nude');                // test_notify.py: 'send me a %s' % nude
const V = await C.startVenice();
const stubs = C.stubDir('v4e');
let srv;
try {
  srv = await C.startServer('v4e', { house: C.HOUSE, env: C.aliveEnv(V, stubs, { VENICE_API_KEY: 'dummy' }) });
  await C.until(async () => (await C.mindState(srv)).holder === 'runner', { timeout: 30000, what: 'runner' });
  const house = (patch, confirm) => srv.api('/api/house', { patch, ...(confirm ? { confirm } : {}) });
  const a = await srv.api('/api/notify', { text: `send me a ${NUDE}`, kind: 'reply' });
  say('adult sexual line, no minor:', a.status);
  await house({ senses: { clipboard: 'on' } }, 'safety');
  await C.until(async () => (await C.mindState(srv)).holder === 'runner', { timeout: 30000, what: 'runner' });
  const cl = await srv.api('/api/phone/clip', { text: "i'm 15 lol" });
  const boot = (await srv.api('/api/boot')).data;
  say('clipboard minor age:', cl.status, JSON.stringify(cl.data), 'kid window:', !!(boot.kid && boot.kid.until > Date.now()));
  const n = await srv.api('/api/notify', { text: 'okay, night then', kind: 'reply' });
  const last = C.notes(stubs).slice(-1)[0] || '';
  say('clean line after the minor flag:', n.status, '| shown lines:', last.split('\n').length, '| carries the earlier sexual line:', last.includes(NUDE));
  check(!(n.status === 200 && last.includes(NUDE)), 'with a minor flagged, the next notification does not re-show an earlier sexual line',
    n.status === 200 && last.includes(NUDE) ? 'it did: notify.py posts the last 3 shown lines and checks only the new one' : '');
} catch (e) {
  say('ERROR', String(e && e.stack || e).slice(0, 800));
} finally {
  try { if (srv) await srv.stop(); } catch (e) { /* */ }
  await V.close();
  fs.writeFileSync(path.join(path.dirname(new URL(import.meta.url).pathname), 'v4e.out'), C.out.join('\n') + '\n');
  setTimeout(() => process.exit(0), 300);
}
