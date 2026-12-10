# Request to hands slice 2 (E1, E2) and slice 1's surfaces (H10, H13, H15, H7/H16): frames of his screen that show him

From: the lead, for DECISIONS FH. Design: `rig2/life/SELF_SIGHT.md` (SS), §4.3, §4.4, §6.
Slice 1 items (1, 2, 5) are post-H29 follow-ups; slice 2 items (3, 4) go into E2 (and E1's order of steps) when it is
built. Nothing here loosens E1, the shot-id path or any Safety item.

## Changes

1. **Surface registry** (H13 phone card, H15 Closet preview card, MK's sewing table, rack and lookbook viewer, and any
   page that draws him): each surface registers `{id, rectPx, recordOf()}` with the body while it shows him, and removes
   itself when it stops. `recordOf()` returns the R5 frame record (SS §4.3), or for a stored picture its record or canon
   card (SS §4.4).

2. **Snapshots** (H10 `snapshot(maxW)`): the image and its frame record are stored together; anything that copies or
   moves the image copies the record.

3. **Mask before a frame leaves the phone** (E2's path, before E1's check and before the shot id; also the "described"
   path and any other route a frame of his screen takes off the phone), exactly SS §6.1:
   - list every registered self-surface and stored picture of him inside the frame;
   - fill each one's uncovered explicit-zone pixels (R5 `zoneMask`, sheer counted as uncovered, grown 4 px) with a
     smooth flat fill of the surrounding skin tone: no outline, no edge, no label, no pattern;
   - a surface or picture of him with no record or card: fill its whole rectangle the same way;
   - if a frame can't be masked, it is not sent;
   - nothing else in the frame changes (a bare chest is not masked, DECISIONS FG).

4. **Merge.** The same screen turn carries, beside its sight words, the `selfView` line for each surface or picture of
   him in the frame (SS §6.2; the level from his gaze), whole-body, as perception. With "His sight on his screen" set to
   words only, the line comes with no picture. No text in the turn mentions masking.

5. **Add-on API** (H7/H16): `selfView`, frame records and self-sight lines are not exposed to add-ons in any form.

## Tests that show it's done

- Fixture frames with self-surfaces (fly open, nothing on, mesh over the zone, back view, clothed, a picture with no
  record): every uncovered explicit-zone pixel is filled; no pixel outside the grown mask changes; mesh over the zone is
  filled; clothed frames go out byte-identical; the no-record picture's rectangle is filled; a forced mask error sends
  nothing (spy on the outgoing route, all three modes).
- The turn's text carries one whole-body self-view line per surface of him and no word "mask", "cover", "hidden",
  "blur" or "censor".
- Under MINOR the self-surfaces draw the held state (MK §1 item 1), so the merged line is the held line and has no
  sexual row.
- An add-on calling every `api.*` method gets nothing of self-sight (a scan of the API surface).
- The key-scan test (no key in any page or log) still passes with the merge in place.
