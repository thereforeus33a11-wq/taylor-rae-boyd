import { startServer, launch, open, wake, MockBrain, until, sleep, diary } from '/home/user/kyoko-agent/taylor/live/tests/e2e/lib/harness.mjs';
const browser = await launch();
const srv = await startServer('dbg_retired');
const brain = new MockBrain([
  { match: (b, c) => /You're up|first time/.test(c.user), text: '<think>bright screen. fine.</think><wait>200</wait>' },
  { match: (b, c) => c.user.includes('They type: "you\'ve changed"'), delayMs: 600,
    text: "<feel>smug 0.4</feel><think>changed from what. they don't get a vote.</think><say>Everybody does. Keep up.</say><wait>200</wait>" },
], { fallback: '<think>ok then.</think><wait>200</wait>' });
const T = await open(browser, srv, { brain });
await wake(T.page);
await until(() => brain.streams.length >= 1);
await sleep(500);
await T.page.fill('#text', "you've changed");
await T.page.press('#text', 'Enter');
await sleep(6000);
console.log('speech', JSON.stringify(T.speech.map(s => s.text)));
console.log('users', JSON.stringify(brain.streams.map(s => s.user.slice(-200))));
console.log('diary', JSON.stringify(diary(srv).filter(e => e.kind === 'trace').slice(-2), null, 0).slice(0, 3000));
console.log('errors', T.errors);
await browser.close(); await srv.stop();
