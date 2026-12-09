// node --test tests/unit/life/governor.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { Bus, Governor, KINDS, kindInfo, summarize, recallWindow, fromEyes, fromEars, houseDiff, PhoneSenses } from '../../../js/senses.js';
import { texasClock } from '../../../js/life.js';

const MIN = 60e3, HOUR = 3.6e6;
const at = (h, m = 0) => new Date(2026, 11, 4, h, m, 0, 0).getTime();
// his day part runs on Texas time (Central Standard Time in December, UTC-6), whatever zone the phone is in
const tx = (h, m = 0) => Date.UTC(2026, 11, 4, h + 6, m);

function rig(state = {}, t0 = at(15)) {
  const clock = { t: t0 };
  const now = () => clock.t;
  const bus = new Bus({ now });
  const persisted = [];
  const st = { ...state };
  const gov = new Governor(bus, { state: () => st, now, persist: (evs) => persisted.push(...evs), flushMs: 0 });
  const attended = [];
  gov.onAttend((ev) => attended.push(ev));
  return { bus, gov, st, clock, attended, persisted };
}

test('bus normalizes events from KINDS and dispatches in order, * first', () => {
  const bus = new Bus({ now: () => 1000 });
  const order = [];
  bus.on('face.arrived', () => order.push('kind'));
  bus.on('*', () => order.push('star'));
  const offBroken = bus.on('*', () => { throw new Error('a broken subscriber does not stop the others'); });
  bus.on('*', () => order.push('star2'));
  const warn = console.warn; let warned = 0;
  console.warn = () => { warned++; };
  const ev = bus.emit({ source: 'eyes', kind: 'face.arrived' });
  console.warn = warn;
  offBroken();
  assert.equal(warned, 1);
  assert.deepEqual(order, ['star', 'star2', 'kind']);
  assert.match(ev.id, /^ev_1000_\d+$/);
  assert.deepEqual([ev.ts, ev.source, ev.kind, ev.stream, ev.salience, ev.ttlClass, ev.persist, ev.count],
    [1000, 'eyes', 'face.arrived', 'camera', 0.7, 'ambient', true, 1]);
  assert.equal(ev.summary, 'they showed up on camera');
  assert.deepEqual(ev.entities, []);
  const s = bus.emit({ kind: 'speech.start', data: { overHer: true } });
  assert.equal(s.persist, false);
  assert.equal(bus.emit({ kind: 'face.mood', data: { mood: 'smiling' } }).salience, 0.45);
  assert.equal(bus.emit({ kind: 'face.mood', data: { mood: 'looking away' } }).salience, 0.3);
  assert.equal(bus.emit({ kind: 'house.eyes_off', data: { by: 'owner' } }).stream, 'house');
  const long = bus.emit({ kind: 'speech.text', data: { text: 'word '.repeat(80) } });
  assert.ok(long.summary.length <= 120);
  for (let i = 0; i < 250; i++) bus.emit({ kind: 'milestone', data: { text: 'm' + i } });
  assert.equal(bus.recent(500).length, 200);
  assert.equal(bus.recent(3).at(-1).summary, 'm249');
  const unsub = bus.on('milestone', () => order.push('m'));
  unsub();
  bus.emit({ kind: 'milestone' });
  assert.ok(!order.includes('m'));
});

test('KINDS covers the agreed kinds; house.* is one entry', () => {
  for (const k of ['speech.start', 'speech.text', 'speech.cancel', 'typed.text', 'face.arrived', 'face.left', 'face.mood',
    'page.hidden', 'page.visible', 'battery.low', 'battery.charging', 'battery.unplugged', 'net.offline', 'net.online',
    'time.daypart', 'time.quiet_start', 'time.quiet_end', 'touch.snap', 'touch.poke', 'house.*', 'phone.notification',
    'self.result', 'body.wall', 'body.feature', 'milestone']) assert.ok(KINDS[k], k);
  assert.equal(kindInfo('house.voice_off'), KINDS['house.*']);
  assert.equal(kindInfo('something.new').stream, 'self');
});

test('summaries are plain and never use the words he must not see', () => {
  const words = /\b(AI|model|prompt|system|token|context|user)\b/i;
  const kinds = Object.keys(KINDS).filter(k => k !== 'house.*').concat(['house.eyes_off', 'house.ears_on', 'house.paused',
    'house.resumed', 'house.forget', 'house.identity', 'house.rules', 'house.voice_off']);
  for (const k of kinds) {
    const s = summarize(k, { text: 'hi', mood: 'smiling', level: 14, part: 'evening', region: 'chest', app: 'WhatsApp', summary: 'x', what: 'search', label: 'a mirror', on: true, scope: 'all' });
    assert.ok(s && s.length <= 120, k);
    assert.ok(!words.test(s), `${k}: ${s}`);
  }
  // (alive3 A3) the region body.js names is the word now (TOUCH_WORDS no longer turns chest into shoulder)
  assert.equal(summarize('touch.poke', { region: 'chest' }), 'somebody touched your chest');
  assert.equal(summarize('house.forget', { scope: 'person' }), 'the house cleared what you knew about them');
});

test('interrupts and the owner\'s switches are attended synchronously inside emit (< 5 ms)', () => {
  const { bus, attended, st } = rig({ busy: true, speaking: true, asleep: true, energyBand: 'sleepy', quietHours: true });
  for (const kind of ['speech.start', 'speech.text', 'typed.text', 'touch.snap', 'house.eyes_off', 'house.paused']) {
    const before = attended.length;
    const t = performance.now();
    const ev = bus.emit({ kind, data: { text: 'hey' } });
    assert.ok(performance.now() - t < 5, kind);
    assert.equal(attended.length, before + 1, kind);
    assert.equal(attended.at(-1), ev);
    assert.equal(ev.attended, true);
  }
  // the end of a false alarm and the answer to his own search always come back to him, even mid-task and asleep
  for (const kind of ['speech.cancel', 'self.result']) {
    const ev = bus.emit({ kind, data: { what: 'search', text: 'three hits' } });
    assert.equal(attended.at(-1), ev, kind);
  }
  // paused: only the house gets through; nothing else is even kept at the edge
  st.paused = true;
  const n = attended.length;
  bus.emit({ kind: 'speech.text', data: { text: 'hello?' } });
  bus.emit({ kind: 'touch.snap' });
  bus.emit({ kind: 'face.arrived' });
  assert.equal(attended.length, n);
  bus.emit({ kind: 'house.resumed', data: { by: 'owner' } });
  assert.equal(attended.length, n + 1);
});

test('paused drops everything but house.* (nothing peripheral, nothing persisted)', () => {
  const { bus, gov, persisted } = rig({ paused: true });
  bus.emit({ kind: 'face.mood', data: { mood: 'smiling' } });
  bus.emit({ kind: 'battery.low', data: { level: 9 } });
  bus.emit({ kind: 'speech.text', data: { text: 'x' } });
  bus.emit({ kind: 'house.eyes_off', data: { by: 'owner' } });
  assert.equal(gov.peripheral().length, 0);
  gov.flush();
  assert.deepEqual(persisted.map(e => e.kind), ['house.eyes_off']);
});

test('salience against the threshold, focus, and mood coupling', () => {
  const r = rig({});
  // no face yet: camera is not a focused stream -> needs 0.45 + 0.2
  r.bus.emit({ kind: 'face.arrived' });                         // 0.7 >= 0.65
  assert.equal(r.attended.at(-1).kind, 'face.arrived');
  r.bus.emit({ kind: 'face.mood', data: { mood: 'looking away' } });   // 0.3 < 0.65
  assert.equal(r.attended.at(-1).kind, 'face.arrived');
  assert.equal(r.gov.peripheral().length, 1);
  // a face present puts the camera in focus: a smile (0.45) reaches him
  r.st.facePresent = true;
  assert.ok(r.gov.focus.has('camera'));
  r.bus.emit({ kind: 'face.mood', data: { mood: 'smiling' } });
  assert.equal(r.attended.at(-1).data.mood, 'smiling');
  // mid-task: the camera is penalized, the conversation is not
  r.st.busy = true;
  assert.equal(r.gov.threshold('camera'), 0.7);
  assert.equal(r.gov.threshold('conversation'), 0.45);
  r.clock.t += 60 * MIN;
  r.bus.emit({ kind: 'face.left' });                            // 0.4 < 0.7
  assert.notEqual(r.attended.at(-1).kind, 'face.left');
  r.st.busy = false;
  // bored: ambient surfaces more (phone in focus, threshold 0.30)
  r.bus.emit({ kind: 'battery.charging', data: { level: 50, charging: true } });
  assert.notEqual(r.attended.at(-1).kind, 'battery.charging');
  r.st.boredom = 70;
  assert.ok(r.gov.focus.has('phone'));
  assert.equal(r.gov.threshold('phone'), 0.3);
  r.bus.emit({ kind: 'battery.unplugged', data: { level: 50, charging: false } });
  assert.equal(r.attended.at(-1).kind, 'battery.unplugged');
  // tired hour and asleep raise the bar
  r.st.boredom = 0;
  r.st.energyBand = 'sleepy';
  assert.equal(r.gov.threshold(), 0.6);
  r.st.asleep = true;
  assert.equal(r.gov.threshold(), 0.9);
  r.st.facePresent = false;
  r.clock.t += 60 * MIN;
  r.bus.emit({ kind: 'face.arrived' });                         // 0.7 < 0.9 + 0.2
  assert.notEqual(r.attended.at(-1).kind, 'face.arrived');
});

test('setFocus keeps the always-on streams and at most 3 more', () => {
  const r = rig({});
  const f = r.gov.setFocus(['phone', 'self', 'camera', 'extra', 'conversation']);
  for (const s of ['conversation', 'house', 'body', 'phone', 'self', 'camera']) assert.ok(f.has(s), s);
  assert.ok(!f.has('extra'));
  assert.equal(f.size, 6);
  r.gov.setFocus([]);
  assert.deepEqual([...r.gov.focus].sort(), ['body', 'conversation', 'house']);
});

test('the same dog is one dog: repeats inside the window merge, no second attend', () => {
  const r = rig({ boredom: 70 });
  const first = r.bus.emit({ source: 'phone', kind: 'phone.notification', entities: ['the neighbor\'s dog'], data: { app: 'Doorbell', summary: 'dog barking' } });
  for (let i = 0; i < 39; i++) { r.clock.t += 5000; r.bus.emit({ source: 'phone', kind: 'phone.notification', entities: ['the neighbor\'s dog'], data: { app: 'Doorbell' } }); }
  assert.equal(first.count, 40);
  assert.equal(first.ts, r.clock.t);
  assert.equal(r.attended.filter(e => e.kind === 'phone.notification').length, 1);
  assert.equal(r.gov.stats.merged, 39);
  // a different dog is a different event
  r.bus.emit({ source: 'phone', kind: 'phone.notification', entities: ['a stray'], data: { app: 'Doorbell' } });
  assert.equal(r.gov.stats.merged, 39);
  // the window slides from the last sighting; after it, the dog is new again
  r.clock.t += 6 * MIN;
  const again = r.bus.emit({ source: 'phone', kind: 'phone.notification', entities: ['the neighbor\'s dog'], data: { app: 'Doorbell' } });
  assert.equal(again.count, 1);
  // moods dedupe by mood: smiling x10 in 30 s is one smile
  r.st.facePresent = true;
  const smile = r.bus.emit({ kind: 'face.mood', data: { mood: 'smiling' } });
  for (let i = 0; i < 9; i++) { r.clock.t += 2000; r.bus.emit({ kind: 'face.mood', data: { mood: 'smiling' } }); }
  assert.equal(smile.count, 10);
  assert.equal(r.attended.filter(e => e.kind === 'face.mood').length, 1);
  // face flapping in and out within 20 s
  const arr = r.bus.emit({ kind: 'face.arrived' });
  r.clock.t += 3000; r.bus.emit({ kind: 'face.arrived' });
  assert.equal(arr.count, 2);
  // persisted once each (the merged ones are not queued again)
  r.gov.flush();
  assert.equal(r.persisted.filter(e => e.kind === 'face.mood').length, 1);
});

test('peripheral decays with a 30-minute half-life, drops below 0.08; recall still reaches it for 6 h', () => {
  const r = rig({}, at(11, 30));
  r.bus.emit({ kind: 'battery.low', data: { level: 14 } });       // 0.5, phone not focused -> edge
  assert.equal(r.attended.length, 0);
  let p = r.gov.peripheral();
  assert.equal(p.length, 1);
  assert.equal(p[0].strength, 0.5);
  assert.equal(p[0].summary, 'the battery got low (14%)');
  assert.equal(r.gov.peripheralCount(), 1);
  r.clock.t += 30 * MIN;
  assert.equal(r.gov.peripheral()[0].strength, 0.25);
  assert.equal(r.gov.peripheralCount(), 1);
  r.clock.t += 1;
  assert.equal(r.gov.peripheralCount(), 0);                      // under 0.25: not "at the edge" any more
  r.clock.t = at(11, 30) + 80 * MIN;                             // 0.5 * 0.5^(80/30) = 0.079
  assert.equal(r.gov.peripheral().length, 0);
  // "somethin' happened 'round noon, gimme a sec"
  r.clock.t = at(15);
  const got = r.gov.recall("'round noon");
  assert.equal(got.length, 1);
  assert.equal(got[0].kind, 'battery.low');
  assert.equal(got[0].recalled, true);
  assert.equal(r.gov.recall('this mornin\'').length, 1);          // 11:30 is still mornin'
  assert.equal(r.gov.recall('this afternoon').length, 0);
  assert.equal(r.gov.recall({ from: at(11), to: at(12) }).length, 1);
  assert.equal(r.gov.recall('earlier').length, 1);
  r.clock.t = at(11, 30) + 6 * HOUR + 1;
  assert.equal(r.gov.recall('earlier').length, 0);
  assert.equal(r.gov.recall({ from: 0, to: r.clock.t }).length, 0);
  assert.equal(r.gov.peripheral(0).length, 0);
});

test('peripheral(since) filters by time and lists newest last', () => {
  const r = rig({}, at(9));
  r.bus.emit({ kind: 'net.offline' });
  r.clock.t += 5 * MIN;
  r.bus.emit({ kind: 'net.online' });
  const all = r.gov.peripheral();
  assert.deepEqual(all.map(x => x.kind), ['net.offline', 'net.online']);
  assert.deepEqual(r.gov.peripheral(at(9) + MIN).map(x => x.kind), ['net.online']);
});

test('recall windows read his time words on the phone clock', () => {
  const now = at(15, 0);
  const w = (x) => recallWindow(x, now);
  assert.deepEqual(w('noon'), { from: at(11), to: at(13) });
  assert.deepEqual(w("this mornin'"), { from: at(5), to: at(12) });
  assert.deepEqual(w('this morning'), { from: at(5), to: at(12) });
  assert.deepEqual(w('around noon'), { from: at(11), to: at(13) });
  assert.deepEqual(w({ from: 5, to: 9 }), { from: 5, to: 9 });
  assert.deepEqual(w('3pm'), { from: at(14, 15), to: now });
  assert.deepEqual(w('1'), { from: at(12, 15), to: at(13, 45) });            // 1 o'clock: the afternoon one
  assert.deepEqual(w('20 min ago'), { from: now - 30 * MIN, to: now - 10 * MIN });
  const ev = w("evenin'");                                                    // not yet today -> yesterday's
  assert.equal(ev.from, at(17) - 24 * HOUR);
  assert.deepEqual(w('earlier'), { from: now - 6 * HOUR, to: now - 5 * MIN });
  assert.deepEqual(w('just now'), { from: now - 15 * MIN, to: now });
});

test('persist is batched: only events with a TTL class and persist !== false', () => {
  const r = rig({});
  r.bus.emit({ kind: 'speech.start' });
  r.bus.emit({ kind: 'speech.text', data: { text: 'hey you' } });
  r.bus.emit({ kind: 'speech.cancel' });
  r.bus.emit({ kind: 'body.wall', data: { on: true, reason: 'before_after' } });
  r.bus.emit({ kind: 'phone.notification', data: { app: 'X', summary: 'y' } });   // the server keeps those itself
  r.bus.emit({ kind: 'body.feature', data: { id: 'mirror', label: 'a mirror' } });
  assert.equal(r.persisted.length, 0, 'nothing until the batch');
  const out = r.gov.flush();
  assert.deepEqual(out.map(e => e.kind), ['speech.text', 'body.wall', 'body.feature']);
  assert.deepEqual(r.persisted.map(e => e.ttlClass), ['party', 'ambient', 'milestone']);
  assert.equal(r.gov.flush().length, 0);
  // body.wall is log only: never attended, never peripheral
  assert.ok(!r.attended.some(e => e.kind === 'body.wall'));
  assert.ok(!r.gov.peripheral().some(e => e.kind === 'body.wall'));
});

test('the batch timer calls persist on its own', async () => {
  const bus = new Bus();
  const got = [];
  const gov = new Governor(bus, { persist: (evs) => got.push(...evs), flushMs: 20 });
  bus.emit({ kind: 'milestone', data: { text: 'first' } });
  await new Promise(r => setTimeout(r, 60));
  gov.stop();
  assert.equal(got.length, 1);
});

test('fromEyes / fromEars put the existing senses on the bus and keep earlier handlers', () => {
  const bus = new Bus();
  const seen = [];
  bus.on('*', (e) => seen.push(e.kind + (e.data.mood ? ':' + e.data.mood : '')));
  const calls = [];
  const eyes = { onChange: (w) => calls.push('eyes:' + w) };
  const un = fromEyes(bus, eyes);
  for (const w of ['arrived', 'smiling', 'looking away', 'looking at you', 'eyes closed', 'left']) eyes.onChange(w, {});
  assert.deepEqual(seen, ['face.arrived', 'face.mood:smiling', 'face.mood:looking away', 'face.mood:looking at you',
    'face.mood:eyes closed', 'face.left']);
  assert.equal(calls.length, 6);
  fromEyes(bus, eyes);                       // hooking twice does not double-emit
  eyes.onChange('arrived');
  assert.equal(seen.filter(k => k === 'face.arrived').length, 2);
  un && eyes.__busUnhook && eyes.__busUnhook();
  const ears = { onStart() { calls.push('start'); }, onCancel() {}, onText(t) { calls.push('text:' + t); } };
  seen.length = 0;
  fromEars(bus, ears);
  ears.onStart({ overHer: true });
  ears.onCancel();
  ears.onText('hey there', { ms: 900, overHer: false });
  assert.deepEqual(seen, ['speech.start', 'speech.cancel', 'speech.text']);
  const last = bus.recent(1)[0];
  assert.deepEqual(last.data, { text: 'hey there', overHer: false, ms: 900 });
  assert.equal(bus.recent(3)[0].data.overHer, true);
  assert.ok(calls.includes('start') && calls.includes('text:hey there'));
});

test('houseDiff names what the owner changed', () => {
  const base = { quietHours: { on: true, start: '23:00', end: '07:00' }, privacy: 'light', notifications: { enabled: false },
    switches: { eyes: 'on', ears: 'on', voice: 'on', mind: 'awake' }, pausedAt: null };
  assert.deepEqual(houseDiff(null, base), []);
  const off = { ...base, switches: { ...base.switches, eyes: 'off', voice: 'off' } };
  assert.deepEqual(houseDiff(base, off, 5).map(e => e.kind), ['house.eyes_off', 'house.voice_off']);
  const paused = { ...base, switches: { ...base.switches, mind: 'paused' }, pausedAt: 1000 };
  assert.deepEqual(houseDiff(base, paused, 2000).map(e => e.kind), ['house.paused']);
  const back = houseDiff(paused, base, 61000);
  assert.equal(back[0].kind, 'house.resumed');
  assert.equal(back[0].data.pausedMs, 60000);
  const rules = houseDiff(base, { ...base, privacy: 'close', quietHours: { on: false, start: '23:00', end: '07:00' } });
  assert.deepEqual(rules[0], { kind: 'house.rules', data: { by: 'owner', at: rules[0].data.at, changed: ['quietHours', 'privacy'] } });
  assert.deepEqual(houseDiff(base, JSON.parse(JSON.stringify(base))), []);
});

const inQuietOf = (kinds) => kinds.filter(k => k === 'time.quiet_start' || k === 'time.quiet_end').length;

test('PhoneSenses: battery, screen, network, clock, server pushes (with fakes)', async (t) => {
  const bus = new Bus();
  const kinds = [], parts = [];
  bus.on('*', (e) => { kinds.push(e.kind); if (e.kind === 'time.daypart') parts.push(e.data.part); });
  const target = () => { const l = {}; return { l, addEventListener(t, f) { (l[t] ||= []).push(f); }, removeEventListener(t, f) { l[t] = (l[t] || []).filter(x => x !== f); }, fire(t) { for (const f of l[t] || []) f({}); } }; };
  const doc = Object.assign(target(), { visibilityState: 'visible' });
  const win = target();
  const batt = Object.assign(target(), { level: 0.5, charging: true });
  const nav = { getBattery: async () => batt };
  class FakeES { constructor(url) { FakeES.url = url; FakeES.last = this; this.l = {}; } addEventListener(t, f) { this.l[t] = f; } close() { this.closed = true; } }
  let house = { quietHours: { on: true, start: '23:00', end: '07:00' }, switches: {} };
  const clock = { t: tx(16, 58) };
  const pushed = [];
  const ps = new PhoneSenses(bus, { house: () => house, onHouse: (h) => pushed.push(h), doc, win, nav, EventSourceImpl: FakeES,
    now: () => clock.t, tickMs: 1e9 });
  ps.start();
  t.after(() => ps.stop());           // a failed assert must not leave the clock timer holding the run open
  await new Promise(r => setTimeout(r, 5));
  assert.deepEqual(ps.battery, { level: 50, charging: true, source: 'phone' });
  batt.charging = false; batt.level = 0.19; batt.fire('chargingchange');
  assert.deepEqual(kinds.slice(-2), ['battery.unplugged', 'battery.low']);
  batt.level = 0.18; batt.fire('levelchange');
  assert.equal(kinds.filter(k => k === 'battery.low').length, 1, 'low is said once per low spell');
  doc.visibilityState = 'hidden'; doc.fire('visibilitychange');
  doc.visibilityState = 'visible'; doc.fire('visibilitychange');
  win.fire('offline'); win.fire('online');
  assert.deepEqual(kinds.slice(-4), ['page.hidden', 'page.visible', 'net.offline', 'net.online']);
  // the day part turns on the Texas clock
  const quietBefore = inQuietOf(kinds);
  clock.t = tx(17, 1); ps.checkClock();
  assert.equal(parts.at(-1), 'evening', 'evening in Texas');
  assert.equal(kinds.lastIndexOf('time.daypart'), kinds.length - 1 - (inQuietOf(kinds) - quietBefore));
  const n = parts.length;
  clock.t = tx(17, 30); ps.checkClock();
  assert.equal(parts.length, n, 'no repeat inside the same Texas day part');
  clock.t = tx(2, 0) + 24 * 3600e3; ps.checkClock();
  assert.equal(parts.at(-1), 'night', '2 AM in Texas is night');
  // the house quiet hours stay on the phone clock
  house = { ...house, quietHours: { on: false } }; ps.checkClock();
  house = { ...house, quietHours: { on: true, start: '23:00', end: '07:00' } };
  clock.t = at(23, 0); ps.checkClock();
  assert.equal(kinds.at(-1), 'time.quiet_start');
  assert.equal(parts.at(-1), texasClock(at(23, 0)).daypart, 'the day part said is always the Texas one');
  const q = kinds.filter(k => k === 'time.quiet_start').length;
  clock.t = at(23, 30); ps.checkClock();
  assert.equal(kinds.filter(k => k === 'time.quiet_start').length, q, 'no repeats');
  house = { ...house, quietHours: { on: false } }; ps.checkClock();
  assert.equal(kinds.at(-1), 'time.quiet_end');
  assert.equal(FakeES.url, '/api/stream');
  FakeES.last.l.house({ data: JSON.stringify({ house: { switches: { eyes: 'off' } } }) });
  assert.deepEqual(pushed, [{ switches: { eyes: 'off' } }]);
  FakeES.last.l.notification({ data: JSON.stringify({ id: 'n1', ts: 5, app: 'Gmail', summary: 'something landed', expires: 99 }) });
  const nt = bus.recent(1)[0];
  assert.deepEqual([nt.kind, nt.ts, nt.data.app, nt.summary], ['phone.notification', 5, 'Gmail', 'Gmail: something landed']);
  // the owner cleared his records from another tab: by default he is told
  FakeES.last.l.forget({ data: JSON.stringify({ scope: 'all', at: 7 }) });
  assert.deepEqual([bus.recent(1)[0].kind, bus.recent(1)[0].data.scope, bus.recent(1)[0].summary], ['house.forget', 'all', 'the house cleared your records']);
  FakeES.last.l.forget({ data: JSON.stringify({ scope: 'bogus' }) });
  assert.equal(bus.recent(1)[0].kind, 'house.forget');
  assert.equal(bus.recent(2)[0].kind, 'phone.notification', 'unknown scopes are ignored');
  ps.stop();
  assert.equal(FakeES.last.closed, true);
  const before = kinds.length;
  win.fire('offline'); doc.fire('visibilitychange'); batt.fire('levelchange');
  assert.equal(kinds.length, before, 'stopped means silent');
});

test('PhoneSenses without the Battery API polls /api/phone (Termux battery) and degrades without it', async () => {
  const bus = new Bus();
  const urls = [];
  const fetchImpl = async (u) => { urls.push(u); return { json: async () => ({ battery: { level: 12, charging: false, source: 'termux' } }) }; };
  const ps = new PhoneSenses(bus, { house: null, doc: null, win: null, nav: {}, EventSourceImpl: null, fetchImpl, tickMs: 1e9, phonePollMs: 1e9 });
  ps.start();
  await new Promise(r => setTimeout(r, 5));
  assert.deepEqual(urls, ['/api/phone']);
  assert.equal(ps.battery.level, 12);
  assert.equal(bus.recent(1)[0].kind, 'battery.low');
  ps.stop();
  const bare = new PhoneSenses(new Bus(), { doc: null, win: null, nav: null, EventSourceImpl: null, fetchImpl: async () => { throw new Error('down'); }, tickMs: 1e9, phonePollMs: 1e9 });
  bare.start();
  await new Promise(r => setTimeout(r, 5));
  assert.equal(bare.battery, null);
  bare.stop();
});

test('PhoneSenses: the page can wire its own clean-up for a forget push', () => {
  class FakeES { constructor() { FakeES.last = this; this.l = {}; } addEventListener(t, f) { this.l[t] = f; } close() {} }
  const got = [];
  const bus = new Bus();
  const ps = new PhoneSenses(bus, { doc: null, win: null, nav: null, fetchImpl: null, EventSourceImpl: FakeES, tickMs: 1e9,
    onForget: (d) => got.push(d.scope) });
  ps.start();
  FakeES.last.l.forget({ data: JSON.stringify({ scope: 'person' }) });
  assert.deepEqual(got, ['person']);
  assert.equal(bus.recent(5).filter(e => e.kind === 'house.forget').length, 0);
  ps.stop();
});
