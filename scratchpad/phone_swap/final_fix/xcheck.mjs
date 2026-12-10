import fs from 'node:fs';
import { privateCheck, heardModel } from '/home/user/kyoko-agent/taylor/live/js/guards.js';
const C = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const mem = { them: { name: null, facts: [] }, people: {}, history: C.words.map(w => ({ role: 'user', content: `[head]\nThey type: "${w}"` })), stats: {} };
const now = 1800000000000;
const out = {};
for (const q of C.queries) { const r = privateCheck(q, { memory: mem, now }); out[q] = r.hits.map(h => h.show).sort(); }
out.__model = heardModel(C.words);
console.log(JSON.stringify(out));
