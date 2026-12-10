const B='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/aging_build/js/aging/';
const A = await import(B+'agemath.js'); const L = await import(B+'ledger.js');
import fs from 'node:fs';
const curves = JSON.parse(fs.readFileSync(B+'curves.json','utf8'));
const BORN = Date.parse('2026-12-09T20:15:00.000Z');
const net = t => ({dateMs: Math.floor(t/1000)*1000, sinceMs: t%1000});
const rd=(f,tt,netOn=true,more={})=>L.readAge(f,{wallMs:tt,net:netOn?net(tt):null,curves,curvesSha:'x',...more});
const far = Date.UTC(2060,0,1);
let f={ledger:null,self:{born:{at:A.isoOf(BORN),from:'first words'},clock:{maxSeenMs:far,trustedMs:BORN}}};
let r = rd(f, BORN+5000, false); console.log('offline genesis at', r.files.ledger.genesis.at, 'Pvis', r.Pvis, 'use.since', r.files.ledger.use.since);
f = r.files;
for (let d=1; d<=400; d++){ r = rd(f, BORN+d*A.DAY_MS, true); f=r.files; }
console.log('after 400 days online: chain kinds', JSON.stringify(f.ledger.chain.reduce((a,e)=>(a[e.kind]=(a[e.kind]||0)+1,a),{})), 'Pvis', r.Pvis, 'genesis.at still', f.ledger.genesis.at, 'repairs', r.diary.length);
