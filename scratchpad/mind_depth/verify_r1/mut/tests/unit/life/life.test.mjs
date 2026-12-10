// node --test tests/unit/life/life.test.mjs   (run.sh runs it with TZ=Pacific/Auckland: the phone's clock is
// whatever zone the phone is in, so a forced zone must show up in every label)
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import path from 'node:path';
import { clock, daypart, DAYPART_WORDS, energyFor, inQuietHours, defaultLife, Life, phoneZone, texasClock, TEXAS_ZONE } from '../../../js/life.js';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const LIVE = path.resolve(HERE, '../../..');
const MIN = 60e3, HOUR = 3.6e6;
const at = (h, m = 0, day = 4) => new Date(2026, 11, day, h, m, 0, 0).getTime();   // phone-local time
const HOUSE = { quietHours: { on: true, start: '23:00', end: '07:00' }, switches: {} };
const tx = (t) => texasClock(t).hour;      // his energy runs on Texas time, whatever zone the phone is in

test('clock uses the phone zone (forced TZ) with the exact label shape', () => {
  const tz = process.env.TZ || phoneZone();
  const c = clock(at(14, 14));
  assert.equal(c.label, 'Fri Dec 4 · 2:14 PM');
  assert.equal(c.weekday, 'Friday');
  assert.equal(c.date, 'December 4');
  assert.equal(c.daypart, 'midday');
  assert.ok(Math.abs(c.hour - (14 + 14 / 60)) < 1e-9);
  assert.equal(c.tz, Intl.DateTimeFormat().resolvedOptions().timeZone);
  if (process.env.TZ) assert.equal(c.tz, tz);
  assert.equal(clock(at(0, 5)).label, 'Fri Dec 4 · 12:05 AM');
  assert.equal(clock(at(12, 0)).label, 'Fri Dec 4 · 12:00 PM');
  assert.equal(clock(at(23, 59)).label, 'Fri Dec 4 · 11:59 PM');
});

test('the same instant reads differently in two phone zones (no fixed zone anywhere)', () => {
  const instant = Date.UTC(2026, 11, 4, 1, 14);     // 01:14 UTC
  const run = (tz) => execFileSync(process.execPath, ['--input-type=module', '-e',
    `import { clock } from ${JSON.stringify(path.join(LIVE, 'js/life.js'))}; const c = clock(${instant}); console.log(JSON.stringify(c));`],
  { env: { ...process.env, TZ: tz } }).toString();
  const nz = JSON.parse(run('Pacific/Auckland')), la = JSON.parse(run('America/Los_Angeles'));
  assert.equal(nz.label, 'Fri Dec 4 · 2:14 PM'); assert.equal(nz.tz, 'Pacific/Auckland'); assert.equal(nz.daypart, 'midday');
  assert.equal(la.label, 'Thu Dec 3 · 5:14 PM'); assert.equal(la.tz, 'America/Los_Angeles'); assert.equal(la.daypart, 'evening');
});

test('day parts and their words', () => {
  const cases = [[0, 'night'], [4.99, 'night'], [5, 'early'], [7.99, 'early'], [8, 'morning'], [11.99, 'morning'],
    [12, 'midday'], [16.99, 'midday'], [17, 'evening'], [20.99, 'evening'], [21, 'late'], [23.99, 'late'], [24, 'night']];
  for (const [h, p] of cases) assert.equal(daypart(h), p, `hour ${h}`);
  assert.deepEqual(Object.keys(DAYPART_WORDS).sort(), ['early', 'evening', 'late', 'midday', 'morning', 'night']);
  // (MIND1) plain state, no order he'd read back ("you'd rather not be spoken to" is gone)
  assert.equal(DAYPART_WORDS.morning, 'slow and short');
  assert.equal(DAYPART_WORDS.early, 'slow and short; too early');
  for (const w of Object.values(DAYPART_WORDS)) assert.doesNotMatch(w, /\byou'd\b|spoken to/, w);
  assert.equal(DAYPART_WORDS.midday, 'coming around');
  assert.equal(DAYPART_WORDS.evening, 'sharpening');
  assert.equal(DAYPART_WORDS.night, 'at your sharpest: your hour');
  for (const w of Object.values(DAYPART_WORDS)) assert.ok(!/\b[a-z]+in'(?![a-z])/.test(w), w);
});

test('his clock: Texas time whatever the phone zone; same zone noticed', () => {
  const instant = Date.UTC(2026, 11, 4, 8, 0);      // 2:00 AM in Texas (CST, UTC-6)
  const t = texasClock(instant);
  assert.equal(t.time, '2:00 AM');
  assert.equal(t.daypart, 'night');
  assert.ok(Math.abs(t.hour - 2) < 1e-9);
  assert.equal(t.sameZone, phoneZone() === TEXAS_ZONE);
  assert.deepEqual(clock(instant).texas, t);
  const run = (tz) => JSON.parse(execFileSync(process.execPath, ['--input-type=module', '-e',
    `import { texasClock } from ${JSON.stringify(path.join(LIVE, 'js/life.js'))}; console.log(JSON.stringify(texasClock(${instant})));`],
  { env: { ...process.env, TZ: tz } }).toString());
  assert.deepEqual(run('America/Chicago'), { ...t, sameZone: true });
  assert.deepEqual(run('Pacific/Auckland'), { ...t, sameZone: false });
  assert.equal(texasClock(Date.UTC(2026, 6, 4, 23, 30)).time, '6:30 PM', 'daylight time in summer (UTC-5)');
});

test('energy curve goes through its knots and interpolates', () => {
  // a night owl: lowest mid-morning, sharpest around 2 AM
  const knots = [[0, 85], [2, 90], [4, 70], [6, 35], [9, 25], [12, 35], [14, 50], [17, 65], [20, 78], [22, 85], [24, 85]];
  for (const [h, e] of knots) assert.ok(Math.abs(energyFor(h) - e) < 1e-9, `knot ${h}`);
  assert.ok(Math.abs(energyFor(1) - 87.5) < 1e-9);
  assert.ok(Math.abs(energyFor(3) - 80) < 1e-9);
  assert.equal(energyFor(24), energyFor(0));
  assert.ok(Math.abs(energyFor(-1) - energyFor(23)) < 1e-9);
  let mx = 0, mn = 100;
  for (let h = 0; h < 24; h += 0.25) { const e = energyFor(h); assert.ok(e >= 25 && e <= 90); mx = Math.max(mx, e); mn = Math.min(mn, e); }
  assert.equal(mx, 90); assert.equal(mn, 25);
  assert.ok(energyFor(2) > energyFor(14) && energyFor(14) > energyFor(9));
});

test('quiet hours wrap midnight, can be off, and ignore nonsense', () => {
  assert.equal(inQuietHours(HOUSE, at(22, 59)), false);
  assert.equal(inQuietHours(HOUSE, at(23, 0)), true);
  assert.equal(inQuietHours(HOUSE, at(3, 0)), true);
  assert.equal(inQuietHours(HOUSE, at(6, 59)), true);
  assert.equal(inQuietHours(HOUSE, at(7, 0)), false);
  assert.equal(inQuietHours(HOUSE, at(12, 0)), false);
  const day = { quietHours: { on: true, start: '13:00', end: '15:30' } };
  assert.equal(inQuietHours(day, at(12, 59)), false);
  assert.equal(inQuietHours(day, at(13, 0)), true);
  assert.equal(inQuietHours(day, at(15, 29)), true);
  assert.equal(inQuietHours(day, at(15, 30)), false);
  assert.equal(inQuietHours({ quietHours: { on: false, start: '00:00', end: '23:59' } }, at(3)), false);
  assert.equal(inQuietHours({ quietHours: { on: true, start: '07:00', end: '07:00' } }, at(7)), false);
  assert.equal(inQuietHours({ quietHours: { on: true, start: 'late', end: '07:00' } }, at(3)), false);
  assert.equal(inQuietHours(null, at(3)), false);
  assert.equal(inQuietHours({}, at(3)), false);
});

test('defaultLife has exactly the new wants (alive3 V11: lust) and nothing from the old life', () => {
  const d = defaultLife(at(10));
  assert.deepEqual(Object.keys(d.needs).sort(), ['attention', 'boredom', 'competence', 'energy', 'lust', 'whim']);
  assert.equal(d.needs.energy, Math.round(energyFor(tx(at(10)))));
  assert.deepEqual([d.needs.boredom, d.needs.attention, d.needs.competence, d.needs.whim, d.needs.lust], [30, 40, 40, 35, 35]);
  assert.equal(d.activity, 'idle');
  for (const k of ['fatigue', 'asleep', 'sleptAt', 'wokenAt', 'restUntil', 'activity', 'activityDetail', 'activityAt',
    'lastTick', 'lastAddressed', 'lastSelfStep']) assert.ok(k in d, k);
  const json = JSON.stringify(d);
  for (const bad of ['hunger', 'comfort', 'stress', 'social', 'bike', 'temperature', 'location', 'register']) assert.ok(!json.includes(bad), bad);
});

test('an old saved life loads clean (old keys dropped, numbers clamped)', () => {
  const old = { needs: { energy: 72, hunger: 35, social: 55, boredom: 300, comfort: 60, stress: 28 }, bike: 58,
    activity: 'on the morning routes', location: 'somewhere', temperature: 44, asleep: false, lastTick: at(9) };
  const life = new Life(old);
  assert.deepEqual(Object.keys(life.s.needs).sort(), ['attention', 'boredom', 'competence', 'energy', 'lust', 'whim']);
  assert.equal(life.s.needs.lust, 35, 'an old life gets the new want at its start');
  assert.equal(life.s.needs.boredom, 100);
  assert.equal(life.s.activity, 'idle');
  for (const k of ['bike', 'location', 'temperature']) assert.ok(!(k in life.s), k);
  const busy = new Life({ activity: 'searching', activityDetail: 'x' });
  assert.equal(busy.s.activity, 'idle', 'a fresh page starts idle');
  assert.equal(new Life({ asleep: true }).s.activity, 'dozing');
});

test('needs drift by the hour: boredom when nothing happens, attention when not looked at', () => {
  const t0 = at(10);
  const life = new Life({ ...defaultLife(t0), lastTick: t0 });
  life.tick(t0 + HOUR);
  const n = life.s.needs;
  assert.ok(Math.abs(n.boredom - 40) < 1e-6, `boredom ${n.boredom}`);
  assert.ok(Math.abs(n.attention - 46) < 1e-6);
  assert.ok(Math.abs(n.competence - 42) < 1e-6);
  assert.ok(Math.abs(n.whim - 39) < 1e-6);
  // being looked at satisfies the want to be looked at
  life.tick(t0 + 2 * HOUR, { lookedAt: true });
  assert.ok(Math.abs(n.attention - 16) < 1e-6, `attention ${n.attention}`);
  // something had her attention lately: no boredom gain
  life.onResult(t0 + 2 * HOUR + 5 * MIN);
  const b = n.boredom;
  life.tick(t0 + 2 * HOUR + 9 * MIN);
  assert.equal(n.boredom, b);
  // clamps at 100 and catches up at most 8 h
  life.tick(t0 + 40 * HOUR);
  assert.ok(n.boredom <= 100 && n.whim <= 100 && n.attention <= 100 && n.competence <= 100);
  assert.ok(Math.abs(n.competence - (44 - 5 + 2 * (9 / 60) + 16)) < 0.01, `competence ${n.competence}`);   // 8 h cap
});

test('energy follows the clock minus talk fatigue, which recovers', () => {
  const t0 = at(10);
  const life = new Life({ ...defaultLife(t0), lastTick: t0 });
  life.tick(t0 + 30 * MIN, { talking: true });
  assert.ok(Math.abs(life.s.fatigue - 6) < 1e-6);
  assert.ok(Math.abs(life.s.needs.energy - (energyFor(tx(t0 + 30 * MIN)) - 6)) < 1e-6);
  life.tick(t0 + 4 * HOUR, { talking: true });
  assert.equal(life.s.fatigue, 20);                               // capped
  life.tick(t0 + 5 * HOUR);
  assert.ok(Math.abs(life.s.fatigue - 10) < 1e-6);                // -10/h
  life.tick(t0 + 7 * HOUR);
  assert.equal(life.s.fatigue, 0);
  assert.ok(Math.abs(life.s.needs.energy - energyFor(tx(t0 + 7 * HOUR))) < 1e-6);
});

test('he dozes only in the house quiet hours after 20 quiet minutes; talking wakes him', () => {
  const t0 = at(23, 0);
  const life = new Life({ ...defaultLife(t0), lastTick: t0, lastAddressed: t0 }, { house: () => HOUSE });
  life.tick(t0 + 10 * MIN);
  assert.equal(life.s.asleep, false, 'addressed 10 min ago');
  life.tick(t0 + 21 * MIN);
  assert.equal(life.s.asleep, true);
  assert.equal(life.activityText(), 'gone quiet');
  assert.equal(life.snapshot(t0 + 21 * MIN).quiet, true);
  // addressed -> awake (the house rule put him down, not his clock: his energy is the Texas clock's)
  life.onHeard(t0 + 60 * MIN);
  assert.equal(life.wakeUp(t0 + 60 * MIN, 'addressed'), 'addressed');
  assert.equal(life.s.asleep, false);
  // 20 quiet minutes later she's out again
  life.tick(t0 + 81 * MIN);
  assert.equal(life.s.asleep, true);
  // the safety net: if the mind only calls onHeard, the next tick wakes her
  life.onHeard(t0 + 90 * MIN);
  life.tick(t0 + 90 * MIN + 1000);
  assert.equal(life.s.asleep, false);
  // quiet hours end -> up
  life.tick(at(1, 0, 5));
  assert.equal(life.s.asleep, true);
  life.tick(at(7, 1, 5));
  assert.equal(life.s.asleep, false);
  assert.equal(life.s.activity, 'idle');
});

test('no house (or quiet hours off) means no automatic sleep; a nap she chose ends on its own', () => {
  const t0 = at(23, 30);
  const free = new Life({ ...defaultLife(t0), lastTick: t0 });
  free.tick(t0 + 2 * HOUR);
  assert.equal(free.s.asleep, false);
  const off = new Life({ ...defaultLife(t0), lastTick: t0 }, { house: { quietHours: { on: false, start: '23:00', end: '07:00' } } });
  off.tick(t0 + HOUR);
  assert.equal(off.s.asleep, false);
  const t1 = at(14);
  const nap = new Life({ ...defaultLife(t1), lastTick: t1 }, { house: () => HOUSE });
  nap.sleep(t1);
  nap.tick(t1 + 60 * MIN);
  assert.equal(nap.s.asleep, true);
  nap.tick(t1 + 95 * MIN);
  assert.equal(nap.s.asleep, false);
});

test('rest is his own choice: minutes, 1..60 (a number over 120 is seconds: his <wait> runs in seconds)', () => {
  const t0 = at(15);
  const life = new Life({ ...defaultLife(t0), lastTick: t0 });
  assert.equal(life.rest(999, t0), 17, '999 seconds');
  assert.equal(life.rest(300, t0), 5, '"rest 300" is five minutes, never five hours');
  assert.equal(life.rest(90, t0), 60);
  assert.equal(life.rest(0, t0), 1);
  assert.equal(life.rest(30, t0), 30);
  assert.equal(life.isResting(t0 + 29 * MIN), true);
  assert.equal(life.activityText(), 'lying low');
  life.tick(t0 + 31 * MIN);
  assert.equal(life.isResting(t0 + 31 * MIN), false);
  assert.equal(life.s.activity, 'idle');
});

test('activity text is only what he is really doing', () => {
  const life = new Life(defaultLife());
  const exp = { idle: 'loafing', talking: 'talking with them', writing: 'writing in your own books',
    mirror: 'looking at yourself', dozing: 'gone quiet', resting: 'lying low' };
  for (const [k, v] of Object.entries(exp)) { life.setActivity(k); assert.equal(life.activityText(), v); }
  life.setActivity('searching', '1909 cent auction');
  assert.equal(life.activityText(), 'looking up "1909 cent auction"');
  life.setActivity('reading', 'x'.repeat(70));
  const t = life.activityText();
  assert.ok(t.startsWith('reading "') && t.length <= 'reading ""'.length + 40, t);
  life.setActivity('delivering', 'packages');
  assert.equal(life.s.activity, 'idle');
  assert.equal(life.activityText(), 'loafing');
});

test('energy bands and feelings', () => {
  const life = new Life(defaultLife());
  const n = life.s.needs;
  Object.assign(n, { energy: 85, boredom: 10, attention: 10, competence: 10, whim: 10 });
  assert.equal(life.energyBand(), 'wide awake');
  // (MIND1) feelings() is the IN YOU text: nothing at rest (energy stays in CURRENT STATE, by its band)
  assert.equal(life.feelings(), '', 'at rest: nothing');
  n.energy = 60; assert.equal(life.energyBand(), 'fine');
  n.energy = 40; assert.equal(life.energyBand(), 'low');
  n.energy = 20; assert.equal(life.energyBand(), 'sleepy');
  Object.assign(n, { energy: 60, boredom: 70, attention: 75, competence: 80, whim: 76 });
  assert.equal(life.feelings(), 'not looked at enough · bored · restless', 'no competence line');
  Object.assign(n, { boredom: 90, attention: 90, whim: 10 });
  assert.equal(life.feelings(), 'starved for eyes · bored stiff');
  n.energy = 30;
  assert.doesNotMatch(life.feelings(), /sleep|awake|\d/);
});

test('context() is the clock label only (alive3 V6: no machine words on his day); nothing with the owner\'s time sense off', () => {
  const t0 = at(14, 14);
  const life = new Life({ ...defaultLife(t0), lastTick: t0 });
  Object.assign(life.s.needs, { energy: 60, boredom: 10, attention: 10, competence: 10, whim: 10 });
  assert.equal(life.context(t0), 'Fri Dec 4 · 2:14 PM');
  life.setActivity('searching', 'storm warnings', t0);
  life.s.needs.boredom = 80;
  assert.equal(life.context(t0), 'Fri Dec 4 · 2:14 PM');
  assert.match(life.context(), /^\w{3} \w{3} \d{1,2} · \d{1,2}:\d{2} (AM|PM)$/);
  // the builder view still reads his wants by word
  assert.equal(life.feelings(), 'bored');
  const off = new Life({ ...defaultLife(t0), lastTick: t0 }, { house: () => ({ senses: { time: 'off' } }) });
  assert.equal(off.context(t0), '');
});

test('onHeard / onResult / onSelfStep move the wants as specified', () => {
  const life = new Life(defaultLife());
  const n = life.s.needs;
  Object.assign(n, { boredom: 50, attention: 50, competence: 50, whim: 50 });
  life.onHeard(1000);
  assert.deepEqual([n.boredom, n.attention, life.s.lastAddressed], [35, 42, 1000]);
  life.onResult();
  assert.deepEqual([n.boredom, n.competence], [25, 45]);
  life.onSelfStep('browse', 2000);
  assert.deepEqual([n.whim, n.boredom, n.competence, life.s.lastSelfStep], [20, 5, 45, 2000]);
  life.onSelfStep('quest');
  assert.deepEqual([n.whim, n.boredom, n.competence], [0, 0, 20]);
  life.onSelfStep('experiment');
  assert.equal(n.competence, 0);
});

test('snapshot() for the governor and the builder view', () => {
  const t0 = at(23, 30);
  const life = new Life({ ...defaultLife(t0), lastTick: t0, lastAddressed: t0 }, { house: () => HOUSE });
  const s = life.snapshot(t0);
  assert.deepEqual(Object.keys(s).sort(), ['asleep', 'attention', 'boredom', 'competence', 'daypart', 'energyBand', 'lust', 'phoneDaypart', 'quiet', 'whim']);
  assert.equal(s.daypart, texasClock(t0).daypart, 'his day part is Texas time');
  assert.equal(s.phoneDaypart, 'late');
  assert.equal(s.quiet, true);
  assert.equal(s.asleep, false);
});

test('none of the old identity\'s assumptions remain in the life/senses files', () => {
  const files = ['js/life.js', 'js/senses.js', 'js/eyes.js', 'js/ears.js', 'serve.py'];
  const badCase = /\bWORK\b|ROUTE|EMERGENCY/;     // the old constants (case-sensitive: "unknown route" is fine)
  // (America/Chicago is his clock now: Texas time is canon)
  const bad = /workWindow|registerFor|\bregister\b|temperature|\bstress\b|\bfarm\b|\bdad\b|\bJim\b|Clementine|courier|blue thing|bedtime|\bwarm\(/i;
  // allowed: the migration's old-canon filter, its owner-relation words and archive labels in serve.py, the privacy
  // gate's owner-relation words ("dad" is how they name their people), and the AudioWorklet API in ears.js
  // (alive3: a request's sampling field, 'temperature': 0 on the FIT CHECK glance, is no weather; nor is the phone's own
  // battery reading from termux-battery-status, A3's heat of the phone)
  const allowed = /OLD_PERSONA|OLD_CANON_PEOPLE|HELD_RELATION|PRIV_RELATION_WORDS|atexit\.register|registerProcessor|registered|registering|'temperature': 0\b|d\.get\('temperature'\)|d\['temperature'\]/;
  const hits = [];
  for (const f of files) {
    readFileSync(path.join(LIVE, f), 'utf8').split('\n').forEach((line, i) => {
      if ((bad.test(line) || badCase.test(line)) && !allowed.test(line)) hits.push(`${f}:${i + 1}: ${line.trim()}`);
    });
  }
  assert.deepEqual(hits, []);
  const life = readFileSync(path.join(LIVE, 'js/life.js'), 'utf8');
  for (const gone of ['export const TZ', 'WORK', 'ROUTE_SPOTS', 'isEmergency', 'workWindow', 'get register', 'warm(', 'isQuiet']) {
    assert.ok(!life.includes(gone), gone);
  }
});
