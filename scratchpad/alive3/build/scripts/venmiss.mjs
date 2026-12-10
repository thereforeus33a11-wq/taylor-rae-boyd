import { readFileSync } from 'node:fs';
const V = readFileSync('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help/out_mind/venice_paste/final/04_prompt.txt','utf8').split('\n');
const doc = readFileSync(process.argv[2],'utf8'); const lines = doc.split('\n');
for (let n=1;n<=109;n++){const v=V[n-1]; if(!v) continue; if([39,44,52].includes(n)) continue;
 const asHeader = lines.some(l => /^## [0-9-]+\. /.test(l) && l.replace(/^## [0-9-]+\. /, '') === v.toUpperCase());
 if(!(lines.includes(v)||asHeader)) console.log(n, JSON.stringify(v.slice(0,110)), v.includes('—')?'EMDASH':'');}
