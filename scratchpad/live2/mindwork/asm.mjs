import { readFileSync } from 'node:fs';
import * as S from '/home/user/kyoko-agent/taylor/live/js/self.js';
import { probe } from '/home/user/kyoko-agent/taylor/live/js/senses.js';
import { clock, DAYPART_WORDS } from '/home/user/kyoko-agent/taylor/live/js/life.js';
const doc = readFileSync('/home/user/kyoko-agent/taylor/live/persona/Taylor_ID.txt', 'utf8');
const house = { quietHours: { on: true, start: '23:00', end: '07:00' }, moneyLock: 'locked', privacy: 'light', notifications: { enabled: true }, switches: { eyes: 'on', ears: 'on', voice: 'on', mind: 'awake' } };
const m = probe({ eyes: { on: true }, ears: { on: true, paused: false }, voice: {}, rig: {}, house, status: { key: true }, online: true, records: { lastWriteOk: true }, visible: true, now: Date.now() });
const mt = S.renderManifest(doc, m);
const R = new S.Records({ fetch: async () => ({ ok: false }) });
const cur = S.currentFrom({ clock: clock(), daypartWords: DAYPART_WORDS, energyBand: 'fine', records: R, sha256: 'f40c3bc3' });
const a = S.assemble({ doc, manifestText: mt, house, current: cur, records: R, memory: { them: { name: 'Sam', facts: ['likes pie'] }, people: {}, summaries: ['we talked about pie'] } });
const gen = a.parts.filter(p => !p.verbatim).map(p => p.text).join('');
console.log(gen);
const scan = gen.replace(mt, S.manifestHeader(m.at));
for (const re of [S.BANNED_81, S.SUBSTRATE_HARD, /\b(AI|model|prompt|system|token|context|user)\b/i]) { const g = new RegExp(re.source, 'gi'); console.log(re.source.slice(0,30), scan.match(g)); }
