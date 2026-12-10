# Drift audit: every look inconsistency so far (consistency study, stage 1)

Internal working note for the consistency study (layers vs 3D anchors vs model locking). It names the Venice edit
models where that matters; strip the model names before quoting any of this to the user.
This is an audit, not a prototype: no image was generated, edited or overwritten. Every crop in `crops/` is a
read-only derived copy. No nude image was opened; the nude-attempt rows below come from the NOTES files only.

All paths are under `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/`.

## 0. Sources and method

- Read: `venice_help/him/HIM_DETAILS.md` (pixel canon, "Never drift" list), `taylor/fix14/DECISIONS.md` (A-AS),
  `venice_help/turnaround/TURNAROUND.md`, `turnaround/clothed_{hisleft,hisright,back}/NOTES.md`,
  `turnaround/vampire_fix/NOTES.md`, `turnaround/v2/FACE_CHANGES.md`, `turnaround/v2/clothed_{hisleft,hisright}/NOTES.md`,
  `turnaround/nude_*/NOTES.md` (text only), `venice_help/out/CANON_APPEARANCE.md` ("recurring losses"),
  `rig_him/REVIEW.md`, `rig_him/face/NOTES.md` (48-call table), `rig_him/body/NOTES.md`, `freewill/rig_studs/NOTES.md`,
  `venice_help/piercing_detail/PIERCING_STYLE.md` + `model/diff_bboxes.json` (in progress, other job).
- Measured myself (PIL / numpy / cv2, scripts in `layers/audit/work/`): the four old clothed views
  (`turnaround/final/clothed_*.png`), the v2 front and both v2 profiles (`turnaround/v2/final/`), and the rig plates
  (`rig_him/rig/plates`, `mouths`). Numbers in `work/measurements.json`.
- Verified first: `final/clothed_front.png` == canon `him/him_front_Apose.png` (0 px differ). v2 front differs only in
  x 655-1033, y 254-605 (97,692 px); v2 his-left only in x 604-807, y 270-547 (47,686 px); v2 his-right only in
  x 784-1077, y 240-545 (59,436 px). All three match their NOTES.
- Coordinates are pixels in the aligned 1664 x 2496 frames (crown y 72, sole y 2453). "His left" = image-right on the front.

## 1. Ranked drift classes (recurrence x rework)

| Rank | Class | Logged instances (all eras) | Rework it caused | Still open now |
|---|---|---|---|---|
| 1 | Small accessories dropped / added / moved / re-typed / re-coloured (piercings, moles, ear dots) | about 25 | vampire_fix job, rig_studs job, about 15 rejected edit calls, 2 paint-overs | 3 ear defects, profile stud placement not mirrored, v2 shifted all "kept" pieces 2-5 px |
| 2 | Whole-frame redraw on every edit ("keep exactly" is not honoured): face interior shifts, reframing, softening, extra rips/moles, growth of chest/seat | present in nearly every model call | 16 of 48 rig calls not kept; 14 calls for one side view; a registration + pinning tool; Venice-chat quality complaints x9 | inherent; only mask-limited composites contain it |
| 3 | Cross-view geometry: no shared skeleton between views (rows of head, choker, torso, seat; mirror pair; chest projection; pose) | about 15 | her era: H1 pose, G1 landmark field, N2/X chest (rejected twice), Z2 mirror; him: guide-row audit, side-pair mismatch left open | yes, and v2 widened the choker-row gap (see 4.5) |
| 4 | Face identity / apparent-age drift and head re-render | about 10 | face v2 job (3 judges), nude head attempts rejected, her era 4 rounds of front head (M, M1c, U, V) | two face versions coexist (old: rig + old sheet; new: v2) |
| 5 | Model-prior inventions (fangs, labret in profile, extra moles, extra hoops, wet-look jeans, glossy choker) | about 20 | 9 of 48 rig calls rejected for fangs, 1 retouch, "no fangs" now in every prompt | rig grin/closed_grin canines; jeans finish |
| 6 | Hands / pose ignore text prompts | 5 hand-only edits with no effect | paint-over + crop re-render + 0.772 squash on his-right | side hands still not mirror-consistent |
| 7 | Fix propagation and source-of-truth churn (patch in one file only, stale sheets/notes, wrong reference image) | about 10 | turnaround restarted once (AB7); sheets rebuilt; rig smug fix; stale-notes corrections | zips carry old smug.png until rebuilt; old/new face fork |
| 8 | Hair detail drift (long strand, crimson lock, ear-top wisps, fringe side) | about 10 | 5 back edits (r2b-r4b) for the strand alone | strand over choker (his-left), strand from hoop (back), his-right ear top bare |

## 2. Drift table: him (8 Dec, turnaround, rig, v2)

| Item | Views | Symptom | Root cause | Fix used | Recurred? |
|---|---|---|---|---|---|
| Vampire bites (lip studs) | his-left, his-right (turnaround) | Views disagreed 3 ways: front 2 corner studs; his-left a weak 6 px stud plus a ball on the profile outline (reads as a labret); his-right no near stud, only the outline ball. User caught it ("changes between views"); the first quick look missed the outline balls at sheet scale. | 7 px items at 2K are below the model's attention; model prior "lip piercing in profile = labret"; no per-item check. | PIL: outline rebuilt (PCHIP path + sampled line profile), canon's own stud pixels pasted (238 / 204 px changed). | Yes: his-left r3_a put the stud on the chin; his-right v1 had an extra chin dot; rig smug plate missing his-right stud; nude head edit put a glossy blob over the studs. 5+ times. |
| Vampire bites (rig) | smug + closed_smug plates | One stud only (his right missing). Two reviews missed it. | Each plate is a separate edit; no automatic stud count. | Copied smile's stud, (+2,-2) px, 109 px. | Code-side residue: at partial viseme strength both face and sprite studs show (4 half-strength studs). Open. |
| Fangs / pointed canines | rig (grin, laugh, E, c_grin) | Seedream adds anime canines whenever teeth show; canon never shows teeth. | Model prior for this style. | 9 of 48 calls rejected; laugh canines inpainted (188 px); "no fangs" in prompts fixed grin/E only. | Yes, every open-mouth call. grin + closed_grin keep mild points (open, user's call). Every v2 prompt now says "no teeth, no fangs". |
| Brow barbell | rig long prompt; rig closed_sad; v2 front draft | Turned silver; doubled lower ball (3 balls in a blink); v2 draft made the brow thick and arched. | Whole-head redraw; blink plates edited separately. | Short prompts; ball removed in repair; canon brow + barbell put back by hand in v2. | Yes (3). |
| Septum ring | Venice chat; nude head edit s1_head_b | Became a nostril stud (chat, 5 dates incl. other piercings); vanished in a head edit. | Tiny item, re-typed by prior. | Rejected outputs. | Yes. |
| Ear piercings | his-right r1-r3, v2_a; back r2b-r3b; his-left | Extra top hoop, 3 piercings on the 2-piercing ear, a second rim hoop re-added, rim hoop moved up 24 px, dot above the lobe hoop; back: right-ear top stud persisted 2 edits, then r3b lost the rim hoop; back left helix drawn silver; his-left extra dot in the ear bowl. | Same as above, plus profile/back views invented from one front. | Paint-over on his-right (dot removed, hoop moved down); prompt rounds on back. | Yes, 8+. Three still open (section 4). |
| Moles | his-right r3_a, v2_a; rig long prompt | Added a mole under the right eye (canon: none), added a mole on the jaw, moved the under-eye moles. | Whole-frame redraw; freckle/mole fields are texture to the model. | Rejected outputs. | Yes. Profile mole pair now ~17 px apart vs ~12 px on the front (measured, minor). |
| Choker | v2 front draft; all views | Draft redrew it glossy, wider, smeared end, notch in the neck line. Back/sides sit 19-35 px higher than the front (TURNAROUND). | Face edit box included the neck; no shared neck geometry. | Repainted matte band by hand; neck slimmed 131 to 112 px. | Yes: v2 front choker now 20 px lower than before, so the cross-view gap grew (section 4.5). Nude specs disagree on choker on/off. |
| Navel skull | his-right | Skull faces the viewer in profile (should be edge-on, as in his-left). | Model draws the charm's "front" toward camera. | None. | Open (minor). |
| Long strand | back r1a-r4b; his-left; nude head | Strand threaded through / hanging from the lobe hoop (3 edits), over the choker in profile, broke at the jaw. | Thin item crossing other items; no layer order. | Prompt rounds; r4a chosen. | Yes. Two still open. |
| Ear-top wisps | his-right | Top third of the ear bare (canon: white wisps + black strands over it). | Profile invented; detail dropped. | None. | Open; v2 kept the old ear pixels. |
| Hands | his-left, his-right | Back of the gloved hand resting on the seat / thigh instead of palm-forward and clear; hand-only edits changed nothing (his-left 1, his-right 4). | Prompts can't move a limb that the model keeps from the input; no pose skeleton. | his-right: painted guide + hand crop re-render + vertical squash 0.772 + composite. | Partly fixed; the two side hands still sit in different places (in front of the hip vs on the seat). |
| Side-pair geometry | his-left vs his-right | his-left torso, elbow, fly 30-60 px lower; seat apex 1220 vs 1170 (TURNAROUND), 1197 vs 1163 by my silhouette; his-left waist +45-50 px; his-right head 22-35 px higher than front. | Each side generated independently from the front; alignment only post hoc (crown/sole scale). | None (deferred: "polish waits for the face answer"). | Open. |
| Chest / seat volume | both profiles; nude attempts | Profiles project 45-55 px; r3_b deeper chest and seat; nude edits enlarged seat and bust. | Prior toward bigger curves; no volume anchor. | Size words in prompts; rejects. | Yes. |
| Crotch profile (clothed) | his-left vs his-right vs front | Front has a rounded shape under the denim, his-right a small painted one, his-left none. | Refusals on prompts that named it; independent views. | Paint-over on his-right only. | Open; side views disagree. |
| Jeans finish | all generated views | Wet-look / leather vs canon semi-gloss stretch denim; rips: r3_b 4-5 on one thigh. | Prior. | Rejects; minor left. | Open (minor). |
| Head re-render in nude edits (qwen-edit-uncensored) | nude his-left attempts | Every nude output redrew the face back toward the old canon face (losing the adult-face edit); a head edit dropped the septum, broke the strand, made the blush heavier; body parts enlarged; nude_back 8/8 drew the wrong anatomy. | That model re-renders the whole head and body on any edit. | All rejected and deleted; v2 notes now say "paste the exact v2 head, never let the model redraw the face". | Yes, every call. Nude set not made. |
| Face v2 side heads | v2 his-left, his-right | Model moved the mouth up / shortened the lower face (both sides), r1_a shifted features up, brow bushy, lid shadow beige or faint, iris darker, background 2-4 levels lighter, throat did not meet the choker, freckles sparser, nose longer. | Head crop re-rendered by the model. | Vertical warp (chin +12 px), lid tint, iris brighten (53 px), bg correction, hand-drawn throat, feathered paste of face only. | Yes, on both sides; 2 and 3 calls. |
| Face v2 front: "kept" items moved | v2 front | Inside the edit box every kept piece moved: his-left ear pieces (-2,-5), his-right rim (+2,-2), lobe (+1,-4), septum (0,-3), moles (-3,-4), studs (-2,-2); brow barbell (-1,+4, intended with the brow). Neck 99 to 112 px. | A redraw inside a box re-places everything in the box. | None needed at this size, but it proves "keep exactly" is approximate. | Measured now (template match, scores 0.82-0.95). |
| Rig face interior | rig plates | Seedream redrew the face 4-13 canon px higher/lower while the outline stayed; 6 of 48 misframed (head larger, zoomed out); long prompt reframed and lengthened the face. | Whole-image redraw. | Short "Edit only his X" prompts (41/47 framing exact), ECC + SIFT registration, Gaussian pin on nose/septum (residual < 0.3 px). | Yes; tool now standard for rig work. |
| Rig ghosts | blink plates | Ghost brow fragments under the fringe (6 plates), ghost lid creases, ghost liner wing tip during blinks, stair-stepped iris top, hair band from mesh snap. | Separate edits per plate composited by masks. | Some repaired; brow smudges left as "nice to fix". | Open (minor). |
| Fly re-closing / flaps | Venice chat; rig body | Fly closed itself in chat edits; seedream redrew open flaps when asked to close it for the avatar. | Prior. | Rig body drawn locally (0 px outside the fly mask). | Yes. |
| Old vs new face fork | rig plates, old SHEET_clothed, final/clothed_* vs v2/final | Phone avatar and the old sheet use the old face; v2 uses the new face (by decision AK1, pending user OK). | Deliberate, but any new art must pick one. | Tracked in DECISIONS. | Open by design. |

## 3. Upstream and earlier eras (for recurrence counts)

### 3a. Venice chat (6-8 Dec, before we took over; from CANON_APPEARANCE.md "recurring losses")

| Item | Symptom | Times reported | Root cause |
|---|---|---|---|
| Long strand | lost for "some time" | 1+ | whole-image redraw |
| Crimson lock / tip | faded to brown or grey | 4 | same |
| Freckles | wiped ("His freckles are missing.") | 3 | same |
| Blush | lost, or became a magenta blob | 4 | same |
| Piercings | decayed to dots or moved; septum became a nostril stud | 5 | tiny items |
| Black fringe | drifted to the centre | several | prior |
| Proportions | flipped leggy vs big-headed; "reads younger/cuter", face "bigger and rounder" | 5 | no proportion anchor |
| Frame width | shoulders/hips stayed narrow | 3 | prior |
| Crotch shape | flipped between invisible and a ball/egg shape | 7 | prior |
| Fly | closed itself (Y seam, half-zipped) | several | prior |
| Shirt | boxy, crew-neck, one shoulder to two, print growing | 2 | prior |
| Rips | multiplied, then fell to 3-4 per leg | 2 | texture to the model |
| Quality | grain, mottling, banding, warped fingers/zips from chained edits | 9 | chained re-encodes |
| Turnaround | views never agreed on proportions, hair volume, heels, pendant | 3 | no shared geometry |
| Self-reports | Venice claimed fixes its own reads contradicted | several | no measurement |

### 3b. Her era (v12-v17, retired character, same pipeline): process-level classes that recurred

| Class | Where (DECISIONS) | Symptom | Root cause | Fix used | Recurred? |
|---|---|---|---|---|---|
| Pose mismatch | H1 | Front in A-pose, others relaxed | Views from different sources | Re-pose front | Again in him: hands per view |
| Cleanup regressions | A, O, P | Dehalo/re-AA passes blurred outlines, punched holes, smoothed away definition lines, wobbly outline | Global passes not mask-limited | Restore v12 pixels; masks; byte-identical-outside rule | Yes (v13, v14) |
| Front head | M, M1b, M1c, U, V | 3/4 head in a "front"; generated square head soft/blurry; pixel-only straightening lost the design; all heads off vs originals | Source was a 3/4 drawing; generative redraw loses quality; pixel moves can't invent hidden geometry | 4 rounds (v15face, v16face, face17) | Yes, 4 rounds |
| Chest front vs side | N2, W, X, Y | Sizes differed; fix matched our own side view, user rejected twice | Our derived view used as truth | Target from originals only | Yes (2 rejections) |
| Landmark heights | G1/S | Eye, bust, navel, crotch heights differed between views (moves of 14.5 to 89 px) | No shared skeleton | One crown-anchored landmark field for all views | Again in him (section 4.5) |
| Mirror pair | Y2, Z2 | herright drifted from the mirror of herleft | Generated separately | Rule: herright = mirror of herleft (u = 1663 - x) | Again in him (side pair) |
| Small feature missing everywhere | V2 | Brow notch missing from v14, v15, v16 | Tiny feature | Reviewer gate | Analogue: his vampire bites |
| Freckle / tan fields | B, L | Freckles only on part of a surface, then too sparse | Per-view painting | One shared calibrated freckle tool | Yes (v13, v14) |
| Stale sheets / wrong truth | R1, T1 | Renders treated as originals; sheet built from old parts | Source-of-truth churn | Originals list; "newest parts or say so on the sheet" | Again in him (AB7 wrong photo) |
| Shirt impression | K5 | Nipple + barbell bumps under the shirt (3 bumps, middle biggest) | New detail across views | Spec | Now AS for him |

## 4. Current state, measured today (8 Dec)

Crops: `crops/01`-`11` (listed in section 7). Views: front old (= canon), front v2, his-left old / v2, his-right old / v2, back.

### 4.1 Vampire bites (`crops/01_vampire_bites_all_views.png`)

| View | Stud centres (x, y) | Glint | Placement |
|---|---|---|---|
| front old | his R (823.1, 471.7), his L (856.9, 469.0); 5-6 px dark cores | his L only (inner max 174 vs 149) | ~12 px under the lip line, 4-6 px inside the corners. Canon. |
| front v2 | his R (821.1, 469.7), his L (858.5, 466.5) | his L only (172 vs 149) | same; mouth is wider, so 5-8 px inside the corners. OK. |
| his-left old | near (706.8, 468.0) | yes | just under the back of the lower lip at the corner. OK (vampire_fix). |
| his-left v2 | near (706.2, 458.2) | yes | ~2 px under the (shorter) lower lip, ~9 px forward of the corner (~716, 447); pale halo weaker (ring mean 196 vs 222). OK, minor. |
| his-right old | near (944.1, 445.7) | no (sheen) | just under the back of the lower lip. OK. |
| his-right v2 | near (935.2, 437.2) | faint (155) | at / just behind the corner (~931, 424), ~12 px below it. OK. |
| back | n/a | | |

Remaining mismatch (minor): the v2 profile pair is not mirror-consistent relative to the mouth: his-left v2 stud sits
under the lower lip ~9 px forward of the corner, his-right v2 sits at/behind the corner, a ~12-14 px difference at
face scale. Both were redrawn by the model inside the v2 boxes (the old ones were the canon-pixel transplants).
No labret ball on any outline (checked). Rig: all 13 face plates and 6 mouth sprites show 2 studs (blob count);
the 11 blink plates have alpha 0 over the mouth.

### 4.2 Septum (`crops/02_septum_all_views.png`)
Present, silver, same type in all 6 face views. Ring rows (approx. centre): front 436, front v2 433, his-left 425,
his-left v2 422, his-right 408, his-right v2 398. The his-right head sits higher (known, TURNAROUND), no item drift.

### 4.3 Brow barbell (`crops/03_brow_barbell.png`)
front x 920.5, balls y 312 / 326; front v2 x 919.5, y 316 / 330 (moved down 4 px with the lowered brow, intended);
his-left x 756.7, y 295 / 310; his-left v2 x 759.7, y 296 / 311; his-right hidden (correct); back n/a. Black,
2 balls, brow line between them in every view. Mismatch: brow-bar-to-stud span is 151.5 (front) vs 165.5 (his-left),
145 (front v2) vs 154.5 (his-left v2); un-rolling the front's 6 deg tilt makes it ~144 / ~139, so the profile face is
~11-15 % longer from brow to lip than the front (front pitch could explain part of it; not measurable from one view).
The v2 notes give the same trend for nose-to-chin: front 97, his-left 109, his-right 101.

### 4.4 Ears (`crops/04a`, `04b`, `04c`)
- front old: his L 3 (black helix ball ~(997, 356), silver mid-helix hoop ~(996, 385), thick lobe hoop ~(960, 427)),
  his R 2 (rim hoop ~(692, 408), lobe hoop ~(740, 450)). Canon.
- front v2: all 5 present; redrawn and shifted 2-5 px up (template match, section 2). OK.
- **his-left (old = v2, ear pixels unchanged): 3 pieces + an extra dark dot ~7 px at (883, 397) inside the ear bowl,
  plus a faint dark mark at (908, 399). OPEN since TURNAROUND #9.** Possibly the model read the canon's line-art
  dashes in the helix fold as a hole.
- **back, his-left ear (image-left): the upper-helix piece is a ~7 px silver/grey bead at ~(699, 310); canon is a
  ~13 px glossy black ball. OPEN since TURNAROUND #11.** Mid hoop and lobe hoop present. His-right ear: 2. OK.
- **his-right (old = v2): 2 pieces (rim hoop on the back rim ~(740, 375), lobe hoop ~(785, 400)), but the top third
  of the ear is bare; canon has white wisps and black strands over it. OPEN since TURNAROUND #12.**

### 4.5 Choker (`crops/11_chokers.png`, `crops/05_feature_rows_aligned_views.png`)
Matte black, no hardware, 19-26 px tall in every view (core median value 7 on the fronts, 15-19 on profiles/back:
the generated views are slightly greyer, minor). Rows (top-bottom):

| View | Rows | vs front v2 centre top (540) |
|---|---|---|
| front old | x 849: 519-539 (x 890: 509-531) | -21 |
| front v2 | x 849: 540-560 (x 810: 528-548) | 0 |
| his-left (= v2) | front end x 845: 502-528; back x 900: 486-511 | -38 to -54 |
| his-right (= v2) | x 760: 468-488; x 820: 482-504 | -52 to -72 |
| back | x 800: 470-489 | -70 |

**Remaining mismatch, made worse by v2:** in the aligned turnaround the choker sits about 70 px (2.9 % of figure
height) lower on the v2 front than on the back, and 40-70 px lower than on the profiles. With the old front it was
about 45-50 px. The v2 front lengthened the chin and dropped the choker ~20 px; the side and back chokers were
kept. Any layer/anchor system must pick one neck row for all views.

### 4.6 Navel skull (`crops/06_navel_skull.png`)
front: horizontal barbell, skull centre ~(838, 983), front-facing, 4 teeth. his-left: ~(680, 1000), 3/4 turn on the
belly contour, OK. **his-right: ~(960, 976), still faces the viewer (OPEN, TURNAROUND #13).** Row mismatch his-left
vs his-right ~24 px, part of the side-pair torso offset. Back: n/a. v2: unchanged (outside the boxes).

### 4.7 Other confirmed open items
- Long strand: his-left crosses the choker (partly a projection effect), back starts right under the lobe hoop
  (`crops/10_long_strand_open_defects.png`).
- Under-eye moles: 2 in front, front v2, his-left, his-left v2 (`crops/08`). Profile pair spacing ~17 px vs ~12 px
  on the front (minor).
- Gloves / nails: front and back hands consistent (black fingerless, thick cuff, black pointed nails); back nails show
  only as dark tips (open, minor). Side hands differ (section 2).
- Rig: grin and closed_grin keep mildly pointed canines (`crops/07_rig_canines_grin_laugh.png`); the rig is on the old face.
- Print "ERASE": only on the front, sides plain black, back no text. Consistent. The new shirt-impression rule (AS)
  bends the print, so it becomes a cross-view item for the first time (profiles must show the impression at the
  chest apex, the back nothing).
- Seat apex rows (silhouette): his-left 1197, his-right 1163 (34 px; TURNAROUND measured 1220 vs 1170).

## 5. Root causes (how the pipeline lets drift in)

| # | Root cause | Classes it drives | Evidence |
|---|---|---|---|
| R1 | Every image-model edit redraws the whole frame (or the whole edit box); "keep everything else identical" is a wish, not a constraint. Chained edits compound it. | 1, 2, 4, 5 | rig interior shifts 4-13 px; v2 "kept" items moved 2-5 px; nude head reverted; Venice x9 quality reports |
| R2 | No shared geometry between views: each view is a separate generation from one front image; alignment is post hoc (crown/sole scaling). | 3, 6 | side pair 30-60 px; choker rows 70 px; her-era G1 moves up to 89 px |
| R3 | Accessories are 5-20 px at 2K: below the model's reliable attention, and below a reviewer's at sheet scale. | 1 | vampire bites missed by the first look; smug stud missed by 2 reviews |
| R4 | Model priors override the reference (anime fangs, labret in profile, nostril stud, extra moles/hoops, glossy leather, bigger curves, closed fly). | 5, 1 | 9/48 fang rejects; labret balls in both profiles |
| R5 | The spec is text; checks are by eye; there was no per-item automated check (count, side, colour, row). | 1, 7 | stale his-right note (2 dots described, pixel check found 1 outline ball) |
| R6 | A fix lives in one file; nothing propagates it to every view, plate, sheet and zip. | 7 | smug plate; zips with the old smug.png; old/new face fork |
| R7 | Mirror pairs and derived views are generated, not derived. | 3 | his-right is not the mirror of his-left (both eras) |
| R8 | Source-of-truth churn (renders vs originals, wrong canon photo, our own view used as reference). | 7, 3 | AB7 restart; X1 chest rejection |
| R9 | Global clean-up passes not limited by masks. | 2 (her era) | A, O, P regressions |

## 6. What held, and what did not

Held (measured):
- Mask-limited composites with byte-identical pixels outside the mask: vampire_fix (204-239 px changed, nothing else),
  rig body (0 px outside the fly mask), v2 heads (all changes inside one box), piercing prototype
  (`changed_outside_piece_boxes: 0`).
- Transplanting the canon's own pixels for tiny items (studs) instead of asking the model to draw them.
- Short "Edit only his X" prompts: framing pixel-exact in 41 of 47 rig calls (the long prompt reframed the head).
- Registration + local pinning: nose residual under 0.3 canon px on every kept rig plate.
- "Paste the exact head, never re-render it" (v2 rule for the nude views).

Did not hold:
- Text-only corrections for hands (5 hand-only edits, no change) and for the strand (3 back edits failed before r4a).
- "No fangs" for laughs (every laugh kept canines).
- Asking the model to keep piercings while it redraws the head (septum vanished, studs blobbed, ears shifted).
- Independent generation of mirror views.

## 7. Implication for the study (data only; the recommendation is another stage)

- Classes 1, 2, 5 and 7 (most instances, most rework) share one cure: the model never owns the pixels of an item it
  was not asked to change. Separate locked layers for accessories, placed per view from an anchor table (eye, mouth
  corners, nose base, ear lobes, neck row, navel), would have prevented every accessory row in section 2. This is the
  user's layer idea, and the evidence supports it for accessories and clothing details.
- Class 3 is not solved by layers alone: layers only stack correctly if every view shares the same anchor rows. That
  needs one geometry source for all views (a 3D proxy, or at minimum one landmark table + derived mirror views).
  Today's choker gap (70 px) and side-pair offset (30-60 px) are this class.
- Class 4 needs the head treated as its own locked layer per view (paste, never regenerate), with re-renders allowed
  only on request and only inside a mask.

## 8. Files

- This file: `layers/audit/DRIFT_AUDIT.md`
- Crops (read-only derived copies; grid ticks every 10 px, labels every 50 px):
  - `crops/01_vampire_bites_all_views.png`
  - `crops/02_septum_all_views.png`
  - `crops/03_brow_barbell.png`
  - `crops/04a_ears_front_vs_v2.png`
  - `crops/04b_ears_profile_back_open_defects.png` (his-left extra dot; back silver helix bead)
  - `crops/04c_hisright_ear_top_exposed.png`
  - `crops/05_feature_rows_aligned_views.png` (guide rows across front, front v2, his-left v2, his-right v2, back)
  - `crops/06_navel_skull.png`
  - `crops/07_rig_canines_grin_laugh.png`
  - `crops/08_under_eye_moles.png`
  - `crops/09_heads_overview.png`
  - `crops/10_long_strand_open_defects.png`
  - `crops/11_chokers.png`
- Scripts and numbers: `work/load.py`, `work/studs.py`, `work/measurements.json`, scratch crops `work/*.png`.
- Spend: 0 USD (no Venice calls, no GPU, no pod).
