// golden copies of his house rules and runtime block, taken BEFORE any Free will edit (design 10.1.7 / 10.1.8)
import { readFileSync, writeFileSync } from 'node:fs';
import crypto from 'node:crypto';
const LIVE = '/home/user/kyoko-agent/taylor/live';
const S = await import(LIVE + '/js/self.js');
const DOC = readFileSync(LIVE + '/persona/Taylor_ID.txt', 'utf8');
const KEYS = S.MANIFEST_KEYS;
const man = (on) => ({ at: 1765000000000, lines: Object.fromEntries(KEYS.map(k => [k, on.includes(k) ? { on: true, why: 'running' } : { on: false, why: 'not wired in this house' }])) });
const MANS = {
  full: man(['FRONT CAM', 'CONTINUOUS MIC', 'BROWSING', 'FILES/MEDIA', 'AUDIBLE SPEECH', 'TEMP BODY (2D)', 'VISIBLE', 'EXPRESSION', 'VOICE SYNC', 'MOTION']),
  bare: man(['AUDIBLE SPEECH']),
};
const houses = {};
for (const q of [true, false]) for (const p of ['light', 'standard', 'close']) for (const n of [true, false]) {
  houses[`q${+q}_${p}_n${+n}`] = { quietHours: { on: q, start: '22:30', end: '06:45' }, moneyLock: 'locked', privacy: p,
    notifications: { enabled: n }, switches: { eyes: 'on', ears: 'on', voice: 'on', mind: 'awake' }, pausedAt: null, updatedAt: 0 };
}
houses.empty = {};
houses.nullish = null;
const current = { weekday: 'Tue', date: 'Dec 8', daypart: 'evening', tz: 'America/Chicago', energyBand: 'fine', sha256: 'fd940e105f91', abCount: 3,
  abLatestAt: '2026-12-07T20:00:00Z', texas: { time: '7:00 PM', daypart: 'evening', sameZone: true } };
const out = { houseRules: {}, runtime: {} };
for (const [k, h] of Object.entries(houses)) out.houseRules[k] = S.houseRulesText(h);
for (const [mk, m] of Object.entries(MANS)) {
  const mt = S.renderManifest(DOC, m);
  for (const hk of ['q1_light_n0', 'q0_close_n1', 'empty']) {
    const t = S.runtimeBlock({ manifestText: mt, house: houses[hk], current });
    out.runtime[`${mk}_${hk}`] = { sha256: crypto.createHash('sha256').update(t).digest('hex'), length: t.length };
  }
}
out.inputs = { current, manifests: { full: MANS.full.lines ? Object.keys(MANS.full.lines).filter(k => MANS.full.lines[k].on) : [], bare: ['AUDIBLE SPEECH'] }, manAt: 1765000000000 };
writeFileSync(process.argv[2], JSON.stringify(out, null, 1));
console.log(Object.keys(out.houseRules).length, 'house fixtures;', Object.keys(out.runtime).length, 'runtime blocks');
