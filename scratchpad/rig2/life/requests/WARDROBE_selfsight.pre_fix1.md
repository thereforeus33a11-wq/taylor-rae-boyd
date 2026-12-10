# Request to the wardrobe lane (WARDROBE_V2.md, WD0/WD1): what he sees is what's drawn

From: the lead, for DECISIONS FH. Design: `rig2/life/SELF_SIGHT.md` (SS).
For the wardrobe fix loop if it is still open, else as a WD0 follow-up. Nothing changes in the minor hold, the asleep
framing or any lock; these are reads and exports.

## Changes

1. **§3.6, after the bullet "`drawState` works out parts, `when` rules and options entirely from `shownState(state, art,
   hold)`…", add a bullet:**
   > - **His sight of himself reads the same function.** `selfView` (SELF_SIGHT §2.3, §7) takes coverage only from
   >   `shownState(state, art, hold)`, so while the hold is on he sees his usual clothes, exactly as the screen draws
   >   them, and every self-sight line carries the hold's words ("your usual clothes, while somebody under 18 is at the
   >   phone").

2. **§3.7, at the end of the asleep bullet's last paragraph ("The sheet is drawing, not wardrobe: …"), add:**
   > Asleep his eyes are shut, so his sight of himself shows nothing (SELF_SIGHT §5.4); the sheet never appears in his
   > words.

3. **§6.3, exports for self-sight** (add after the `floor.soles` bullet):
   > - **Exports for self-sight and the slice 2 mask** (SELF_SIGHT §2.3, §3.2, §6.1), from `js/wardrobe2.js` / the
   >   layers reader, pure and the same on page and server:
   >   - `zoneParts(view)`: the piece ids and row ranges the explicit-zone check (§4.2) treats as the explicit zone
   >     (genitals, buttocks). One definition: the check, self-sight and the mask all import it.
   >   - `topOf(stateShown, layers, region)`: the item or skin on top of a body segment, read from `covers`,
   >     `cover.windows` (with each window's `show` list) and `sheer`, never from draw order.
   >   - Each window carries a `region` (the `touchmap.json` region it opens onto: `thigh_R` for the right rip,
   >     `pelvis` for the fly V), so the words can name what shows through it.

4. **§6.4 "Honesty", append:**
   > `topOf` agrees with the piece-id pass's top piece for every region with ≥ 40 visible pixels over the combination
   > corpus (SELF_SIGHT §10.3 test 1); `zoneParts` is the only zone definition (a test greps for a second one);
   > self-sight under the hold names the held items and the hold line.

5. **§8 "For the owner", if it mentions the mirror, add:** "He sees all of himself, in his mirror and anywhere else
   (SELF_SIGHT)."

## Tests that show it's done

- `zoneParts`, `topOf` and window `region`s exist, are pure, and give the same answers in JS and Python on the 2,000-state
  parity corpus.
- The combination test's explicit-zone check imports `zoneParts` (no copied list).
- The goldens of item 4 pass.
