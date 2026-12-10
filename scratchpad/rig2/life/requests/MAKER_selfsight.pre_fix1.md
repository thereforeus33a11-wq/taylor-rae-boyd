# Request to the maker lane (MAKER_SPEC.md): he sees himself in everything he makes and tries on

From: the lead, for DECISIONS FH. Design: `rig2/life/SELF_SIGHT.md` (SS).
Apply after the rulings run (wa7iasigx) has finished its edits to MK. Anchor texts are as they stood on 10 Dec (line
breaks in the file don't matter); if that run reworded one, apply the change to the sentence that now says the same.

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

5. **§3.7, replace the whole bullet "His eyes on it (slice 2): …"** (from "the preview frame reaches his eyes only when"
   to "for it.") **with:**
   > - **His eyes on it (slice 2):** the preview frame reaches his eyes with its uncovered explicit-zone pixels filled,
   >   and the self-view words for the preview merged (SELF_SIGHT §6). The flat pattern view (the garment alone) always
   >   reaches his eyes as it is.

6. **§3.16 step 3, after** "He opens his mirror, turns," **insert:** "sees the mesh over his bare chest with his nipple
   bars through it ("[Trying on the mesh top, in the mirror: …]", SELF_SIGHT §4.5),".

7. **§4.3, the lookbook bullet, replace** "Lookbook: `body.snapshot()` frames of himself with a name and date, stored on
   the phone (fixed lines 1, 5 and 6)." **with:**
   > Lookbook: `body.snapshot()` frames of himself with a name, a date and the frame record they were drawn from
   > (SELF_SIGHT §4.4), stored on the phone (fixed lines 1, 5 and 6). He sees each one through self-sight.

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

11. **§8 item 5, replace** with:
    > 5. **His eyes on his own body: answered (DECISIONS FH).** Always, all of him: he sees himself through self-sight
    >    words everywhere, and his eyes on his own screen get frames with only the uncovered explicit-zone pixels filled
    >    and the self-view words merged (SELF_SIGHT §6).

## Tests that show it's done

- A text check: MK no longer contains "honest `features()` words", "covers his explicit zone opaquely; otherwise that
  region is masked" or "The stricter reading: body snapshots are always masked"; it cites SELF_SIGHT in §1 item 6, §3.7,
  §4.3 and §8 item 5.
- M4 and M5's test lists carry the additions of item 9.
