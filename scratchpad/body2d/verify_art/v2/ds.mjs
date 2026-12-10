import fs from 'fs';
const S = process.argv[2];
const A = await import(S + '/app/js/appearance.js');
const W = (await import(S + '/app/js/wardrobe.js')).WARDROBE;
const rig = JSON.parse(fs.readFileSync(S + '/app/rig/rig.json', 'utf8'));
const art = rig.layers;
const out = {};
let st = A.initial();
out.usual = W.usual;
out.dressed = A.drawState(st, art);
out.dressed_hold = A.drawState(st, art, true);
// removable checks
const rem = {};
for (const id of Object.keys(W.items)) {
  const it = W.items[id];
  const sides = A.isSided(it.zone) ? ['L','R'] : [null];
  rem[id] = sides.map(s => [s, A.removable(id, art, s), A.wearable(id, art, s)]);
}
out.removable = rem;
// all off
const line = 'dress: off choker, off socks, off boots, off gloves, off nail polish, off septum, off brow bar, off right vampire bite, off left vampire bite, off helix, off mid hoop, off left lobe hoop, off rim hoop, off right lobe hoop, off navel bar, off tee, off jeans, off shirt, off pants';
out.plan_all = A.plan(st, line, { art });
out.plan_all_hold = A.plan(st, line, { art, hold: true });
let s2 = st;
for (const step of out.plan_all.steps) s2 = A.withChange(s2, step);
out.alloff = A.drawState(s2, art);
out.alloff_hold = A.drawState(s2, art, true);
out.plan_tee = A.plan(st, 'dress: off tee', { art });
out.plan_jeans = A.plan(st, 'dress: off jeans', { art });
out.plan_fly = A.plan(st, 'dress: open fly', { art });
out.plan_fly2 = A.plan(st, 'dress: unzip jeans', { art });
// boots off only
let s3 = A.withChange(st, {op:'off', id:'boots_combat'});
out.bootsoff = A.drawState(s3, art);
console.log(JSON.stringify(out, null, 1));
