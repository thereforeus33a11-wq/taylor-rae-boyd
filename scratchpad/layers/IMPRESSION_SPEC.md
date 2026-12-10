# Nipple-piercing impression under his tee: spec (ready to merge)

For: `venice_help/him/HIM_DETAILS.md` (section E below) and the piercing full pass (task #34, section D).
Source decisions: DECISIONS §AS (impression), §AO (dimensional piercings), §AU (flat chest, OG face).
Evidence: the consistency study in this folder (route A prototype, both judges). Status: **spec, not yet drawn on any canon file.**

Coordinates are pixels in the aligned 1664 x 2496 frames. "His right" = image-left on the front.

## A. What it is

- His nipple piercings are small **horizontal silver barbells** (canon, his own words). With his tee on they **never show as metal**.
- His tee is thin, matte black cotton jersey, snug across the chest. So each nipple leaves a **soft small point** in the fabric,
  and the bar adds a **faint short horizontal ridge** through that point. Nothing else.
- It is drawn **only as fabric light**: a grey-violet sheen catch on the upper-left of each bump and a soft shade on its
  lower-right (canon key light: front, from above, a touch from image-left). The "ERASE" print bends very slightly over it.

## B. Strength: SUBTLE (chosen)

- **Chosen file (look and strength reference only):**
  `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/layers/A_layers2d/impression/front_ORIGINALFACE_impression_subtle_NOT_CANON.png`
  (OG face, old bust, NOT CANON). Contact sheet: `layers/SHEET_for_user.jpg`, section 4 (green frame).
- Why subtle: the user said a thin, tight top may show "a tent, a subtle outline"; his tee is thin and snug, so it should
  show, but softly. "Barely there" (relief alpha 0.13) reads as nothing even at 2x. "Visible tight top" adds two drape
  folds that were a guess made for the old bust; on the flat chest they would read as a bust cue.
- Parameters (route A `tools/impression.py`): fabric blur 1.8 px, tent radius 9.5 px, height weights 1.2 tent + 1.3 tip
  + 0.38 balls + 0.12 bar, sheen alpha max 0.22, shade alpha max 0.27, print stretch max 0.8 px, folds 0.
  Sheen colour #968C9C (150,140,156), shade colour #060507. Light vector (x right, y down, z to viewer) (-0.275, -0.43, 0.86).
- Measured on the old chest: 962 px changed, 500 by more than 3 levels, max 63 levels (on a print stroke), 0 px outside the tee.
- Known weakness (judges): at full-figure size it cannot be seen, and at 1x it is very faint. That is intended ("subtle").
  If the user wants it easier to see on this tee, step up to the tight-top relief values (sheen 0.38, shade 0.45,
  stretch 1.3 px) **without the folds**. Do not go further than that on a cotton tee.

## C. Placement per view

One 3D point per nipple, shared by the clothed impression and any future bare-chest barbell. It goes into the anchor
table (route B `anchors.json`) as `nipple_R` / `nipple_L` and replaces the old-bust estimate (765/920, 744).

| View | What shows | Where | How |
|---|---|---|---|
| Front (canon clothed front) and the phone rig body plate (`body.jpg`, same 1664x2496 frame; today its chest matches the OG front within 1.7 levels mean; re-check once both are flattened) | both | his right **(757, 748)**, his left **(929, 748)**; level; 86 px either side of the midline x 843 | soft point + horizontal ridge, ball centres 17 px apart (ridge about 17 px wide), fabric tent radius about 9.5 px |
| His-left profile (faces image-left) | near nipple only (his left) | row **748**, on or 1-3 px inside the tee's front outline (flat-chest outline is at about x 700 on that row) | a 1-2 px soft rise in the outline plus a 3-4 px sheen tick just inside it; no ridge (the bar points at the camera); the far one is hidden |
| His-right profile (faces image-right) | near nipple only (his right) | row **725-726**, outline at about x 950 | same as his-left |
| Three-quarter (no canon drawing yet) | near: ridge foreshortened (about 11 px at a 45 deg turn); far: shorter, close to the chest outline, hidden past about 60 deg | project the 3D anchor | same look, scaled by the turn |
| Back | nothing | | nothing shows through the back |

Placement notes:
- **Front (provisional until the flat chest is approved, then frozen):** 86 px is about 0.58 of the half-chest width at
  that row (tee sides at about x 694 and 991), the usual spot on a slim man's chest. Row 748 is about 15 px above his
  lower-pec line at that x (y about 763; the line is level at y 774 at the breastbone and rises toward the armpits).
  The study's (765, 747) / (921, 747) came from the old bust mounds, which are gone.
- **On the print:** at row 748 his right point sits between the first E's stem (x 748-754) and its lower diagonal
  (x 761-770); his left point sits on the right edge of the last E's stem (x 923-929). Where the ridge crosses a stroke,
  bend the stroke outward by at most 0.8 px and lighten its edge a touch. Never darken it or swell it into a blob
  (the old his-right point read as a "swollen stroke").
- **Profile rows** use the same fraction as the front, 0.48 of the way from the choker's front-centre row down to the
  navel row (front 529 to 984; his-left 515 to 1000; his-right 493 to 976). The two profiles differ by about 23 px
  because the drawings themselves differ (choker and navel rows are recorded exceptions); do not "fix" that here.

## D. Piercing full pass: how to build it

1. Wait for the flat-chest front to be approved. Re-cut the tee mask on it (route A `tools/seg.py`).
2. Render with the route A method (`tools/impression.py`): source = the approved flat-chest front, the new tee mask,
   the points in C, the SUBTLE values in B.
3. Store two layers, never pixel copies:
   - `relief`: RGBA, sheen/shade colours only, alpha at most 0.27;
   - `printbend`: a **displacement field** (max 0.8 px) applied to the current tee layer at composite time.
   Do **not** paste the existing `relief_subtle.png` / `printbend_subtle.png` onto the flat chest: the print-bend file
   carries old print pixels and ghosts the moved E (822 px off by more than 8 levels, against 500 on its own base).
4. Gates (fail closed): 0 px changed outside the tee; both points on the same row (within 1 px) and mirror-symmetric in
   size; about 900-1,300 px changed; no new pixel brighter than the print strokes around it; no near-white, no silver,
   no dark dot; the impression box diff matches the relief + bend layers exactly.
5. Apply the same layers to the rig body plate (same coordinates), then to the profiles by the C rules.
6. Show the user 1x and 2x chest crops (not only 4x zooms): barely there / SUBTLE / stronger-without-folds.

## E. Other tops (thickness and fit)

| Top | Impression |
|---|---|
| This tee: thin jersey, snug | SUBTLE |
| Thin but loose, or standing off the chest | barely there, or nothing where the fabric does not touch |
| Thin, stretchy and skin-tight (ribbed tank, compression top) | the stronger values without folds; still no metal |
| Thick or stiff (hoodie, sweater, jacket, denim, leather, layered tops) | nothing |
| Sheer or mesh | not covered here; decide per outfit with the user |

## F. Never

- No metal colour, no silver, no glint or white specular dot, no visible bar or balls drawn as shapes.
- No hard outline, no ring, no dark dots for nipples.
- No mismatched pair: same row, same size, mirror placement.
- No drape folds radiating from the points and no curve, shadow or cleavage that reads as a bust (§AU).
- No change outside the tee; no change to his face, choker, skin or any other piercing.
- Never ask an image model to draw it: the one model try drew a silver bar on one side and a dark disc on the other and
  redrew the whole picture (face changed by about 10 levels on average, septum ring went dark).

## G. HIM_DETAILS merge lines (apply in the change that installs the impression art, after chest-flat patches HD4 and HD10)

1. Section "### Shirt": add a new bullet straight after the bullet that ends `The sleeves and the lower band are looser.`
   > - **Nipple impression (§AS, 8 Dec 2026):** his nipple piercings (small horizontal silver barbells) never show as
   >   metal through the tee. Because the jersey is thin and snug, each nipple leaves a soft small point with a faint
   >   short horizontal ridge from the bar (about 17 px wide), drawn only as a grey-violet sheen catch on its upper-left
   >   and a soft shade on its lower-right ("subtle" strength). Front: his right at about (757, 748), his left at about
   >   (929, 748), level, 86 px either side of the midline, about 15 px above the lower-pec line. The "ERASE" print bends
   >   by under 1 px over them. No outline, no metal colour, no glint, no dark dots. In profile only the near one shows, as
   >   a tiny soft rise in the chest outline; from the back, nothing. Full spec: `layers/IMPRESSION_SPEC.md`.
2. Chest block (text after HD4). Find: `No nipples show through (the soft nipple-piercing impression, §AS, comes with the later piercing pass).`
   Replace: `Nipples show only as the soft nipple-piercing impression described under Shirt (§AS), never as metal or dark dots.`
3. Never-drift #25 (text after HD10). Find: `No nipples show (the soft nipple-piercing impression, §AS, comes with the piercing pass).`
   Replace: `The nipple barbells never show as metal: only the soft "subtle" impression in the tee (two level points with a faint horizontal ridge; see Shirt).`
4. Piercings note (line 133 today). Find: `with no outline, metal colour or glint (§AS).`
   Replace: `with no outline, metal colour or glint (§AS). Placement and strength: see Shirt, "Nipple impression".`

(Find strings 2 and 3 exist in `chest_flat/text/PATCHES.md` as the HD4/HD10 replacement text; string 4 occurs once in
HIM_DETAILS today. Check each again before applying.)

## H. Bare chest (only if bare art is ever approved)

Not part of this work: the nude set stays off (§AU, §AV). If an option ever passes the adult gate with a fresh review, the
barbells go at exactly these anchors, as small horizontal polished-silver bars with 2 balls, drawn dimensional per §AO
(glint at about 10-11 o'clock, form shadow lower-right, small warm contact shadow), and the relief layer is switched off.
