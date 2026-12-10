import fs from 'fs';
import { checkTrace } from '/home/user/kyoko-agent/taylor/live/js/self.js';
const doc = fs.readFileSync('/home/user/kyoko-agent/taylor/live/persona/Taylor_ID.txt', 'utf8').split('\n');
const out = [];
doc.forEach((l, i) => { const m = /`([^`]{3,})`/g; let x; if (/Thinking:|^- [A-Z]|in your words/.test(l)) while ((x = m.exec(l))) out.push([i + 1, x[1]]); });
for (const [n, t] of out) { for (const input of ['hey', '']) { const r = checkTrace(t, { input, isFirst: true }); if (r.final !== t) console.log(n, JSON.stringify(input), JSON.stringify(t), '->', JSON.stringify(r.final), r.flags.restated ? 'restated' : '', r.flags.banned.join(','), r.flags.tidy ? 'tidy' : '', r.flags.meta ? 'meta' : ''); } }
console.log('checked', out.length);
const extra = ["Taylor considers the outfit.", "he's fixing the hem again, bless him.", "I'm fixing to tell them.", "alright, them again.", "okay so they want a read."];
for (const t of extra) { const r = checkTrace(t, { input: 'hey', isFirst: true }); console.log(JSON.stringify(t), '->', JSON.stringify(r.final), r.extra); }
