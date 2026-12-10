import { readFileSync } from 'node:fs';
const A = await import('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/body2d/app/js/appearance.js');
const rig = JSON.parse(readFileSync('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/body2d/app/rig/rig.json','utf8'));
const art = rig.layers;
const init = A.initial ? A.initial() : null;
const d = A.drawState(init, art, false);
console.log('usual parts', d.parts.length, d.parts.join(','));
console.log('face', d.face.join(','));
// a state with everything off
const st = JSON.parse(JSON.stringify(init));
if (st && st.worn) { for (const k of Object.keys(st.worn)) { const v = st.worn[k]; st.worn[k] = (typeof v === 'object' && v) ? Object.fromEntries(Object.keys(v).map(s=>[s,false])) : false; } }
const d2 = A.drawState(st, art, false);
console.log('all-off state parts', d2.parts.length, 'same as usual:', d2.key === d.key);
console.log('removable any:', Object.keys(art.items).map(id => [id, A.removable(id, art)]).filter(x=>x[1]).length);
console.log(JSON.stringify(init && init.worn).slice(0,400));
