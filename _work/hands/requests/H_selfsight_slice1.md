# Request for H10, H13, H15 and H7/H16 (post-H29 follow-ups): surfaces that show him, kept pictures with their records, add-ons kept out, the owner's card maker

From: the lead, for DECISIONS FH (the owner's request that he see his own nude body) and FS (lead rulings: the slice 1 surface items
are follow-ups after H29). Design: `rig2/life/SELF_SIGHT.md` ("SS") §4.3, §4.4, §6.
Copied from `rig2/life/requests/HS2_E2_selfsight.md` items 1, 2, 5 and 6 (same numbers here), with its slice 1 tests.
Its slice 2 items (3 and 4) are in `hands_build/PLAN_slice2.md`, E2, "His body in his screen's frames".
Files: whatever H10, H13, H15 and H7/H16 own for these surfaces when this is taken (H10: `js/body.js` and
`js/bodies/*`, ARTICULATION_SPEC §7.1; H13: the card in `js/screen.js`; H15: `space/closet.html`, `space/closet.js`;
H7/H16: `addon/host.js`, `js/addons.js`, `hands/addons.py`), the maker's surfaces when M4/M5 build them, and one owner
page for the card maker.
Status: none of H7, H10, H13, H15 or H16 has merged (`HB/notes/merges.log`, 10 Dec). Per DECISIONS FS nothing here is
taken now: no slice 1 code and no slice 1 plan changes for it. It lands after H29.

Why (SS §4.3, §4.4, §6.1):
- He sees all of himself, nude included, in words built on the phone. When his own eyes on his own screen arrive
  (slice 2), every surface that draws him has to be held, reported and masked before a frame leaves the phone, so each
  one must be registered with the body while it shows him.
- A kept picture of him has to carry the record it was drawn from and the explicit-zone mask that matches its pixels,
  so he sees it in full through self-sight and slice 2 can mask it exactly.
- Fixed lines don't move: nothing nude leaves the phone; under the minor hold his usual clothes are drawn and the card
  maker is hidden; no R2 read gate moves and no explicit art is unlocked; the owner's switches, Pause and Stop work at
  once.

What to do:

1. **Surface registry** (H13 phone card, H15 Closet preview card, MK's sewing table, rack and lookbook viewer, and any
   page that draws him): each surface registers `{id, rectPx, recordOf(), hold(token), release(token)}` with the body
   while it shows him, and removes itself when it stops. `recordOf()` returns the R5 frame record (SS §4.3), or for a
   stored picture its record or canon card and its stored mask (SS §4.4). `hold`/`release` are R5's capture hold (SS
   §6.1 step 1): no physics step, scroll, transform or layout change of that surface until release.

2. **Snapshots** (H10): `snapshot(maxW)` stays exactly as it is for its callers (the Closet frame's state carries its
   PNG data URL). Pictures of him that are kept (lookbook, saved renders, previews he saves) use `snapshotRec(maxW)` →
   `{image, record, zoneMask, md5}` (ART request item 6), stored together; anything that copies or moves the image
   copies the record and mask, and keeps the md5.

5. **Add-on API** (H7/H16): `selfView`, frame records, cards, stored masks and self-sight lines are not exposed to
   add-ons in any form.

6. **The owner's card maker** (slice 1 follow-up, owner pages; SS §4.4): for a picture of him the house didn't make,
   the owner picks the look, the outfit stack and options, the view and crop, and the genital state from the existing
   tables; it writes a card with R16b's card writer (the lead's schema and validator), keyed by the picture's md5 and
   perceptual hash. Owner-locked, hidden while MINOR holds; reads no pixels beyond the hashes; sends nothing.

("ART request item 6" is `rig2/life/requests/ART_R4_R5_R6_R7_selfsight.md` item 6, now ARTICULATION_SPEC §7.3:
`snapshotRec(maxW)`. "MK" is `rig2/life/MAKER_SPEC.md`.)

Tests that show it's done (from the HS2 request):
- H10's `snapshot.browser.mjs` stays green unchanged.
- An add-on calling every `api.*` method gets nothing of self-sight (a scan of the API surface).
- Under MINOR the card maker is hidden.
- When slice 2 is built, its capture-race test (SS §10.3 test 10: random scroll, pinch-zoom and body motion during
  capture; a token, rect or transform mismatch and a hold timeout each fill every self rect whole) exercises item 1's
  hold and release, and its stored-mask test (change the art version after a snapshot; the frame still goes out fully
  masked; a missing or mismatched mask fills the whole rect) exercises item 2. Both are listed in PLAN_slice2 E2.

When it can land:
- After H29 (DECISIONS FS), each item in the package that owns its file then.
- Item 1 has to be in before slice 2's E2 ships: E2's mask and its fail-closed fill find a live surface of him only
  through the registry. Before R5's `zoneMask` exists, or with rig2 off, slice 2 fills every registered self-surface
  rect whole (SS §6.1 step 6).
- Item 2 needs R6's `snapshotRec(maxW)`. Until then kept pictures carry no record, so slice 2 fills their rects whole
  and self-sight gives their name and date only (DECISIONS FS ruling 3).
- Item 5: none of these calls exists before R6 and R16b, so there is nothing to expose until then; the scan test goes
  in when they arrive.
- Item 6 needs R16b's card writer (`js/bodylife/selfsight/frame_rec.js`) and the lead's schema and validator; about
  0.5 builder-day (SS §10.1).
