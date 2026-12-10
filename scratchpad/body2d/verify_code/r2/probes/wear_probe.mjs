import { readFileSync } from 'node:fs';
const A = await import(process.cwd() + '/js/appearance.js');
const W = (await import(process.cwd() + '/js/wardrobe.js')).WARDROBE;
const art = JSON.parse(readFileSync('rig/rig.json', 'utf8')).layers;
const rows = [];
for (const id of Object.keys(W.items)) for (const s of [null, 'L', 'R']) {
  const it = W.items[id]; const sided = W.sided.includes(it.zone);
  if (sided === (s === null)) continue;
  const rm = A.removable(id, art, s), we = A.wearable(id, art, s);
  if (rm && !we) rows.push(`${id}${s ? ':' + s : ''} removable but NOT wearable`);
}
console.log(rows.join('\n') || 'every removable item is wearable');
// his act: choker off, then choker on
let st = A.initial();
let p = A.plan(st, 'off choker', { art });
console.log('off choker steps', p.steps.map(x => x.op + ':' + x.id));
st = A.withChange(st, { op: 'off', id: 'choker_plain' });
p = A.plan(st, 'on choker', { art });
console.log('on choker steps', JSON.stringify(p.steps), 'held', JSON.stringify(p.held));
console.log('dress line with the choker off:\n', A.dressLine(st, art, false));
// all removable items off, then can everything go back?
let all = A.initial();
for (const id of Object.keys(W.items)) for (const s of (W.sided.includes(W.items[id].zone) ? ['L','R'] : [null])) if (A.removable(id, art, s)) all = A.withChange(all, { op: 'off', id, side: s });
console.log('dress line with all off:\n', A.dressLine(all, art, false));
console.log('drawState choker off parts include choker?', A.drawState(st, art).parts.includes('choker'));
