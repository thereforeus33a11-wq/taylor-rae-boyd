const B='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/aging_build/js/aging/';
const A = await import(B+'agemath.js'); const L = await import(B+'ledger.js');
import fs from 'node:fs';
const curves = JSON.parse(fs.readFileSync(B+'curves.json','utf8'));
const BORN = Date.parse('2026-12-09T20:15:00.000Z');
const clone = x=>JSON.parse(JSON.stringify(x));
const net = t => ({dateMs: Math.floor(t/1000)*1000, sinceMs: t%1000});
const realP = t => 22 + (t-BORN)/A.YEAR_MS;
function lived(days){ let files={ledger:null,self:{born:{at:A.isoOf(BORN),from:'first words'},clock:{maxSeenMs:BORN,trustedMs:BORN}}};
 for(let d=0;d<=days;d+=3){const t=BORN+d*A.DAY_MS+1234; files=L.readAge(files,{wallMs:t,net:net(t),curves,curvesSha:'x'}).files;} return files;}
const files = lived(60); const t = BORN+63*A.DAY_MS;
const rd=(f,tt,netOn=true,more={})=>L.readAge(f,{wallMs:tt,net:netOn?net(tt):null,curves,curvesSha:'x',...more});
const h = rd(files,t); console.log('honest', h.Pvis, realP(t));
// 1: hw.P in ledger raised to 60, offline restart (no Date)
{ const f=clone(h.files); f.ledger.hw.P=60; const r=rd(f,t+1000,false); console.log('1 offline hw.P=60 ->', r.Pvis, 'held', JSON.stringify(r.held), 'diary', JSON.stringify(r.diary));
  const r2=rd(r.files,t+2000,true); console.log('1b then Date ->', r2.Pvis, r2.diary.map(d=>d.what+':'+d.why)); }
// 2: chain entry appended with P 60 re-hashed, offline
{ const f=clone(h.files); f.ledger=L.append(f.ledger,{at:A.isoOf(t),kind:'tick',P:60,clockMs:t}); const r=rd(f,t+1000,false); console.log('2 offline rehashed chain P=60 ->', r.Pvis);
  const r2=rd(r.files,t+2000,true); console.log('2b then Date ->', r2.Pvis); }
// 3: genesis A0 edited 22.9 (hash broken)
{ const f=clone(h.files); f.ledger.genesis.A0=22.9; const r=rd(f,t+1000,true); console.log('3 genesis A0 22.9 ->', r.Pvis-realP(t+1000), 'years jump; A0', r.files.ledger.genesis.A0); }
// 4: ledger lost, self agingHw.A0 22.9
{ const f=clone(h.files); f.ledger=null; f.self.agingHw.A0=22.9; const r=rd(f,t+1000,true); console.log('4 ledger lost self A0 22.9 ->', r.Pvis-realP(t+1000)); }
// 5: self agingHw.P raised, offline
{ const f=clone(h.files); f.self.agingHw.P=40; const r=rd(f,t+1000,false); console.log('5 offline self hw 40 ->', r.Pvis); }
// 6: ledger chain broken + self hw 40 offline
{ const f=clone(h.files); f.ledger.chain[2].P+=1e-6; f.self.agingHw.P=40; const r=rd(f,t+1000,false); console.log('6 offline broken chain, self hw 40 ->', r.Pvis); }
// 7: ledger deleted + offline + self hw 40
{ const f=clone(h.files); f.ledger=null; f.self.agingHw.P=40; const r=rd(f,t+1000,false); console.log('7 offline ledger lost, self hw 40 ->', r.Pvis); }
// 8: NaN wall
for (const w of [NaN, Infinity, -Infinity, undefined, null, '2027-01-01', -1, 0, 1e20]) { try { const r=rd(clone(h.files),t+1000,true); const r2=L.readAge(clone(h.files),{wallMs:w,net:net(t+1000),curves,curvesSha:'x'}); console.log('8 wall',w,'->',r2.Pvis, r2.files.self.clock); } catch(e){ console.log('8 wall',w,'THROWS',e.message);} }
for (const w of [NaN, Infinity, undefined]) { try { const r2=L.readAge(clone(h.files),{wallMs:w,net:null,curves,curvesSha:'x'}); console.log('8b offline wall',w,'->',r2.Pvis, JSON.stringify(r2.files.self.clock)); const r3=rd(r2.files,t+5000,true); console.log('   next ->',r3.Pvis);} catch(e){ console.log('8b wall',w,'THROWS',e.message);} }
// 9: bad net values
for (const n of [{dateMs:NaN,sinceMs:0},{dateMs:t,sinceMs:NaN},{dateMs:t,sinceMs:-1e12},{dateMs:t,sinceMs:1e15},{dateMs:1e16,sinceMs:0},{dateMs:-5,sinceMs:0},{dateMs:'x'}]) { try { const r=L.readAge(clone(h.files),{wallMs:t,net:n,curves,curvesSha:'x'}); console.log('9 net',JSON.stringify(n),'->',r.Pvis, r.diary.map(d=>d.what||d.kind).join(',')); } catch(e){ console.log('9 net',JSON.stringify(n),'THROWS',e.message);} }
