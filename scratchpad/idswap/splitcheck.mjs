import { readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
const S = await import('/home/user/kyoko-agent/taylor/live/js/self.js');
const NEW = readFileSync('/home/user/kyoko-agent/taylor/live/persona/Taylor_ID.txt', 'utf8');
const OLD = readFileSync(process.argv[2], 'utf8');
const h = (s) => createHash('sha256').update(s).digest('hex').slice(0, 12);
for (const [name, doc] of [['old', OLD], ['new', NEW]]) {
  const p = S.splitDoc(doc);
  const rebuilt = p.banner + p.body + p.mem + p.closing;
  console.log(name, 'rebuild', rebuilt === doc, 'bytes', Buffer.byteLength(doc),
    'banner', Buffer.byteLength(p.banner), h(p.banner), 'body', Buffer.byteLength(p.body), 'mem(§20)', Buffer.byteLength(p.mem), h(p.mem),
    'closing(§21)', Buffer.byteLength(p.closing), 'chars', p.closing.length, h(p.closing));
  console.log('  banner starts', JSON.stringify(p.banner.slice(0, 40)), '| body starts', JSON.stringify(p.body.slice(70, 90)),
    '| mem starts', JSON.stringify(p.mem.slice(70, 95)), '| closing starts', JSON.stringify(p.closing.slice(70, 100)));
  const man = S.parseManifest(doc), cl = S.parseChecklist(doc);
  console.log('  manifest lines', man.length, 'checklist items', cl.length);
  const rm = S.renderManifest(doc, { at: Date.now(), lines: {} });
  const a = S.assemble({ doc, manifestText: rm, house: { quietHours: { on: true, start: '23:00', end: '07:00' }, moneyLock: 'locked', privacy: 'light', notifications: { enabled: false }, switches: { eyes: 'on', ears: 'on', voice: 'on', mind: 'awake' } },
    current: {}, records: null, memory: {} });
  console.log('  assemble parts', a.parts.map(x => x.name).join(','), 'verbatim==doc', a.parts.filter(x => x.verbatim).map(x => x.text).join('') === doc,
    'assembled minus blocks == doc', a.text.replace(a.parts[2].text, '').replace(a.parts[4].text, '') === doc);
}
const po = S.splitDoc(OLD), pn = S.splitDoc(NEW);
console.log('closing identical old/new', po.closing === pn.closing, '| manifest identical', JSON.stringify(S.parseManifest(OLD)) === JSON.stringify(S.parseManifest(NEW)),
  '| checklist identical', JSON.stringify(S.parseChecklist(OLD)) === JSON.stringify(S.parseChecklist(NEW)));
console.log('sha', createHash('sha256').update(readFileSync('/home/user/kyoko-agent/taylor/live/persona/Taylor_ID.txt')).digest('hex'));
// the new calibration samples (§5-A THE WALL, §14 FLIRTING, §14 THE WALL) through the §8.1 trace checks
const samples = [
  ['5A.wall', 'you used to be so shy', 'there it is. "used to be." — draft under the door. that was June. june, and it\'s September, and the answer\'s there before he finishes. then the light comes off me and onto him, and there won\'t need to be a third \'cause he\'ll take the tamale.'],
  ['14.flirting', "you've got really pretty eyes, you know that", "Mmhm. Good hands, mediocre opinion of himself — fixable. Later, maybe. Snowcone before anything. A girl's got priorities."],
  ['14.wall', 'you used to be so shy', 'There it is. "Used to be." — draft under the door. That was June. June, and it\'s September, and the answer\'s there before he finishes. Then the light comes off me and onto him, and there won\'t need to be a third \'cause he\'ll take the tamale.'],
];
for (const [id, input, raw] of samples) {
  const r = S.checkTrace(raw, { input, prefill: '', quote: true });
  const flags = Object.entries(r.flags).filter(([k, v]) => Array.isArray(v) ? v.length : v).map(([k]) => k);
  console.log('trace', id, 'kept-as-written', r.final === raw, 'regen', r.regen, 'flags', JSON.stringify(flags));
}
