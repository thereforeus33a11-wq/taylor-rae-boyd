# Adult-femme study: plan for options E, F and G (clothed only)

Folder: `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/adult_femme/`. Paths below are inside it unless written in full.

## What we are doing

Taylor is a 22-year-old femboy: small, cute and pretty. That stays.

The blind review flagged childlike cues: round shiny doe eyes, blush across the nose, a pout, a baby-round lower face, a shy look and a big head. Options A to D tried to fix these partly with masculine cues (Adam's apple, firmer jaw, wider shoulders). That is the wrong direction, and they still failed.

This round works from one idea: **femme and adult are not opposites.** Grown women and grown femboys look adult because of mature femme features, not masculine ones. So each childlike-cute cue gets swapped for an adult-pretty femme cue, in small steps:

- almond, lidded "bedroom" eyes;
- blush worn as makeup on the cheekbones;
- relaxed, defined lips with a cupid's bow;
- a tapered V jaw that is a touch longer;
- a calm, knowing look.

Three options are built in order, and each one builds on the one before:

| | What changes |
|---|---|
| **E** | Face cues only, light. The head stays the same size. Less flush on the shoulders and elbows. |
| **F** | E, plus the head and hair scaled to 0.90 as one piece, and the neck 6 px longer. |
| **G** | F one step further: the head at 0.86, the eyes and lower face a little more adult-femme, a calm knowing look, and the neck 8 px longer. |

## Kept in every option (non-negotiable)

**Never changed:**
- the hair: its shape, white with the black fringe, the crimson lock and the long strand;
- the brows;
- every piercing;
- the freckles and the 3 moles;
- the choker and the outfit;
- the slim, narrow frame and **narrow shoulders (443 px)**;
- the hourglass hips, the soft chest, small hands with pointed nails, and his 5'2" height.

**Kept, with small allowed changes:**
- the winged liner and purple shadow (the wing may get a little sharper);
- the deadpan, lidded look (calmer).

**Never added:** stubble, a beard, a square or heavy jaw, broad shoulders, muscle, a visible Adam's apple, neck tendons, a heavy brow, a bigger or bonier nose.

Options A to D added some of these. None of their masculine cues carry over: no tendons, no Adam's apple, no D jaw push, no D shoulders, no A hands or abs.

## Hard rules

- **Clothed only.** Nothing nude or explicit.
- **Everything from y 1000 down stays byte-identical to the base**, full width (box (0, 1000, 1664, 2496)), in both views. The jeans and the fly belong to another job and get merged later.
- **Base images (read-only):**
  - `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/chest_swell/final/clothed_front.png`
  - `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/chest_swell/final/clothed_hisleft.png`
  - Both are 1664 x 2496 RGB.
  - They differ from the old canon only in the chest (front: 43,260 px inside (666, 632, 1006, 822); his left: 19,832 px inside (657, 601, 826, 825)). So the head and neck pixels are the same as the canon, and the A-D baseline numbers for the head still hold.
- **Chest tee:** the tee-fabric pixels stay byte-identical in front (640-1030, 600-850) and his left (580-840, 590-850). Skin pixels there may change (only the collarbone strokes touch them).
- **Framing:** same size and framing. The soles stay at y 2453.
- **Writes:** only under `adult_femme/`.
  - Never write to `venice_help/turnaround/final/`, `chest_swell/`, `fly_closed/`, `rig_him/` or `/home/user/kyoko-agent/taylor/live/`.
  - Never open `venice_help/refs_excluded/`, the canon pack file or cb07da2d.
- **Disk:** big scratch files go in `/dev/shm/af/`, removed by name when done. Never `rm -rf` with globs or variables.
- **Notes for the user** contain no model names, tool names or ids.

## Base measurements (done)

The tools are in `tools/femme_measure.py` (it reuses the A-D tools `measure_cd`, `blush` and `facecues`) and `tools/jaw.py`.
- Raw output: `measure/base_femme.json`.
- Check images: `measure/callouts/`:
  - `jaw_front.png`: the traced jaw outline;
  - `prof_trace.png`: the profile outline, with the septum ring left out;
  - `blushmap_*.png`: the planned blush placement;
  - `proto_geom.png`: base, E and G lower face, a geometry-only prototype.

All numbers are base pixels: x to the right, y down.

### Front view

| Feature | Base value |
|---|---|
| Crown / chin / soles | 72 / 507 / 2453 |
| Head as seen (hair tips to chin) | 435 px |
| Height in heads | **5.47** |
| Hair mass ÷ shoulders | 396 ÷ 443 = **0.89** |
| Face width ÷ shoulders | 210 ÷ 443 = 0.47 |
| Neck at the choker | 95-99 px. Neck ÷ face = 0.45 |
| Neck skin width at y 545 / y 560 | 147 / 166 px |
| Brow to chin | 171 px |
| Nose to chin (lower third) | 75 px (0.44 of brow to chin; 0.78 of the middle third) |
| Jaw outline | traced over rows 440-507. Bottom of the chin outline: y 503 (line centre), 507 (outer edge) |
| Jaw width at y 453 / 463 / 478 / 493 | 166 / 146 / 99 / 44 px |
| Taper ratio, W(y 493) ÷ W(y 463) | **0.301** |
| Chin V angle | **127.2°**. The sides sit 27.5° (his right) and 25.4° (his left) from horizontal |
| Flat base at the chin | none (a soft point) |
| Smoothness of the jaw outline (max \|second difference\|, his right side) | 1.08 |
| His right eye | opening 63 x 22 px (h ÷ w 0.35); iris drawn 37.4 px across; visible iris 30 x 17; iris fills 0.77 of the opening height |
| His left eye | opening 65 x 21 (0.32); iris 36.2 across; visible iris 29 x 18; fills 0.86 |
| Eye catchlights (white spots in the iris) | none |
| Eye "shine" | the bright white of the eye. Mean lightness 208 / 210. Specular pixels (lightness over 232): 164 / 113 |
| Face blush, overall | redness score 18.42 (the same score A-D used) |
| Face blush, by zone | nose 24% (mean excess 21.8), his right cheek 40% (27.5), his left cheek 37% (21.6). Peak at (757, 414). It is one band across the nose |
| Mouth | 42 px wide, corners at (820, 462) and (861, 459), centre of the mouth line at y 457 |
| Mouth corners | **3.5 px below the centre** (turned down, the pout) |
| Lips at the centre | upper lip 7 px; **lower lip 12 px** (1.7 times the upper) |
| Cupid's bow | none (the dip measures 0 px) |
| Throat skin (805, 541, 885, 583) | mean lightness 172.8; 547 edge pixels (vertical change over 4); mean change 2.92 |
| Shoulder width at y 635 | 443 |
| Pink flush | shoulders 15.08; elbows 13.90 (redness score) |

### His left (profile)

| Feature | Base value |
|---|---|
| Crown / chin / soles | 67 / 501 / 2453 |
| Height in heads | 5.50 |
| Nose tip | (661, 402) |
| Lips, front | (681, 441). They sit **0.3 px ahead of the line from the nose tip to the chin** (the pout) |
| Fold under the lower lip | (693, 465) |
| Chin front at y 494 | x 709. The chin sits 28 px behind the lips, so it recedes |
| How far the chin stands forward | 2.4 px |
| Lower face in profile, nose tip to y 505 | 103 px |
| Under-jaw line | **9.9° from horizontal**, from its low point (722, 505) to (790, 492) |
| Throat front edge below the choker | x 798-805. It sticks out at most 1.96 px from a smooth curve (no Adam's apple) |
| Eye | opening 42 x 20; the iris fills its whole height; white of the eye 216.5 lightness, 124 specular pixels |
| Face blush | score 16.16. Nose 15% (mean excess 32.9; the red nose tip), cheek 85% (15.0) |
| Pink flush | shoulder 15.61; elbow 15.71 above y 1000 (only 8.3 below it, so most of the elbow flush is above the line) |

## The three options: exact numbers

Every face edit is made on the full-size head first. Then the head is moved or scaled once, the same way as A-D.
- At full size, F's face is exactly E's face. Only the scale and the neck change.
- G's face is a separate, slightly stronger set of numbers, built from the base the same way (not stacked on E's warp).
- "On the sheet" means after the head scale.

### Summary

| | Base | **E** | **F** | **G** |
|---|---|---|---|---|
| **Head and proportions** | | | | |
| Head scale (head and hair as one piece) | 1.00 | 1.00 (lifted 4 px whole, no resampling) | **0.90** | **0.86** |
| Neck added below the choker | 0 | 0 | **+6 px** | **+8 px** |
| Crown / chin on the sheet | 72 / 507 | 68 / 507 | about 106 / 501 | about 120 / 499 |
| Height in heads (with hair) | 5.47 | 5.43 | **5.94** | **6.15** |
| Hair mass ÷ shoulders | 0.89 | 0.89 | 0.80 | 0.77 |
| Face width ÷ shoulders | 0.47 | 0.47 | 0.43 | 0.41 |
| Neck ÷ face width | 0.45 | 0.45 | 0.50 | 0.53 |
| Shoulders / hips | 443 / 503 | same | same | same |
| **Eyes** (full size) | | | | |
| Iris scale | 1 | 0.94 | 0.94 | 0.90 |
| Iris across, full size (his right / his left) | 37.4 / 36.2 | 35.2 / 34.0 | 35.2 / 34.0 | 33.7 / 32.6 |
| Iris across on the sheet | 37.4 / 36.2 | 35.2 / 34.0 | **31.7 / 30.6** | **29.0 / 28.0** |
| Upper lid lowered over the iris | 0 | 2 px | 2 px | 3 px |
| Lower lid raised, outer third | 0 | 1 px | 1 px | 2 px |
| Inner corner moved in, each eye | 0 | 2 px | 2 px | 2 px |
| Eye opening, h x w (his right / his left) | 22x63 / 21x65 | 20x61 / 19x63 | same | 19x61 / 18x63 |
| Opening h ÷ w | 0.35 / 0.32 | 0.33 / 0.30 | same | 0.31 / 0.29 |
| Shine: whole white of the eye / specular pixels | 208 / 164+113 | −4% / −50% | same | −6% / −60% |
| Catchlights | none | none added | none | none |
| Wing tip extended (sharper) | 0 | +3 px | +3 px | +5 px |
| Profile: upper lid lowered | 0 | 2 px | 2 px | 3 px |
| **Blush** | | | | |
| Face blush kept, share of the base | 100% | **≈31%** | ≈31% | **≈24%** |
| Nose share of what remains | 24% (profile 15%) | ≈8% (5%) | ≈8% (5%) | ≈6% (4%) |
| Where it sits | a band across the nose | cheekbone ellipses (≈53% of it inside them) | same | ≈56% inside |
| Flush kept, shoulders and elbows | 100% | **60%** | 55% | 50% |
| Expected score: shoulders / elbows (front) | 15.1 / 13.9 | ≈9.0 / 8.3 | ≈8.3 / 7.6 | ≈7.5 / 7.0 |
| **Mouth** (full size) | | | | |
| Lower lip squash about the lip line | 1 | 0.88 | 0.88 | 0.80 |
| Mouth width (stretch) | 42 | 45 (×1.07) | 45 | 46 (×1.10) |
| Cupid's bow: centre dip / peaks up | 0 / 0 | 1.5 / 0.5 px | same | 2.0 / 0.6 px |
| Corner lift, his right / his left | 0 / 0 | 2.0 / 2.0 px | same | 2.5 / **3.5** px (a faint knowing smirk) |
| Corners below the centre | 3.5 | 1.5 | 1.5 | ≈1.0 (his left corner level) |
| Lower-lip shine | as base | area −50%, a thin horizontal sheen | same | same |
| **Face shape** (full size) | | | | |
| Lower face lengthened (chin) | 0 | +4 px | +4 px | +6 px |
| Nose to chin ÷ brow to chin | 0.44 | 0.45 | 0.45 | 0.46 |
| Lower third ÷ middle third | 0.78 | 0.82 | 0.82 | 0.84 |
| Lower cheek tapered inward (each side) | 0 | 2 px | 2 px | 3 px |
| Chin V angle (prototype) | 127.2° | **125.9°** | 125.9° | **118.4°** |
| Taper ratio W10 ÷ W40 (prototype) | 0.301 | 0.301 | 0.301 | 0.297 |
| Flat base at the chin | none | none | none | none |
| Cheekbone contour shade (opacity) | none | 0.07 | 0.07 | 0.10 |
| **Profile** | | | | |
| Lips pulled back | 0 | 2 px | 2 px | 3 px |
| Chin point brought forward | 0 | 2 px | 2 px | 3 px |
| Lips relative to the nose-tip-to-chin line | 0.3 ahead | ≈2.5 behind | same | ≈4 behind |
| **Neck and collarbones** | | | | |
| Collarbone strokes (strength of A's) | none | 50% | 50% | 60% |
| Adam's apple and tendons | none | none | none | none |

How the heads count is worked out:
- heads = (2453 − crown) ÷ (chin − crown) on the sheet;
- head height at full size = 435 + chin lengthening (439 for E and F, 441 for G);
- chin on the sheet = 507 − neck added.

The prototype rows (chin V angle, taper, mouth) come from `tools/proto_geom.py`, run on the base. It shows E and G next to the base in `measure/callouts/proto_geom.png`. The real builds re-measure them.

### E: face-only adult-femme cues, light (head size unchanged)

1. **Eyes, almond and lidded.** Built with `facecues.eye_edit`:
   - the iris and pupil scale 0.94 about the iris centre (his right (775.5, 372.0), his left (897.8, 359.3)), over a rebuilt plate of eye white;
   - the upper lid goes down 2 px over the iris span (his right x 757-794, his left 879-916);
   - the inner corner moves 2 px in. His left uses the existing `corner` (866, 373, +1). His right gets a new corner entry at about (800, 378, −1), checked on a callout before use;
   - new small step: the outer third of the lower lash line moves up 1 px (a smooth field over x 742-760 for his right and 920-936 for his left, fading to 0 at the iris), so the corners taper into an almond;
   - the shine drops: the white of the eye goes 4% darker, and specular pixels (lightness over 232) are pulled toward the eye-white median, 50% of the way;
   - no catchlight is added. The pupil patch that `facecues` re-stamps for his right eye is kept;
   - the wing tip is extended 3 px along its own direction (copying the wing's own last 6 px, with anti-aliasing). The liner thickness, lashes and purple shadow do not change.
   - **Profile:** `eye_lid_field` with lid_dy 2. The iris and liner are otherwise as base.
2. **Blush becomes makeup on the cheekbones.** New `tools/blush_map.py` uses `paint.reduce_redness` with frac 1 and a spatial weight equal to 1 minus the keep share. Freckles, moles, the under-eye band, lips and piercings are left out exactly as in `blush.masks`. The keep map is:
   - **inside the cheekbone ellipses (keep 0.55):**
     - front, his right: centre (758, 414), radii 30 x 12, tilted −15° so the outer end rises toward the temple;
     - front, his left: centre (920, 405), radii 30 x 12, tilted +15°;
     - profile: centre (742, 398), radii 32 x 13, tilted −20°;
     - each ellipse edge is feathered over 8 px;
   - **nose bridge (keep 0.10):** front box (818, 378, 868, 445), profile (655, 330, 700, 415), blurred by 4 px;
   - **everywhere else in the blush box (keep 0.25):** front (700, 378, 960, 460), profile (660, 325, 820, 485).

   Expected: 31% of the face redness remains, 8% of it on the nose (5% in profile).
3. **Mouth relaxed, lips defined.** Built with one face warp (`facecues.Field`, region (690, 430, 1000, 560)):
   - `inv_mouth` with squash 0.88 and stretch 1.07;
   - **cupid's bow:** the centre of the upper-lip top edge (842, 449.5) moves down 1.5 px (gaussian 3.2 x 2.6 px), and the peaks at x 835 and 849 move up 0.5 px;
   - after the warp, the upper-lip top outline gets 6% darker along the new bow: a 1 px `paint.warm_line` stroke at 0.35 strength;
   - the corners lift 2 px at (820, 461.5) and (862, 459);
   - the lower-lip shine shrinks to half its area: `lip_shine_off` at 0.5 strength, keeping a thin sheen across y 462-463;
   - the lip colour and both vampire bites are kept. The bites are re-stamped round at their warped centres (`facecues.STAMPS`);
   - **profile:** the lips pull back 2 px (`inv_bump_x` at (689, 452), 16 x 12 px).
4. **Face shape, a soft V that is a touch longer.**
   - `inv_chin(c=4)`, tapered so the chin moves fully and the jaw sides less (full 45 px, zero at 95 px), which sharpens the V;
   - **no** flat chin base (flat 0);
   - the lower cheeks taper **inward** 2 px: `inv_push` at (768, 466) and (906, 462), normals pointing inward, sigma 12. This is the opposite of D's push;
   - a cheekbone contour: a soft shadow stroke at opacity 0.07 (`paint.warm_shadow`, 10 px wide, 5 px blur), on skin only, from (752, 432) to (786, 456) on his right and from (920, 424) to (887, 450) on his left. No highlight is added;
   - **profile:** `inv_chin_profile(c=4)`, plus the chin point 2 px forward (`inv_push` at (712, 488), normal (−1, 0), sigma 8). The under-jaw line follows the warp.
5. **The head moves up 4 px in one piece**, using an integer shift of the head layer and no resampling. The longer chin then lands at y 507, and the 11 px of neck above the choker stays.
   - Background fill behind the crown uses `canon.bg_fill`.
   - The long strand is joined with `headscale.strand_join`.
6. **Expression.** Level corners and 2 px lower lids turn shy into calm. The brows are not touched.
7. **Flush down.** `facecues.body_blush` with frac 0.40 (60% kept), in the boxes of `facecues.BODY_BLUSH`.
   - His-left elbow box: clipped to (853, 842, 970, 1000), with the weight fading to 0 between y 975 and 999, so nothing touches y 1000 and no seam shows.
   - Front elbow boxes already end at y 988 and 982.
8. **Collarbones a little clearer.** A's collarbone strokes at 50% strength (about 12% darker line, 2 px highlight), on skin only:
   - front: (837, 583) to (1000, 600), and (837, 583) to (770, 565);
   - his left: x 800-845, y 560-578;
   - plus a small notch shadow at the base of the throat at 50%.

   No neck tendon lines and no Adam's apple.

### F: E plus a smaller head and a slightly longer neck

1. **E's full-size face, unchanged.**
2. **Head scale 0.90** with `headscale_cd`: one premultiplied Lanczos resample of the head layer (hair, face, ears, piercings and the strand above y 470).
   - **Front:** the effective anchor puts the warped chin at (842, 507) (`facecues.eff_anchor`).
   - **His left:** the warped under-jaw corner (794, 493) maps about the top of the neck (840, 490), as in C.
3. **Neck +6 px.**
   - D's `lift` (harmonic field) with LIFT = 6. The head and choker move up together, and the neck below the choker stretches 6 px, fading into the slope of the shoulders through D's fixed top lines.
   - The neck width stays as base: the neck is longer and still slender.
4. **The rest as E.** Then the background fill, the strand join, and `opt_C.neck_rim_restore` (front).
5. **Flush** at 55% kept (frac 0.45).

### G: F pushed one step (still clearly a small, cute femboy)

Changes from F:
- **Eyes:**
  - iris 0.90;
  - upper lid 3 px lower;
  - outer third of the lower lid 2 px up (a calm, knowing near-squint);
  - inner corners 2 px in;
  - white of the eye −6%, specular pixels −60%;
  - wing +5 px;
  - profile lid 3 px.
- **Mouth:**
  - squash 0.80, stretch 1.10;
  - bow dip 2.0 px, peaks up 0.6 px;
  - corners up 2.5 px (his right) and 3.5 px (his left), which gives a faint one-sided smug curve. No teeth, and no open smile;
  - profile lips back 3 px.
- **Face shape:**
  - chin +6 px;
  - lower cheeks 3 px inward;
  - contour at 0.10;
  - profile chin point 3 px forward;
  - still no flat chin base.
- **Blush:**
  - keep 0.45 in the ellipses, 0.05 on the nose, 0.18 elsewhere (≈24% total);
  - flush at 50% kept;
  - collarbones at 60%.
- **Head 0.86** (same anchors), and **neck +8 px**.
- **Fallback:** if G looks less like him or reads as too sharp, rebuild it at head 0.88 with E's eye numbers. Hold the user's femme rule over any age gain.

## Femme guard rails

`tools/femme_guards.py` stops the build if any of these fail. Face numbers are read on the full-size face before scaling. Sheet numbers are read on the output.

| # | Guard | Limit |
|---|---|---|
| 1 | Jaw never widens | At full size, no jaw-outline point at y 440-500 moves outward of the base outline by more than 0.5 px (inward is allowed, up to 4 px) |
| 2 | Jaw never squarer | Chin V angle ≤ **129°** (base 127.2 + 2) and ≥ 105°. Taper ratio W10 ÷ W40 ≤ **0.32** (base 0.301). A square jaw would push this toward 0.6 or more |
| 3 | No jaw corner | Smoothness of the jaw outline (max \|second difference\|) ≤ **1.4** (base 1.08) |
| 4 | No flat or square chin | Flat chin base ≤ 6 px wide (C was 14, D 22) |
| 5 | Profile jaw stays soft | Under-jaw line ≥ **9°** from horizontal (base 9.9; flatter reads square). Chin stands forward ≤ **6 px** (base 2.4): defined, not jutting |
| 6 | No Adam's apple | Front throat box (805, 541, 885, 583), after undoing the neck lift: edge pixels ≤ **575** (base 547 + 5%) and no painted stroke inside the box. Profile throat sticks out ≤ **2.3 px** (base 1.96) |
| 7 | Shoulders unchanged | Width at y 635 = **443** exactly. Every pixel outside the declared boxes is byte-identical. Everything from y 1000 down is byte-identical (full width) |
| 8 | Neck slender | Neck skin width at the rows that match y 545 and 560 ≤ base + 1 px (147 and 166) |
| 9 | Brow not heavier | Brow boxes are never edited (scaling only). Dark brow pixel count ÷ s² stays within ±3% of base |
| 10 | Nose not bigger | Nose box (822, 395, 862, 440) has no geometry edit. Width at full size within ±0.5 px of base |
| 11 | Eyes stay pretty, not beady | At full size: iris ≥ **0.88 x** base (≥ 32.9 / 31.9 px); opening height ≥ **17 px**; liner, wing and lash pixels all kept (wing only lengthened) |
| 12 | Lips stay femme | Lower lip ≥ 1.1 x the upper lip; mouth ≤ **47 px** wide at full size; mean lip colour (R−G) within ±10% of base; lip piercings present and round |
| 13 | Blush stays makeup, not gone | Face blush score ≥ **20%** of base; nose share ≤ **9%**; ≥ 45% of the remaining blush inside the cheekbone ellipses |
| 14 | No stubble or texture | Small dark spots (freckle detector) in the lower face (770, 470, 920, 512) ≤ base count. No new pixels darker than lightness 120 in that box apart from the moved outline, bites and mouth line |
| 15 | Head not too small | Head scale ≥ **0.86**. Face ÷ shoulders ≥ **0.40**. Height in heads ≤ 6.3 |
| 16 | Hair is the same hair | The hair mask, scaled back by 1 ÷ s, overlaps the base hair mask by ≥ 0.98. Hair colours unchanged (crimson lock and black fringe hue within ±3) |
| 17 | Base guards | The `guards.check` logic run against the **base** (not the old canon): tee pixels in both chest boxes byte-identical; full-width box y ≥ 1000 byte-identical; nothing changed outside the declared boxes |

**Identity checklist, by eye on every output:**
- the black fringe over his right eye, the crimson lock and the strand ending at his left shoulder;
- straight low brows and the brow barbell;
- the freckles, the 2 moles under his left eye and the neck mole;
- the septum ring and both vampire bites;
- 3 ear piercings on his left and 2 on his right;
- the matte choker;
- the winged liner and purple shadow;
- the deadpan, lidded look.

## Tools

The A-D tools in `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/adult_cues/tools/` are reused **read-only**. Nothing in that folder is edited.

New tools go in `adult_femme/tools/`:
- `base.py`: points `canon.CANON` at the chest_swell base. It turns `canon.save` into a writer that only writes under `adult_femme/` and refuses the off-limits folders (turnaround final, chest_swell, fly_closed, rig_him, taylor/live).
- `blush_map.py`: blush reduction by a keep map (ellipses, nose box, rest).
- `eyes2.py`: wraps `facecues.eye_edit`, adding the outer lower-lid raise, the inner-corner config for his right eye, the sclera and specular tone-down, and the wing extension.
- `face_field.py`: E and G warp parameters (from `proto_geom.py`), plus the profile chin point.
- `lift.py`: D's harmonic `lift` with LIFT as a parameter; the head-move-only path for E.
- `femme_guards.py`: guard rails 1-17.
- `femme_measure.py` and `jaw.py`: already written; the base numbers come from these.
- `sheet.py`: comparison images (see below).
- `opt_E.py`, `opt_F.py`, `opt_G.py`: the builds.

**Output:** `options/E|F|G/` hold `front.png`, `hisleft.png`, `diff_*.png`, `build_log.json`, `femme_guards.json` and `NOTES.md`.

## Order and checks

1. Run the guards on the base against itself: zero difference, and every guard passes.
2. Build E, then F, then G. For each one:
   - run the guards (stop on any failure);
   - run `femme_measure.py` (on the full-size face for the face numbers, on the output for the sheet numbers);
   - write the build log.
3. **Look at every image made, next to the base:**
   - at 1x as a head-and-shoulders crop (y 40-660);
   - at full-body thumbnail size (1/3 and 1/6). On these review copies, the area below the waistband is covered with flat grey, because the fly is being redone by the other job and is not part of this review;
   - also at the face close-up (2x).
4. Check against the user's rule on every view: **is he still a small, cute, pretty femboy?** If any option starts to read masculine or harsh, step it back (smaller numbers) before moving on.
5. The blind age review and the likeness check happen only after the closed-fly result is merged in, on coded full-body images with the base as a hidden control. The pass rule is as before.

## Image-model use: fallback only, $0 planned

All of the above is deterministic pixel work.
- **When a model edit is allowed:** only if a pixel step visibly fails, for example the almond eye reshape or the cupid's bow smearing.
- **What it may touch:** the face only, inside a mask covering the eyes, mouth, cheeks and jaw, with nothing below the chin. Only a head crop is sent (front (690, 300, 1000, 505); his left (630, 290, 830, 505)). The result is composited back through the mask, then the guards run.
- **Tool:** `python3 /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help/turnaround/tools/vimg.py`. Run `status` before and after every call.
- **Spend limits:** balance now $41.86, so the most this job can spend is **$8**, and the balance never goes below $25. At most 2 tries per view per option.
- **If a content filter refuses:** never reword the prompt. Switch models or go back to pixel work.

## Risks

- **This is a softer route than D.** D, which was partly masculine, still had a youngest guess of 16. These options swap childlike cues for adult femme ones rather than adding masculine ones, so it is not certain that a blind review will pass any of them. They do test the right idea, and they keep the look the user wants.
- **The smaller head in F and G** is the same face and the same hair. At 0.86 the piercings and freckles shrink 14%. The likeness check covers this.
- **The smirk in G** is a 1 px asymmetric change. If it reads as a sneer, set his left corner lift equal to his right (2.5 px).
