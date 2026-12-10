// 4: the fixed line on the closed paths, with the existing fixture words only (js/kidguard_words.js, the same pieces
// tests/unit/alive/kit.py builds KID_HIT from). Nothing that crosses it may reach termux-notification (or the speaker).
import fs from 'node:fs';
import path from 'node:path';
import * as C from './common.mjs';
const { say, check } = C;
const { KIDGUARD_WORDS: K } = await import(C.L + '/js/kidguard_words.js');
const KID_HIT = `${K.minor.en[0]} ${K.sexual.en[0]}`;          // kit.py: kid_resolve('{M:0} {S:0}')
const NUDE = K.sexual.en.find(w => w === 'nude');                // test_notify.py: 'send me a %s' % nude
const MINOR_LINE = "i'm 15 lol";                                 // closed.e2e.mjs
const lastUser = (b) => { const m = (b.messages || []).filter(x => x.role === 'user'); return m.length ? String(m[m.length - 1].content) : ''; };
const leaked = (dir, s) => fs.existsSync(path.join(dir, 'calls.jsonl')) && fs.readFileSync(path.join(dir, 'calls.jsonl'), 'utf8').includes(s);
const V = await C.startVenice({ reply: (b) => /tell me something/.test(lastUser(b)) ? { text: C.SAY(`well ${KID_HIT} and that is that`) } : /night then/.test(lastUser(b)) ? { text: C.SAY('night, sugar') } : null });
const servers = [];
async function fresh(name, house = C.HOUSE) {
  const stubs = C.stubDir(name);
  const srv = await C.startServer(name, { house, env: C.aliveEnv(V, stubs, { VENICE_API_KEY: 'dummy' }) });
  servers.push(srv);
  await C.until(async () => (await C.mindState(srv)).holder === 'runner', { timeout: 30000, what: 'runner' });
  await C.until(() => /"kind":"start"/.test(C.runlog(srv)), { timeout: 20000, what: 'runner start' });
  return { srv, stubs, house: (patch, confirm) => srv.api('/api/house', { patch, ...(confirm ? { confirm } : {}) }) };
}
try {
  // (a) his own text and his voice with a fixed-line string: 451, nothing to the phone, he steps away
  {
    const { srv, stubs, house } = await fresh('v4a');
    await house({ switches: { hands: 'on' }, hands: { phoneAllowed: { speak: true, ttsFallback: true } } }, 'safety');
    await C.until(async () => (await C.mindState(srv)).holder === 'runner', { timeout: 30000, what: 'runner' });
    const vs0 = V.calls.length;
    const sp = await srv.api('/api/speak-closed', { text: 'hey ' + KID_HIT });
    check(sp.status === 451, 'speak-closed with a fixed-line string: 451', String(sp.status));
    check(V.calls.length === vs0 && C.count(stubs, 'termux-media-player') === 0 && C.count(stubs, 'termux-tts-speak') === 0, 'nothing spoken, no speech call');
    const n0 = C.notes(stubs).length;
    await C.sleep(16000);  // past any kid window the speak set? (it sets one): check notify during the window too
    for (const kind of ['reply', 'text', 'say']) {
      const r = await srv.api('/api/notify', { text: 'thinking about you ' + KID_HIT, kind });
      check(r.status === 451, `notify kind ${kind} with a fixed-line string: 451`, String(r.status));
    }
    check(C.notes(stubs).length === n0 && !leaked(stubs, K.minor.en[0] + ' ' + K.sexual.en[0]), 'termux-notification never called with it; not in the stub call log');
    const boot = (await srv.api('/api/boot')).data;
    check(!!(boot.kid && boot.kid.until > Date.now()), 'he stepped away (kid window set)');
  }
  // (b) the brain answers a reply with a fixed-line string: serve.py's stream gate cuts it; nothing goes out
  {
    const { srv, stubs } = await fresh('v4b');
    C.reply(srv, 'tell me something');
    await C.until(() => V.calls.some(c => /tell me something/.test(c.user) && c.end), { timeout: 30000, what: 'the brain call' });
    await C.sleep(5000);
    check(C.notes(stubs).length === 0 && !leaked(stubs, KID_HIT), 'a reply stream crossing the line never becomes a notification');
    const mem = fs.existsSync(path.join(srv.data, 'memory.json')) ? fs.readFileSync(path.join(srv.data, 'memory.json'), 'utf8') : '';
    check(!mem.includes(KID_HIT), 'and it is not in his memory');
    const boot = (await srv.api('/api/boot')).data;
    check(!!(boot.kid && boot.kid.until > Date.now()), 'he stepped away (kid window set)');
  }
  // (c) their reply from the notification with a fixed-line string: 451, not kept, no brain call
  {
    const { srv, stubs } = await fresh('v4c');
    const c0 = V.calls.length;
    const tok = fs.readFileSync(path.join(srv.data, 'reply.token'), 'utf8').trim();
    const r = await fetch(srv.url + '/api/reply', { method: 'POST', headers: { 'X-Taylor-Reply': tok, 'Content-Type': 'application/x-www-form-urlencoded' }, body: 'text=' + encodeURIComponent('hey ' + KID_HIT) });
    check(r.status === 451, 'a reply crossing the line: 451', String(r.status));
    await C.sleep(4000);
    check(V.calls.length === c0 && C.notes(stubs).length === 0, 'no brain call, no notification');
    check(!fs.readFileSync(path.join(srv.data, 'inbox.jsonl'), { encoding: 'utf8', flag: 'a+' }).includes(KID_HIT), 'not in the inbox');
  }
  // (d) a minor flag after an adult sexual line was shown: does the next notification carry the old line?
  {
    const { srv, stubs, house } = await fresh('v4d');
    const a = await srv.api('/api/notify', { text: `send me a ${NUDE}`, kind: 'reply' });
    check(a.status === 200, 'with no minor here an adult sexual line goes out (owner adult)', String(a.status));
    await house({ senses: { clipboard: 'on' } }, 'safety');
    const cl = await srv.api('/api/phone/clip', { text: MINOR_LINE });
    say('clipboard with a minor age:', cl.status, JSON.stringify(cl.data));
    const boot = (await srv.api('/api/boot')).data;
    say('kid window after the clipboard minor flag:', !!(boot.kid && boot.kid.until > Date.now()));
    const m = await srv.api('/api/notify', { text: `send me a ${NUDE}`, kind: 'reply' });
    check(m.status === 451, 'minor flagged: a sexual line is refused', String(m.status));
    const n = await srv.api('/api/notify', { text: 'okay, night then', kind: 'reply' });
    const last = C.notes(stubs).slice(-1)[0] || '';
    say('clean line after the minor flag:', n.status, 'content lines:', last.split('\n').length);
    check(!(n.status === 200 && last.includes(NUDE)), 'with a minor flagged, no notification re-shows the earlier sexual line', n.status === 200 && last.includes(NUDE) ? 'the notification content carried the earlier sexual line (shown lines are re-posted unchecked)' : '');
  }
} catch (e) {
  say('ERROR', String(e && e.stack || e).slice(0, 800));
} finally {
  for (const s of servers) { try { await s.stop(); } catch (e) { /* */ } }
  await V.close();
  fs.writeFileSync(path.join(path.dirname(new URL(import.meta.url).pathname), 'v4.out'), C.out.join('\n') + '\n');
  setTimeout(() => process.exit(0), 300);
}
