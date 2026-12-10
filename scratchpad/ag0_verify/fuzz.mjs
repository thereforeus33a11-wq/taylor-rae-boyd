const B='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/aging_build/';
const A = await import(B+'js/aging/agemath.js'); const L = await import(B+'js/aging/ledger.js');
const { rng } = await import(B+'tests/unit/aging/lib/rng.mjs');
import fs from 'node:fs';
const curves = JSON.parse(fs.readFileSync(B+'js/aging/curves.json','utf8'));
const clone = x=>x==null?x:JSON.parse(JSON.stringify(x));
const Y = Math.floor(A.YEAR_MS);
const allowed = new Set((process.env.TAMPER||'selfHwHigh,ledHwLow,ledDel,selfClockHuge,chainCut,ledHwHighOn,dateSkew,genesisA0,selfBornEarly').split(','));
const seed = Number(process.env.SEED||5), runs = Number(process.env.RUNS||3000);
const r = rng(seed); const viol = {};
for (let i=0;i<runs;i++){
  const t0 = A.AGING_EPOCH_MS + Math.floor(r.range(0, 2*Y)); const born = t0 + r.int(60000);
  let trueMs=t0, offset=0, netOn=true, run={net:null}, skew=0, lastTamper='none';
  let files={ledger:null,self:{born:{at:A.isoOf(born),from:'first words'},clock:{maxSeenMs:born,trustedMs:t0}}};
  let last=null; const tr=[];
  const n = 20 + r.int(40);
  for (let k=0;k<n;k++){
    const x=r();
    try {
    if (x<0.35){
      if (netOn) run.net={dateMs:Math.floor((trueMs-skew)/1000)*1000, at:trueMs};
      const net = run.net?{dateMs:run.net.dateMs,sinceMs:trueMs-run.net.at}:null;
      const res=L.readAge({ledger:files.ledger,self:files.self,page:last!=null&&r()<0.3?{P:last}:null},{wallMs:trueMs+offset,net,curves,curvesSha:'x'});
      if(res.wrote) files={ledger:res.files.ledger,self:res.files.self};
      const cap = 22 + (trueMs + A.PMAX_SLACK_MS - born)/A.YEAR_MS;
      if (res.Pvis!=null){
        if (last!=null && res.Pvis < last - 1e-12) { (viol['down:'+lastTamper] ??= []).push({i,from:last,to:res.Pvis}); }
        if (res.Pvis > Math.max(22,cap)+1e-12) { (viol['old:'+lastTamper] ??= []).push({i,shown:res.Pvis,cap, online: !!net}); }
        last = Math.max(last??res.Pvis, res.Pvis);
      } else if (last!=null) (viol['null:'+lastTamper] ??= []).push({i});
      if (files.ledger && !L.verifyLedger(files.ledger).ok) (viol['unverified:'+lastTamper] ??= []).push({i});
    } else if (x<0.5){ const y=r(); trueMs += y<0.2?0: y<0.5?1+r.int(1000): y<0.8? r.int(30*A.DAY_MS): r.int(40*Y); }
    else if (x<0.6){ offset = r.pick([0,-Y,10*Y,-30*Y,A.DAY_MS*2,-1, Math.floor(r.range(-50,50)*Y)]); }
    else if (x<0.7){ netOn = r()<0.6; }
    else if (x<0.8){ run={net:null}; }
    else {
      const kinds=[...allowed]; const kind=r.pick(kinds); if(!files.ledger) continue;
      if (kind==='selfHwHigh') files.self.agingHw={...files.self.agingHw,P:files.ledger.hw.P+r.range(0,40)};
      else if (kind==='ledHwLow') files.ledger.hw.P=22;
      else if (kind==='ledHwHighOn') files.ledger.hw.P += r.range(0,40);
      else if (kind==='ledDel') files.ledger=null;
      else if (kind==='selfClockHuge') files.self.clock.maxSeenMs = trueMs + r.int(50*Y);
      else if (kind==='chainCut') files.ledger.chain = files.ledger.chain.slice(0, r.int(files.ledger.chain.length+1));
      else if (kind==='dateSkew') skew = r.pick([0, 1000, A.HOUR_MS, A.DAY_MS - 1]);
      else if (kind==='genesisA0') files.ledger.genesis.A0 = 22 + r.range(0,0.999);
      else if (kind==='selfBornEarly') files.self.born = {...files.self.born, at: A.isoOf(Math.max(A.AGING_EPOCH_MS, born - r.int(30*A.DAY_MS)))};
      lastTamper=kind;
    }
    } catch(e){ (viol['throw:'+lastTamper+':'+e.message] ??= []).push({i}); }
  }
}
for (const [k,v] of Object.entries(viol)) console.log(k, v.length, JSON.stringify(v[0]));
console.log('done', runs);
