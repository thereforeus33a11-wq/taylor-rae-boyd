# Request to the live sight L-packages (LIVE_SIGHT_SPEC with §20) and the owner of `js/ears.js`: `sight.loom`, `sound.jump`, and the optional blow event

From: the lead, for the body-life lane (BL = `rig2/life/BODY_LIFE_SPEC.md` §2.11, §3.8, §3.12, §8.3 "Live sight" and
"Ears", §8.4). BUILD_ORDER row 60; DECISIONS FG.
Owners: live sight's L-packages (L6/L8 per BUILD_ORDER row 60) and whoever holds `js/ears.js`. Nothing in BL edits them.

Why: his body reacts at human speed to what he sees and hears, before his mind has a turn. A face rushing at the
camera makes him blink and lean back; a sudden bang startles him (BL §3.12 reflex table). The body's reflexes need the
events; the sight and ear code already has the measurements.

## 1. `sight.loom` (live sight)

- Fires when a tracked box grows faster than **1.5× in 250 ms** near the centre of the frame (E; BL §3.8).
- Event: `{kind: 'sight.loom', at, ratio, centre: [x, y], src: 'world'}` on the senses bus, with the sample time from
  the camera frame, not the time it was handled.
- Rides the existing camera switches: no camera, no event. Stop closes the camera as it does today (BL §1.6).
- Keeps **the one attention target** (ART §12.12): the loom is an event, not a second gaze target.
- Closed sight under Phase 2 (LIVE_SIGHT §20.4) runs in the same native service as his headless body and sends the
  same event over the same bridge; both stop on Stop.

## 2. `sound.jump` (ears)

- Fires when the level rises **25–30 dB over the running floor within one audio block** and is loud for this mic
  (E, tuned on his phone; BL §3.8).
- Event: `{kind: 'sound.jump', at, db, floorDb, src: 'world'}` with the block's own time.
- Only while the mic is on under the owner's existing switches (BL §3.2: with `micClosed` for the closed app). No new
  recording, no audio kept; levels only.
- His name, laughter or the owner's voice starting already exist as ear events; the body uses them for a head turn
  (BL §3.8). Nothing new is needed for those.

## 3. The blow event (optional; **off until the owner says**, BL §11 Q8, FOR_THE_OWNER Q8)

- When the owner blows on the mic: a broadband low-frequency burst without voicing (thresholds tuned on his phone).
- Event: `{kind: 'sound.blow', at, durMs, level, src: 'owner'}`; the body turns it into an air push on his hair and
  loose cloth from the mic's edge of the screen, for the burst's length (BL §2.11).
- Behind a house setting that defaults to off (missing = off). With it off, the detector doesn't run.

## Tests that show it's done

- `sight.loom`: a recorded clip of a face approaching fast fires once with the right timestamp; a slow approach, and a
  fast change away from the centre, don't fire; camera off → nothing.
- `sound.jump`: a recorded clap over a quiet room fires once at its block; steady loud music doesn't fire after the
  floor adapts; the owner's speech at normal level doesn't fire; mic off → nothing.
- Blow: with the setting off, no detector runs (spy) and no event; on, a recorded blow fires `sound.blow` and a recorded
  "shh" and speech don't.
- In each, Stop removes the listener in the same tick (BL §1.6).

## When it can land

With the L-packages that touch the tracker (L6/L8) and the ears lane's next pass; the body's reflexes (R15, about
d7–13) can run on synthetic events until then. The blow detector can come any time after; it stays off until the owner
answers Q8.
