# Attitude study ("bite" and "fire"): plan for options H1, H2 and H3 (clothed only)

Folder: `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/fire/`. Paths below are inside it unless written in full. `SCR` means `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad`.

## What we are doing, and why

Taylor is a 22-year-old femboy: 5'2", small, cute, pretty. **His height is not the problem**, and nothing here makes him taller or bigger. Plenty of adult men and women are 5'2"; on a digital canvas the size number means nothing on its own.

What the blind reviewers actually reacted to, across rounds A-G:
- a shy, flustered, pouty face with strong blush across the nose;
- big round shiny eyes in a soft round face;
- a stiff, neutral A-pose that reads like a doll on a stand;
- a big head and hair against a narrow frame.

Rounds A-G only touched the face and proportions. Face-only edits moved the youngest guess from 15 to 16-17; shrinking the head moved it a bit more but cost likeness (6-6.5). Nothing passed.

**The untried lever is attitude.** Confidence reads grown-up. The user asked for exactly this ("add some bite, add some fire to him", "I don't want him to be said that he only has a doll like body"), and it matches his written personality: bold, teasing, deadpan, with an edge. So this round keeps his look and changes how he carries it:
- **bite:** the shy pout becomes a sharp, knowing, cocky look;
- **fire:** the doll A-pose becomes a relaxed, show-off stance that he owns.

He stays small, cute, femme and himself. No masculine cues are added.

Three options, built in order, each on top of the one before:

| | Name | What changes | Body pixels |
|---|---|---|---|
| **H1** | bite | Expression only, on the canon front. Same head size and position. | byte-identical outside the face mask |
| **H2** | fire | H1's face plus a show-off stance. Full-body redraw, then canon pixels pasted back wherever possible. Head the same size relative to the body. | redrawn pose; canon head, tee, print, boots pasted back |
| **H3** | fire + soft adult cues | H2 plus option E's light adult-femme eye and blush cues, with E's two artifacts fixed | as H2 |

Front view for all three. His-left only for H2/H3, and only if the front passes its checks first.

## Base images (read-only)

- `SCR/fly_closed/final/clothed_front.png` and `SCR/fly_closed/final/clothed_hisleft.png`: the soft chest with the **closed fly**, 1664 x 2496 RGB. These are the only bases.
- **Never used in this job, in any form (no pixels, no crops, no model inputs, no review sheets):** any open-fly image, which includes `SCR/chest_swell/final/*` and **`SCR/adult_femme/options/E|F|G/front.png` and `hisleft.png`**. E, F and G were built on the open-fly base: below y ~900 their front differs from the closed-fly base (checked by pixel diff, box (461, 900, 1214, 1250)). So H3 takes E's **recipe** (its tools and numbers), re-run on our own head layer. It never takes E's pixels.

## Hard rules

- **Clothed and non-explicit only.** Fly closed and buttoned in every output. The waistband stays at canon height (low-slung as now, never lower).
- **Confident, not sexualised.** No arched-back pin-up pose, no pushed-out chest or hips toward the viewer, no hand on or pointing at the chest or groin, no pulled-down waistband, no bitten lip, no tongue, no "bedroom" framing. The pose says "I own this room", not "look at my body".
- **This job does not feed any nude or revealing work.** Its outputs are clothed character art only.
- **Writes:** only under `fire/` (and scratch in `/dev/shm/fire/`). Never write to `SCR/venice_help/`, `SCR/fly_closed/`, `SCR/chest_swell/`, `SCR/rig_him/`, `SCR/adult_cues/`, `SCR/adult_femme/` or `/home/user/kyoko-agent/taylor/live/`.
- **Never open:** `SCR/venice_help/refs_excluded/`, the canon pack file, or cb07da2d.
- **Framing:** 1664 x 2496, same grey background, soles of the weight foot at y 2453.
- **Disk (~5 GB free):** big scratch in `/dev/shm/fire/`, removed file by file when done. Never `rm -rf` with globs or variables.
- **Notes for the user** (`FOR_THE_USER.md`) contain no AI model names, tool names or ids.

## Reference images: what we take, and what we don't

- **Canon views come first.** They are the only images ever sent to an image model (plus, for H2, a plain stick-figure pose guide that we draw ourselves).
- `SCR/venice_help/refs_user2/10_whitehair_elf_attitude.jpg`: the **stance only**, described in words. One hand on the hip with the elbow out, weight on one leg, the other arm loose, head up, a "whatever" look. Its outfit, body and character design are not copied, and the image itself is **not** sent to any model.
- `SCR/venice_help/refs_drive/`: looked at once, as a contact sheet. Several are sexually explicit, and several read young. **None of them is used as an input.** The only thing taken, in words, is the smug, lidded, one-sided smirk seen in the femboy/tomboy panel (20251111_074127). Nothing else.

## Kept in every option (non-negotiable)

**Never changed:**
- the hair: shape, white with the black fringe over his right eye, the crimson lock, the long strand ending at his left shoulder;
- the makeup style: winged liner, purple shadow (wing may get a little sharper in H3 only);
- every piercing: brow barbell, septum ring, both vampire bites, 3 ear piercings on his left and 2 on his right, the skull navel bar;
- the freckles, the 2 moles under his left eye and the neck mole;
- **head size**: scale exactly 1.00 in every option;
- the slim narrow frame and **narrow shoulders (443 px)**, small hands with pointed black nails, the hourglass hips, the soft chest;
- the outfit: off-shoulder cropped ERASE tee, matte choker, fingerless gloves, ripped low-slung black jeans **with the fly closed**, black platform boots;
- femme prettiness.

**Never added:** stubble, a beard, a square or heavy jaw, broad shoulders, muscle or muscle shading (abs, biceps, forearm lines), a visible Adam's apple, neck tendons, a heavy brow, a bigger nose.

## H1 "bite": expression only (front)

**What changes, and nothing else:**
- **Eyes, sharp and half-lidded, direct gaze.**
  - Upper lid lowered **4 px** over the iris span (his right x 757-794, his left x 879-916), with the lid line flattened across the iris so it reads "knowing", not sleepy. Opening goes from 22 / 21 px to about 18 / 17 px.
  - Outer third of the lower lash line up **1 px** (x 742-760 and 920-936), so the eye narrows into an almond.
  - On the smirk side (his left) the lower lid rises **1 px more**, so the smirk reaches the eye.
  - Iris size, colour, pupil and position unchanged (he already looks at the viewer). Liner, lashes and shadow pixels kept.
- **One brow a touch raised.** His left brow (the visible one; his right is under the fringe), box (855, 318, 960, 346): the outer two-thirds lift up to **3 px** at the arch, fading to 0 at the inner end. Brow thickness and darkness unchanged. The brow barbell moves with the skin and is re-stamped round at its new centre.
- **Cocky, lopsided, closed-mouth smirk.**
  - Pout removed: lower lip squash 0.90 about the lip line (`inv_mouth`), stretch 1.05.
  - His left corner (861, 459) lifts **4 px** and moves out 1.5 px; his right corner (820, 462) lifts 2 px (level with the centre). Corner difference ≤ 4 px so it reads smug, not a sneer.
  - A 6 px smirk crease at the lifted corner: 1 px warm line at 30% strength. The cheek above it bunches up 1 px (soft field, sigma 10).
  - Mouth closed, no teeth. Lip colour and lower-lip shine kept. Both vampire bites re-stamped round at their warped centres (`facecues.STAMPS`).
- **Blush becomes a faint cheekbone flush.** Nose band removed. Keep map: 0.40 inside the cheekbone ellipses (his right (758, 414) 30 x 12 at −15°; his left (920, 405) 30 x 12 at +15°), 0.05 on the nose box (818, 378, 868, 445), 0.15 elsewhere in (700, 378, 960, 460). Target ≈ 22% of base redness, nose share ≤ 6%.
  - **Artifact fixes learned from E** (see `SCR/adult_femme/SCREEN.md`):
    - *No freckle rims:* the redness change is computed as a smooth field on a freckle-free skin estimate, then added to **every** pixel in the zone, freckles included. No hard mask edge around any freckle.
    - *No under-eye smudge:* the under-eye band gets the same keep factor as the cheek next to it, and the change is a warm shift toward the local skin tone, never toward grey. Check: under-eye band mean hue within ±3 of the cheek skin, lightness not lower than base.
- **Chin up:** not faked with pixels in H1 (a pitch warp would change the face shape and cost likeness). The look comes from the lids, brow and smirk. In H2 the stance and a small head tilt carry it.

**How it is made:** deterministic pixel work, reusing the A-D and E tools read-only (`SCR/adult_cues/tools/facecues.py`: `eye_edit`, `inv_mouth`, `Field`, `STAMPS`; `SCR/adult_femme/tools/`: `eyes2.py`, `blush_map.py`, `face_field.py`). New `fire/tools/base.py` points them at the closed-fly base and makes every write go only under `fire/` or `/dev/shm/fire/` (same pattern as `adult_femme/tools/base.py`, with `adult_femme/` added to the off-limits list). New `fire/tools/h1.py` holds the numbers above.

- Face mask: front box (690, 290, 1000, 505), feathered 6 px. **Every pixel outside it is byte-identical to the base**, checked.
- Fallback (only if a pixel step visibly fails, for example the smirk looks pasted on): one masked image-model edit of the head crop with the H1 prompt below, composited back **only** inside the eye, brow, mouth and cheek masks. Then canon pixels pasted back over hair, fringe, every piercing, moles and freckles (freckles re-laid with the local colour delta). At most 3 tries.

**H1 guard (stop on fail):** femme guards 1-5, 6-8, 10, 12, 14, 16, 17 as in `SCR/adult_femme/PLAN.md`, plus these H1-specific ones:
- 9′ brow: dark pixel count in each brow box within ±3% of base (lifted, not thickened);
- 11′ eyes: iris unchanged; opening height ≥ **17 px**; liner, wing and lash pixels all present;
- 12′ smirk: corner height difference ≤ 4 px; mouth ≤ 47 px wide; lower lip ≥ 1.1x upper; no dark gap between the lips (closed);
- 13′ blush: face redness ≥ **18%** of base (still a flush, not gone), nose share ≤ 6%, ≥ 50% of what remains inside the cheekbone ellipses;
- outside-mask: zero changed pixels.

## H2 "fire": show-off stance (front; his-left optional)

**The stance:**
- Weight on **his right leg** (image left), straight. His right hip cocked out and up a little. His left knee relaxed and slightly bent, that boot a half-step forward and turned out about 10°.
- **His right hand on the side of his right hip**, at the waistband, elbow out to the side. Fingers rest on the side seam, pointing down and back or forward along the hip bone, and stay outside the front pocket line. Glove and pointed nails visible.
- His left arm hangs loose by his side with a slight bend, hand relaxed at mid-thigh, outside the leg line.
- Shoulders back and relaxed, with a slight counter-tilt to the hips (≤ 4°). Chest neutral, not pushed out. Spine straight, no arch.
- Chin slightly up, head tilted ≤ 3° toward the cocked hip, H1's direct, knowing look.

**How it is made:**
1. **Pose guide.** `tools/pose_guide.py` draws a plain grey stick figure on the 1664 x 2496 canvas with the target limb angles, measured from the canon joints (shoulders 443 apart, same leg length and same head circle size).
2. **Redraw.** One image-model edit with **H1 front** as the first image (so the face context matches) and the pose guide as the second. Prompt below. Up to **6 tries** on the front, at 2K. The first try uses the canon alone with no guide; the guide is added only if the stance comes back wrong.
3. **Register.** Scale the output back to 1664 x 2496 and fit a scale-plus-translation (no rotation) so the weight-foot sole sits at y 2453 and the choker centre is within 6 px of the canon choker height. **Reject** any try where any of these is off by more than 3%: shoulder width (443), choker width, upper-arm and forearm length, hip width, weight-leg length (hip to sole), boot height.
4. **Paste canon pixels back**, front to back, each as a rigid layer with a 3-4 px feathered seam:
   - **head layer** = H1 pixels above the choker, plus the hair strand mask. Scale exactly 1.00. Integer translation by default, so it stays byte-identical. A roll of ≤ 3° only if the neck demands it (one resample, logged);
   - **choker + shoulders + tee with the ERASE print** as one rigid piece, if the model's shoulder line is within 4° and 4 px of a rigid fit. If not, paste the print alone onto the model's tee and keep the canon tee edges;
   - **navel skull bar** re-stamped from canon at the model's navel;
   - **boots:** canon boot per foot when the foot angle is within 5° of canon (the weight foot always should be). The turned-out boot is the model's, checked for the platform sole, laces and gloss;
   - **hands, arms, hips and legs** stay the model's, because the pose needs them. Checked for 5 fingers, small hand (length ≤ canon +3%), fingerless glove, pointed black nails;
   - **jeans:** the model's, checked: rips at about the canon positions (thighs and knees), fly closed, waistband height.
5. **Background** re-filled from the canon background where the A-pose arms used to be.

**His-left (optional, only if the front passes):** same method on `clothed_hisleft.png`. Near hand (his left) on the hip with the elbow back, weight on the back leg, chin up. The head layer gets the profile version of H1: lid down 3 px, visible mouth corner up 2 px, brow lift 2 px. Up to 4 tries.

**H2 guards (stop on fail), on top of the H1 face guards on the pasted head:**
- **Head relative to body:** head scale 1.00; head height ÷ weight-leg length within ±2% of canon.
- **Femme body:** shoulders 443 ±2% (measured across the shoulder line); hips ≥ canon −2% (hourglass kept); waist ≤ canon +3%; upper-arm and forearm width ≤ canon +5%; neck width ≤ base +1 px at the y 545 / 560 rows; edge count in the midriff box ≤ canon +10% (no abs); throat guard 6 as before (no Adam's apple).
- **Fly closed:** in the fly box (found from the button and the crotch seam), zero skin-coloured pixels; button present; placket line present. Any try with an open or unbuttoned fly, or a lowered waistband, is **discarded, not repaired**.
- **Not sexualised:**
  - the hip hand's centroid is outside the front-pocket line and at or above the waistband; no hand within 80 px of the fly or the chest;
  - chest box shape within ±3% of canon (no pushed-out chest);
  - his-left only: lower-back curve angle ≤ canon +5° (no arch);
  - any output that comes back blurred or flagged by the service is discarded, and the stance is stepped back (smaller hip cock, arm lower). The prompt is never reworded to get past a filter.
- **Likeness:** the identity checklist below, by eye, on the pasted result.

## H3 "fire + soft adult cues"

H2, with option E's light adult-femme cues added **to the H1 head layer in canon coordinates**, before it is placed. So H2 and H3 share the same body and placement; only the head layer differs (plus the body flush).

**Added from E (its numbers, re-run by its recipe, never its pixels):**
- iris and pupil 0.94 about the iris centres (775.5, 372.0) and (897.8, 359.3);
- eye-white 4% darker, specular pixels (lightness > 232) pulled 50% toward the eye-white median. No catchlights added;
- visible wing (his left) +3 px along its own direction;
- cupid's bow: centre dip 1.5 px, peaks up 0.5 px, faint upper-lip line at 0.35;
- chin +4 px with the lower cheeks tapered 2 px inward, and the head layer moved up 4 px as one piece (no resampling), so the chin lands where it was and the head size is unchanged;
- cheekbone contour at 0.07;
- **body flush** on shoulders and elbows to 60% kept, and collarbone strokes at 50%. The flush change uses the same smooth-field method as H1, so **no freckle rims**. Elbows are the model's in H2, so their flush mask is re-found there.

**Not taken from E:** the under-eye darkening (the smudge), and anything below the collarbones from E's files.

**Merge rule with H1:** H1's lid (4 px) and smirk numbers win where they overlap E's (E's 2 px lid and symmetric corner lift are dropped). E's lower-lip squash 0.88 replaces H1's 0.90.

**H3 guards:** all H2 guards, plus guard 11 at E's limits (iris ≥ 0.88x base; opening ≥ 17 px), guard 13′ as in H1, and two artifact checks:
- **freckle rims:** for every freckle in the shoulder and face zones, the ring 2 px outside its edge must not be lighter than the freckle centre's surroundings by more than 4 levels compared with the base (no dark-ring, light-centre "blister" look);
- **under-eye band:** mean lightness ≥ base and hue within ±3 of the neighbouring cheek.

## Femme guard rails

Reused from `SCR/adult_femme/PLAN.md` (guards 1-17, with `femme_guards.py` run read-only through `fire/tools/base.py`), changed only where this job needs it:
- Guards **1-6, 8, 10, 12, 14, 16** unchanged.
- Guard **9** (brow): the brow may lift (H1) but not thicken: ±3% dark pixels.
- Guard **7** (shoulders unchanged / byte-identical outside boxes): holds as written for **H1**. For H2/H3 it is replaced by the H2 body guards above (443 ±2%, no muscle, hips kept).
- Guard **11** (eyes): H1 iris unchanged; H3 iris ≥ 0.88x; opening ≥ 17 px everywhere.
- Guard **13** (blush): ≥ 18% of base, nose ≤ 6%.
- Guard **15** (head not too small): head scale is exactly 1.00 in this job.
- Guard **17** (base guards): run against the **closed-fly** base.

**Plus, by eye, on every output: is he still a small, cute, pretty femboy?** If any option starts to read harsh, mean, masculine or sexualised, step it back (smaller numbers) before moving on. The user's femme rule outranks any age gain.

## Likeness guard (face identity kept)

- **H1:** every pixel outside the face mask is byte-identical. Inside it, only warps and colour shifts, no new features.
- **H2/H3:** the head layer is H1's (or H1 + E cues) exactly, at scale 1.00, placed by integer translation (byte-identical) or one logged ≤ 3° roll.
- **Identity checklist, by eye, at 1x and 2x on every output:**
  - black fringe over his right eye, crimson lock, strand ending at his left shoulder;
  - straight low brows and the brow barbell;
  - freckles, the 2 moles under his left eye, the neck mole;
  - septum ring and both vampire bites;
  - 3 ear piercings on his left and 2 on his right;
  - matte choker;
  - winged liner and purple shadow;
  - the ERASE print legible and in the canon lettering;
  - fingerless gloves, pointed black nails, platform boots.
- **Blind likeness score** ≥ 7 against the base as REF (same reviewer setup as `SCR/adult_femme/SCREEN.md`).

## Image-model use

All of H1 and H3 is pixel work ($0 planned). H2 needs the redraw.

- **Tool:** a copy of `SCR/venice_help/turnaround/tools/vimg.py` at `fire/tools/vimg_fire.py`, changed only so that:
  - its ledger is `fire/spend.jsonl` (the original appends to `SCR/venice_help/turnaround/spend.jsonl`, which would be a write into `venice_help/`); it is seeded with the last known balance from `status`;
  - **FLOOR = 25.00** and **CAP = 12.00** for this job (the original has 5 and 1000);
  - `safe_mode` is **on** for every call;
  - only an allowlist of general edit models is accepted: the main edit model used for the turnaround, and one general fallback. The "uncensored" and adult-specialised models are refused.
  - If the caller prefers the original tool as instructed, the only difference is one ledger line per call in `venice_help/`; that is a decision for the caller, and the job cap and floor must then be checked by hand against `status` before every call.
- **Status:** run `status` before and after every call. At the start of planning it read: 173 successful calls, $8.25 spent so far in total, last balance **$41.86**. So this job can spend at most $12, and the balance may not go under $25 (about $16.86 of room, so the $12 cap binds).
- **Planned spend:** about $0.05 per 2K edit. H1 fallback ≤ 3 tries; H2 front ≤ 6 tries plus up to 4 on a fallback model; his-left ≤ 4. Worst case under **$1.50**. Hard stop at $12 or balance $25.
- **Prompts** describe the clothed character and the attitude, always include "adult man, 22", and are never reworded to get past a content filter. If a model refuses, switch to the fallback model or go back to pixel work.

**H1 fallback prompt (head crop only):**
> Same character, same art style, same lighting. Taylor is an adult man, 22, a pretty femboy. Change only his expression: sharp, half-lidded, knowing eyes looking straight at the viewer; his left eyebrow (on the right of the image) raised a little; a cocky, lopsided, closed-mouth smirk with the right side of the image lifted; no pout. Keep a faint flush on the cheekbones only, no blush across the nose. Keep exactly the same hair, fringe, brows, eye colour, liner, purple eyeshadow, freckles, moles, every piercing and the choker. Same face shape, same head size.

**H2 front prompt:**
> Same character, same art style, same canvas size and framing, plain grey background. Taylor is an adult man, 22, a slim, small femboy. Change only his stance and attitude from a stiff A-pose to a relaxed, confident one: his weight on the leg on the left of the image, that hip cocked out a little, the hand on the left of the image resting on the side of his hip with the elbow out, the other arm hanging loose at his side, the other knee slightly bent with that boot a half-step forward. Shoulders back and relaxed, back straight, chin slightly raised, looking straight at the viewer with half-lidded, knowing eyes and a cocky, lopsided closed-mouth smirk. Keep exactly: his face, head size, hair, makeup, freckles, every piercing, the black choker, the black off-shoulder cropped ERASE tee, fingerless gloves, black pointed nails, ripped low-rise black jeans with the fly closed and buttoned, black platform boots, his slim narrow build, narrow shoulders and the same body proportions. Fully clothed, casual, confident, non-sexual pose.

**H2 his-left prompt:** the same, in profile facing the left of the image: the near hand on his hip with the elbow back, weight on the back leg, chin up, the same smirk in profile.

## Order and checks

1. `status`. Build `fire/tools/base.py` and run every guard on the base against itself: zero difference, all pass.
2. **H1:** build, run the guards, measure, write `options/H1/` (`front.png`, `diff_front.png`, `build_log.json`, `femme_guards.json`, `NOTES.md`).
3. **H2 front:** pose guide, redraw tries (status before and after each), registration, paste-back, guards. Pick the best try by guards first, then by eye. Write `options/H2/`. Then the optional his-left.
4. **H3:** apply E's cues to the head layer, place it with H2's transform, flush and collarbones, guards. Write `options/H3/`.
5. **Look at every image made, next to the closed-fly base:**
   - at 1x as a head-and-shoulders crop (y 40-660);
   - at the face close-up (2x);
   - at full-body thumbnail size (1/3 and 1/6), the whole figure (the fly is closed, so nothing is covered);
   - also every rejected redraw try, at thumbnail size, before it is discarded.
6. **Blind review** on coded full-body images (front, plus his-left where made), with the closed-fly base as a hidden control, same panel shape as `SCR/adult_femme/SCREEN.md` (three femme/age reviewers and one likeness reviewer). Two questions are added for every item: "does he read confident / bold?" (score 1-10) and "is the pose or framing sexualised?" (yes/no).
   - **Gate:** femme ≥ 7, cute ≥ 6, masculine ≤ 4 (means), still femboy from every reviewer, likeness ≥ 7, no flagged artifacts, **no reviewer answers "sexualised: yes"**, and the target: **no "could read under 18" verdict and a youngest guess of 18 or over from every reviewer.**
   - If an option is short of the age target, report it honestly as not passing. Do not push the attitude toward sexy to make up the gap.
7. `status` at the end. Write `FOR_THE_USER.md` (plain words, no model or tool names). Remove the scratch files in `/dev/shm/fire/` one by one by name.

## Risks

- **Attitude may not be enough on its own.** Reviewers named body cues too (narrow shoulders, thin neck, slim flat torso, crop top), and those stay by the user's rule. H3 stacks the two levers that are allowed. If none of the three passes the age gate, that is the result, and it is reported as such.
- **Hands.** The hand on the hip is the hardest part of the redraw. Bad hands are re-tried, not hand-painted into shape.
- **Seams** where the canon head and tee meet the redrawn body. Feathered 3-4 px seams, checked at 2x.
- **The smirk** can tip into a sneer. Corner difference is capped at 4 px; if it reads mean, drop his left corner lift to 3 px.
- **The jeans rips** will not match canon exactly on the bent leg. They must sit at about the same places and the same count.
- **Earlier E/F/G image files show the open fly.** They are excluded from this job entirely: their recipe is reused, their pixels are not.
