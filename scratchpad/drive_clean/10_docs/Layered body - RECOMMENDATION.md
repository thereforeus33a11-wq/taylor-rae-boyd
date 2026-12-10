# Recommendation: keeping Taylor consistent (consistency study, 8 Dec 2026)

Answers the user's note (DECISIONS §AS): nipple piercings hidden under tops, and "build his body, accessories and clothing
as separate layers ... give me other ideas if they are better". Everything made in this study is a test copy; no canon file was changed.
**Goal (9 Dec):** his body is a full skin body (pubic hair included) and his clothes are separate, removable layers over
it, in every body, model, rig and avatar build; clothes are never baked into the skin texture or mesh. The user: "he
has pubic hair, he wears clothing like that for a reason (his personality and identity) and he does have skin
underneathe them. I really hope you dont bake the clothes onto his skin." Paths are under
`S/` (written `S/` below).

## 1. Decision

**Adopt a hybrid with the user's layers idea at its core:**

1. **Layers + accessory kit** (route A, the user's idea): every view split into layers; every piercing, the choker and
   the tee details kept as one exact sprite each; fixes made once, in the layer, and recomposited everywhere.
2. **One landmark/anchor table** (the light core of route B): the canon front owns every row; depth for each small item
   comes from one profile and its twin is mirrored. It says *where* each piece goes in each view and turns cross-view
   drift into numbers.
3. **Paste, never regenerate** approved parts (head, piercings), plus an **automatic per-item checker** on every output.
4. **Image models only as guarded helpers** (route C's rules): short single-image edits used only inside one layer's
   mask; never let a model draw a piercing.

No 3D character model and no custom-trained model now.

**Why, in one line each:**
- Layers were the only route that removed measured drift in an image, and both judges ranked them first
  (evidence judge 7/10; practicality judge 7.5/10 alone, 8.5/10 for this hybrid).
- The anchor table fixes what layers can't: which row and depth a piece sits at in each view (5.5/10 alone).
- Model-side locking failed the one test that matters: 0 of 15 tries fixed one lip stud (2-3/10).

The user's idea is right for the most frequent, most costly drift: accessories dropped, moved or recoloured; models
redrawing the whole frame; and fixes that never reached every copy (audit classes 1, 2, 5, 7; about 25 logged cases,
two dedicated fix jobs, about 15 rejected edits). On its own it does **not** fix cross-view geometry, new poses, or a body
under the clothes. Hence the hybrid.

## 2. Evidence (all measured; both judges re-measured the key numbers)

| Route | What it showed | Verdict |
|---|---|---|
| A. 2D layers + kit + impression layer | 22 layers; recomposite max diff 1 level, 99.918% identical, 0 px off by 2+. Kit stamp changed 153 px, all inside its 18 x 15 box. Impression: 962-1,211 px changed, all on the tee. The one image-model try at the same impression drew metal, a mismatched pair, and redrew the face (about 10 levels mean). | Core of the plan. Built on the shelved v2 face and the old bust, so its files are redone, its tools reused. |
| B. 3D proxy / anchor table | Outlines IoU 0.86-0.93; 48 of 51 visible/hidden calls right (3 misses, all head). Depth from one profile predicts the other profile's ear pieces within 2 px (horizontal). Found the art's own row drift: heads 12 / 34 / 50 px higher than the front (his-left / his-right / back), choker 14-36 px. | Keep the anchor table and the numbers; not the carved body for the head. |
| C. Model-side locking | 0/15 stud fixes correct. Edit endpoints refuse a seed. Text-only drew septum, lip studs, crimson lock and ear layout 0/4 times. A 3/4 head turn: 4/6 outputs wrong or with added pieces. By arithmetic a trained model cannot hold 5-20 px items. | Rules only. |

## 3. Ordered adoption steps

0. **Set the base.** His look = OG face + the vampire-bite fix + the flat chest (§AU), from
   `S/chest_flat/final/*.png`. The v2 face is not used, so route A's v2 layers, kit sprites and impression files are
   stale; reuse its tools (`seg.py`, `build_layers.py`, `proof.py`, `kit.py`, `impression.py`).
1. **Freeze the anchor table** (about 0.5 day). Front owns rows; depth from one profile, twin mirrored; head
   visibility from side tags (his left / his right / centre), not the carved body. Add the missing small items (moles,
   neckline slits and thread spikes, rips, rivets, boot bows) and the two nipple points from `IMPRESSION_SPEC.md`.
   Re-pick by hand any depth the flat chest changed (the 2-minute rebuild does not re-pick). Store each anchor twice:
   in local frames (face, mouth, ear, waist, neck; used to stamp existing views) and as global rows (used for checks and
   new views). Record today's per-view offsets as known exceptions instead of warping.
2. **Split the four approved views into layers** (about 1-2 h each with checks). Per-view draw order; the long strand on
   its own layer. Gate: recomposite within 1 level, 0 px off by 2 or more.
3. **Make the piercing full pass (task #34) produce the kit as it goes.** It already paints each piece inside its own box
   (0 px outside). Also save each piece as an RGBA sprite with pivot and contact shadow plus a kit entry keyed to the
   local frames. Fold in the open defects: his-left extra ear dot at about (883, 397) and the mark at (908, 399); back
   view his-left helix piece drawn silver (must be a black ball, about (699, 310)); bare top third of the his-right ear
   (wisps); navel skull facing the viewer in his-right; long strand over the choker (his-left) and under the lobe hoop
   (back). Keep each profile stud's drawn rim highlight or re-light the sprite per view, so nothing looks pasted.
4. **Shirt impression on the flat chest** per `IMPRESSION_SPEC.md` (strength SUBTLE): relief as a shading layer,
   print bend as a displacement field, never as copied pixels. Show the user 1x and 2x crops.
5. **Automatic per-item checker** (about 1 day): anchor projections + the blob detector from route C
   (`C_modelside/work/measure_A.py`) + template match on the kit sprites. Per item: present, side, colour, size, row
   within tolerance; diff = 0 outside the edited layer's mask. Fail closed. Run it on every copy (views, rig plates,
   mouth sprites, sheets) so a fix reaches all of them. Route C's 15 outputs are a ready known-bad test set.
6. **Image-model rules, in force now (free):** short single-image "Edit only his X" calls; output kept only inside one
   layer's mask; multi-reference only for genuinely new views, registered before compositing; never let a model draw or
   keep a piercing; never re-render the head (paste it); no head re-render tool near any piercing; describe the lip
   studs plainly and drop the word "vampire" from prompts (it triggered drips); clean a reference view before using it
   (one try drew an ear dot like the his-left view's known defect, probably copied from that reference).
7. **Phone rig:** install the flat-chest body plate, the impression and the dimensional pieces with the safety-switch
   build (the free-will job owns `live/`). Later, add the anchors' depths to `rig.json` so accessory sprites shift with
   head turns (route B estimate: septum about 24 px at a 10 deg turn). Re-check the grin plates' mild canines.
8. **New outfits, poses and views:** each garment is its own layer (plus a shadow layer) over the same base view; paste
   the locked head, stamp the kit, run the checker. Each new view: generate or draw, register, split (about 1 h), stamp,
   check.
9. **Deferred:** a custom-trained model plus pose/depth guidance on the pod, only after the voice job frees it, the
   reference views are clean and the anchor table exists, and only for new poses, never as the accessory lock (about
   $5-10 of pod time). A full rigged 3D character: weeks; not now.

## 4. What it changes in the current pipeline

| Area | Change |
|---|---|
| Turnaround | The four canon views become layer stacks plus one anchor table. Fixes are masked stamps from the kit with 0 px changed elsewhere. The mirror profile's item positions are derived from the other side, not generated. Existing row offsets (heads, choker, back ears) stay as recorded exceptions unless the user asks for warps. |
| Skin body and nude set | The goal is one stack: a full skin body at the bottom, clothing layers on or off. Bare art is made and shown once his art reads as an adult at full-body size (the 8 Dec age review did not pass). Then clothed and bare are the same stack: one base body, clothing layers on or off, the impression layer swapped for the barbell sprite at the same anchor, the head pasted. Every non-clothing pixel would then be identical between the two. No base body art exists yet. |
| Piercing full pass (#34) | Also outputs the kit (sprites, pivots, kit entries), adds the shirt impression on clothed views, absorbs the open ear/navel/strand defects, and must pass the checker on every copy. Drop the v2 views and the nude set from its list (shelved / none exists). |
| Phone rig | Already plate-based (body, 13 face plates, closed-eye plates, 6 mouths, hair front, irises), so no code change now. `body.jpg` is the same 1664 x 2496 frame as the canon front and today its chest matches the OG front within 1.7 levels (mean), so the front anchors apply as they are; re-check once both are flattened. Later: depth-based parallax for accessories. |
| Venice / prompts | Step 6 rules. The cost logger leaves out the clothed-edit tool's surcharge of about $0.0102 per input image (it undercounted route C: $1.077 logged vs about $1.40 published); its owner should add it. |

## 5. Costs

- **This study:** route A $0.051, route B $0, route C about $1.40 at published prices, both judges $0, this write-up $0.
  Total about **$1.45** of the $4 cap. No pod or GPU time.
- **Adoption, steps 0-8:** $0 image-model spend; about 3-4 agent-days (anchor table 0.5 day, view splits 0.5-1 day,
  kit output on the piercing pass about 0.5 day, impression 1-2 h, checker 1 day, rig wiring 0.5-1 day later).
  Optional warps of the existing side/back views: 1-2 more days.
- **Later, optional:** about 1 agent-day plus 2-3 pod hours (about $5-10) for a custom-trained model with pose guidance.

## 6. Risks

- Hand-tuned masks (about 1 h per view) can mis-split hair, liner and fringe edges. Mitigation: the recomposite gate.
- Assets go stale when the base changes; this already happened twice (v2 face shelved, chest flattened). Store edits as
  procedures (displacement fields, shading layers, anchor rules) and key every asset to its base file's checksum.
- Pasted sprites can look pasted (the stamped profile stud lost its rim light). Re-light per view.
- The global anchor rows don't match today's side and back art (26-50 px off on the head); stamping must use local frames.
- A checker tuned badly gives false passes on 5-20 px items. Tune it on known-good canon and the 15 known-bad outputs.
- Layers protect only what is already approved; every new pose or outfit still starts with a model or an artist.
- Two sources of numbers (HIM_DETAILS text and the anchor table) can disagree; the anchor table should own the numbers.
- Bare-skin layers are shown once his art reads as an adult at full-body size (age review, 8 Dec).

## 7. What stays unsolved

- Cross-view geometry already in the art: heads about 12 / 34 / 50 px higher than the front (his-left / his-right /
  back), choker 14-36 px, back ears drawn 30-40 px closer together, his-left wrist 121 px lower, profile face 10-15%
  longer than the front, boot collars 15-26 px.
- New views and poses, hands (text prompts had no effect on hands, 5 of 5), and hair volume.
- A body under the clothes (gated; none exists).
- The impression cannot be seen at full-figure size; that is intended, but it means a user check at 1x and 2x.
- The anchor proxy gets 3 head visibility calls wrong (brow bar in his-left; the far lip stud in each profile); side
  tags are used there instead.
- Until the piercing pass runs: the 3 ear defects, the his-right navel skull, the strand path and the rig's grin canines.

## 8. Claims that did not hold up

- **A, "fix once, applies to both":** holds across the two face versions (chest rows identical) but **not** for the flat
  chest: the print-bend layer copies old print pixels and ghosts the moved E (822 px off by more than 8 levels, against
  500 on its own base). The placement came from bust mounds that no longer exist.
- **A, "the impression reads as asked":** only partly. At 1x and 0.5x all three strengths are near-invisible; the
  his-right point reads as a swollen print stroke; only the his-left point reads as a ridge, and only zoomed in.
- **A, "the profile lip-stud mismatch is fixed / the pair now mirrors":** shown only on the shelved v2 profile. The OG
  profile is a different drawing at the mouth (1,862 px off by more than 8 levels in the mouth box) and its studs were
  already correct. The 0.55 rule is a symmetrising choice that does not follow the front's asymmetric studs, and the
  stamped sprite lost the profile's rim light.
- **A, "accessories exist as one exact source":** they do, but for the shelved v2 face, and as flat pieces the
  piercing pass will replace. Not adoptable as they are.
- **B, "ear pieces land within 2 px in both directions":** rests on 2 independent comparisons (the two directions are
  one mirrored number), one of which pairs two different piercings, horizontal axis only. On the back view the anchors
  miss by 27-42 px across and 50-53 px down; with the proxy alone, by 53-105 px.
- **B, "places every small item in every view":** not on existing art; on his-right the anchors fall 26-50 px below
  the drawn ear and mouth.
- **B, "rebuilds in about 2 minutes on new art":** the carved body rebuilds (123 s measured on the flat-chest views),
  but every recommended anchor is a hard-coded hand pick, so the anchor table came out unchanged; its nipple depth now
  sits 54-72 px in front of the flat-chest profile outline.
- **C, "models never remove a small wrong item":** true for the clothed-edit tool (kept it 11/11); the head re-render
  tool removed it in 2 of 4, but broke those images (drips, oversized balls).
- **C, "single-image edits are pixel-exact outside the box":** the framing is exact, but "0.0% changed" is at a
  24-level threshold; the mean change outside the mouth is 0.92 levels. A mask-only composite is still required.
- **C, "Venice cannot use a custom-trained add-on model":** plausible, but the saved docs don't show it.

## 9. Files

- Write-up: `S/layers/RECOMMENDATION.md` (this), `S/layers/IMPRESSION_SPEC.md`, `S/layers/FOR_THE_USER.md`,
  `S/layers/SHEET_for_user.jpg` (built by `S/layers/writeup/make_sheet.py`).
- Audit: `S/layers/audit/DRIFT_AUDIT.md`, `S/layers/audit/crops/`.
- Route A: `S/layers/A_layers2d/` (`layers/manifest.json`, `proof/PROOF.json`, `kit/kit.json`,
  `kit/demo/vampire_stamp_before_after.png`, `impression/IMPRESSION.json`, `tools/`).
- Route B: `S/layers/B_proxy3d/` (`anchors.json`, `error_table.md`, `overlays/`, `work/run_all.sh`).
- Route C: `S/layers/C_modelside/` (`tests/A_bites_fix_hisright/measure_A.json`, `tests/costs.csv`, `work/measure_A.py`).
- Judges' checks: `S/layers/judge_work/` (`chest_1x.png`, `flat_apply_4x.png`, `stamp_6x.png`),
  `S/layers/judge_practical/` (`recomp.py`, `imp_check.py`, `b_rerun/`).
