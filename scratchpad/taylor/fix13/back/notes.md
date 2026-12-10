# Taylor back view, v13 (clothed + bare)

Outputs (1664x2496 RGB):
- clothed_v13.png, bare_v13.png
- compare_clothed_v12_v13.png, compare_bare_v12_v13.png (full view, side by side)
- compare_clothed_details_v12_v13.png, compare_bare_details_v12_v13.png (crops: freckles, shoulders, nape, waist, hands, knees, feet)

Orientation: seen from behind, her left = image left (the ahoge tip falls to image left, unchanged from v12).

## Pipeline (work/)
freckles.py -> build.py -> final.py; tiles.py makes the 3x sweep tiles (sweep/s13a..s13m).
- Base: A (clothed regen, aligned to v12) and Q (bare regen) layered as S = A*(1-w) + Qh*w, where Qh keeps A's hair (hair matte hs).
- Bare = S + hands/feet from Qh + nape from a warped Q (napewarp.py), protected under the hair interior.
- Clothed = garment layer from A over the same skin base U (so covered skin keeps its form shading, with crisp 1-2 px tan edges along the garment).

## Freckles (spec 8)
- One procedural field (seed 20261204), rendered once and applied to both images: 133 dots.
  - 107 on the buttocks: densest at the lower-outer cheek (10 dots in the densest 50x50 window), thinning upward and toward the cleft, a little onto the tan, stopping before the gluteal fold.
  - 26 as a light dusting on the shoulders and the backs of the upper arms.
  - None anywhere else.
- Placement is clustered Poisson; dots are irregular ellipses 1-3.5 px in warm browns.
- This replaces v12's dense band that sat only along the lower buttock tan line.

## Rim band (spec 157, matched to front v13)
- The neutral-grey inner band became blue-grey (lit #CBD5DD, shadow side 173,182,196), with a light cyan line next to the ink.
- Pink lit rims were converted too, mauve stretches were joined, and band gaps were synthesised so the band runs continuously along the legs and arms.
- Warm specks inside the band were removed.
- Forearms (new this pass): the global pass stopped at y~980, so three forearm edges ended their band mid-forearm. All four forearm edges now carry it to the glove cuff (clothed) or to the hand. On the bare hands it narrows to ~3 px and tapers out at the first knuckle.

## Fixes this pass (after the first sweep)
- **Bare shoulders:** v13 bare shoulders were 4-8 px wider than v12 bare (they had followed the sleeve outline). A horizontal-only local warp pulls both outlines back to the v12 bare line, and the step at the tan line is gone. Now within ~1 px.
- **Waist under the hair tips:** at her left ~(690,845) and her right ~(968,862), the regen base broke the body line. Both images now use a narrow feathered outline strip from v12 there, taken before the rim pass. On her right, the band now tapers in from the hair-tip junction, and pale specks beside the hair line are cleared.
- **Bare left wrist:** the outline gap at (460-466, 1034-1050) is closed. The hand edge is warped onto v12's straight line (it stepped 3.7 px).
- **Bare left hand edge:** the broken cyan/white flecks and the dotted light streak are replaced with a clean continuous band. The brown cluster at the first knuckle (407-414, 1196-1207) is cleaned, and the crease now starts as a tapered line.
- **Bare right hand:** it sat 3-8 px inside the v12 bare outline from wrist to knuckles. Its outer edge is warped onto the v12 line (now within 0.5 px), and the wrist line is redrawn as one smooth stroke.
- **Bare inner wrists:** both have a clean line where the forearm line hands over to the hand line. Her right (1145-1160, 1054-1076) had a jog; her left (500-515, 1054-1078) had a doubled, blurred line.
- **Background cleanup:**
  - Cyan glow removed inside enclosed finger gaps (dehalo_holes).
  - Stray pink tick on the background at (689, 816-832), in both images; also present in v12.
  - Grey tick beside the bare left heel (899-904, 2340-2358).
- **Earlier in this pass:**
  - Hair-matte fixes beside both arms (no blur or line breaks where hair meets arm).
  - Nape hair no longer pink.
  - Blue blob on the left hand removed.
  - Right-wrist outline bridge.
  - Left-ankle band notch fixed.
  - No light halo outside any outline (dehalo_bg).

## Kept per spec / judged fine
- Waist tan band, the buttock highlights (smoothed ellipses from the regen base), lower-back dimple arcs, flank shading, and the ahoge (same as v12).
- Gloves: pale from wrist to knuckles, thumb pale to its first joint, fingers tan.
- Feet: Y-strap marks plus a pale heel cap (~14 px dome); soles pale.

## Silhouette
- Clothed vs v12 clothed: no deviation over 3.5 px. The only differences are v12 junk removed: the hair-gap flecks at (1010, 703-716) and a cuff-top fleck at (1146-1151, 1061-1067).
- Bare vs v12 bare, intentional:
  - Natural crotch gap at (808-852, 1204-1241).
  - Bare feet follow the clothed foot shape, not v12 bare's smudged toes: 4-10 px at (739-749, 2349-2381), (598-610, 2374-2386), (911-918, 2387-2400), (732-735, 2390-2404).
  - Thumb side of her right hand bulges 5 px at (1161-1163, 1103-1115).

## Remaining / uncertain
- Tiny hatch dots on two fingertips at (428-440, 1268-1284) and (455-460, 1272-1280), in both images and inherited from v12.
- Small pale wedge where the left knee crease meets the inner band, at (640-648, 1702-1716).
- Ankle junction where the toe outline meets the ankle line, at (640-648, 2317-2330).
- On the pale bare hands the band uses the lit colour, so it reads lighter and thinner than on tan skin. This is consistent with the rule, but low contrast.
