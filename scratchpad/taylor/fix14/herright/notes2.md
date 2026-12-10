# her-right v14: notes (round v14, mirror of the her-left master)

Both side views were finished together. her-left is the master (see `../herleft/notes2.md` for the master steps, the regression guard and the cross-view items).

her-right is the master mirrored (x_hr = 1663 - x_hl, same heights: crown about y 97, soles about y 2399), plus her-right's own side-specific parts. Everything else is the same pixels as her-left, so proportions, silhouette, butt, shorts, tan layout and band widths, tuft, nipple and areola, navel, far leg, feet and line quality agree by construction.

## Outputs (all 1664x2496 RGB, canvas unchanged)

| file | what |
|---|---|
| `clothed_v14.png`, `bare_v14.png` | final images (freckles applied last) |
| `clothed_clean_v14.png`, `bare_clean_v14.png` | the same images before freckles (keep for any re-run; never erase freckles from a freckled image) |
| `freckles_layer.npz`, `freckles_dots.json`, `freckles_stats.json`, `freckles_view.json` | freckle layer, dots, stats and the view json used |
| `freckles_*_v14a.*` | the v14a freckle files, renamed and kept |
| `compare_v13_v14.png`, `compare_v13_v14_details.png` | v13 against v14, whole figure and details |
| `compare_sides_flipped_v14.png`, `compare_sides_flipped_details_v14.png` | her-left, her-right flipped, and their difference map (identical copies of the files in `../herleft/`) |

The older `compare_*.png` files in this folder are from v14a and were not touched.

## Build

The build scripts are in `../herleft/v15/`; the outputs are in `v15/w/`.

- **`h1_build.py`**: mirror of the final master (`../herleft/clothed_clean_v14.png`, `../herleft/bare_clean_v14.png`) plus three of her-right's own parts, taken from her-right v14a, each pasted with a feathered (Gaussian 1.5) mask:
  - **Face lock (near cheek):** a polygon, plus the pixels near it where v14a differs from the lock-less mirrored face. That second part keeps the lock's cheek-side outline whole. The clothed paste is clipped below the brim (y≥213), the bare one below the crown (y≥110), so the master's head outline and ahoge root stay crisp.
  - **Plain shirt front** with no logo (clothed).
  - **Near knee** without the band-aid. The band-aid is on the far knee, so it is hidden.
- **`h2_lockedge.py`**: the lock's heavy 3-4 px right edge is redrawn as a lighter, tapered lock line.
- **`h3_visor.py`** (clothed):
  - one boundary between face and lock under the visor;
  - the lock's left line joins the brim;
  - the stray tick is removed;
  - the flat shadow block gets a curved, soft edge.
- **`h4_apex.py`** (bare): the ghost wisp beside the lock apex is cleared and the apex edge is redrawn as one crisp line tapering in from the parting.
- **Freckles last:** the shared tool `fix14/freckles/freckles14.py` v14b, run `--no-erase` on the clean images. It used the view json `../herleft/frk/herright15.json` (copied here as `freckles_view.json`), with its own seeds and the tool's `mirror_map`. Render parameters are untouched. Run with `PYTHONDONTWRITEBYTECODE=1`, writing only into these folders.

### Checks

- **Whole-image difference** of her-right against mirror(master), freckles excluded: changes only in the lock, shirt-logo and knee areas.
- **Side by side:** `compare_sides_flipped_v14.png` shows her-left and her-right flipped. The difference map is empty except for the lock, logo, band-aid, ahoge and freckle dots, which are side-specific by design.
- **Guard (DECISIONS A) against her-right v14a.** Every tile flagged "ink lighter" was looked at at 3x, and each one is intended:
  - the lock edge was thinned (HL5);
  - the ahoge, wedge, navel, groin and butt/shorts now follow the master's cleaned design;
  - at the knee and the far foot, the doubled strap line was removed.

  There is no lighter or softer outline anywhere else.
- **3x sweep** of her-right's own regions: the lock top and lower part, the visor, the shirt, the knee, and the butt and shoulder freckles.
  - This sweep found that the bare lock paste had brought back v14a's soft head outline at the ahoge root. Fixed by the y≥110 clip.
  - It also found that the lock's cheek-side outline was being lost. Fixed by the diff-derived mask.

  The mirrored master regions were covered by the master's full 3x sweep.

## Review items: her-right

Status: **fixed**, **not changed** (with the reason), or **open**.

### Realism

| id | sev | box | status |
|---|---|---|---|
| HR1, HR2 | med | dotted trail on the tan below the crescent (bare, clothed) | **fixed.** New field with new support and seeds. Visible dots in 14 px strips at y 1186-1228 are now 16, 10 and 8 at x 662, 676 and 690 (v14a: about 15 in one strip, 5 and 1 either side). The field thins smoothly; there is no column. |
| HR3 | med | field reads as a band along the back outline | **fixed.** The support runs from the back contour forward past the hand onto the side of the hip, with the forearm and hand cut out. Visible dots per 10 px column (y 1035-1232), from x 660 forward: 40, 37, 42, 42, 31, 24, 8, then hand, then a light sprinkle of 1-17 at x 800-870. In v14a they fell to 17-19 and then 0. No visible dot sits on the background. |
| HR4 | med | hip V-line stops at the tan line (bare) | **fixed.** One continuous, tapered line from the oblique into the groin crease (master m8). Weight restored (m31). |
| HR5 | med | mons is a pointed V-wedge | **fixed.** Convex mons into the crotch (master m8) |
| HR6 | low | no freckles right of the glove | **fixed.** A light sprinkle on the side of the hip in front of the hand (lobe weight 0.28): 13 per 50x50 px in front against 40 behind. |
| HR7 | low | V-line clothed stops 25 px above the waistband | **fixed.** It runs down until the shorts hide it (m8). |
| HR8 | low | pubic hair is faint vertical scratches | **fixed.** Soft wavy cream wisps at and just past the mons, starting at the top of the pale band (m9). Same as her-left. |
| HR9 | low | crescent freckles lack dark accents | **not changed.** Dot darkness comes from the shared tool's render parameters, which this round leaves untouched. Measured: the darkest crescent dot dips 62 in L (v14a 63; her-left 61), p90 39. Raising it here alone would make the two side views disagree. **For the lead / tool owner**: one calibration change across all views. |
| HR10 | low | shoulder dots trace the top outline | **fixed.** The cap lobe moved down off the contour, so there is no arc along the outline. |
| HR11 | low | dusting goes two-thirds of the way to the elbow | **fixed.** It ends at about a third of the way to the elbow. |
| HR12 | low | nipple not at the apex | **fixed.** The master breast is mirrored: nipple at the apex (y about 575), rounded, with an areola cap, inside the shirt silhouette. |
| HR13 | low | flat side-of-hip panel | **not changed.** The back view is equally flat. Adding form to the side views alone would make them disagree with it. **For the lead**: one change across all three views (same as her-left O11). |
| HR14 | low | rim-light wedge in the gluteal fold | **fixed** (m21) |
| HR15 | low | inframammary line ends in a blunt cut | **fixed.** Tapers to the contour (m5-m7, m27). |
| HR16 | low | clothed and bare lower buttock differ | **fixed.** Both images share one outline and rim band (master m12, m21). |

### Linework

| id | sev | box | status |
|---|---|---|---|
| HL1 | med | mons outline beaded where tuft wisps cross | **fixed.** One continuous outline; the wisps sit inside it (m8, m9). |
| HL2, HL3 | med | underbust crease blunt square end | **fixed.** Tapered tip, no blocks (m6, m7). |
| HL4 | med | under-visor shadow is a flat rectangle | **fixed** (h3) |
| HL5 | low | lock right edge heavy and doubled | **fixed** (h2) |
| HL6 | low | ghost wisp and blurry lock apex | **fixed** (h4). The "loose light-brown pixels at (921-924, 188-195)" are the edge of the lock's shade band, not loose pixels. Left as they are. |
| HL7 | low | pale block under the back-sleeve hem | **fixed** (m23) |
| HL8 | low | rim-band width jump at the sleeve tan line | **fixed** (m3) |
| HL9, HL10 | low | glove outlines jagged | **fixed** (m1, m11, m29) |
| HL11 | low | leg-opening band line does not close against the glove | **fixed** (m11, m16) |
| HL12, HL13 | low | navel smear and aliased V | **fixed.** Soft notch at contour weight, piercing kept (m10). |
| HL14 | low | oblique stroke broken, staircase | **fixed.** It is now part of the one continuous V-line (m8). |
| HL15 | low | ahoge blob at the head | **fixed.** The master's ahoge root is mirrored (the bare lock paste is clipped to y≥110). |
| HL16 | low | dashed line under the visor brim | **fixed.** The master has no dashed line there, and that area is now mirrored from the master. |
| HL17 | low | far leg stiff and ruler-straight | **fixed** (m14) |
| HL18 | low | far-foot sole lumpy, two-toned strip | **fixed** (m20). The far foot's height and placement are out of scope (DECISIONS F) and were not moved. |
| HL19 | low | band corner square against the rim | **fixed** (m3, m22) |
| HL20 | low | shin jog | **fixed** (m14) |
| HL21 | low | crease shadow stair-stepped | **fixed** (m7) |
| HL22 | low | forearm nub | **fixed** (m24) |
| HL23 | low | freckle on the rim band | **fixed.** No dot lands on the rim band (3x check). |
| HL24 | low | breast outline jagged, halo, thin brown nipple line | **fixed** (m5, m27) |
| HL25 | low | hair/arm wedge | **fixed** (m26) |
| HL26 | low | field reads as haze at 0.36x | **not changed.** Comes from the shared tool's calibration (dot size and tone). At 1x and 3x it resolves into dots, with no rows or trails. **For the lead / tool owner.** |

### On-model

| id | sev | box | status |
|---|---|---|---|
| HO1 | med | shorts' rear outline inside the bare contour | **fixed.** The clothed rear-top outline is on the bare contour (m12): within 0-1 px at y 1000-1040 (at y 1020: clothed 697, bare 698; v14a 704 against 698). |
| HO2, HO3 | med | vertical freckle row (bare, clothed) | **fixed** (HR1) |
| HO4 | low | smudge under the hem's front corner | **fixed.** The clothed underbust skin is taken from bare (m6). |
| HO5 | low | tuft is a faint column | **fixed** (HR8) |
| HO6 | low | pale sliver at the crotch point | **fixed** (m8) |
| HO7 | low | no freckles on the top of the cheek | **fixed.** 6.9 visible dots per 50x50 px over x 686-728, y 995-1045 (spec 3-8; v14a 0). |
| HO8 | low | notch and tick at the shorts/forearm corner | **fixed** (m16) |
| HO9 | low | front view's shorts about 55 px longer | **not changed. Cross-view, for the lead.** The side views and the back agree; the front is the outlier. |

### Out of scope, untouched

Per DECISIONS F: the face (including face freckles), the front torso turn, far-foot height and placement, and visor brim length. Per DECISIONS K: the v15 items. her-right's face is the mirrored master face plus its own lock.

## Freckles

- **Tool and inputs:** `fix14/freckles/freckles14.py` v14b, run `--no-erase` on `clothed_clean_v14.png` and `bare_clean_v14.png`.
- **View json:** `herright15.json` (copied here as `freckles_view.json`). Built by `../herleft/frk/make_views15.py`: the same area changes as her-left, mirrored, with her-right's own seeds. Render parameters untouched.
- **Acceptance:** 41 checks, 0 failed.
- **Visible dots per 50x50 px:**

| | crescent | tan below | middle |
|---|---|---|---|
| behind the hand | 40.5 | 22.5 | 25.0 |
| in front of the hand | 13.2 | 9.9 | 1.8 |

- **Top of the cheek:** 6.9 per 50x50 px.
- **Compared with her-left:** her-left is 34.1, 25.1 and 20.4 behind, so the density pattern matches.
- **Visual check:** at 0.4x, 1x and 3x, no rows, trails or arcs, and no dots on the hand, the outline or the rim band.

## Cross-view items for the lead

These are the same as in `../herleft/notes2.md`:
1. **Butt height:** the side views have the buttock/thigh junction at y about 1298, against the back view's folds at about 1240-1250.
2. **Front view:** its navel is about 40 px higher, its band-aid about 30 px higher, its crotch is at 1175 (back view 1236), and its shorts are about 55 px longer at the outer thigh.
3. **Flat covered hip/buttock form:** shared with the back view, so change all three or none.
4. **Freckle tool calibration:** dark accents (HR9) and the haze at 0.36x (HL26).
