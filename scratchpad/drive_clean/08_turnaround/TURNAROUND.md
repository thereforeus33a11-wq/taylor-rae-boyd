# Taylor Rae Boyd: turnaround sheets

Assembled with PIL only (no generation calls in this step). All paths below are under
`S/venice_help/`.

## What was built

| File | What it is |
|---|---|
| `turnaround/SHEET_clothed.png` | 4250 x 2856. Front, his-left, back, his-right on one grey canvas (#B2B0AE, the views' own background grey, so no halos). Guide lines at the front's crown, chin, shoulder, waist, crotch, knee and sole. Labels "FRONT 0°", "HIS LEFT 90°", "BACK 180°", "HIS RIGHT 270°". Title "Taylor Rae Boyd — turnaround (clothed)". Views are at full source resolution (1 px = 1 px of the aligned views). |
| `turnaround/final/clothed_front.png` | The canon front, pixel-identical to `him/him_front_Apose.png` (it defines the height and baseline). |
| `turnaround/final/clothed_hisleft.png` | `clothed_hisleft/FINAL.png` scaled x0.99126 and moved so crown = y 72, soles = y 2452-2453. |
| `turnaround/final/clothed_back.png` | `clothed_back/FINAL.png` scaled x1.00042, same alignment. |
| `turnaround/final/clothed_hisright.png` | `clothed_hisright/FINAL.png` scaled x1.00295, same alignment. |
| `turnaround/_sheet_work/` | Scripts (`tools/measure2.py`, `align.py`, `sheet.py`, `zoom.py`, `bands.py`), `align_report.json`, `silhouette_overlay.png` (front red vs back cyan; his-right red vs mirrored his-left cyan; black lines are the guide rows) and the zoom crops in `inspect/`. |

All single views are 1664 x 2496, the same as the canon front. Where the his-left view was scaled down, the 7-14 px strip it leaves at the frame edges is filled by edge replication. The canon and the generated views all carry a lighter band about 20 px wide on the right and bottom frame edges. It is still in `final/*.png`, but the sheet leaves it out because it pastes each figure through a feathered silhouette mask.

### Not built: the nude set
`SHEET_nude.png` and `final/nude_*.png` do **not** exist, because none of the four inputs exist:
`nude_front/FINAL.png`, `nude_hisleft/FINAL.png`, `nude_back/FINAL.png` and `nude_hisright/FINAL.png` are all missing. Reasons, from each folder's NOTES.md:
- `nude_front/NOTES.md`, `nude_hisright/NOTES.md`: no calls made, twice. The workers and the reviewer judged the canon face "borderline, not clearly adult" for a full-frontal nude with genitals ("doll-like" short lower face, small pointed chin, no Adam's apple, heavy blush). They would not generate until the user approves a clothed adult-face revision.
- `nude_hisleft/NOTES.md`: 6 qwen calls. A clothed head-only edit (`nude_hisleft/r2_work/s1_head_a.png`) gave a clearly adult face. All 4 nude outputs failed: the face drifted back to the canon face, the genitals came out wrong or missing, and the seat was enlarged. Those outputs were deleted.
- `nude_back/NOTES.md`: 8 qwen calls, and all 8 drew female genitals between the thighs. The second pass made no calls, for the same age-reading reason.
- What happened next (8 Dec): the user approved a face revision (v2), then went back to the OG face (log AU). The nude set was not made: the 8 Dec age review found no version that reads clearly adult at full-body size.

## Method
1. **Crown and sole:** for each image, a foreground mask (any channel more than 22 levels from a per-row background estimate taken from the side strips). Then the largest connected component plus any other component over 2000 px, with holes filled. Crown = its top row (hair tip), sole = its bottom row (boot sole). The canon front gives 72 / 2453 (height 2381), which matches HIM_DETAILS.md.
2. **Scale and baseline:** each view is scaled by 2381 / its own height about the point (bbox centre x, sole). The soles go onto the front's row 2453, and each view keeps its own horizontal centre. Re-measured after alignment: crowns 71-72, soles 2452-2453, heights 2380-2382 (within 1 px).

| View | Source crown / sole / height | Scale | Aligned crown / sole |
|---|---|---|---|
| front (canon) | 72 / 2453 / 2381 | 1 | 72 / 2453 |
| his-left | 59 / 2461 / 2402 | 0.99126 | 72 / 2452 |
| back | 72 / 2452 / 2380 | 1.00042 | 72 / 2453 |
| his-right | 80 / 2454 / 2374 | 1.00295 | 71 / 2453 |

3. **Guide rows** (front view, aligned px): crown 72, chin 500 (bottom of chin), shoulder 552 (top of the shoulder outline), waist 905 (narrowest, 211 px), crotch 1302 (top of the thigh gap), knee 1655 (kneecap centre), sole 2453. These agree with the HIM_DETAILS.md landmark table within 5 px.

## Models, prompts and calls (see each NOTES.md)

| View | Model | Calls | Prompts and history |
|---|---|---|---|
| front | none: this is the user's canon `him/him_front_Apose.png` | 0 | `him/HIM_DETAILS.md`, `him/HIM_PROMPT_LONG.txt`, `him/HIM_PROMPT_SHORT.txt` |
| his-left | seedream-v5-5-edit, 2K, single-image edit from the canon front | 3 ok this run (+2 refused and refunded, 1 blocked locally) | `turnaround/clothed_hisleft/NOTES.md`; FINAL = r3_b from `prompt_r3.txt` |
| back | seedream-v5-5-edit, 2K: canon front -> r1a -> r2b -> r3a -> r4a | 8 | `turnaround/clothed_back/NOTES.md`; `r1a_prompt.txt` ... `r4a_prompt.txt` |
| his-right | seedream-v5-5-edit, 2K, plus a PIL paint-over and composite (`work/make_guide.py`, `work/compose_final.py`) | 14 | `turnaround/clothed_hisright/NOTES.md`; FINAL = v3_final (r1_b base + v2_b arm + v3_hand + v3_head ear) |
| nude_* | qwen-edit-uncensored | nude_back 8, nude_hisleft 6, nude_front 0, nude_hisright 0 | the four `turnaround/nude_*/NOTES.md`; no FINALs |

## Spend
`python3 turnaround/tools/vimg.py status` (after this step, which made no calls):
`{"calls": 53, "ok": 50, "spent_est": 2.345, "last_balance": 54.38160939, "cap": 1000.0, "floor": 5.0}`.
From `turnaround/spend.jsonl`, by area: probes 0.051, clothed his-left 0.408 (11 logged, 8 ok; includes the earlier superseded-photo run), clothed back 0.612 (12), clothed his-right 0.714 (14), nude back 0.32 (8), nude his-left 0.24 (6). Total about 2.35 USD. The last known balance is 54.38 USD.

## Guide-line check (aligned px; 2% of height = 48 px)

| Guide (front) | his-left | back | his-right |
|---|---|---|---|
| crown 72 | 72 (0) | 72 (0) | 71 (-1) |
| chin 500 | ~500 (0) | not visible; choker top ~470 vs front ~503 (-33, 1.4%) | ~478 (-22, 0.9%) |
| shoulder 552 | ~543 (-9) | ~533 (-19, 0.8%) | ~517 (-35, 1.5%) |
| waist 905 | belly contour almost straight from 870 to 970, deepest ~950 (**+45 to +50, about 2.0-2.1%**, low confidence: the back contour is hidden by the arm; the navel is only +12) | 890 (-15) | ~910 (+5) |
| crotch 1302 | not visible in profile; the gluteal fold is ~1340 (+38, 1.6%) | thigh-gap top 1342 (+40, 1.7%; the gluteal fold normally sits a little below the crotch) | not visible; the gluteal fold is ~1315 (+13) |
| knee 1655 | ~1645 (-10) | ~1645 (-10) | ~1665 (+10) |
| sole 2453 | 2452 | 2453 | 2453 |

**Over 2%:** only the his-left waist, and only borderline (+45 to +50 px, measured on an almost straight belly contour). Every other guide row is within 1.7%.

**Other cross-view mismatches (not guide rows):**
- The seat apex is ~1220 in his-left and ~1170 in his-right, a 50 px difference (2.1%) between the mirrored pair. The his-left elbow (~940) sits about 60 px lower than his-right's (~880), and its fly flap about 30-50 px lower.
- The boot collar is ~2002 in the front, ~2015-2025 in his-left, ~2017 in the back and ~2028 in his-right (up to +26, 1.1%).
- Hips: the front is widest at y 1274 (502 px) and the back at y 1238 (505 px); the widths match within 1%. Leg widths from 1500 to 1850 match front and back within 1-4 px.

## Remaining defects, per view

**Front (canon, unchanged)**
- None introduced. Source quirks: a lighter ~20 px band on the right and bottom frame edges (left out of the sheet), and the 6 deg head roll, which no other view reproduces clearly.

**His left 90°** (`clothed_hisleft/NOTES.md`, plus this check)
1. Hand: we see the back of the gloved hand hanging against the side of the seat (fingertips ~1380), not palm-forward and clear of the body. One hand-only fix made no change.
2. The midsection sits lower than his-right's: waist borderline +2% (above), seat apex 50 px lower, elbow ~60 px lower than his-right.
3. No profile bulge at the crotch. The current his-right FINAL has a small painted one, so the two side views now disagree.
4. A tiny extra black dot inside the ear bowl (the canon left ear has exactly 3 piercings).
5. The long strand overlaps the choker in profile (in the canon it hangs about 40 px clear of it).
6. The head roll does not read in profile. The jeans read slightly more wet-look than the canon.
7. Source crown was 13 px high (about 1% tall); corrected here by scaling.

**Back 180°** (`clothed_back/NOTES.md`, plus this check)
1. Choker and shoulders sit 19-33 px higher than the front (under 1.5%). The thigh-gap top is 40 px below the front crotch row (1.7%).
2. The strand starts right under the lobe hoop and can read as hanging from the earring.
3. The grey-mauve nape shadow covers a wide band of the back hair. The head roll partly reads as a turn.
4. The jeans are a little leather/wet-look. The shirt's image-left hem corner has no clear low point.
5. The elbow blush is on the backs of the elbows. The nails show only as dark tips.
6. A faint pink blotch in the background at about (350, 1900) (left out of the sheet).

**His right 270°** (`clothed_hisright/NOTES.md`, plus this check)
1. The hand hangs free in front of the hip, but it still does not clearly read as palm-forward/thumb-toward-viewer. Its position also differs from the his-left hand (in front of the hip here, on the seat there), so the side views are not mirror-consistent.
2. Head, choker and shoulders sit 22-35 px higher than the front (under 1.5%). The seat apex is 50 px higher than his-left's.
3. The top third of the ear is exposed (the canon has wisps over it).
4. The navel skull charm faces the viewer instead of showing edge-on.
5. The boot collar is ~26 px lower than the front's. The head roll does not read in profile. The nape tips are only slightly toned down.
6. It has a small painted profile bulge that his-left lacks (see his-left 3).

**All clothed views**
- The canon face is unchanged everywhere. The nude workers and the reviewer judged it "borderline, not clearly adult" for explicit nude use (see the nude NOTES). That does not block the clothed sheet, but it is the open decision behind the missing nude set.

## Final review

Reviewer step: no generation calls. I looked at `SHEET_clothed.png`, the four `final/clothed_*.png` singles and my own zoom crops, which are in `turnaround/_final_review/` (`heads_strip.png`, `face2x_*.png`, `torso_strip.png`, `hips_strip.png`, `boots_strip.png`, `hands.png`, `back_upper.png`, `back_ears4x.png`, `side_pair_overlay.png` (his-right red against mirrored his-left cyan), `side_pair_sbs.png`). I did not open any nude candidate image.

### Verdict
- **Clothed sheet: usable as a clothed design reference, with medium fixes still owed.** It is one recognisable character in every view. Hair sections, the strand, the crimson lock, piercing sides, the shirt's off-shoulder side, the closed pout, freckles and blush are all on the correct sides. Guide rows hold within 2%, except the borderline his-left waist. The weak spot is the two side views, which do not mirror each other (torso height, hand placement, bulge).
- **Nude sheet: does not exist and cannot be reviewed.** `SHEET_nude.png` and `final/nude_*.png` are missing (see "Not built" above).
- **Adult reading: not met.** The body reads adult in every view: an hourglass build, about 7.6 heads tall measured from the estimated skull top, adult hip and thigh mass, and pubic hair in the front. The face does **not** clearly read as an adult man in any view. It has a doll-like short lower face, a small pointed or recessed chin, big eyes, a small upturned nose, a pout, a heavy full-face blush and no Adam's apple. A head-only crop could read as under 18, and the his-right profile reads youngest (round cheek, recessed chin). Male cues are thin: the only one is the bulge (in the front, and painted into his-right). This agrees with the four nude NOTES and the earlier reviewer.

### Side-placement check (all pass)
| Rule | Front | His left | Back | His right |
|---|---|---|---|---|
| Black panel over his right eye / right side | image-left, ok | front silhouette only, ok | image-right, ok | covers the eye, ok |
| Crimson lock, his left temple | image-right, ok | visible, ok | image-left, ok | hidden, ok |
| Long strand, his left, white to red | image-right, ok | visible, ok (but see 10) | image-left, ok (but see 11) | hidden, ok |
| Brow barbell, his left | ok | visible, ok | n/a | hidden, ok |
| Ear count: left 3, right 2 | ok | 3 + extra dot (see 9) | left 3 (finish off, see 12), right 2 | 2, ok |
| 2 moles under his left eye only | ok | 2, ok | n/a | none, ok |
| Off-shoulder on his left, cold-shoulder strap on his right | ok | bare, ok | image-left bare, image-right strap, ok | strap/cut-out, ok |
| No shirt text from behind; knees hidden from behind | n/a | n/a | ok | n/a |
| Lips closed, neutral face | ok | ok | n/a | ok |

### Problems (most severe first)

| # | View | What | How bad | How to fix next time |
|---|---|---|---|---|
| 1 | All (face) | The face does not read clearly as an adult man in any view; his-right is the youngest-reading. The canon front also shows the open fly with pubic hair, so even the clothed sheet already carries sexual exposure on that face. | **Blocker** for any nude or explicit use. Medium for the clothed sheet. | The user must approve a **clothed** adult-face revision first (seedream, no nudity): a longer lower face, a defined jaw and chin, a slight Adam's apple, lighter blush and a less childlike pout, keeping the hair, makeup and piercings. Then redo the three side and back heads from that face. Make no nude until that face is canon. |
| 2 | Nude set | Not built: no nude FINALs and no `SHEET_nude.png`. | **Blocker** (nothing to review). | Only after #1. Generate each nude from its own clothed FINAL (with the new face). Never edit the groin twice in a row. Check the anatomy at 6x before accepting. |
| 3 | Housekeeping | `nude_back/r1a.png` to `r4b.png` (8 failed nude candidates with wrong anatomy, unusable per `nude_back/NOTES.md`) are still on disk. The his-left failures were deleted; these were not. | Medium | Delete them (the user or lead decides; this step only writes this section). Delete failed nude candidates as soon as they are judged unusable. |

Status on 9 Dec: #1 the user tried the v2 face and chose the OG face (log AU); #2 the nude set was not made (age review, 8 Dec); #3 done, the failed candidates were deleted on 8 Dec.
| 4 | His left vs his right | The side views do not mirror each other. In his-left the torso sits lower: hem, elbow and fly about 30-60 px lower and the seat apex about 50 px lower (2.1%). The his-left boot is about 10-15 px longer, and its shins lean about 10-15 px further forward (`side_pair_overlay.png`). | Medium | Generate one side, then use its mirrored image as a second (silhouette) image in a multi-image edit for the other side, and repaint the side-specific details (strand, lock, ears, piercings, flap button). Or build a guide-row template and include it as an image. |
| 5 | His left and his right (hands) | Neither side view shows the A-pose hand. In his-left the back of the hand rests on the seat (too far back). In his-right the hand hangs in front of the hip, beside the open fly (too far forward), where it can read as reaching for the fly. | Medium | In a profile of this A-pose the arm lies over the outseam at mid-depth, and the hand is seen edge-on with the thumb pointing at the viewer and the palm facing forward. Paint that as a guide and edit hand-only from it, the same way on both sides. |
| 6 | His left vs front and his right | Bulge: the front has one, his-right has a small painted one, his-left has none (flat flap). | Medium | Give his-left the same small profile bulge under taut denim (a clothed seedream edit or a paint-over matching his-right), or apply one treatment to both sides at once. |
| 7 | His left and his right (chest) | Both profiles show a rounded bust projecting about 45-55 px in front of the belly. The two sides agree with each other, but they read at the top of, or slightly above, the front's "small-to-moderate". | Low to medium | **Superseded 8 Dec, late (DECISIONS §AU):** the chest is now flat with a slight softness to the pecs. The chest pass flattens both profiles: the chest line runs nearly straight from the collarbone to the ribcage, with at most a gentle soft pec swell, and the tee falls close to the body down to the hem. Do not use the old "small soft chest" size anchor. |
| 8 | His left | The long strand lies over the choker. In the canon it hangs about 40 px clear of it. | Minor to medium | Prompt "the strand hangs free in the air in front of the ear, clear of the choker", or paint it out and back in. |
| 9 | His left | One or two tiny extra black dots inside the ear bowl (the canon left ear has exactly 3 pieces). | Minor | Paint them out with PIL. |
| 10 | Back | The strand starts right under the lobe hoop, so it reads as hanging from the earring. | Minor to medium | Show the strand coming from the temple, in front of the ear, so it appears beside the ear and not out of the hoop. |
| 11 | Back | The upper-helix piece on his left ear is a small grey/silver ball. The canon has a glossy **black** ball (`back_ears4x.png`). | Minor | Paint it black, or put "black ball at the top of the left ear" in the prompt. |
| 12 | His right | The top third of the ear is bare. The canon has white wisps and black strands over it. | Minor | Edit the head only, with "white side wisps cover the top of the right ear". |
| 13 | His right | The navel skull faces the viewer. It should show edge-on in profile, as it does in his-left. | Minor | Paint-over, or name it in the prompt. |
| 14 | All generated views | The jeans read more wet-look/leather than the canon's semi-gloss stretch denim. The back hair is flatter and smoother than the front's spiky texture. Side and back views are slightly smoother overall. | Minor | Prompt "semi-gloss black stretch denim, not leather" and "spiky feathered tips, same line art as the front". |
| 15 | Back | The grey-mauve nape band is wide. The head roll reads partly as a turn. The nails show only as dark tips (the backs of the hands should show the nail plates). Elbow blush is on the backs of the elbows. | Minor | Fix in a single back touch-up pass. |
| 16 | Side and back | The 6 deg head roll is not reproduced (it should show in the back as a tilt toward image-right). | Minor | Rotate the head in a PIL paint-over, or put the roll in the prompt for the back view. |
| 17 | All | The boot collar is up to 26 px (1.1%) lower than the front's. The singles keep the light ~20 px edge band, and the back single has a faint pink background blotch at about (350, 1900). The sheet hides both. | Minor | Fill the edge band and the blotch in the singles if they are used alone. |

### Notes
- The front single is pixel-identical to `him/him_front_Apose.png` (0 differing pixels).
- Guide rows: no new findings beyond the table above. Everything is within 1.7%, except the his-left waist at about 2%.
- Style, background grey, line weight and colour palette are consistent across all four views. Identity reads as one character.

## Update 8 Dec: vampire bites (lip studs)

The user said "his lip piercing changes between views. He has vampire bites as his lip piercing." The two side views were patched at the mouth only, with PIL/numpy/cv2 and no generation calls. The patch went into both `clothed_his{left,right}/FINAL.png` and `final/clothed_his{left,right}.png`, so re-running `_sheet_work/tools/align.py` keeps it. `SHEET_clothed.png` and `_sheet_small.jpg` were rebuilt with `_sheet_work/tools/sheet.py` (same title and guide rows; only the two mouths differ).
- Front: unchanged. Both studs as canon.
- His left: the ball on the profile outline (read as a labret) is removed. The near stud is now the canon his-left stud (7 px, glint upper right, halo), just under the lower lip at the corner.
- Back: no mouth in view; nothing to do.
- His right: the near stud was missing and only a labret-like ball on the outline showed. That ball is removed, and the canon his-right stud (7 px, dim sheen, halo) is added in the mirrored place.
- Side-placement rule now met: front = both studs; profile = the near stud just under the lower lip near the corner, the far one hidden. See `vampire_fix/NOTES.md`, `vampire_fix/before.png` and `vampire_fix/after.png`. Backups are in `vampire_fix/orig/`.
