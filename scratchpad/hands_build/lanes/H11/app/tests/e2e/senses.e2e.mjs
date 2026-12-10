// What he feels through the phone (A3), end to end: serve.py's senses thread reads the stub Termux:API sensors while the
// page holds him, and the facts reach his next brain call as brackets. The phone sits still, then moves: "[Phone: they
// picked you up.]" is in the next request; the battery runs hot: an earned turn of its own with "[Phone: really hot,
// 45 C.]"; the room going dark is a fact; place is off, so termux-location is never run.
// TAYLOR_SENSE_SCALE=0.01 (test-only) makes the senses' minutes into fractions of a second.
import { test, after, before } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { startServer, launch, open, wake, until, sleep, chromium, LIVE2, HOUSE, MockBrain } from './lib/harness.mjs';
import { startVenice, aliveEnv } from './lib/venice.mjs';

const skip = (!chromium && 'no playwright') || (!(process.env.PATH || '').includes('tests/stubs/bin') && 'the stub Termux:API set is not on PATH (tests/run.sh puts it there)');
let browser;
const servers = [], venices = [];
before(async () => { if (chromium && !skip) browser = await launch(); });
after(async () => { if (browser) await browser.close(); for (const s of servers) await s.stop(); for (const v of venices) await v.close(); });

const stubDir = (name) => { const d = path.join(LIVE2, 'testdata', 'stubs-e2e', `${name}-${Date.now().toString(36)}-${process.pid}`); fs.mkdirSync(d, { recursive: true }); return d; };
const calls = (dir) => { try { return fs.readFileSync(path.join(dir, 'calls.jsonl'), 'utf8').split('\n').filter(Boolean).map(l => JSON.parse(l)); } catch (e) { return []; } };
// one termux-sensor burst as the phone prints it: six readings of each sensor, back to back
function burst(acc, lux = 500, cm = 5) {
  let out = '';
  for (const a of acc) out += JSON.stringify({ 'LSM6DSO Accelerometer': { values: a } }) + '\n';
  for (let i = 0; i < 6; i++) out += JSON.stringify({ 'TCS3701 Light': { values: [lux] } }) + '\n';
  for (let i = 0; i < 6; i++) out += JSON.stringify({ 'TCS3701 Proximity': { values: [cm] } }) + '\n';
  return out;
}
const STILL_UP = Array.from({ length: 6 }, () => [0.01, 0.02, 9.81]);
const MOVING = [[0, 0, 9.8], [0.3, 0, 11.5], [0, 0.2, 8.2], [0, 0, 11.0], [0.2, 0, 8.5], [0, 0, 11.2]];
const battery = (t) => ({ stdout: JSON.stringify({ health: 'GOOD', percentage: 80, plugged: 'UNPLUGGED', status: 'DISCHARGING', temperature: t, current: -300000 }) });
const answer = (dir, cmd, v) => fs.writeFileSync(path.join(dir, cmd + '.json'), JSON.stringify(v));

test('the stub phone: picked up is in the next bracket, heat earns a turn, the room going dark is a fact, place off never runs termux-location', { skip, timeout: 180000 }, async () => {
  const V = await startVenice();
  venices.push(V);
  const stubs = stubDir('senses');
  answer(stubs, 'termux-sensor', { stdout: burst(STILL_UP) });
  answer(stubs, 'termux-battery-status', battery(30.5));
  const srv = await startServer('senses', { house: HOUSE,
    env: aliveEnv(V, stubs, { TAYLOR_NO_RUNNER: '1', TAYLOR_NO_SENSES: null, TAYLOR_SENSE_SCALE: '0.01' }) });
  servers.push(srv);
  const brain = new MockBrain();
  const T = await open(browser, srv, { brain });
  await wake(T.page);
  const idle = () => T.page.evaluate(() => !window.__taylor.mind.busy && !(window.__taylor.voice && window.__taylor.voice.speaking));
  await until(async () => brain.streams.length >= 1 && await idle(), { timeout: 30000, what: 'his first turn' });
  // the senses ran while the page held him (the stub was asked), and the first light reading is a fact he has
  await until(() => calls(stubs).filter(c => c.cmd === 'termux-sensor').length >= 2, { timeout: 10000, what: 'a sensor burst' });
  assert.ok(calls(stubs).some(c => c.cmd === 'termux-battery-status'));

  // heat: an earned turn on its own (nobody typed anything)
  const n0 = brain.streams.length;
  answer(stubs, 'termux-battery-status', battery(45.2));
  await until(() => brain.streams.slice(n0).some(r => r.user.includes('[Phone: really hot, 45 C.]')), { timeout: 15000, what: 'the heat turn' });
  const heat = brain.streams.slice(n0).find(r => r.user.includes('[Phone: really hot, 45 C.]'));
  assert.ok(!/They (type|say):/.test(heat.user), 'the heat turn came with nothing typed');
  await until(idle, { timeout: 15000, what: 'the heat turn to end' });

  // picked up after a long sit (still over "20 minutes", scaled: an earned fact), then moving; the fact reaches his next
  // brain call as its own line
  const firstBurst = calls(stubs).find(c => c.cmd === 'termux-sensor').at * 1000;
  await until(() => Date.now() - firstBurst >= 14000, { timeout: 20000, every: 200, what: 'a long sit' });
  const n1 = brain.streams.length;
  answer(stubs, 'termux-sensor', { stdout: burst(MOVING) });
  await sleep(2500);
  await T.page.fill('#text', 'hey, you awake?');
  await T.page.press('#text', 'Enter');
  try {
    await until(() => brain.streams.slice(n1).some(r => r.user.includes('[Phone: they picked you up.]')), { timeout: 15000, what: 'the pickup in his bracket' });
  } catch (e) {
    let ev = ''; try { ev = fs.readFileSync(path.join(srv.data, 'events.jsonl'), 'utf8').split('\n').filter(l => /phone\./.test(l)).map(l => JSON.parse(l).kind).join(','); } catch (x) { ev = String(x); }
    throw new Error(e.message + ' | events: ' + ev + ' | sent: ' + JSON.stringify(brain.streams.slice(n1).map(r => r.user.slice(0, 600))) + ' | stub: ' + calls(stubs).filter(c => c.cmd === 'termux-sensor').length);
  }
  // the head bracket of that next call has it too (his phone facts, at most 2, under 20 minutes old)
  assert.match(brain.streams.slice(n1).find(r => r.user.includes('[Phone: they picked you up.]')).user, /phone: [^\]]*they picked you up/);
  // light: the room goes dark (3 lux); the next call has it, as its own line when it caught his attention, else in the
  // head bracket's phone facts
  await until(idle, { timeout: 15000, what: 'that turn to end' });
  const n2 = brain.streams.length;
  answer(stubs, 'termux-sensor', { stdout: burst(STILL_UP, 3, 5) });
  await sleep(2500);
  await T.page.fill('#text', 'lights off');
  await T.page.press('#text', 'Enter');
  await until(() => brain.streams.length > n2, { timeout: 15000, what: 'the next call' });
  assert.match(brain.streams[n2].user, /\[Phone: dark around you\.\]|phone: [^\]]*dark around you/);

  // place is off by default: termux-location never ran
  assert.equal(calls(stubs).filter(c => c.cmd === 'termux-location').length, 0);
  // camera and mic are the runner's only (and off by default): never run for the open page
  assert.equal(calls(stubs).filter(c => c.cmd === 'termux-camera-photo' || c.cmd === 'termux-microphone-record').length, 0);
  assert.deepEqual(T.errors, []);
  await T.context.close();
});
