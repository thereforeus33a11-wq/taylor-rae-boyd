// Bridge from the Python sweeps to R0's governor (js/rig2/limits.js), so every swept pose is the governor's own output.
//   node gov_r0.mjs LIMITS_JS LIMITS_JSON  < request.json  > reply.json
// request: {"start": {channel: value}, "wear": [clothes names], "paths": [[{channel: target}, ...], ...]}
// Each path starts at P_art (start, made legal by the governor), then for each target holds it with EFFORT on every
// channel and steps the governor (dt 0.1 s) until nothing moves: the legal pose the governor settles at.
// reply: {"paths": [[{"values": {channel: applied, only what differs from the start}, "notes": [{channel, reason}]}, ...]]}
import { readFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';

const [limitsJs, limitsJson] = process.argv.slice(2);
const { createGovernor, FLAG } = await import(pathToFileURL(limitsJs).href);
const table = JSON.parse(readFileSync(limitsJson, 'utf8'));
const req = JSON.parse(readFileSync(0, 'utf8'));
const gov = createGovernor(table, { mode: '2d' });
for (const w of req.wear || []) gov.wear(w);
const N = gov.N;
const startVec = new Float64Array(N);
const artIdx = gov.compiled.art;
for (let i = 0; i < N; i++) startVec[i] = artIdx[i];
for (const [id, v] of Object.entries(req.start || {})) { const i = gov.index(id); if (i >= 0) startVec[i] = v; }
const flags = new Uint8Array(N).fill(FLAG.EFFORT);
const out = [];
for (const path of req.paths) {
  gov.reset(startVec);
  const base = Float64Array.from(gov.applied);
  const res = [];
  for (const target of path) {
    const prop = Float64Array.from(gov.applied);
    for (const [id, v] of Object.entries(target)) { const i = gov.index(id); if (i >= 0) prop[i] = v; }
    let prev = Float64Array.from(gov.applied);
    for (let k = 0; k < 2000; k++) {
      gov.step(prop, flags, 0.1);
      const a = gov.applied;
      let moved = false;
      for (let i = 0; i < N; i++) if (Math.abs(a[i] - prev[i]) > 1e-9) { moved = true; break; }
      if (!moved) break;
      prev = Float64Array.from(a);
    }
    const values = {};
    const notes = [];
    const a = gov.applied;
    for (let i = 0; i < N; i++) {
      if (Math.abs(a[i] - base[i]) > 1e-9) values[gov.ids[i]] = a[i];
      if (Math.abs(a[i] - prop[i]) > 1e-6 && Object.prototype.hasOwnProperty.call(target, gov.ids[i])) {
        notes.push({ channel: gov.ids[i], from: target[gov.ids[i]], to: a[i] });
      }
    }
    res.push({ values, notes });
  }
  out.push(res);
}
gov.reset(startVec);
const start = Object.fromEntries(gov.ids.map((id, i) => [id, gov.applied[i]]));
process.stdout.write(JSON.stringify({ paths: out, start }));
