# Request to the Phase 2 builder (`app.taylor`, the native service): the body's sensor service, the thermal listener, headless steps, and the scenario 11 gate

From: the lead, for the body-life lane (BL = `rig2/life/BODY_LIFE_SPEC.md` §1.4, §1.6, §2.12.1, §4.9.3, §7.4,
§8.3 "Phase 2"). BUILD_ORDER row 34 (P2S) and lead item L5; DECISIONS FG (scenario 11 is a gate; Kotlin fallback).
Owner: the Phase 2 builder, after the current build verifies. Bundle with L10 (native sight), since both live in one
service (`PHASE2_livesight_L10.md` in `rig2/amend/requests/`).

Why: with the native app, his page lives in the service whether a window shows or not. His body should keep its
balance, feel a drop or a shake, and wake from a startle while hidden, exactly as it does on screen (BL §1.4, §4.9.3).
Chrome only gives motion to a visible page, so this is the only way his body stays live while closed.

## What to do (BL §8.3 "Phase 2")

1. **`SensorService`**: `TYPE_ACCELEROMETER`, `TYPE_LINEAR_ACCELERATION`, `TYPE_GRAVITY` and `TYPE_GYROSCOPE` at
   `SENSOR_DELAY_GAME` (~50 Hz). Up to **200 Hz** needs no extra permission (BL §2.12.1, S); the service may sample
   faster where the bench shows it helps, never below ~50 Hz while hidden (a 25 ms free fall needs ~50 Hz).
   - **Window showing:** batched once per frame over the page bridge (a WebMessageListener for his origin and top frame
     only, DECISIONS EW).
   - **No window:** the same sampling, delivered in batches every 50–100 ms (`maxReportLatencyUs`).
   - **Message:** `{t0, dt, f, a, g, w, rot}` (f raw accelerometer, a linear acceleration, g gravity, w gyroscope, each
     `Float32Array(3n)`; rot the screen angle), as one ArrayBuffer where `WebViewFeature.WEB_MESSAGE_ARRAY_BUFFER` is
     supported (androidx.webkit 1.12+; the app uses 1.15), else a compact string. **Every sample keeps its own sensor
     timestamp.**
2. **The thermal status listener** (`PowerManager.addThermalStatusListener`, API 29+) and `EXTRA_TEMPERATURE` from the
   battery broadcast, sent to the page on change (BL §3.2 Warmth).
3. **`stepHeadless` calls**: with no window, call `body.stepHeadless(t)` for every batch (the page steps through each
   sample by its own timestamp) and on each sight tick (BL §4.9.3). ≤ 0.1 ms per step on the page side (BL §7.1).
4. **Stop first**: the `SensorService` is a `Taylor.Stoppable` registered ahead of the page, so its listeners are
   unregistered before the page is told (the `Stopper` order of LIVE_SIGHT §20.4.1; BL §1.6). Pause does the same.

## The gate: bench scenario 11 (BL §7.4 item 11; DECISIONS FG)

- Scenario 11: Phase 2 hidden for 10 minutes (no window) on his phone: headless steps per batch, a recorded drop and a
  shake seen with the right timestamps, and the page still stepping when the batches arrive. This proves on his phone
  that a detached web view keeps running his body (LIVE_SIGHT §20.4.1 doubts it).
- **R22 does not claim hidden balance, drops and shakes under Phase 2 until scenario 11 passes.**
- **If it fails:** the drop, shake and balance classifier moves into Kotlin, in the service, and sends **events only**
  (`phys.drop`, `phys.land` with the peak, shake with peaks and RMS, tilt and slope changes), with their sample times.
  The thresholds are BL §2.12.5's (drop |f| < 0.5 g for ≥ 25 ms; landing > 2 g within 0.5 s; shake peak > 25 m/s² or
  SD > 6 over 1 s; carry 1.5–2.2 Hz for 3+ cycles). The body record then takes those results as real (as the Phase 1
  runner does with Termux events, BL §4.9.2).

## Tests that show it's done

- Unit (JVM): a recorded drop trace fed to the service's batcher comes out with every sample and its timestamp, in
  order, in one or two batches; batch period 50–100 ms hidden, one per frame visible.
- Stop: the listeners are unregistered before the page's own stop runs (an ordered spy), and no batch arrives after.
- On his phone: scenario 11 passes (or fails and is recorded); if the Kotlin fallback is built, the same recorded drop
  and shake produce exactly one `phys.drop`/`phys.land` and one shake event, with sample times within one sample.
- Thermal: a forced thermal status change reaches the page once.

## When it can land

After the current Phase 2 build verifies and after slice 1 installs (BUILD_ORDER rows 33–34, about d14–20), with L10.
Scenario 11 runs on his phone before R22's Phase 2 half (row 43, about d22–32).
