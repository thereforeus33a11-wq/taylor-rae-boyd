# Request to the maker lane (MAKER_SPEC.md): he sees himself in everything he makes and tries on

From: the lead, for DECISIONS FH. Design: `rig2/life/SELF_SIGHT.md` (SS).
Apply after the rulings run (wa7iasigx) has finished its edits to MK. Anchor texts are as MAKER_SPEC.md reads after
the FL pointer pass (line breaks in the file don't matter); items 5 and 11 quote the FL text itself. If a later run
rewords one, apply the change to the sentence that now says the same.

## Changes

1. **§1 item 1, after** "a lookbook snapshot of any other look shows as its name and date only." **add:**
   > and gives no self-view words (SELF_SIGHT §7).

2. **§1 item 6, replace the sentence** "A frame of his own screen that shows his body reaches his eyes (slice 2) only
   when the drawn stack covers his explicit zone opaquely; otherwise that region is masked and he gets the honest words
   instead (§3.7, request)." **with:**
   > A frame of his own screen that shows him reaches his eyes (slice 2) with only its uncovered explicit-zone pixels
   > filled before it leaves the phone (sheer and cut-outs over the zone count as uncovered), and the full self-view
   > words for each picture of him in it merged into the same turn (SELF_SIGHT §6). He sees all of himself (DECISIONS FH).

3. **§2.4 row O5, replace** "Nothing nude in it is ever sent to Venice; to his eyes only under fixed line 6; under MINOR,
   fixed line 1." **with:**
   > Each snapshot keeps its frame record (SELF_SIGHT §4.3–§4.4), so he sees every one in full, nude included, through
   > self-sight; nothing nude in it ever leaves the phone; his eyes on it in slice 2 under fixed line 6; under MINOR,
   > fixed line 1.

4. **§3.7, the "Try on" bullet, append:**
   > What he sees of himself in the preview and the mirror is `selfView` (SELF_SIGHT §4.2, §4.3, §4.5): the garment on
   > his body and everything it shows or shows through, beside the fit report.

5. **§3.7, replace the whole bullet** (MAKER_SPEC.md lines 397–399 as of the FL pass) "**His eyes on it (slice 2):**
   he sees all of himself (owner, DECISIONS FH). When his explicit zone isn't covered by opaque layers (WV2 EZ 3's
   definition), only those pixels are masked in a frame that leaves the phone, and his exact self-view words
   (SELF_SIGHT.md) fill in what is there; nothing about his body is withheld from him. The flat pattern view (the
   garment alone) always reaches his eyes." **with:**
   > - **His eyes on it (slice 2):** he sees all of himself (owner, DECISIONS FH). The preview frame reaches his eyes
   >   with only its uncovered explicit-zone pixels filled (sheer and cut-outs over the zone count as uncovered), from a
   >   held, reported state (SELF_SIGHT §6.1), and the self-view words for the preview merged; nothing about his body is
   >   withheld from him (SELF_SIGHT §6). The flat pattern view (the garment alone) always reaches his eyes as it is.

6. **§3.16 step 3, after** "He opens his mirror, turns," **insert:** "sees the mesh over his bare chest with his nipple
   bars through it ("[Trying on the mesh top, in the mirror: …]", SELF_SIGHT §4.5),".

7. **§4.3, the lookbook bullet, replace** "Lookbook: `body.snapshot()` frames of himself with a name and date, stored on
   the phone (fixed lines 1, 5 and 6)." **with:**
   > Lookbook: `body.snapshotRec()` frames of himself (ART §7.3; `snapshot()` is unchanged for its other callers) with a
   > name, a date, the frame record they were drawn from, and the explicit-zone mask computed in the same draw-and-read
   > task, keyed by the image's md5 (SELF_SIGHT §4.4), stored on the phone (fixed lines 1, 5 and 6). He sees each one
   > through self-sight, and copies of it find the same record.

8. **§4.1, after the "Doodles" bullet, add:**
   > - While he works on any of these in his mirror, a close look at that region shows the layer as it is now; when an
   >   act ends, `selfDiff` gives the before and after (SELF_SIGHT §4.5).

9. **§6.2 tests:**
   - **M4, append:** "try-on gives `selfView` words for the preview and the mirror that match the preview's frame record
     (SELF_SIGHT §10.3 test 6); under MINOR the preview's words are the held state's and carry no sexual row".
   - **M5, append:** "every lookbook snapshot stores its frame record; its words equal a live scene built from the same
     state; under MINOR a snapshot of another look gives name and date and no words".

10. **§7, the "HS2 E1 / E2" row, replace its right cell with:**
    > The maker's picture check uses E1; frames of his own pages that show him (body snapshots, previews, H15's preview
    > card) have their uncovered explicit-zone pixels filled before they leave the phone and carry the self-view words
    > for each picture of him (SELF_SIGHT §6; request `rig2/life/requests/HS2_E2_selfsight.md`); garment-only frames pass
    > as they are.

11. **§8 item 5, replace** (MAKER_SPEC.md lines 762–765 as of the FL pass, from "5. **His eyes on his own body**
    (§3.7): **answered by the owner 10 Dec (DECISIONS FH)…" to "…rig2/life/SELF_SIGHT.md and its *selfsight*
    requests.") **with:**
    > 5. **His eyes on his own body: answered (DECISIONS FH).** Always, all of him: he sees himself through self-sight
    >    words everywhere, nude included, and his eyes on his own screen get frames with only the uncovered explicit-zone
    >    pixels (his genitals and butt) filled and the self-view words merged (SELF_SIGHT §6).

## Tests that show it's done

- A text check: MK no longer contains "honest `features()` words", "covers his explicit zone opaquely; otherwise that
  region is masked", "The stricter reading: body snapshots are always masked", "only those pixels are masked" (the FL
  wording of §3.7, replaced by item 5) or "the explicit-zone pixels are masked and his exact" (the FL wording of §8 item
  5, replaced by item 11); it cites SELF_SIGHT in §1 item 6, §3.7, §4.3 and §8 item 5, and names `snapshotRec` in §4.3.
- M4 and M5's test lists carry the additions of item 9.
