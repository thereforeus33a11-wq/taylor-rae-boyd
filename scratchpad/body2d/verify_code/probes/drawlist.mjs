import fs from 'node:fs';
const APP = process.argv[2];
const A = await import(APP + '/js/appearance.js');
const M = JSON.parse(fs.readFileSync(APP + '/rig/rig.json', 'utf8'));
const L = M.layers;
const d = A.drawState(A.initial(), { ...L }, false);
const dh = A.drawState(A.initial(), { ...L }, true);
// rig.js _defaultLook
const refs = new Set(), keep = new Set(Array.isArray(L.body) ? L.body : []);
for (const a of Object.values(L.items || {})) { for (const n of a.parts || []) keep.add(n); for (const l of Object.values(a.sides || {})) for (const n of l) keep.add(n); }
for (const u of Object.values(L.under || {})) for (const n of u.parts || []) if (!keep.has(n)) refs.add(n);
const def = (L.order || Object.keys(L.parts)).filter(n => L.parts[n] && !L.parts[n].slot && (L.parts[n].tiles || []).length && !refs.has(n));
console.log(JSON.stringify({ drawState: d.parts, face: d.face, same_hold: d.key === dh.key, defaultLook: def, equal: JSON.stringify(def) === JSON.stringify(d.parts) }));
