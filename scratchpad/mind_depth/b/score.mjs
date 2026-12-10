import fs from 'fs';
const A = process.argv[2];
const { himScore, repairThought } = await import(A + '/js/voicecheck.js');
const T = JSON.parse(fs.readFileSync(A + '/tests/unit/mind/fixtures/live_thoughts.json')).thoughts;
const rank = { OWN: 2, MIXED: 1, NARRATOR: 0 };
const sc = T.map(t => { const ctx = { brackets: t.brackets, input: t.input, raw: t.final }; const r = repairThought(t.final, ctx); return { ...t, s: himScore(r.final, t.says, ctx) }; });
for (const t of sc) console.log(t.rating.padEnd(8), String(t.s).padStart(3), t.id + '#' + t.n);
let ok = 0, n = 0; const bad = [];
for (const a of sc) for (const b of sc) if (a.cell === b.cell && a.n === b.n && rank[a.rating] > rank[b.rating]) { n++; if (a.s > b.s) ok++; else bad.push(`${a.id}#${a.n}(${a.s}) vs ${b.id}#${b.n}(${b.s})`); }
console.log('pairs', n, 'ok', ok, (ok / n).toFixed(2)); console.log(bad.join('\n'));
