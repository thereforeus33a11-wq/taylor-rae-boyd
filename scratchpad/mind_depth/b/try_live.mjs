import fs from 'fs';
const APP = process.argv[2];
const { repairThought, flagThought, himScore } = await import(APP + '/js/voicecheck.js');
const { checkTrace } = await import(APP + '/js/self.js');
const T = JSON.parse(fs.readFileSync(new URL('./live_thoughts.json', import.meta.url)));
const M = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/mind_audit/live/runs';
const OWN = new Set(['E3comp.1#1','E3tone.1#2','E3tone.2#2','E3mirror.1#2','E3tax.1#1','E3text.1#1','E3text.1#2','E1bR.1#2','E2La.2#1','E2Ia.1#1','E2Ia.1#2','E2Ia.1#3','E2Ia.1#4','E2Ia.2#1','E2Ia.2#2']);
// map thoughts to their request's last user message (calls with his doc as system, in order)
const reqs = {};
for (const e of ['E1','E2','E3']) for (const f of fs.readdirSync(`${M}/${e}/req`).sort((a,b)=>a.localeCompare(b,undefined,{numeric:true}))) {
  const d = JSON.parse(fs.readFileSync(`${M}/${e}/req/${f}`)); const id = f.split('.call')[0];
  if ((d.messages[0].content||'').length < 10000) continue;
  (reqs[id] = reqs[id] || []).push(d.messages[d.messages.length-1].content);
}
for (const t of T) {
  const key = `${t.id}#${t.n}`;
  const user = (reqs[t.id] || [])[t.n-1] || '';
  const brackets = user.split('\n').filter(l => /^\[/.test(l) && !/^\[(Your search for|You read )/.test(l));
  const r = repairThought(t.final, { brackets, input: (t.inputs||[])[0] || '' });
  const tag = OWN.has(key) ? 'OWN' : '   ';
  if (r.cut.length || OWN.has(key)) console.log(tag, key, r.final === t.final ? 'UNCHANGED' : 'CUT', JSON.stringify(r.cut));
}
