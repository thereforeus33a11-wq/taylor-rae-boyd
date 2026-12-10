import fs from 'node:fs';
const APP = process.argv[2];
const A = await import(APP + '/js/appearance.js');
const M = JSON.parse(fs.readFileSync(APP + '/rig/rig.json', 'utf8'));
const L = M.layers;
const art0 = { ...L };
// nothing removable today
const ids = Object.keys(L.items);
console.log('removable today:', ids.filter(id => ['L','R',null].some(s => A.removable(id, art0, s))));
console.log('wearable today:', ids.map(id => [id, A.wearable(id, art0)]).filter(x => !x[1]).map(x => x[0]));
// pretend a gate passed: give the slot parts tiles and flip statuses
function passed(keys) {
  const art = JSON.parse(JSON.stringify(L));
  for (const k of keys) {
    art.under[k].status = 'passed';
    for (const n of art.under[k].parts) { delete art.parts[n].slot; art.parts[n].tiles = [[0, 0, 0, 0, 0]]; }
  }
  return art;
}
// tee: torso_under passes
let art = passed(['torso_under']);
let st = A.initial();
let p = A.plan(st, 'off tee', { art });
console.log('tee off plan steps', p.steps.map(s => s.op + ':' + s.id), 'held', p.held);
st = A.withChange(st, { op: 'off', id: 'tee_erase' });
p = A.plan(st, 'on tee', { art });
console.log('tee back on plan steps', p.steps.map(s => s.op + ':' + s.id), 'held', p.held.map(h => h.why));
console.log('dressLine after tee off:', A.dressLine(st, art));
// jeans: lower_full passes
art = passed(['lower_full']);
st = A.initial();
// boots/socks block jeans; take them off in state directly
for (const id of ['boots_combat', 'socks_black']) st = A.withChange(st, { op: 'off', id });
p = A.plan(st, 'off jeans', { art });
console.log('jeans off steps', p.steps.map(s => s.op + ':' + s.id), 'held', p.held.map(h => h.why), 'blocked', p.blocked.length);
st = A.withChange(st, { op: 'off', id: 'jeans_ripped' });
const d = A.drawState(st, art);
console.log('jeans off draw has skin_lower_full', d.parts.includes('skin_lower_full'), 'underwear', d.parts.includes('underwear'));
p = A.plan(st, 'on jeans', { art });
console.log('jeans back on steps', p.steps.map(s => s.op + ':' + s.id), 'held', p.held.map(h => h.why));
console.log('ON YOU after jeans off:\n' + A.onYouText(st, { art }));
// ON YOU vs picture when the body falls back (art null) and state has something off
let s2 = A.withChange(A.initial(), { op: 'off', id: 'choker_plain' });
console.log('fallback ON YOU:\n' + A.onYouText(s2, { art: null }));
console.log('fallback drawState', A.drawState(s2, null));
console.log('mirror (shown):', A.mirrorClause(A.shownState(s2, null)));
// with real art (choker not removable) state choker off
console.log('real art, choker off state, drawn has choker:', A.drawState(s2, art0).parts.includes('choker'));
console.log('real art ON YOU:\n' + A.onYouText(s2, { art: art0 }));
