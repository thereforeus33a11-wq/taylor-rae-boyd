// His own initiative on a fake clock (page.clock). The page runs in Pacific/Auckland (timezoneId set explicitly): the
// head and the house quiet hours run on the phone clock, his day part and energy on Texas time. Three hours of an
// afternoon stay under the caps with itch brackets and body-only idle beats; no project itch (retired), no ledger
// price itch without an open position; quiet hours and a hidden page start nothing at all.
import { test, after, before } from 'node:test';
import assert from 'node:assert/strict';
import { startServer, launch, open, wake, MockBrain, until, chromium, sleep, diary } from './lib/harness.mjs';
import { BUDGET } from '../../js/config.js';
import { texasClock } from '../../js/life.js';

const skip = !chromium && 'no playwright';
const TZ = 'Pacific/Auckland';
// 2:00 PM in Auckland (NZDT, UTC+13) on Sat Dec 5 2026; 11:00 PM on Fri Dec 4
const DAY = new Date('2026-12-05T01:00:00Z');
const NIGHT = new Date('2026-12-04T10:00:00Z');
let browser;
const servers = [];
before(async () => { if (chromium) browser = await launch(); });
after(async () => { if (browser) await browser.close(); for (const s of servers) await s.stop(); });

// everything after the wake request that nobody asked for (her itches and her follow-ups)
const own = (brain) => brain.streams.slice(1).filter(s => !/They (type|say):/.test(s.user));

async function run(T, minutes, { step = 60 } = {}) {
  for (let i = 0; i < minutes * 60 / step; i++) {
    await T.page.clock.fastForward(step * 1000);
    await sleep(15);
    if (await T.page.evaluate(() => window.__taylor.mind.busy || window.__taylor.voice.speaking)) {
      await T.page.waitForFunction(() => !window.__taylor.mind.busy && !window.__taylor.voice.speaking, null, { timeout: 20000 }).catch(() => {});
    }
  }
}

test('three hours of a quiet afternoon: under the caps, itch brackets, idle beats without requests', { skip, timeout: 300000 }, async () => {
  const srv = await startServer('spont_day'); servers.push(srv);
  // (MIND1) a different thought each turn: the same thought word for word again is a repeat the voice check cuts, and
  // a thought left mostly cut gets one more try of the same request (keep-best), which would count as a second request
  const AFTERNOON = ['sun on the floor.', 'that rail needs redoing.', 'nothing on the auction feed.', 'this hem has been bugging me all day.',
    'somebody should press these slacks.', 'dying for a cold coke.', 'the pearl snaps can wait.', 'I could reorganize the boots.'];
  let k = 0;
  const brain = new MockBrain([() => ({ keep: true, text: `<think>slow afternoon. ${AFTERNOON[k++ % AFTERNOON.length]}</think><wait>900</wait>` })],
    { fallback: "<think>slow afternoon. sun on the floor.</think><wait>900</wait>" });
  const T = await open(browser, srv, { brain, timezoneId: TZ, clock: { time: DAY } });
  await wake(T.page);
  // the scheduler's own draws on a fixed seed: a run of idle draws can't leave three hours without an itch by luck
  await T.page.evaluate(() => { let s = 7; window.__taylor.mind.spont.rand = () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; }; });
  const w = await until(() => brain.streams[0], { what: 'the wake request' });
  assert.match(w.user, /^\[Sat Dec 5 · 2:0\d PM · /, 'the head runs on the phone clock (Auckland)');
  assert.equal(texasClock(DAY.getTime()).daypart, 'evening', '7 PM Friday in Texas');
  const daypart = await T.page.evaluate(() => window.__taylor.life.snapshot(Date.now()));
  assert.equal(daypart.daypart, 'evening', 'his day part is Texas time');
  assert.equal(daypart.phoneDaypart, 'midday', "the phone's is Auckland's");
  await sleep(500);
  const t0 = await T.page.evaluate(() => Date.now());
  await run(T, 180);
  const reqs = own(brain);
  const at = await T.page.evaluate(() => Date.now());
  assert.ok(at - t0 >= 3 * 3600e3 - 60e3, 'three hours went by on her clock');
  // her own turns: never more than the cap in any hour (alone, so the alone cap)
  const times = await T.page.evaluate(() => (window.__taylor.mind.budget.t.spont || []).slice());
  const d = diary(srv).filter(e => e.kind === 'spont');
  const asked = d.filter(e => e.bracket);
  const beats = d.filter(e => !e.bracket);
  for (const e of asked) assert.ok(reqs.some(r => r.user.includes(e.bracket)), `the itch went out: ${e.bracket}`);
  const itchReqs = reqs.filter(r => asked.some(e => r.user.includes(e.bracket)));
  assert.equal(itchReqs.length, asked.length, 'one request per itch, none for body-only beats');
  assert.ok(reqs.length >= 1, 'he did something on his own');
  assert.ok(reqs.length <= 3 * BUDGET.spontPerHour, `${reqs.length} own turns in three hours`);
  for (const r of reqs) assert.match(r.user, /\[(?:Quiet|Itch|You want|The want's|It's been|Your memory log|Something at the edge|New in your body|New on you)/, r.user.slice(0, 300));
  for (const r of reqs) {
    assert.doesNotMatch(r.user, /project|big question|finishing school/i, 'the project itch is retired');
    assert.doesNotMatch(r.user, /check a price you're holding/, 'no ledger itch without an open position');
  }
  // (verify fix) an itch is worded as his own want now, with no "Itch:" label
  assert.ok(reqs.some(r => /\[(?:Quiet\. )?You want|\[The want's|and you want/.test(r.user)), 'itch brackets present');
  // the caps hold on her clock: no rolling hour holds more own turns than the alone cap allows
  const ownAt = asked.map(e => Date.parse(e.at));
  for (const t of ownAt) {
    const n = ownAt.filter(x => x >= t && x < t + 3600e3).length;
    assert.ok(n <= BUDGET.spontPerHourAlone, `${n} own turns in the hour from ${new Date(t).toISOString()} (alone cap ${BUDGET.spontPerHourAlone})`);
  }
  const usage = await T.page.evaluate(() => window.__taylor.mind.budget.usage());
  assert.ok(usage.spontHour <= BUDGET.spontPerHour);
  console.log(`own turns ${reqs.length}, body-only beats ${beats.length}, spont usage ${JSON.stringify(usage)}, budget times ${times.length}`);
  await T.context.close();
});

test('quiet hours: he starts nothing for three hours', { skip, timeout: 300000 }, async () => {
  const srv = await startServer('spont_quiet', { house: { quietHours: { on: true, start: '22:00', end: '07:00' }, privacy: 'light', notifications: { enabled: false } } });
  servers.push(srv);
  const brain = new MockBrain([], { fallback: "<think>late. quiet house.</think><wait>900</wait>" });
  const T = await open(browser, srv, { brain, timezoneId: TZ, clock: { time: NIGHT } });
  await wake(T.page);
  await until(() => brain.streams[0], { what: 'the wake request' });
  assert.match(brain.streams[0].user, /^\[Fri Dec 4 · 11:0\d PM · /);
  await sleep(500);
  assert.equal(await T.page.evaluate(() => window.__taylor.mind.spont.off()), 'quiet hours');
  await run(T, 180);
  assert.equal(own(brain).length, 0, 'no spontaneous request in quiet hours');
  await T.context.close();
});

test('a hidden page: he starts nothing', { skip, timeout: 300000 }, async () => {
  const srv = await startServer('spont_hidden'); servers.push(srv);
  const brain = new MockBrain([], { fallback: "<think>slow afternoon.</think><wait>900</wait>" });
  const T = await open(browser, srv, { brain, timezoneId: TZ, clock: { time: DAY } });
  await wake(T.page);
  await until(() => brain.streams[0], { what: 'the wake request' });
  await sleep(500);
  await T.page.evaluate(() => {
    Object.defineProperty(document, 'visibilityState', { configurable: true, get: () => 'hidden' });
    Object.defineProperty(document, 'hidden', { configurable: true, get: () => true });
    document.dispatchEvent(new Event('visibilitychange'));
  });
  await run(T, 120);
  assert.equal(own(brain).length, 0, 'no spontaneous request while hidden');
  await T.context.close();
});
