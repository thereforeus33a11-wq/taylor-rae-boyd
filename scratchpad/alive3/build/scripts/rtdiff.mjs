import { readFileSync, writeFileSync } from 'node:fs';
const root = process.argv[2], out = process.argv[3];
const S = await import(root + '/js/self.js');
const FW = JSON.parse(readFileSync(root + '/tests/unit/mind/fixtures/freewill_golden.json', 'utf8'));
const DOC = readFileSync(root + '/persona/Taylor_ID.txt', 'utf8');
const m = { at: FW.inputs.manAt, lines: Object.fromEntries(S.MANIFEST_KEYS.map(k => [k, ['FRONT CAM', 'CONTINUOUS MIC', 'BROWSING', 'FILES/MEDIA', 'AUDIBLE SPEECH', 'TEMP BODY (2D)', 'VISIBLE', 'EXPRESSION', 'VOICE SYNC', 'MOTION'].includes(k) ? { on: true, why: 'running' } : { on: false, why: 'not wired in this house' }])) };
const h = { quietHours: { on: true, start: '22:30', end: '06:45' }, moneyLock: 'locked', privacy: 'light', notifications: { enabled: false }, switches: { eyes: 'on', ears: 'on', voice: 'on', mind: 'awake' }, pausedAt: null, updatedAt: 0 };
writeFileSync(out, S.runtimeBlock({ manifestText: S.renderManifest(DOC, m), house: h, current: FW.inputs.current }));
