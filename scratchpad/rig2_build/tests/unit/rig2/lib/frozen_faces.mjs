// The verifier's frozen faces (R0 fix round 4): three face states where the round-3 governor stood the whole face group
// still for good while it held a legal target. The lids rested on the curved lidsCross limit, so every point on the
// straight path to the target broke it by a hair, at every halving. The states are in frozen_faces.json.
import { readFileSync } from 'node:fs';

export const FROZEN = JSON.parse(readFileSync(new URL('./frozen_faces.json', import.meta.url), 'utf8'));

const vector = (g, base, values) => {
  const v = Array.from(base);
  for (const [id, x] of Object.entries(values)) v[g.index(id)] = x;
  return v;
};

// put the governor exactly at a recorded state: a reset there (which makes it legal as if any flag could come next, and
// so moves a few values a little), then steps toward it under its own flags until every value is exactly the recorded
// one. Returns the held target and flags, and whether it landed exactly.
export function placeAt(g, fx, dt = 1 / 60) {
  const C = g.compiled, N = g.N;
  const state = vector(g, C.art, fx.state), target = vector(g, C.art, fx.target);
  const flags = new Uint8Array(N);
  for (const [id, f] of Object.entries(fx.flags)) flags[g.index(id)] = f;
  g.reset(state);
  let exact = false;
  for (let k = 0; k < 60 && !exact; k++) {
    g.step(state, flags, dt);
    exact = true;
    for (let i = 0; i < N; i++) if (g.applied[i] !== state[i]) { exact = false; break; }
  }
  return { target, flags, exact };
}

// hold a target for some frames. Returns the frame on which every member of the group first sat at its projected
// target (-1 if never), and how many frames before that the group did not move at all.
export function holdGroup(g, members, target, flags, frames, dt = 1 / 60) {
  const C = g.compiled;
  const prev = new Float64Array(g.N);
  let still = 0;
  for (let k = 0; k < frames; k++) {
    prev.set(g.applied);
    g.step(target, flags, dt);
    let moved = false, all = true;
    for (const i of members) {
      if (g.applied[i] !== prev[i]) moved = true;
      if (Math.abs(g.applied[i] - g.projected[i]) > 1e-9 * Math.max(1, C.max[i] - C.min[i])) all = false;
    }
    if (all) return { reached: k + 1, still };
    if (!moved) still++;
  }
  return { reached: -1, still };
}
