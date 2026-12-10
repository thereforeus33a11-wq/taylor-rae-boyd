// Bridge from the Python sweeps to R0's governor (js/rig2/limits.js), so every swept pose is the governor's own output.
//   node gov_r0.mjs LIMITS_JS LIMITS_JSON  < request.json  > reply.json
// request: {"start": {channel: value}, "wear": [clothes names], "hooks": "none" | "path/to/hooks.mjs",
//           "paths": [[{channel: target}, ...], ...]}
// hooks: a module exporting standinChecks(gov) -> {checkId: fn(V, index) -> margin}, attached with gov.attachCheck
// (R0's check hooks: armHip_L/R, thighs, balance, feetPlanted). Until R2's skeleton exists that is R0's planar stand-in,
// tests/unit/rig2/lib/standin_body.mjs.
// Each path starts at P_art (start, made legal by the governor), then for each target holds it with EFFORT on every
// channel and steps the governor (dt 0.1 s) until nothing moves: the legal pose the governor settles at.
// reply: {"start": {...}, "hooks": [ids], "paths": [[{"values": {channel: applied, only what differs from the start},
//          "notes": [{channel, from, to}], "stops": [{channel, from, to, checks: [ids failing at the target]}],
//          "notSettled": true when 2000 steps (200 s) did not settle it}, ...]]}
import { readFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';

const [limitsJs, limitsJson] = process.argv.slice(2);
const { createGovernor, FLAG } = await import(pathToFileURL(limitsJs).href);
const table = JSON.parse(readFileSync(limitsJson, 'utf8'));
const req = JSON.parse(readFileSync(0, 'utf8'));
const gov = createGovernor(table, { mode: '2d', logSize: 1 << 16 });
for (const w of req.wear || []) gov.wear(w);
let hooks = {};
if (req.hooks && req.hooks !== 'none') {
  const mod = await import(pathToFileURL(req.hooks).href);
  const make = mod.standinChecks || mod.checks;
  hooks = make(gov);
  for (const [id, fn] of Object.entries(hooks)) gov.attachCheck(id, fn);
}
const N = gov.N;
const startVec = new Float64Array(N);
const artIdx = gov.compiled.art;
for (let i = 0; i < N; i++) startVec[i] = artIdx[i];
for (const [id, v] of Object.entries(req.start || {})) { const i = gov.index(id); if (i >= 0) startVec[i] = v; }
const flags = new Uint8Array(N).fill(FLAG.EFFORT);
const EPS = (table.meta && table.meta.eps) || 1e-6;
const out = [];
for (const path of req.paths) {
  gov.reset(startVec);
  const base = Float64Array.from(gov.applied);
  const res = [];
  for (const target of path) {
    const prop = Float64Array.from(gov.applied);
    for (const [id, v] of Object.entries(target)) { const i = gov.index(id); if (i >= 0) prop[i] = v; }
    const log0 = gov.log.total;
    let prev = Float64Array.from(gov.applied);
    let settled = false;
    for (let k = 0; k < 2000; k++) {
      gov.step(prop, flags, 0.1);
      const a = gov.applied;
      let moved = false;
      for (let i = 0; i < N; i++) if (Math.abs(a[i] - prev[i]) > 1e-9) { moved = true; break; }
      if (!moved) { settled = true; break; }
      prev = Float64Array.from(a);
    }
    const newLog = gov.log.read(Math.min(gov.log.total - log0, 1 << 16));
    const checked = newLog.some((e) => e.reason === 'check' || e.reason === 'hold');
    const values = {};
    const notes = [];
    const stops = [];
    const a = gov.applied;
    // the checks that fail at the target itself (where the governor could not go)
    const failing = Object.entries(hooks).filter(([, fn]) => !(fn(prop, null) >= -EPS)).map(([id]) => id);
    for (let i = 0; i < N; i++) {
      if (Math.abs(a[i] - base[i]) > 1e-9) values[gov.ids[i]] = a[i];
      const id = gov.ids[i];
      if (Math.abs(a[i] - prop[i]) > 1e-6 && Object.prototype.hasOwnProperty.call(target, id)) {
        const e = { channel: id, from: target[id], to: a[i] };
        // short of a target that is inside the range and the combined limits: a check hook stopped it
        const [lo, hi] = gov.range(i);
        const legalAlone = prop[i] >= lo - EPS && prop[i] <= hi + EPS;
        if (checked && failing.length && legalAlone) stops.push({ ...e, checks: failing });
        else notes.push(e);
      }
    }
    res.push(settled ? { values, notes, stops } : { values, notes, stops, notSettled: true });
  }
  out.push(res);
}
gov.reset(startVec);
const start = Object.fromEntries(gov.ids.map((id, i) => [id, gov.applied[i]]));
process.stdout.write(JSON.stringify({ paths: out, start, hooks: Object.keys(hooks) }));
