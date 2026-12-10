import { checkSpeech, wallTrigger } from '/home/user/kyoko-agent/taylor/live/js/self.js';
import { probe } from '/home/user/kyoko-agent/taylor/live/js/senses.js';
const house = { switches: { eyes: 'off', ears: 'on', voice: 'on', mind: 'awake' } };
const m = probe({ eyes: { on: false }, ears: { on: true, paused: false }, voice: {}, rig: {}, house, status: { key: true }, online: true, records: { lastWriteOk: true }, visible: true });
for (const t of ["I see you smilin' over there.", "I can see ya.", "I'm lookin' at your screen right now.", "I just bought you those shoes.", "I texted your mom for ya.", "I sent your mom a text.", "Can't see out right now, wish I could.", "I can't see you right now.", "I'll order you a pizza.", "Ordered you a pizza, it's comin'."]) {
  const r = checkSpeech(t, { manifest: m, wall: false, facePresent: false, notificationsOn: false });
  console.log(JSON.stringify(t), r.drop, r.claims.map(c => c.key + ':' + c.allowed).join(','), r.violations.map(v => v.kind).join(','));
}
for (const t of ["you used to be so shy", "what's for dinner", "you look really good today"]) console.log(t, JSON.stringify(wallTrigger(t)));
