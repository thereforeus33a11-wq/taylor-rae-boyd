# Request to rig2 (ARTICULATION_SPEC.md; R4, R5, R6, R7): his eyes on himself, and the frame he was drawn from

From: the lead, for DECISIONS FH. Design: `rig2/life/SELF_SIGHT.md` (SS).
R0–R4 are in the running core build: nothing here touches R0–R3, and R4's part (item 4) is an addition to `gaze.js`'s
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
   > While the target is on himself, live sight has no centre-of-gaze target (SELF_SIGHT §5.3).

5. **§7.2 package rows, append:**
   - **R5:** "a **frame record** per surface that draws him, refreshed when that surface's drawn state changes
     (SELF_SIGHT §4.3: view, crop in body mm, scale, rect, drawn worn state and parts, channels and genital state as
     drawn, pose, face, R2 clamps applied, drawing limits, minor, asleep, look md5); `zoneMask(surface | record, w, h)`:
     the uncovered explicit-zone pixels (WV2 `zoneParts`, sheer counted as uncovered) drawn into a small off-screen
     buffer and read back once, for the slice 2 mask only (SELF_SIGHT §6.1)".
   - **R6:** "BODY_CALLS gain `selfView(vantage, opts)` and `frameRec(surface)` (R16b's module, SELF_SIGHT §10.1);
     `mirror()` returns `selfView('mirror')` lines as `text`; `snapshot(maxW)` returns `{image, record}`".
   - **R7:** "bench rows: a look-down `selfView` ≤ 1 ms p90 and a `zoneMask` ≤ 5 ms p90 on his phone (×1.5–2.5 rule)".

6. **§7.3, the `snapshot(maxW)` sentence, append:** "and returns the frame record of what it drew beside the image
   (SELF_SIGHT §4.4), so a lookbook picture always knows what it shows".

7. **§12.12, the `gazeNow()` note, append:** "`gazeNow()` also reports the current self-target (`kind: 'body' | 'mirror'
   | 'surface'`) and `lid`, which self-sight reads (SELF_SIGHT §5.4)".

## Tests that show it's done

- `BODY_CALLS` contains `selfView` and `frameRec`; `missingCalls(rig2Body)` is empty.
- R5: for 500 random states per surface, the frame record's `drawn.parts` equals the parts R5 drew, and its crop rows
  equal the visible body rows within 1 px; `zoneMask` covers every uncovered explicit-zone pixel of the piece-id pass
  and nothing outside the 4 px grown mask (SELF_SIGHT §10.3 test 10).
- R4/R6: a `{kind: 'body', landmark: 'navel_C'}` target moves the drawn head down and the eyes down within the caps,
  with a blink on a head move over 17°; live sight's centre-of-gaze target is empty meanwhile.
- H10's `snapshot.browser.mjs` stays green with the record added (rig2 on and off).
- R7: the two bench rows report on his phone.
