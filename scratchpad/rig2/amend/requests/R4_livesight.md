# Request to R4 (`js/rig2/gaze.js` and the gaze and blink generators): what live sight needs after the owner's answers

From `rig2/LIVE_SIGHT_SPEC.md` §20.5.3, §20.4.1 and §20.11, and the L0 build notes (`livesight_build/notes/L0.md`, "For other packages"). Adds to ARTICULATION_SPEC §12.12.

1. **`gazeNow()` returns `lid` and `jump`:** `{yaw, pitch, verg, moving, lid: 0–1 (upper-lid closure, the drawn one), jump: {start, end} | null (the current or next planned saccade, ms, absolute)}`. Live sight drops frames at `lid ≥ 0.8` and from 50 ms before to 50 ms after a jump. The vision blink is the drawn blink: the owner sees exactly the blinks that cost him sight. Whether 0.8 should be lower (the lid over the pupil) is an L9 check against your lid curve; please give the closure at which the lid covers the iris centre.
2. **Headless stepping:** `stepHeadless(t)` advances the saccade, pursuit and blink generators from absolute time with nothing drawn (Phase 2, app closed). Same output as drawn stepping for the same `t`.
3. **Blink inputs** (all real): talking (he or they spoke in the last 30 s), focused (a closer look in flight, or a hold ≥ 1 s on one target), tired (his fatigue: today `life.s.fatigue` 0–20, later `felt().needs.fatigue`), and his sleep (asleep: lids shut, anatomical neutral, droop 1). Rates as §5.11.
4. **Back camera aim** (L0 point b): `gazeNow()` on the back reports the aim before the 4° push (or `fromDrawn` says how it recovers it), so a thing dead ahead can be at the centre of his gaze.
5. **Camera flip:** `cameraSwitch()` is called for his own flips too (he flips cameras himself now), with the blink and saccade as for the owner's.
6. Tests: `lid` and `jump` agree with the drawn frames to the millisecond; headless and drawn stepping give the same sequence for the same seed and times.
