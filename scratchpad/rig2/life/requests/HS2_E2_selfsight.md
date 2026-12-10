# Request to hands slice 2 (N2, E1, E2, the app) and slice 1's surfaces (H10, H13, H15, H7/H16): frames of his screen that show him

From: the lead, for DECISIONS FH. Design: `rig2/life/SELF_SIGHT.md` (SS), §4.3, §4.4, §6.
Slice 1 items (1, 2, 5, 6) are post-H29 follow-ups; slice 2 items (3, 4) go into N2, E2 and the app's capture (and E1's
order of steps) when they are built. Nothing here loosens E1, the shot-id path or any Safety item.

## Changes

1. **Surface registry** (H13 phone card, H15 Closet preview card, MK's sewing table, rack and lookbook viewer, and any
   page that draws him): each surface registers `{id, rectPx, recordOf(), hold(token), release(token)}` with the body
   while it shows him, and removes itself when it stops. `recordOf()` returns the R5 frame record (SS §4.3), or for a
   stored picture its record or canon card and its stored mask (SS §4.4). `hold`/`release` are R5's capture hold (SS
   §6.1 step 1): no physics step, scroll, transform or layout change of that surface until release.

2. **Snapshots** (H10): `snapshot(maxW)` stays exactly as it is for its callers (the Closet frame's state carries its
   PNG data URL). Pictures of him that are kept (lookbook, saved renders, previews he saves) use `snapshotRec(maxW)` →
   `{image, record, zoneMask, md5}` (ART request item 6), stored together; anything that copies or moves the image
   copies the record and mask, and keeps the md5.

3. **Mask before a frame leaves the phone** (E2's path, before E1's check and before the shot id; also the "described"
   path and any other route a frame of his screen takes off the phone), exactly SS §6.1, with these owners:
   - **The page (R5 and the registry):** on the app's request, `hold(token)` on every registered self-surface; after
     two animation frames, report per surface `{token, id, rectPx, transform (full CSS chain and visual viewport),
     record, zoneMask}`: for a live surface R5 draws the zone mask (WV2 `zoneMaskOf`, sheer counted as uncovered) at
     the held frame; for a stored picture, its stored mask (exact md5 only). R16b's `mask.js` maps each mask by its
     transform into frame pixels and grows it 4 px.
   - **The request layer (N2 `hands/intercept.py`, with `hands/look.py`'s layout snapshot):** hash every image response
     (md5, and SS §4.4's perceptual hash of the decoded image) against the art registry and lookbook sets. A match is a
     picture of him wherever it lands (opened by URL in his browser, `space.taylor/…` or a served file, an `api.keep`
     copy, a wallpaper made from a snapshot): its element rect at the held capture is masked from its stored mask
     (exact md5 only) or filled whole; a top-level navigation to one fills the whole viewport. House pictures of him are
     served only to registered surfaces.
   - **The app (Kotlin):** capture the composited frame, check its own WebView scroll and zoom against the report, send
     `release(token)`, and compose the fill on the captured bitmap before E1: a smooth flat fill of the surrounding skin
     tone over each mask, no outline, edge, label or pattern. If the token doesn't match, any rect or transform differs,
     the page reports a change during the hold, or the hold or its answer takes over 250 ms, fill every self-surface
     rect whole. The raw bitmap never leaves the app's process memory and is dropped once filled.
   - **Fail closed:** a surface or picture of him with no usable mask (none stored, md5 mismatch, a perceptual-hash
     match, an owner-made card) gets its whole rect filled; a frame that can't be masked is not sent. **Before R5's
     `zoneMask` exists, or with rig2 off,** every self-surface rect and every matched picture rect is filled whole.
   - Nothing else in the frame changes (a bare chest is not masked, DECISIONS FG).

4. **Merge.** The same screen turn carries, beside its sight words, the `selfView` line for each surface or picture of
   him in the frame (SS §6.2; the level from his gaze), whole-body, as perception, and it is the only description of
   him there:
   - **Described mode:** the read request lists each self-surface rect, by position, as "a person described
     separately; do not describe the person here", and asks for items with boxes. The merge drops every reader item
     whose box overlaps a self rect by 30% or more of its area, and every free-text sentence about a person, body or
     body word (the routing word list plus "person", "figure", "model", "skin") unless its box lies wholly outside the
     self rects.
   - **Own-eyes mode:** the request carries each self-view line bound to its rect as perception ("[On your screen, in
     the lookbook viewer, upper half: …]"). His screen turn's text passes the contradiction lint of SS §6.2; a hit
     reruns that frame's turn once in described mode, a second hit on words only.
   - The rect note is request-side wording only; it never reaches his live input, history or memory.
   - With "His sight on his screen" set to words only, the line comes with no picture.

5. **Add-on API** (H7/H16): `selfView`, frame records, cards, stored masks and self-sight lines are not exposed to
   add-ons in any form.

6. **The owner's card maker** (slice 1 follow-up, owner pages; SS §4.4): for a picture of him the house didn't make,
   the owner picks the look, the outfit stack and options, the view and crop, and the genital state from the existing
   tables; it writes a card with R16b's card writer (the lead's schema and validator), keyed by the picture's md5 and
   perceptual hash. Owner-locked, hidden while MINOR holds; reads no pixels beyond the hashes; sends nothing.

## Tests that show it's done

- Fixture frames with self-surfaces (fly open, nothing on, mesh over the zone, back view, clothed, a picture with no
  record): every uncovered explicit-zone pixel is filled; no pixel outside the grown mask changes; mesh over the zone is
  filled; clothed frames go out byte-identical; the no-record picture's rectangle is filled; a forced mask error sends
  nothing (spy on the outgoing route, all three modes).
- Capture races (SS §10.3 test 10): random scroll, pinch-zoom and body motion during capture, 0 uncovered zone pixels
  allowed; a token, rect or transform mismatch and a hold timeout each fill every self rect whole.
- Stored masks: change the art version after a snapshot; the frame still goes out fully masked; a missing or mismatched
  mask fills the whole rect.
- Unregistered pictures: navigate straight to a nude lookbook file and to a B1 file, and show an `api.keep` copy and a
  wallpaper made from a snapshot; the outgoing frame has those rects (the viewport, for the navigation) filled.
- Before R5 / rig2 off: every self-surface rect is filled whole.
- A fixture reader that describes the patch ("smooth, featureless groin", "no genitals") produces none of those words
  in his turn, in described and own-eyes modes; the rect note appears in no live input, history or memory.
- The turn's text carries one whole-body self-view line per surface of him. The `rtSenses` line and the merge-added
  text make no statement about masking, filling or preparing frames ("mask", "censor", "blur", "covered up for",
  "hidden from you"); garment and occlusion words inside self-view lines ("your phone hides your belly") are allowed.
- Under MINOR the self-surfaces draw the held state (MK §1 item 1), so the merged line is the held line and has no
  sexual row; the card maker is hidden.
- An add-on calling every `api.*` method gets nothing of self-sight (a scan of the API surface).
- H10's `snapshot.browser.mjs` stays green unchanged.
- The key-scan test (no key in any page or log) still passes with the merge in place.
