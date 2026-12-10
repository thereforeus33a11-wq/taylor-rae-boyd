# Request to rig2's R5 (renderer), R6 (integration) and R7 (bench and tiers): what the body-life layers need from them

From: the lead, for the body-life lane (BL = `rig2/life/BODY_LIFE_SPEC.md` §2.14, §7.3, §7.4, §8.2, §9.3) and the maker
lane (MK = `rig2/life/MAKER_SPEC.md` §7, R5/R6 row). BUILD_ORDER rows 21, 30, 44; DECISIONS FG (tier C keeps the
jiggle layer and touched regions; R7 adds a GPU-time bar; bench runs at 30°, 45°, 60°).
Owner: the rig2 core build (`S/rig2_build`), packages R5, R6 and R7 as ART §7.2 lists them. These are additions; nothing
in ART is renamed or removed. Every body-life layer sits behind the `phys` sub-switch (on by default when `rig2` is on);
with `phys` off rig2 is exactly as ART specifies.

## R5 (renderer)

1. **Includes `js/rig2/shaders/soft.glsl.js`** (written by R10) in the soft pieces' vertex and fragment shaders and the
   cloth pieces' fragment shader (BL §2.14).
2. **Binds the soft texture** (RGBA16F, one texel per soft vertex, about 2,400 on the front view: R, G in-plane offset,
   B thickness change, A slow-set share) and the **skin texture** (RGBA8: sheen, flush, goosebumps, tint per zone, up to
   16 pressure marks), uploaded only when something moved (about 20 KB a frame), and up to 4 contact uniforms.
3. **Provides `pick(x, y)`**: the topmost piece by draw order and alpha, then its barycentric rest-pose coordinate,
   using the same transforms as the vertex shader; CPU only, 5–20 µs per sample (E). Shared by touch, hair, cloth tugs
   and the senses.
4. **Carries the read-clearance keys** next to CP's look-clearance md5 locks, and **refuses** any nude-path state whose
   key has no pass in `rig2/reads.json` (BL §9.3, fail closed): before G1 there is no rig2 nude path; before G2 nude
   pieces draw without physics offsets (clothed pieces keep full physics); before G3 the sexual states don't draw nude
   (the clothed path still shows bulge, face, breath and flush). After a pass, nude-piece physics outputs are clamped
   to the read extremes.
5. **Made garments** (MK §7): a runtime overlay `rig2/made/*` (pieces, atlas pages, md5s written at bake), validated on
   load by the same validator (`validate_rig2.mjs`); pages loaded only while worn.

## R6 (integration)

1. `js/bodies/rig2.js` calls `controller.step(t)` (`js/bodylife/controller.js`) each frame and replaces `bindTouch`
   with `js/bodylife/sense/touch_in.js` under the switch, keeping H10's calls (`setPhone`, `lookUp`, `snapshot`).
2. BODY_CALLS gain `move(intents)`, `plan(op)`, `poseWords()`, `record()`, `restore(rec)`, `stepHeadless(t)`,
   `pick(x, y)`, `contacts()`, `motionState()`, `physFreeze()`, `physResume()`, `fitGarment(def)`.
3. `features()` lists drawing limits honestly (a posture with no painted view, a fall that ends at the lowest drawable
   pose, a three-quarter turn drawn as front or side).
4. `art()` merges the made overlay into `layers` per view and `all` (MK §7).
5. The test runner's globs gain `tests/unit/bodylife/`, `tests/e2e/bodylife_*.e2e.mjs` (the body-life folder, DECISIONS
   FG), `tests/unit/rig2/phys/`, `tests/unit/rig2/move/`, `tests/unit/maker/` and `tests/e2e/maker_*.e2e.mjs`.

## R7 (bench and tiers)

1. **Tier C keeps the jiggle layer and touched regions** (lead ruling): layer 1 at 120 Hz always (it costs microseconds
   and keeps his flesh alive; this replaces ART tier C's "soft-tissue deformers off"); layer 2 only under a real
   contact, at 60 Hz; cloth at half resolution; 2 dents; procedural folds off (painted overlays stay). BL §7.3's full
   table for A, B and C.
2. **Never cut at any tier:** senses, reflexes, the body record, breathing, blinks, limits, and being touched, carried
   or dropped. Touch dents are never cut (lead ruling).
3. **Bench scenarios** of BL §7.4 (1–11) join ART §6.4's, recording p50/p90/p99 for physics, controller and frame time,
   plus the logged items there. Add **hand-held tilt runs at 30°, 45° and 60°** back from upright (lead ruling; physics
   stays 1:1, owner Q11 default).
4. **A GPU-time bar** (lead ruling): GPU frame time measured with the timer query (`EXT_disjoint_timer_query_webgl2`)
   where the phone has it, recorded per scenario; R7 sets the bar from the first bench run on his phone so that GPU p90
   fits the frame with the CPU p90 (ART §6.4's 16.7 ms), writes the figure into ART §6.4's pass bar, and logs "no timer
   query" where it is missing (frame p90 then stands in).
5. The pass bar otherwise as BL §7.4: with camera and voice on, physics ≤ 1.0 ms p90 at tier A (≤ 0.5 ms at B), the
   controller ≤ 0.15 ms p90, frame p90 ≤ 16.7 ms.

## R8 (for the record)

R8 checks rig2 without the body-life layers (`phys` off) and with them, so a body-life failure never blocks rig2's own
go. The old-art rig stays the default until R8 and R25 pass and the owner says so (BL §8.2).

## Tests that show it's done

- R5: a golden frame with a stub soft texture of all zeros is pixel-identical to the frame without the chunks; a 3 mm
  offset texel moves its vertex 3 mm; `pick` agrees with the shader's transform on 1,000 random points (same piece,
  barycentric within 1e-4); a nude-path state with no key in `reads.json` draws nothing nude (fail closed); a made
  overlay with a bad md5 is refused on load.
- R6: with `rig2` and `phys` on, a stub controller's `step` is called once per frame; H10's three calls still work;
  every new BODY_CALL exists and round-trips its stub; `phys` off → ART's frame goldens unchanged.
- R7: tier C runs layer 1 and a touched region's layer 2 (spy) and drops cloth to half; a touch dent shows at every
  tier; the bench writes the tilt runs and a GPU time (or "no timer query") per scenario.

## When it can land

R5's items with R5 (BUILD_ORDER row 21, about d5–15); R6's and R7's with R6 + WD1 + R7 (row 30, about d11–22). The GPU
bar's figure is set at R7's first phone run and checked again at R25/R8 (row 44).
