const B='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/aging_build/js/aging/';
const A = await import(B+'agemath.js'); const L = await import(B+'ledger.js');
import fs from 'node:fs';
const curves = JSON.parse(fs.readFileSync(B+'curves.json','utf8'));
const BORN = Date.parse('2026-12-09T20:15:00.000Z');
const clone=x=>JSON.parse(JSON.stringify(x));
const net = t => ({dateMs: Math.floor(t/1000)*1000, sinceMs: t%1000});
const rd=(f,tt,netOn=true,more={})=>L.readAge(f,{wallMs:tt,net:netOn?net(tt):null,curves,curvesSha:'x',...more});
let f={ledger:null,self:{born:{at:A.isoOf(BORN),from:'first words'},clock:{maxSeenMs:BORN,trustedMs:BORN}}};
for (let d=0; d<=365; d+=5) f = rd(f, BORN+d*A.DAY_MS).files;
const t = BORN + 366*A.DAY_MS;
f.ledger.use = {...f.ledger.use, AU12_L: 100, runH: 1000, at: A.isoOf(t - A.HOUR_MS)};
// papers back-dated one hour before the ledger's save, with 8000 AU-hours
const papers = { aging: {...clone(f.ledger), use: {...f.ledger.use, AU12_L: 8000, at: A.isoOf(t - 2*A.HOUR_MS)}} };
const r = rd({...f, papers}, t, true, {restore:{confirmOlderBorn:false}});
console.log('backdated papers use: AU12_L', r.files.ledger.use.AU12_L, 'repairs', r.diary.map(d=>d.what));
// useAdd with clock flip-flop
let u = { AU12_L: 0, at: A.isoOf(t) }; let total=0;
for (let i=0;i<10;i++){ const now = i%2 ? t + i*60000 : t - 10*A.HOUR_MS; const res = L.useAdd(u, {AU12_L: 9}, now); u=res.use; }
console.log('useAdd flip-flop 10 calls over ~10 real min: AU12_L =', u.AU12_L);
// birthday same-date flag change spends the correction
const led = L.ledgerNew({at:A.isoOf(BORN), bornAt:A.isoOf(BORN), curvesSha:'x'});
const s1 = L.setBirthday(led, {month:3, day:3}, BORN+1000);
const s2 = L.setBirthday(s1.ledger, {month:3, day:3, feb29:'mar1'}, BORN+2000);
console.log('flag-only change status', s2.status, 'corrected', s2.ledger.birthday.corrected);
// amount with NaN A0
console.log('amount A0 NaN', A.amount(curves, 'earLength', 30, NaN));
