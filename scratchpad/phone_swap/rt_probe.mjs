import { readFileSync } from 'node:fs';
const LIVE = '/home/user/kyoko-agent/taylor/live';
const S = await import(LIVE + '/js/self.js');
const { probe } = await import(LIVE + '/js/senses.js');
const doc = readFileSync('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/phone_swap/Taylor_ID_him.txt', 'utf8');
const house = { quietHours: { on: false }, moneyLock: 'locked', privacy: 'light', notifications: { enabled: false }, switches: { eyes: 'on', ears: 'on', voice: 'on', mind: 'awake' } };
for (const [name, args] of [['online', { status: { key: true }, online: true }], ['offline', { status: null, online: false }]]) {
  const m = probe({ eyes: { on: true }, ears: { on: true }, voice: {}, rig: { loaded: false, notDrawn: true }, house, records: { lastWriteOk: true }, visible: true, now: Date.now(), ...args });
  const mt = S.renderManifest(doc, m);
  const rt = S.runtimeBlock({ manifestText: mt, house, current: {} });
  console.log('---', name);
  console.log(mt.split('\n').filter(l => /BROWSING|TEMP BODY|AUDIBLE/.test(l)).join('\n'));
  console.log(rt.split('\n').filter(l => /front camera|look things up|web isn't|body movements|grown adults/.test(l)).join('\n'));
}
