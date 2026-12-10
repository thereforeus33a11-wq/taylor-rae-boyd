# Request to the canon pass: what aging §15 needs painted

Source: `rig2/AGING_SPEC.md` §15.8.1 (and §6.2), as reviewed and cross-checked. Adds to
`CANON_nails_hairline_condition.md`, whose §2 (hairline) and §4 (R2) stand; §1 and §3 are extended here. Everything is
invisible at rest unless said. Lead rulings of 10 Dec (DECISIONS FR; AGING §15.14) applied; copy before them: `AGING15_CANON.pre_rulings.md`. Changed: N9; new: N11, N12. Second check (AGING §15.14 item 41; copy before it: `AGING15_CANON.pre_check2.md`): N9 and N11 point to the open H3 point. Lead rulings FV (copy before them: `AGING15_CANON.pre_lead3.md`): H3 is reading B, so N9's daily-height frames are +16 / −2 mm and N11 measures canon at `spineLoad` 0.9375; N12 notes that the owner's answer can change.

N1. AGING §6.2 items 1–7. **Item 6 is required:** skin under the hairline at least 12 mm past today's hairline at the
    temples and front, plus a hairline edge map (the edge moves back up to 10 mm, mostly between 30 and 40).
N2. Root-distance map with per-strand grey thresholds (seeded at genesis; grey share up to 0.5 of new growth).
N3. Nails, every hand variant and both feet, his left hand first:
    - bare nail at L0 + 10 mm (toes L0 + 12 mm) with a free-edge length map;
    - polish overlay with a cuticle-distance map and a chip mask per nail (painted at full wear);
    - a broken-edge mask per nail;
    - gloss as a shader value.
    Measure each nail's canon free edge L0 at the cut. Tips and nail art (MAKER L8) ride the same plates and masks.
N4. Filed shapes as free-edge outlines: pointed (canon), almond, round, square.
N5. Lean and full guides (code geometry) for every depot outline, by body-life's soft region ids (§15.5.9): thighs,
    hips, seat, belly (under the skin and inner), waist, chest (to the gland's extreme), upper arms, cheeks, neck and
    under the chin, calves, backs of the hands. Mark the pivots.
N6. A canon weight estimate from the proxy body's volume (E), used only for the record's bounds and his words.
N7. New maps: orbit-rim shading, upper-lid fold, neck lines, gum line, hand tendons and veins, knuckles, nail ridges,
    toenail thickening, calf veins, knee texture, body skin laxity, morning lid puffiness; a hair-region density map and
    a tint for body hair.
N8. Spot decals (up to 8 brown raised spots on trunk and face, up to 10 small red dots on the trunk) at positions fixed
    at genesis, at hidden weight.
N9. R2: render the condition read's frames from the rig (AGING §15.8.4):
    - fat −8 and +12 kg; thighs only; chest only with the gland at 1; belly only;
    - muscle 0.05 and 0.6; daily height top and bottom, +16 and −2 mm about canon (canon = his midday height,
      `spineLoad` 0.9375, N11; the cycle's limits +15.94 / −1.06 mm rounded outward; lead ruling FV);
    - nails bare-short, long-polished and broken; hairline at 44;
    - **the two joint corners**: youngest-reading (fat −8, muscle 0.05, gland 0, hairline 0, nails bare-short, daily
      height top) and fullest (fat +12, gland 1, muscle 0.6, daily height bottom).
    - only if the owner says yes to chest and belly hair (N12): that layer at full and at 3-day stubble;
    - the fat extremes are today's read edges; with the +12 kg cap removed (lead ruling X-L3), a wider read is
      pre-registered the same way when his record nears one, and until it passes both paths hold at the edge.
    The lead pre-registers it; builders never run or tune it.
N10. Optional (cross-check, E): a flood-edge mask per fingernail, so a coat he paints on his left hand with his
    non-dominant right can show a little edge flood. Low priority; without it both hands paint clean.
N11. **Teeth, eyes and canon height (lead rulings R6, H3; AGING §15.7.2, §15.7.4, §15.7.7):**
    - **Tooth-tint layer** on every visible tooth in the mouth pieces, fangs included, painted once at full: intrinsic
      darkening, about −10 L* and a touch warmer (a little more red; studies differ on yellow) (E; AGING §15.12 [N21]), even across each tooth with a little more at
      the cervical third near the gum (where lightness falls first, [N21]); no stain pattern (he has no food, drink or
      smoke). Row `toothDarken` is its weight (0.18 at 40, 0.43 at 50, 1 at 80). Registered to the gum-line map.
    - **Limbal-arc map per eye** (both eyes alike), painted once at full: a thin grey-white band about 1 mm wide (E) just
      inside the edge of the cornea over the iris margin, with a clear sliver between it and the limbus; weight order
      upper arc first, then lower, then the sides closing into a ring. Row `cornealArcus` thresholds it (0 to 50, 0.26
      at 60, 0.74 at 70, 1 at 80). It sits under the lids, lashes and catchlights, follows the iris piece and never
      changes the iris colour or eye shape (rule 5).
    - **Canon height at midday** (lead ruling FV, H3 reading B): measure 6'1" and the 8-head proportion at `spineLoad`
      0.9375 (his midday level, 4 h up). Mark the spine segment pivots so the spine can draw from +16 to −2 mm about it
      (the R2 frames; the cycle itself runs from +15.94 mm on waking to −1.06 mm after a long day up), and so `lateGrowth` (+2 mm by 25) and `heightLoss` ride the same segments.
N12. **Chest-and-belly hair layer: prepare the spec now; paint it only if the owner says yes** (owner question Q2;
    lead ruling R7; AGING §15.7.6). Until answered he stays smooth as his canon and nothing is painted or drawn.
    - **Area:** sternum and between the pecs, round each areola, the line from the navel down to the pubic hair (joining
      it without a seam), and the upper and lower belly; never the back or shoulders.
    - **Look at full** (E): light to moderate, soft and fine, the colour of his natural brown roots (not his bleached
      scalp lengths), denser on the navel line and sternum, sparse round the areolae and at the outer chest; lies flat
      with the skin. Painted over the canon chest at its flat-chest canon and following the chest and belly depth maps,
      so depots and `chestGland` move it with the skin.
    - **Maps:** a growth-order map (the value at which each follicle comes in: navel line and sternum first, then round
      the areolae, then spreading; row `chestBellyHair` 0..1 is the threshold); a length map (natural length per
      follicle, E 15–25 mm, shorter at the edges); a stubble-dot layer for 0–3 mm regrowth (shaving and the first days
      after waxing); and a tint for greying that rides `bodyHairGrey`.
    - **States drawn as thresholds, never repaints:** coming in (growth-order threshold, short), full, shaved (length 0,
      stubble dots fading in over 1–3 days), waxed (none for about 2–3 weeks, then sparse fine regrowth), trimmed.
    - **R2:** the frames of N9 (full and 3-day stubble) before any nude draw of it.
    - The owner can change the answer at any time, from that day forward (lead ruling FV). Hair already grown stays
      (forward-only) and he can shave it, so once painted the layer stays in use.
