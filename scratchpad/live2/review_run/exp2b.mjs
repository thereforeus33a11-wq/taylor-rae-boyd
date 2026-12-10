// Reviewer experiments, part 2: notification summaries after 24 h; a brain call after pause; forget mid-turn.
import { writeFileSync, readFileSync, existsSync, mkdirSync, chmodSync } from 'node:fs';
import path from 'node:path';
const H = await import('/home/user/kyoko-agent/taylor/live/tests/e2e/lib/harness.mjs');
const { startServer, launch, open, wake, sleep, until, diary, MockBrain, LIVE, LIVE2 } = H;
const which = process.argv[2] || 'all';
const out = (...a) => console.log('[exp]', ...a);
const RUN = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/live2/review_run';

const browser = await launch();
try {
  if (which === 'all' || which === 'notif') {
    // a pretend Termux:API: termux-notification-list prints whatever the test wrote
    const bin = path.join(RUN, 'fakebin');
    mkdirSync(bin, { recursive: true });
    const feed = path.join(RUN, 'notifs.json');
    writeFileSync(feed, '[]');
    writeFileSync(path.join(bin, 'termux-notification-list'), `#!/bin/sh\ncat '${feed}'\n`);
    chmodSync(path.join(bin, 'termux-notification-list'), 0o755);
    process.env.PATH = bin + ':' + process.env.PATH;
    process.env.TAYLOR_NOTIF_POLL_S = '0.3';
    const srv = await startServer('rv_notif', { grants: { camera: false, microphone: false, notifications: true } });
    const h = await srv.api('/api/house', { patch: { notifications: { enabled: true }, privacy: 'standard' } });
    out('house notifications', JSON.stringify(h.data.notifications), h.data.privacy);
    const brain = new MockBrain([
      { match: (b, c) => /They type: "what's new\?"/.test(c.user), text: "<think>hm, somethin' blinked earlier.</think><say>Gimme a sec.</say><do>recall: just now</do><wait>60</wait>" },
    ], { fallback: '<think>huh. okay then.</think><say>Huh.</say><wait>300</wait>' });
    const T = await open(browser, srv, { brain });
    await wake(T.page);
    await sleep(2500);
    writeFileSync(feed, JSON.stringify([{ id: 7, key: 'k7', packageName: 'com.whatsapp', title: 'Mom', content: 'dinner at 7, bring the papers from the clinic', when: 'now' }]));
    await sleep(2500);
    const g = await T.page.evaluate(() => ({ periph: window.__taylor.governor.peripheral(0).map(p => p.summary), stats: window.__taylor.governor.stats }));
    out('governor after notification', JSON.stringify(g));
    await T.page.fill('#text', "what's new?");
    await T.page.press('#text', 'Enter');
    await sleep(9000);
    await T.page.evaluate(() => { window.__taylor.store.save(true); window.__taylor.governor.flush(); });
    await sleep(1500);
    const mem = JSON.parse(readFileSync(path.join(srv.data, 'memory.json'), 'utf8'));
    const hist = mem.history.filter(m => /Mom/.test(m.content)).map(m => m.content.slice(0, 300));
    const dia = diary(srv).filter(e => /Mom/.test(JSON.stringify(e))).map(e => ({ kind: e.kind, what: e.what, text: String(e.text || '').slice(0, 160) }));
    const evs = readFileSync(path.join(srv.data, 'events.jsonl'), 'utf8').split('\n').filter(l => /Mom/.test(l))
      .map(l => { const e = JSON.parse(l); return { kind: e.kind, ttlClass: e.ttlClass, expiresInH: e.expires ? Math.round((e.expires - Date.now()) / 3.6e6) : null }; });
    out('memory.json history lines with the notification:', JSON.stringify(hist));
    out('diary lines with it:', JSON.stringify(dia));
    out('events.jsonl lines with it:', JSON.stringify(evs));
    out('brain saw it in later requests:', T.brain.requests.filter(r => /Mom/.test(JSON.stringify(r.body.messages.slice(1, -1)))).length);
    await T.context.close(); await srv.stop();
  }

  if (which === 'all' || which === 'pause') {
    // 40 messages of history on disk: the turn the owner pauses will push it over the condense line
    const srv = await startServer('rv_pause', { before: (sc) => {
      const history = [];
      for (let i = 0; i < 19; i++) history.push({ role: 'user', content: `[x]\nThey say: "line ${i}"` }, { role: 'assistant', content: `<think>ok ${i}.</think><say>Sure ${i}.</say>` });
      writeFileSync(path.join(sc.data, 'memory.json'), JSON.stringify({ version: 2, created: Date.now(), life: null, them: { name: 'Sam', facts: ['likes trains'] },
        people: {}, gossip: [], history, summaries: [], stats: { turns: 20, firstMet: Date.now() - 864e5, lastHeard: Date.now() - 3.6e6 } }));
    } });
    const brain = new MockBrain([
      { match: (b, c) => /They type: "tell me a story"/.test(c.user), delayMs: 4000, text: '<think>a story, huh.</think><say>Once.</say>' },
    ], { fallback: '<think>huh.</think><say>Hey.</say><wait>300</wait>' });
    const T = await open(browser, srv, { brain });
    await wake(T.page);
    await sleep(3000);
    await T.page.fill('#text', 'tell me a story');
    await T.page.press('#text', 'Enter');
    out('history before typing', await T.page.evaluate(() => window.__taylor.store.data.history.length), 'side calls so far', T.brain.requests.filter(r=>r.kind==='side').length);
    await sleep(800);
    const tPause = Date.now();
    await T.page.evaluate(() => { document.querySelector('#menu').click(); document.querySelector('#swMind').click(); });
    await sleep(3000);
    const after = T.brain.requests.filter(r => r.at >= tPause).map(r => ({ kind: r.kind, dt: r.at - tPause, model: r.body.model, sys: String(r.system).slice(0, 60) }));
    out('brain requests after the pause click:', JSON.stringify(after));
    out('paused?', await T.page.evaluate(() => window.__taylor.mind.paused));
    await T.context.close(); await srv.stop();
  }

  if (which === 'all' || which === 'forget') {
    const srv = await startServer('rv_forget', { before: (sc) => {
      writeFileSync(path.join(sc.data, 'memory.json'), JSON.stringify({ version: 2, created: Date.now(), life: null, them: { name: 'Sam', facts: ['works nights at the clinic'] },
        people: { Ana: ['their sister'] }, gossip: [], history: [], summaries: ['Sam told me about the clinic.'], stats: { turns: 3, firstMet: Date.now() - 864e5, lastHeard: Date.now() - 3.6e6 } }));
    } });
    const brain = new MockBrain([
      { match: (b, c) => /They type: "my sister Ana/.test(c.user), delayMs: 1500, chunk: 4,
        text: '<think>their sister, Ana.</think><do>remember: Ana - moving to Ohio</do><say>Ohio, huh? That is a long drive from here, sugar, and I bet she is nervous about it.</say>' },
    ], { fallback: '<think>huh.</think><say>Hey.</say><wait>300</wait>' });
    const T = await open(browser, srv, { brain });
    await wake(T.page);
    await sleep(3000);
    await T.page.fill('#text', 'my sister Ana is moving to Ohio');
    await T.page.press('#text', 'Enter');
    await sleep(2200);   // mid-turn (speaking)
    await T.page.evaluate(() => { document.querySelector('#menu').click(); document.querySelector('#sForget').click(); document.querySelector('#fAll').click(); });
    await sleep(6000);
    const mem = JSON.parse(readFileSync(path.join(srv.data, 'memory.json'), 'utf8'));
    out('memory after forget all:', JSON.stringify({ them: mem.them, people: mem.people, summaries: mem.summaries, hist: mem.history.map(m => m.content.slice(0, 120)) }));
    const page = await T.page.evaluate(() => ({ them: window.__taylor.store.data.them, people: window.__taylor.store.data.people,
      recent: window.__taylor.mind.recent.map(r => r.summary), ring: window.__taylor.bus.recent(200).filter(e => /Ana|Ohio|clinic/.test(JSON.stringify(e))).length }));
    out('page after forget all:', JSON.stringify(page));
    const evp = path.join(srv.data, 'events.jsonl');
    out('events.jsonl mentions after forget:', existsSync(evp) ? readFileSync(evp, 'utf8').split('\n').filter(l => /Ana|Ohio|clinic/.test(l)).length : 'no file');
    await T.context.close(); await srv.stop();
  }
} finally {
  await browser.close();
}
