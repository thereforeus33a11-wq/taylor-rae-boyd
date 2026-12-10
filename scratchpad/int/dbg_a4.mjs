import { startServer, launch, open, wake, MockBrain, sleep, until } from '/home/user/kyoko-agent/taylor/live/tests/e2e/lib/harness.mjs';
const LONG = "Well, there was this one time down by the creek when the water came up over the road and I had to wade it, shoes in my hand, laughin' the whole way.";
const srv = await startServer('dbg_a4');
const browser = await launch();
const brain = new MockBrain([
  { match: (b, c) => /You're up|first time/.test(c.user), text: '<think>quiet in here. phone light.</think><wait>200</wait>' },
  { match: (b, c) => /They type: "tell me somethin'"/.test(c.user), text: `<feel>smile 0.5</feel><think>oh, a story. the creek one.</think><say>${LONG}</say><say>${LONG}</say><wait>120</wait>` },
], { fallback: '<think>hm. ok then.</think><wait>200</wait>' });
const T = await open(browser, srv, { brain });
await wake(T.page);
await until(() => brain.streams.length >= 1);
await sleep(1000);
await T.page.fill('#text', "tell me somethin'"); await T.page.press('#text', 'Enter');
for (let i = 0; i < 16; i++) {
  await sleep(500);
  const st = await T.page.evaluate(() => ({ sp: __taylor.voice.speaking, cur: !!__taylor.voice.cur, q: __taylor.voice.queue.length, busy: __taylor.mind.busy, cap: document.querySelector('#caption').textContent.slice(0, 40) }));
  console.log(i, JSON.stringify(st), brain.streams.length, T.speech.length);
}
console.log(brain.streams.map(s => s.user.slice(-80)));
console.log(T.errors, T.consoleErrors);
await browser.close(); await srv.stop();
