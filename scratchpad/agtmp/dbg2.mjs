import fs from 'node:fs';
import * as A from '../aging_build/js/aging/agemath.js';
import * as L from '../aging_build/js/aging/ledger.js';
const curves = JSON.parse(fs.readFileSync('../aging_build/js/aging/curves.json', 'utf8'));
const BORN = Date.parse('2026-12-09T20:15:00.000Z');
const net = (t) => ({ dateMs: Math.floor(t / 1000) * 1000, sinceMs: t % 1000 });
let files = { ledger: null, self: { born: { at: A.isoOf(BORN), from: 'first words' }, clock: { maxSeenMs: BORN, trustedMs: BORN } } };
for (let d = 0; d <= 10; d += 3) { const t = BORN + d * A.DAY_MS + 1234; files = L.readAge(files, { wallMs: t, net: net(t), curves, curvesSha: 'x' }).files; }
const t = BORN + 11 * A.DAY_MS;
const on = L.readAge(JSON.parse(JSON.stringify(files)), { wallMs: NaN, net: net(t), curves, curvesSha: 'x' });
console.log(on.files.self.clock, t, on.dateApplied, on.datePending, on.why, on.diary);
