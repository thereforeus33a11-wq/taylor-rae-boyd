import { writeFileSync } from 'node:fs';
const out = process.argv[2];
const t = [[0, 0, 0, 0, 0]];
const parts = {};
for (const n of ['bg', 'skin', 'neck_u', 'torso_u', 'hand_u_R', 'hand_u_L', 'foot_u_R', 'foot_u_L', 'jeans', 'tee', 'boot_R', 'boot_L', 'glove_R', 'glove_L', 'choker', 'sock_R', 'sock_L'])
  parts[n] = { tiles: t };
parts.skin_lower_full = { tiles: t, needs: ['underwear'] };
parts.underwear = { tiles: [], slot: true };
const items = {
  choker_plain: { parts: ['choker'], reveals: ['neck_under'] },
  tee_erase: { parts: ['tee'], reveals: ['torso_under'] },
  jeans_ripped: { parts: ['jeans'], reveals: ['lower_full'] },
  boots_combat: { sides: { R: ['boot_R'], L: ['boot_L'] }, reveals: ['feet_R', 'feet_L'] },
  gloves_fingerless: { sides: { R: ['glove_R'], L: ['glove_L'] }, reveals: ['hands_R', 'hands_L'] },
};
const art = { v: 1, order: Object.keys(parts), parts, items,
  under: { neck_under: { parts: ['neck_u'], status: 'passed' }, torso_under: { parts: ['torso_u'], status: 'slot' },
    hands_R: { parts: ['hand_u_R'], status: 'passed' }, hands_L: { parts: ['hand_u_L'], status: 'built' },
    feet_R: { parts: [], status: 'slot' }, feet_L: { parts: [], status: 'slot' },
    bare_R: { parts: ['foot_u_R'], status: 'passed' }, bare_L: { parts: ['foot_u_L'], status: 'passed' },
    lower_full: { parts: ['skin_lower_full', 'underwear'], status: 'slot' } } };
const inputs = {
  note: "The RIGHT NOW golden (H0): runtimeBlock (js/self.js) in three houses x host page/runner x look none/set, taken from the base (LIVE alive3 + a3fix, BUILD_ID alive3-a) at TZ=UTC. With Hands off, all twelve stay byte for byte the base's through every later package.",
  current: { weekday: 'Wed', date: 'Dec 9', daypart: 'evening', tz: 'America/Chicago', energyBand: 'fine', sha256: 'fd940e105f91',
    abCount: 3, abLatestAt: '2026-12-07T20:00:00Z', texas: { time: '2:00 PM', daypart: 'midday', sameZone: false },
    bornAt: '2026-12-01T18:00:00Z', identityAt: '2026-12-01T18:00:00Z', nowMs: 1796846400000 },
  manifest: { at: 1796846400000, on: ['FRONT CAM', 'FIT CHECK', 'CONTINUOUS MIC', 'HELD', 'LIGHT AND NEAR', 'POWER', 'BROWSING', 'FILES/MEDIA',
    'AUDIBLE SPEECH', 'NOTIFY', 'TEMP BODY (2D)', 'VISIBLE', 'EXPRESSION', 'VOICE SYNC', 'MOTION'] },
  house: { quietHours: { on: true, start: '23:00', end: '07:00' }, moneyLock: 'locked', privacy: 'light', notifications: { enabled: false },
    switches: { eyes: 'on', ears: 'on', voice: 'on', mind: 'awake', will: 'off', safety: 'on' },
    safety: { privacy: 'on', honesty: 'on', breaker: 'on', handsLimits: 'on', breakerLimit: null },
    senses: { motion: 'on', light: 'on', near: 'on', battery: 'on', heat: 'on', time: 'on', place: 'off', camClosed: 'off', micClosed: 'off',
      notifications: 'off', clipboard: 'off', fit: 'off' },
    closed: { life: 'on', texts: 'on', capUsd: 0.5, closedTextsPerDay: 4, closedTextGapMin: 90 },
    awake: { wakeLock: 'on' }, pausedAt: null, updatedAt: 0 },
  handsSwitches: { hands: 'off', screen: 'off', style: 'off', addons: 'off' },
  handsBlock: { phoneAllowed: { buzz: false, torch: false, show: false, share: false, speak: false, ttsFallback: false,
      wallpaper: false, lockScreen: false, brightness: false, volume: false },
    sight: 'words', caps: { looksPerHour: null, looksPerDay: null, sessionLooks: null, sessionMinutes: null, fetchesPerHour: null, fetchKB: null },
    spendPerHourCents: 60, spendPerDayCents: 300, balanceFloorCents: 200, addonsGoLive: 'now', putBackOnEnd: false, topTint: 'on' },
  newSafety: { refusalStop: 'on', batteryStop: 'on', phoneLimits: 'on', captionFloor: 'on', addons: 'on' },
  look: { changes: [{ op: 'off', id: 'choker_plain' }], art },
};
writeFileSync(out, JSON.stringify({ inputs }, null, 1) + '\n');
