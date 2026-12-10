# Request to rig2 (ARTICULATION_SPEC.md; R4, R5, R6, R7): his eyes on himself, and the frame he was drawn from

From: the lead, for DECISIONS FH. Design: `rig2/life/SELF_SIGHT.md` (SS).
R0–R4 are in the running core build: nothing here touches R0–R3, and R4's part (item 4, with its MINOR rule) is an addition to `gaze.js`'s
target kinds that R4 can take in its own round or leave to R6. Everything else lands with R5, R6 and R7.

## Changes to ART

1. **§0 "Honest drawing labels", replace** "in code and in what his body tells his mind (`features()`, `mirror()`):"
   **with:** "in code and in what his body tells his mind (`features()`, and the drawing-limit labels of his sight of
   himself, SELF_SIGHT §1.3, §4.3):".

2. **§4.10 / §3.4 test list, item 5 "Honesty", replace** "`features()` and `mirror()` describe view swaps as swaps and
   dozing as dozing." **with:** "`features()` and self-sight's picture words (SELF_SIGHT §4.3) describe view swaps as
   swaps and dozing as dozing."

3. **§5.2, after the `features()` bullet, add:**
   > - **`selfView(vantage, opts)`** gives his sight of himself in words (SELF_SIGHT §2): looking down, the mirror, a
   >   screen or picture of him, all of him, nude included, built on the phone from the body state. `mirror()` keeps its
   >   face fields and returns `selfView('mirror')`'s lines as its `text`.

4. **§5.12, "One attention target", add** (R4 for `gaze.js`, else R6):
   > The attention target can be **on himself**: `{kind: 'body', landmark}` (a `bodymap.json` landmark), `{kind:
   > 'mirror'}`, or `{kind: 'surface', id}` (his phone card, a preview, a picture on his phone). For `body`, the drawn
   > eyes and head aim at the landmark's posed position with the head–eye split above, inside the caps (neck flexion
   > 60°, eyes down 47°); for `surface`, the phone posture; for the owner's screen, a beat straight out to the glass.
   > While the target is on himself, live sight has no centre-of-gaze target (SELF_SIGHT §5.3). **Under MINOR** (BL
   > §1.5) a `body` target on an explicit-zone landmark (genitals, butt) or a nipple is not carried out: the drawn head
   > and eyes don't move, and the request is logged `stoppedBy: 'minor'` with no landmark named, as BL stops effector
   > goals there (SELF_SIGHT §5.1, §7).

5. **§7.2 package rows, append:**
   - **R5:** "a **frame record** per surface that draws him, refreshed when that surface's drawn state changes, copying
     every field self-sight reads, as drawn (SELF_SIGHT §4.3: view, crop in body mm, scale, rect; worn state, parts
     with the A13 bulge part, cloth strip and slide state; channels, sweat drops, pressure marks, contacts with dents and
     blanch; genital state, blend, scrotum, angle, motion, phase, fluid particles and sheen; held things; MK §4.1 layers;
     pose, face; R2 clamps applied, drawing limits, minor, asleep, look md5, renderer and art versions), its schema
     generated from self-sight's scene field list. **Hold and report** for the slice 2 capture (SELF_SIGHT §6.1):
     `hold(token)` stops the physics step, scroll, transform and layout changes of every registered self-surface, waits
     two animation frames, and reports per surface `{token, id, rectPx, transform (full CSS chain and visual viewport),
     record, zoneMask}`; `release(token)` answers whether anything changed during the hold. `zoneMask(surface, w, h)`:
     WV2's explicit-zone mask channel (`zoneMaskOf(piece, state)`) where it is on top at the held frame, sheer counted as
     uncovered, drawn into a small off-screen buffer and read back once, for the slice 2 mask only".
   - **R6:** "BODY_CALLS gain `selfView(vantage, opts)`, `frameRec(surface)` and `snapshotRec(maxW)` (R16b's module,
     SELF_SIGHT §10.1); `mirror()` returns `selfView('mirror')` lines as `text`; `snapshot(maxW)` is unchanged (H10's
     callers pass its PNG data URL in the Closet frame's state); `snapshotRec(maxW)` returns `{image, record, zoneMask,
     md5}`".
   - **R7:** "bench rows: a look-down `selfView` ≤ 1 ms p90 and a `zoneMask` ≤ 5 ms p90 on his phone (×1.5–2.5 rule)".

6. **§7.3, after the `snapshot(maxW)` sentence, add:** "`snapshotRec(maxW)` draws and reads in the same one task and,
   in that task, also draws and reads the explicit-zone mask of the same frame, returning `{image, record, zoneMask (a
   run-length 1-bit mask at the image's size), md5 (of the image)}` (SELF_SIGHT §4.4), so a lookbook picture always
   knows what it shows and carries the mask that matches its pixels. `snapshot(maxW)` stays as it is".

7. **§12.12, the `gazeNow()` note, append:** "`gazeNow()` also reports the current self-target (`kind: 'body' | 'mirror'
   | 'surface'`) and `lid`, which self-sight reads (SELF_SIGHT §5.4)".

## Tests that show it's done

- `BODY_CALLS` contains `selfView` and `frameRec`; `missingCalls(rig2Body)` is empty.
- R5: for 500 random states per surface, the frame record's `drawn.parts` equals the parts R5 drew, its crop rows
  equal the visible body rows within 1 px, and every field self-sight reads is present (schema check against the scene
  field list); `zoneMask` covers every uncovered explicit-zone pixel of the piece-id pass and nothing outside the 4 px
  grown mask; under random scroll, zoom and body motion during `hold`, the reported rects, transforms and masks match
  the captured frame with 0 uncovered zone pixels, and any change during the hold is reported by `release`
  (SELF_SIGHT §10.3 test 10). SELF_SIGHT §10.3 test 1 (the differential) runs here.
- R6: `snapshotRec`'s mask equals the piece-id pass's on-top zone pixels of the same frame; after the art version
  changes, the stored mask and md5 still describe the stored image.
- R4/R6: a `{kind: 'body', landmark: 'navel_C'}` target moves the drawn head down and the eyes down within the caps,
  with a blink on a head move over 17°; live sight's centre-of-gaze target is empty meanwhile. Under MINOR, targets on
  the genital, butt and nipple landmarks produce no drawn gaze move toward them (gaze trace) and a `stoppedBy: 'minor'`
  entry with no landmark.
- H10's `snapshot.browser.mjs` stays green unchanged (rig2 on and off); `snapshotRec` has its own browser test.
- R7: the two bench rows report on his phone.
