// 3: the owner's switches on the closed paths: each sense switch off means that sensor is never polled (stub call log);
// pause stops thinking, texting and sensing; Safety (handsLimits, quiet hours) holds his hands; the closed spend cap stops
// his own moments and the house says so. Senses run at TAYLOR_SENSE_SCALE (test knob) so a minute is ~1 s.
import fs from 'node:fs';
import path from 'node:path';
import * as C from './common.mjs';
const { say, check } = C;
const SCALE = 0.02;
const lastUser = (b) => { const m = (b.messages || []).filter(x => x.role === 'user'); return m.length ? String(m[m.length - 1].content) : ''; };
const V = await C.startVenice({ reply: (b) => /ping you/.test(lastUser(b)) ? { text: C.SAY('pong, sugar') } : null });
const stubs = C.stubDir('v3');
const rd = (name, vals) => JSON.stringify({ [name]: { values: vals } });
const still = () => [...Array(6)].map((_, i) => rd('LSM6DSO Accelerometer', [0.01, 0.02 + i * 0.001, 9.81]) + rd('TCS3701 Light', [120]) + rd('TCS3701 Proximity', [5])).join('\n');
const moving = () => [...Array(6)].map((_, i) => rd('LSM6DSO Accelerometer', [1 + (i % 2) * 3, 2, 9.81 + (i % 3) * 2]) + rd('TCS3701 Light', [300]) + rd('TCS3701 Proximity', [5])).join('\n');
const setSensor = (s) => fs.writeFileSync(path.join(stubs, 'termux-sensor.json'), JSON.stringify({ stdout: s }));
setSensor(still());
const ENV = C.aliveEnv(V, stubs, { VENICE_API_KEY: 'dummy', TAYLOR_NO_SENSES: null, TAYLOR_SENSE_SCALE: String(SCALE), TAYLOR_MIC_WAIT_S: '0.3', TAYLOR_NOTIF_POLL_S: '1' });
let srv;
const CMDS = ['termux-sensor', 'termux-battery-status', 'termux-location', 'termux-camera-photo', 'termux-microphone-record', 'termux-clipboard-get', 'termux-notification', 'termux-vibrate', 'termux-torch'];
const snap = () => Object.fromEntries(CMDS.map(c => [c, C.count(stubs, c)]));
const diff = (a, b) => Object.fromEntries(CMDS.map(c => [c, b[c] - a[c]]).filter(([, n]) => n));
async function windowCounts(ms) { const a = snap(); await C.sleep(ms); return diff(a, snap()); }
try {
  srv = await C.startServer('v3', { house: C.HOUSE, env: ENV });
  const house = (patch, confirm) => srv.api('/api/house', { patch, ...(confirm ? { confirm } : {}) });
  await C.until(async () => (await C.mindState(srv)).holder === 'runner', { timeout: 30000, what: 'runner' });
  await C.sleep(3000);
  const h0 = (await srv.api('/api/house')).data;
  say('default senses:', JSON.stringify(h0.senses), 'closed:', JSON.stringify(h0.closed), 'hands switch:', h0.switches.hands);
  const base = await windowCounts(12000);
  say('P0 defaults, 12 s (~10 scaled min):', JSON.stringify(base));
  check((base['termux-sensor'] || 0) > 0 && (base['termux-battery-status'] || 0) > 0, 'defaults: motion/light/near and battery are read');
  check(!base['termux-location'] && !base['termux-camera-photo'] && !base['termux-microphone-record'] && !base['termux-clipboard-get'], 'defaults: place, camera, mic, clipboard never read');

  await house({ senses: { motion: 'off', light: 'off', near: 'off' } });
  await C.sleep(1500);
  const p1 = await windowCounts(10000);
  say('P1 motion/light/near off:', JSON.stringify(p1));
  check(!p1['termux-sensor'], 'motion, light, near off: termux-sensor never runs');
  const sensorArgs = C.calls(stubs).filter(c => c.cmd === 'termux-sensor').slice(-3).map(c => c.args.join(' '));
  await house({ senses: { motion: 'on', light: 'off', near: 'off' } });
  await C.sleep(3000);
  const onlyMotion = C.calls(stubs).filter(c => c.cmd === 'termux-sensor').slice(-1).map(c => c.args.join(' '))[0];
  check(onlyMotion && /-s accelerometer -d/.test(onlyMotion), 'light and near off: only the accelerometer is asked for', onlyMotion);
  await house({ senses: { motion: 'on', light: 'on', near: 'on', battery: 'off', heat: 'off' } });
  await C.sleep(1500);
  const p2 = await windowCounts(12000);
  say('P2 battery+heat off:', JSON.stringify(p2));
  check(!p2['termux-battery-status'], 'battery and heat off: termux-battery-status never runs (12 s window)');
  await house({ senses: { battery: 'on', heat: 'on', place: 'on' } }, 'safety');
  await C.sleep(1500);
  const p3 = await windowCounts(14000);
  say('P3 place on:', JSON.stringify(p3));
  check((p3['termux-location'] || 0) > 0, 'place on: termux-location runs');
  await house({ senses: { place: 'off' } });
  await C.sleep(1500);
  const p3b = await windowCounts(14000);
  check(!p3b['termux-location'], 'place off again: termux-location never runs');
  // no coordinates kept
  const dataFiles = fs.readdirSync(srv.data).filter(f => !fs.statSync(path.join(srv.data, f)).isDirectory());
  const coordHit = dataFiles.filter(f => /32\.12|94\.65/.test(fs.readFileSync(path.join(srv.data, f), 'latin1')));
  check(coordHit.length === 0, 'no coordinates in any data file', coordHit.join(','));

  // camera/mic/clipboard on pickup, with eyes and ears off
  await house({ senses: { camClosed: 'on', micClosed: 'on', clipboard: 'on' }, switches: { eyes: 'off', ears: 'off' } }, 'safety');
  setSensor(still()); await C.sleep(Math.ceil(26 * 60000 * SCALE) + 2000);
  setSensor(moving()); await C.sleep(4000);
  const pk1 = snap();
  setSensor(still());
  say('P5 after pickup with eyes/ears off: camera', pk1['termux-camera-photo'], 'mic', pk1['termux-microphone-record'], 'clipboard', pk1['termux-clipboard-get']);
  check(!pk1['termux-camera-photo'] && !pk1['termux-microphone-record'], 'eyes off and ears off: no camera, no mic on a pickup');
  check(pk1['termux-clipboard-get'] > 0, 'clipboard on: read on the pickup');
  const evs = (await srv.api('/api/events?kind=phone.picked')).data.events || [];
  say('picked events:', evs.length);

  // pause: the runner leaves; no thinking, no texts, no sensing (no holder)
  const c0 = V.calls.length;
  await house({ switches: { mind: 'paused', eyes: 'on', ears: 'on' } });
  await C.until(() => C.runners(srv.port).length === 0, { timeout: 15000, what: 'runner gone on pause' }).catch(() => {});
  check(C.runners(srv.port).length === 0, 'paused: the runner left');
  await C.sleep(1500);
  const C1 = V.calls.length;
  C.reply(srv, 'ping you?');
  const pp = await windowCounts(12000);
  say('paused window:', JSON.stringify(pp));
  check(V.calls.length === C1, 'paused: no brain call (a reply waits)', `${C1}->${V.calls.length}`);
  check(!pp['termux-notification'] && !pp['termux-sensor'] && !pp['termux-battery-status'], 'paused: no notification and no sensor read');
  const st = await C.mindState(srv);
  check(st.holder === null, 'paused: nobody holds him');
  await house({ switches: { mind: 'awake' } });
  await C.until(() => C.notes(stubs).some(t => /pong, sugar/.test(t)), { timeout: 40000, what: 'his answer after pause' }).catch(() => {});
  check(C.notes(stubs).some(t => /pong, sugar/.test(t)), 'awake again: the waiting reply is answered');

  // Safety: his hands (switch on, buzz/torch/share ticked)
  await house({ switches: { hands: 'on' }, hands: { phoneAllowed: { buzz: true, torch: true, share: true } } }, 'safety');
  await C.until(async () => (await C.mindState(srv)).holder === 'runner', { timeout: 30000, what: 'runner' });
  const buzz = async () => (await srv.api('/api/hand', { what: 'buzz', arg: 'short' })).status;
  const bs = []; for (let i = 0; i < 7; i++) bs.push(await buzz());
  say('7 buzzes with Safety on:', bs.join(','));
  check(bs.slice(0, 6).every(s => s === 200) && bs[6] === 429, 'Safety handsLimits: 6 buzzes an hour, the 7th refused');
  const now = new Date(); const hh = (d) => String(d.getHours()).padStart(2, '0') + ':' + String(d.getMinutes()).padStart(2, '0');
  await house({ quietHours: { on: true, start: hh(new Date(now - 3600e3)), end: hh(new Date(+now + 3600e3)) } });
  const tq = await srv.api('/api/hand', { what: 'torch', arg: 'on' });
  check(tq.status === 423 && /quiet/.test(JSON.stringify(tq.data)), 'quiet hours (now inside): torch refused', String(tq.status));
  const nq = await srv.api('/api/notify', { text: 'hey you', kind: 'text' });
  check(nq.status === 423, 'quiet hours: his own text refused', String(nq.status));
  const nr = await srv.api('/api/notify', { text: 'answering you though', kind: 'reply' });
  check(nr.status === 200, 'quiet hours: his answer to them still goes', String(nr.status));
  const so = await house({ switches: { safety: 'off' } }, 'safety');
  say('safety master off:', so.status);
  const b8 = await buzz(); const t8 = (await srv.api('/api/hand', { what: 'torch', arg: 'on' })).status;
  check(b8 === 200 && t8 === 200, 'Safety master off: no hourly cap and quiet hours lifted', `${b8} ${t8}`);
  await house({ switches: { safety: 'on' } });
  const b9 = await buzz();
  check(b9 !== 200, 'Safety back on: buzz capped/quiet again', String(b9));
  await house({ switches: { hands: 'off' } });
  const ho = await srv.api('/api/hand', { what: 'buzz', arg: 'short' });
  check(ho.status === 423, 'hands switch off: 423', String(ho.status));
  await house({ quietHours: { on: false } });

  // the closed spend cap
  await house({ closed: { capUsd: 0.0001 } });
  await C.sleep(1000);
  const rc0 = V.calls.filter(c => c.host === 'runner').length;
  await house({ switches: { will: 'on' } });
  await C.until(() => C.notes(stubs, 'taylor-house').length >= 1, { timeout: 30000, what: 'house note' }).catch(() => {});
  const hn = C.notes(stubs, 'taylor-house');
  check(hn.length === 1 && /done for today/.test(hn[0]), 'cap reached: the house tells the owner once', JSON.stringify(hn));
  await C.sleep(8000);
  check(V.calls.filter(c => c.host === 'runner').length === rc0, 'cap reached: his own moments never reach the brain');
  const sp = (await srv.api('/api/spend')).data;
  say('spend:', JSON.stringify(sp));
  const pr = (await srv.api('/api/permissions')).data.items.find(i => i.id === 'runner');
  say('permissions runner row at cap:', JSON.stringify({ state: pr.state, detail: pr.detail }));
} catch (e) {
  say('ERROR', String(e && e.stack || e).slice(0, 800));
} finally {
  try { if (srv) await srv.stop(); } catch (e) { /* */ }
  await V.close();
  fs.writeFileSync(path.join(path.dirname(new URL(import.meta.url).pathname), 'v3.out'), C.out.join('\n') + '\n');
  setTimeout(() => process.exit(0), 300);
}
