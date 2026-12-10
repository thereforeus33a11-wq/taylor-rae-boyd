# her-left v14: notes (round v14, master side view)

Both side views were finished together. her-left is the master. her-right is built from it by mirroring (x_hr = 1663 - x_hl) plus her-right's own side-specific parts. See `../herright/notes2.md` for her-right.

## Outputs (all 1664x2496 RGB, canvas unchanged)

| file | what |
|---|---|
| `clothed_v14.png`, `bare_v14.png` | final images (freckles applied last) |
| `clothed_clean_v14.png`, `bare_clean_v14.png` | the same images before freckles. Kept for any re-run; never erase freckles from a freckled image |
| `freckles_layer.npz`, `freckles_dots.json`, `freckles_stats.json`, `freckles_view.json` | freckle layer, dots, stats (acceptance), and the view json used |
| `compare_v13_v14.png` | whole figure: clothed v13, clothed v14, bare v13, bare v14 (0.5x) |
| `compare_v13_v14_details.png` | head, chest, navel/mons, butt+hand, knee, feet (1-2x): v13 and v14, clothed and bare |
| `compare_sides_flipped_v14.png` | her-left v14, her-right v14 flipped, and a magenta difference map (clothed and bare) |
| `compare_sides_flipped_details_v14.png` | the same comparison at 1x for chest, butt and feet |

Working scripts are in `v15/` (`m1`-`m35` for the master, `h1`-`h4` for her-right, plus the `guard.py`, `tileink.py`, `wscan.py` and `pwidth.py` checks). Freckle runs are in `frk/`.

Heights are unchanged: crown about y 97, soles about y 2399. her-right sits at the same heights.

## Method

1. **Master = her-left.** It starts from her-left v14a (`w/pre_c.png`, `w/pre_b.png`). Where her-right v14a had the better solution for a shared element, it was mirrored in with feathered seams:
   - the fully tan bare hand and the glove (m1);
   - the arm-back contour and the shoulder cap line (m2);
   - the breast shading (m5).
2. **Fixes on the master.** Every step is a small, masked, local edit: `m1`-`m35`, listed below.
3. **her-right = mirror(master)** plus three of its own parts, taken from her-right v14a (`h1`), then fixed (`h2`-`h4`):
   - the face lock;
   - the plain shirt front (no logo);
   - the near knee without the band-aid.

   The ahoge simply mirrors.
4. **Regression guard (DECISIONS A).** Difference maps against v14a and v13 for all four images, with the freckle layer excluded. Each changed region was looked at at 3x, with an ink-darkness check per region and per 48 px tile, and perpendicular line-width scans. Any outline that came out lighter or thinner than v14a was restored (m27-m35; see the Regression guard section).
5. **Final sweep.** A full 3x tile sweep of the master, clothed and bare (16 sheets). For her-right: the regions that are its own, its freckles, a whole-image diff against the mirrored master, and a per-item check of every review box.
6. **Freckles last.** The shared tool `fix14/freckles/freckles14.py` (v14b) was run `--no-erase` on the clean images. It used local view json in `frk/`, with `PYTHONDONTWRITEBYTECODE=1`, and wrote only into this folder.

### Master steps

| step | what it does |
|---|---|
| m1 | hand + glove from her-right v14a (mirrored): bare hand fully tan (DECISIONS I) |
| m2 | arm-back contour and bare shoulder cap from her-right v14a: one clean line, no doubled lens/X blob |
| m3 | rim band cleanup |
| m4 | pale block on the clothed arm below the hem removed |
| m5 | breast: her-right shading (no highlight disc); new contour with the nipple at the apex (y ~575, tip ~665); soft areola cap |
| m6 | clothed underbust taken from bare (shared skin) |
| m7 | stair-stepped lower edge of the inframammary shadow softened |
| m8 | mons rebuilt: convex mons into the crotch; one continuous tapered V-line into the groin crease; beads and ghosts removed |
| m9 | profile tuft (bare), plus the clothed fringe above the waistband, rising into the tan |
| m10 | navel as a soft notch at contour weight, piercing kept |
| m11 | glove outlines smooth (thumb side, back edge), specks removed |
| m12 | shorts' rear-top outline put onto the bare buttock contour; olive ghost and blocky texture in the upper buttock removed |
| m13 | toe underside rebuilt on the footbed line |
| m14 | far-shin fork closed; shin lump below the knee smoothed |
| m15 | band-aid outline redrawn smooth |
| m16 | shorts/forearm corner jag and ticks |
| m17 | back hair lock edge as one tapered line |
| m18 | bare bangs streak recoloured warm |
| m19 | groin shadow de-grained |
| m20 | far-foot strap/sole tan steps made smooth AA |
| m21 | rim light faded out of the gluteal fold apex |
| m22 | clothed front-thigh AA matched to bare |
| m23 | back-sleeve hem corner wedge removed |
| m24 | forearm nub removed |
| m25 | soft curved edge on the under-visor shadow |
| m26 | hair-tip / arm wedge split into arm outline plus occluded hair |
| m27-m35 | regression-guard restorations (next section) |

## Regression guard (DECISIONS A): what it found and what was done

Changed regions against v14a were found by connected difference regions with the freckle layer masked out, plus a per-48 px-tile ink check. Each region was looked at at 3x (`v15/w/rs_b_*.png`, `rs_c_*.png`). Line weights were measured with perpendicular sub-pixel profiles.

**Restored (the outline had become lighter or thinner):**

| step | line | v14a | before fix | after fix |
|---|---|---|---|---|
| m27 | bare breast contour | about 3.3 | about 30% lighter | 3.0-3.5 |
| m28, m33 | bare upper-chest contour, x 700-782 | (see below) | nudged and thin, with a soft grey ramp on the background side (already present in v14a) | crisp, 3.2-3.5 |
| m29 | hand outlines, bare and clothed fingers/thumb (the her-right hand pasted in m1 had thinner lines) | median 3.8 | median 2.9 | median 3.7 bare, 4.0 clothed |
| m30 | near-foot toe underside after the m13 smoothing | 3.6-4.1 | 2.9-3.1 | 3.4-4.1 |
| m31 | groin crease below the tan band | 2.6-3.4 | 2.3 | 2.7-3.2 (the deliberate taper through the tan band is kept) |
| m32 | bare neck form line: the clean single line had come out brown | L about 0 | L about 50 | L 14 (ink), same width, v14a's white double-line removed |
| m34 | clothed bangs outline under the visor brim (her-right v14a had about 3.2) | hard-edged, stair-stepped, 1.6-2.6 px (her-left v14a) | (unchanged until fixed) | crisp, about 3.1 |
| m35 | big-toe tip | 2 px jog left by m13 | (unchanged until fixed) | one smooth stroke |

For m28/m33, the width was measured over x 708-756.

**Flagged "ink lighter" but intended, checked at 3x:**
- **Arm back (891-976, 443-743):** the doubled line and the X-blob were removed (review item).
- **Hair-tip wedge (945-967, 770-846):** the 5-7 px black wedge was split into the arm line plus hair.
- **Breast front tile (624, 624):** the contour moved about 6 px when the nipple was raised (review item). Line width is unchanged at a median of 3.6 against 3.7.
- **Linea end-blob removed (tile 672, 1008):** review item.
- **Toes tile (720, 2352):** the scalloped bumps were removed, so the total line length is shorter. The width is restored.
- **Against v13 only:** the chin stroke at (701-726, 336-353) was already removed in v14a. It is in the face, which is out of scope, and was not touched.

The final guard on the freckled finals against v14a shows only the intended arm-back and wedge regions as lighter, in both images.

## Review items: her-left

Status: **fixed**, **not changed** (with the reason), or **open**.

### Realism

| id | sev | box | status |
|---|---|---|---|
| R1 | high | glove tan on the bare hand | **fixed.** The hand is the same tan as the forearm from wrist to fingertips, with no glove edges (m1, from her-right v14a). Outline weight restored (m29). |
| R2 | high | clothed crescent with no freckles | **fixed.** Freckles applied (shared tool). Measured density behind the hand: crescent 34 per 50x50 px (spec 25-45), tan below 25 and 20 per 50x50 px. |
| R3 | high | no bare buttock field | **fixed.** One field per cheek: dense lower and outer curve, thinning upward, onto the tan, stopping before the fold. The support now runs past the hand onto the side of the hip (with the hand cut out), so it no longer hugs the outline. |
| R4 | med | no shoulder dusting | **fixed.** Light irregular dusting on the shoulder cap and back of the shoulder, ending about a third of the way to the elbow. |
| R5 | med | neckline tan under the collar trim | **fixed.** The tan step is now at the collar's skin edge: x=800 at y 500 (v14a 508); x=794 at 503 (v14a 510); x=810 at 494 (v14a 504). |
| R6 | med | nipple low and small | **fixed.** Apex at y about 575, rounded bump, pinker areola cap about 12 px. It stays inside the shirt silhouette. her-right has the identical shape (mirrored). |
| R7 | low | nipple V-kink, weak areola | **fixed** (same as R6) |
| R8 | low | highlight disc on the breast | **fixed.** her-right's soft form shading, no bounded oval (m5). |
| R9 | low | no freckles on the clothed upper arm | **fixed.** A few faint dots below the sleeve, from the same shared field as bare. |

### Linework

| id | sev | box | status |
|---|---|---|---|
| L1 | high | glove tan | **fixed** (R1) |
| L2, L3 | med | navel "<" chevron | **fixed.** Soft notch at contour weight, piercing kept (m10). |
| L4 | med | pale block on the clothed arm | **fixed** (m4) |
| L5 | med | toe underside blocky | **fixed.** Smooth line (m13), weight restored (m30), tip jog removed (m35). |
| L6 | low | glove thumb aliased, detached pixels | **fixed** (m1, m11, m29) |
| L7 | low | glove cuff jog and speckle column | **fixed** (m1, m11) |
| L8 | low | belly contour tuft smear and waistband step | **fixed** (m9, m16) |
| L9 | low | back hair lock beaded | **fixed** (m17) |
| L10 | low | band-aid outline aliased | **fixed** (m15) |
| L11 | low | far shin fork gap | **fixed** (m14) |
| L12 | low | shin soft lump | **fixed** (m14) |
| L13 | low | linea blob at the tan line | **fixed.** Tapers through the tan band into the groin crease (m8). |
| L14 | low | footbed hump | **fixed.** Smoothed (guard region 846-929 × 2356-2378, weight equal). |
| L15 | low | nipple spike | **fixed** (R6) |
| L16 | low | highlight oval | **fixed** (R8) |
| L17 | low | bare tuft scribbles over the outline | **fixed.** Soft AA wisps inside the outline, starting at the top of the pale band (m9). |
| L18 | low | shoulder-cap end, white stripe, X junction | **fixed.** Neck line single and clean (m2, neck pass, m32). |
| L19 | low | arm back doubled line and blob | **fixed** (m2) |
| L20 | low | grey bangs streak | **fixed** (m18) |
| L21 | low | thumb bulge | **fixed** (m1, m29) |
| L22 | low | knuckle blotches | **fixed.** Hand repainted tan (m1). |
| L23 | low | olive ghost line on the buttock | **fixed** (m12) |
| L24 | low | groin crease beaded | **fixed.** One continuous line (m8), weight restored (m31). |

### On-model

| id | sev | box | status |
|---|---|---|---|
| O1, O2, O3 | high | glove tan, crescent and shoulder freckles, bare freckles | **fixed** (R1-R4, R9) |
| O4 | med | nipple | **fixed** (R6) |
| O5 | med | clothed tuft unreadable | **fixed.** Wisps at the belly contour rising into the tan above the waistband (m9). |
| O6 | med | butt height against the back view | **not changed. Cross-view, for the lead.** her-right mirrors this view, so both side views agree. |
| O7 | med | front-view landmarks | **not changed. Cross-view, for the lead.** her-left matches the spec canvas; the front is the outlier. |
| O8 | low | bare tuft too low and faint | **fixed** (m9) |
| O9 | low | doubled arm line | **fixed** (m2) |
| O10 | low | neckline tan too deep at the front | **fixed** (R5) |
| O11 | low | covered hip and buttock skin flat | **not changed.** The back view is equally flat. Adding form only to the side views would make them disagree with the back. Flagged for the lead as one change across all three views. |

### Out of scope, untouched

Per DECISIONS F:
- the face (including face freckles);
- the front torso turn;
- far-foot height and placement;
- visor brim length.

Per DECISIONS K: the v15 items. Nothing there was changed.

## Freckles (shared tool, run last)

- **Tool and inputs:** `fix14/freckles/freckles14.py` v14b. Clean images `clothed_clean_v14.png` and `bare_clean_v14.png`, run `--no-erase`.
- **View json:** `frk/herleft15.json` (copied here as `freckles_view.json`). It is built by `frk/make_views15.py` from the tool's herleft view. Render parameters are untouched; only the areas changed.
- **Butt area changes:**
  - The support runs from the back contour forward past the hand onto the outer hip and leg-opening band, with the forearm and hand cut out (`exclude`).
  - A lobe keeps the side of the cheek dense right up to the hand.
  - A light lobe gives a sprinkle in front of the hand.
  - The extent reaches there too.
- **Shoulder area changes:**
  - The cap lobe moved down off the top contour, so there is no arc along the outline.
  - The arm lobe moved so the dusting ends about a third of the way to the elbow.
- **Acceptance:** 42 checks, 0 failed.
- **Measured visible dots per 50x50 px:**

| | crescent | tan below | middle |
|---|---|---|---|
| behind the hand | 34.1 | 25.1 | 20.4 |
| in front of the hand | 14.9 | 9.1 | 6.3 |

- **Visual check:** looked at 0.4x, 1x and 3x. No rows, trails or arcs, and no dots on the hand, the outline or the rim band.

## Cross-view items for the lead

1. **Butt height (O6):** the side-view buttock/thigh junction is at y about 1298, against the back view's gluteal folds at about 1240-1250. Both side views agree. Decide which way to align.
2. **Front-view landmarks (O7):** compared with the side views and the spec canvas, the front view's navel is about 40 px higher, its band-aid about 30 px higher and its crotch gap 1175 (against 1236 in the back view). Its shorts are about 55 px longer at the outer thigh (her-right HO9). The front is the outlier.
3. **Flat covered hip/buttock form (O11 / her-right HR13):** it is shared with the back view, so it should be changed in all three views or none.
4. **Freckle haze at 0.36x and dark accents (her-right HL26, HR9):** these come from the shared tool's calibration. The visible density is within spec.
