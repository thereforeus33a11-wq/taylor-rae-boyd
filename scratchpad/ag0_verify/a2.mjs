const B='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/aging_build/js/aging/';
const A = await import(B+'agemath.js'); const L = await import(B+'ledger.js');
import fs from 'node:fs';
const curves = JSON.parse(fs.readFileSync(B+'curves.json','utf8'));
const BORN = Date.parse('2026-12-09T20:15:00.000Z');
const clone = x=>JSON.parse(JSON.stringify(x));
const net = t => ({dateMs: Math.floor(t/1000)*1000, sinceMs: t%1000});
const realP = t => 22 + (t-BORN)/A.YEAR_MS;
const rd=(f,tt,netOn=true,more={})=>L.readAge(f,{wallMs:tt,net:netOn?net(tt):null,curves,curvesSha:'x',...more});
let files={ledger:null,self:{born:{at:A.isoOf(BORN),from:'first words'},clock:{maxSeenMs:BORN,trustedMs:BORN}}};
for(let d=0;d<=30;d+=1){ files=rd(files,BORN+d*A.DAY_MS+1234).files; }
const backup = clone(files.ledger);  // aging.json at day 30
for(let d=31;d<=60;d+=1){ files=rd(files,BORN+d*A.DAY_MS+1234).files; }
const t = BORN + 60*A.DAY_MS + 5000;
const shown = files.ledger.hw.P;
// old aging.json backup restored, self.json current, offline restart
{ const f = {ledger: clone(backup), self: clone(files.self)}; const r = rd(f, t, false);
  console.log('old aging.json restored, offline: shown before', shown, 'now', r.Pvis, 'drop days', (shown - r.Pvis)*365.2425, 'held', r.held.map(h=>h.from), 'diary', r.diary.length); 
  const r2 = rd(r.files, t+1000, false); console.log('  next offline read', r2.Pvis);
}
// ledger hw lowered only (half-write), offline restart
{ const f = clone(files); f.ledger.hw.P = 22; const r = rd(f, t, false); console.log('ledger hw lowered only, offline:', (shown - r.Pvis)*365.2425*86400, 's down'); }
// Date header 10 minutes behind after a restart
{ const f = clone(files); const r = L.readAge(f,{wallMs:t,net:{dateMs:t-600000,sinceMs:0},curves,curvesSha:'x'}); console.log('Date 10 min behind:', (shown - r.Pvis)*365.2425*86400, 's down; diary', r.diary.map(d=>d.what+':'+d.why)); }
// skew null case: Date behind such that born > net+1day? born at t0; Date 1 day behind right after born
{ let f={ledger:null,self:{born:{at:A.isoOf(BORN),from:'first words'},clock:{maxSeenMs:BORN,trustedMs:BORN}}};
  const r1 = rd(f, BORN+1000); f=r1.files; console.log('first', r1.Pvis);
  const r2 = L.readAge(f,{wallMs:BORN+2000,net:{dateMs:BORN-A.DAY_MS+3600000,sinceMs:0},curves,curvesSha:'x'}); console.log('Date 23h behind just after day 0 ->', r2.Pvis, r2.diary.map(d=>d.what+':'+d.why));
  const r3 = L.readAge(f,{wallMs:BORN+2000,net:{dateMs:BORN-A.DAY_MS-3600000,sinceMs:0},curves,curvesSha:'x'}); console.log('Date 25h behind just after day 0 ->', r3.Pvis, r3.wrote, r3.diary.map(d=>d.what+':'+d.why));
}
