// 7: sensor polls at the defaults, in real time (no scale), the phone still on a table and the app closed (the runner
// holds him): S1 all defaults; S2 the same with battery and heat switched off (does anything still read the battery?).
import fs from 'node:fs';
import path from 'node:path';
import * as C from './common.mjs';
const { say, check } = C;
const WIN = Number(process.env.WIN_S || 330) * 1000;
const V = await C.startVenice();
const rd = (name, vals) => JSON.stringify({ [name]: { values: vals } });
const still = [...Array(6)].map((_, i) => rd('LSM6DSO Accelerometer', [0.01, 0.02 + i * 0.001, 9.81]) + rd('TCS3701 Light', [120]) + rd('TCS3701 Proximity', [5])).join('\n');
const servers = [];
async function run(name, house) {
  const stubs = C.stubDir(name);
  fs.writeFileSync(path.join(stubs, 'termux-sensor.json'), JSON.stringify({ stdout: still }));
  const srv = await C.startServer(name, { house, env: C.aliveEnv(V, stubs, { VENICE_API_KEY: 'dummy', TAYLOR_NO_SENSES: null }) });
  servers.push(srv);
  await C.until(async () => (await C.mindState(srv)).holder === 'runner', { timeout: 30000, what: 'runner' });
  const t0 = Date.now();
  await C.sleep(WIN);
  const cs = C.calls(stubs).filter(c => c.at * 1000 >= t0 - 2000);
  const by = {};
  for (const c of cs) { const k = c.cmd + (c.cmd === 'termux-sensor' ? ' ' + c.args.slice(0, 2).join(' ') : ''); (by[k] = by[k] || []).push(Math.round(c.at * 1000 - t0) / 1000); }
  return { by, secs: (Date.now() - t0) / 1000 };
}
try {
  const [S1, S2] = await Promise.all([
    run('v5def', C.HOUSE),
    run('v5nobatt', { ...C.HOUSE, senses: { battery: 'off', heat: 'off' } }),
  ]);
  say('S1 defaults over', S1.secs, 's:', JSON.stringify(S1.by));
  say('S2 battery+heat off over', S2.secs, 's:', JSON.stringify(S2.by));
  const nb = (S2.by['termux-battery-status'] || []).length;
  check(nb === 0, 'battery and heat off: termux-battery-status never runs with the app closed', `${nb} call(s) at ${JSON.stringify(S2.by['termux-battery-status'] || [])} s`);
} catch (e) {
  say('ERROR', String(e && e.stack || e).slice(0, 800));
} finally {
  for (const s of servers) { try { await s.stop(); } catch (e) { /* */ } }
  await V.close();
  fs.writeFileSync(path.join(path.dirname(new URL(import.meta.url).pathname), 'v5.out'), C.out.join('\n') + '\n');
  setTimeout(() => process.exit(0), 300);
}
