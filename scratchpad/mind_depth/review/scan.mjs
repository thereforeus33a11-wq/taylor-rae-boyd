import fs from 'fs';
const W='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/hands_build/work/app';
const { kidHit } = await import(W+'/js/kidguard.js');
const S = await import(W+'/js/self.js');
const ADULTS=[S.ADULTS_LINE, S.ADULTS_LINE.replace('the opinion in §13', "the opinion you'll defend to the death")];
const doc=fs.readFileSync(process.argv[2],'utf8');
let hits=0, lines=doc.split('\n').map(l=>{for(const w of ADULTS) l=l.split(w).join(' '); return l;});
lines.forEach((l,i)=>{ if(kidHit(l)){hits++;console.log('HIT',i+1,l.slice(0,100));}});
for(let i=0;i+1<lines.length;i++){ const t=lines[i]+'\n'+lines[i+1]; if(kidHit(t) && !kidHit(lines[i]) && !kidHit(lines[i+1])) {hits++; console.log('PAIR',i+1);} }
if (kidHit(lines.join('\n'))) console.log('WHOLE hit');
console.log('hits',hits,'lines',lines.length);
const { checkTrace } = S;
const out=[]; lines.forEach((l,i)=>{ const m=/`([^`]{3,})`/g; let x; if (/Thinking:|^- [A-Z]|in your words/.test(l)) while((x=m.exec(l))) out.push([i+1,x[1]]);});
let ch=0; for (const [n,t] of out) for (const input of ['hey','']) { const r=checkTrace(t,{input,isFirst:true}); if(r.final!==t){ch++;console.log('TRACE',n,JSON.stringify(input),t.slice(0,60),'->',JSON.stringify(r.final));} }
console.log('thoughts',out.length,'changed',ch);
