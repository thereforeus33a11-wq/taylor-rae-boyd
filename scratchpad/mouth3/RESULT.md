# Taylor's mouth, round 3: result

**Why this round:** the user: "Lets change the mouth as we said we were going to. use the mouth images as reference." The goal is a mouth true to who he is (smug, bitchy, cocky, flirty, never shy) that also helps him read early 20s. The user hopes for 21 and would settle for 20. Earlier: "You can widen his mouth. Doesnt have to be small. If its more in like with who and how he is, go with that."

**Recommendation:** **R1E "Sly smirk + smiling eyes"**, with **R2 "Wide smile"** as the runner-up. R1E fits who he is best. R2 helped the age read most. This is a real trade-off, and it is set out in §5.

**Spend: $0.00.** Everything was hand-painted or pixel-warped, with no image-model calls. `spend.jsonl` has three $0 records: the study, the build and the fix pass.

**Nothing is canon yet.** The head is **not** levelled in any option; another job straightens his head afterwards and carries the picked mouth with it.

---

## 1. Method

- **Base:** `scratchpad/fly_closed/final/clothed_front.png`, 1664 x 2496, front A-pose, clothed, fly closed. Every option has the same size and mode.
- **Study:** `STUDY.md` measured the user's 8 mouth references (01-03 and 05-09; 04 was left out on purpose) for mouth mechanics only: width against the eyes and the face, how high the corners go, how teeth are drawn, and what the eyes do. The references were never fed to an image model, and no character's design, face, hair or style was copied.
- **What the references share:** teeth showing, lips parted, wide, corners pulled up and out, often one side higher. Teeth are drawn as one soft band, never tiles. Heavy lids, with the lower lids pushed up by the cheeks.
- **On him** that became mouths **64-74 px wide** (the base is 42), with the corners **5-10 px** above the level line and one side 3-6 px higher.
- **Build** (`tools/build3.py`, settings in `tools/tune.json`):
  1. The old lips and both vampire bites were lifted out and refilled with matching skin and grain.
  2. His own lip pixels were remapped into each new shape, so there is no lipstick. The lip cores stay within ΔE 2.04 of his own (limit 3).
  3. The teeth are one soft off-white band coloured from his eye whites. There are no tooth outlines, no tiles and no dark line under the band. No tooth pixel has a channel above 237.
  4. The lip line was repainted in his own style: pale tips, two dark strokes from the corners and a lighter centre.
  5. The black ball studs were cut with their halos and moved by whole pixels with the corners.
  6. Everything was composited inside the mouth mask, and his original pixels were pasted back everywhere outside it.
- **R1E** (`tools/eyes_r1e.py`): R1's mouth, pixel for pixel, plus a vertical slide of both eyelids painted at 4x. Upper lids down 2.5 px, lower lids up 2.6 px (his right) and 3.0 px (his left), fading to 0 at the corners. The iris, pupil and eye whites do not move. No crease or smile line was added.
- **Passes:** first build, then two checker reviews, then a fix pass that applied **every** checker fix to R1-R4 and added R1E. Each previous version is kept beside it as `*_prefix.*`.

## 2. The options and where they come from

| Code | Plain name | What it is | Refs | Width | Corners above level (his right / his left) | Bites (his right / his left) |
|---|---|---|---|---|---|---|
| Now | Now | Small, closed, corners slightly down | | 42 | 0 / -1.4 | (823.2,471.8) / (856.8,469.0) |
| M1 | Small smirk (last round) | Closed, lopsided half-smile | 01 (round 1) | 45.5 | +1.06 / +5.28 | as now |
| **R1** | **Sly smirk** | Closed on his right, parted on his left (smirk side) over soft clenched teeth. Smirk corner pulled up and out. | 03, 06, 08 | 68 (67 measured) | +1.95 / +8.92 | (815.2,471.8) / (872.8,466.0) |
| **R2** | **Wide smile** | Wide, lips parted on a soft lens of clenched teeth, both corners up, his left clearly higher | 01 | 74 (73) | +2.99 / +9.02 | (809.2,471.8) / (871.8,466.0) |
| **R3** | **Sneer** | Upper lip lifted off the teeth on his left in one smooth arch, with one small pointed canine. His right half closed. | 09, a touch of 06 | 64 (63) | +2.04 / +6.52 | (818.2,471.8) / (871.8,466.0) |
| **R4** | **Taunting grin** | Lips a little open, the upper teeth showing with two small soft canines, both corners up | 05, 02 (toned down) | 70 (69) | +3.48 / +7.52 | (811.2,472.8) / (870.8,467.0) |
| **R1E** | **Sly smirk + smiling eyes** | R1's mouth, plus heavier upper lids and lower lids pushed up by the cheeks | eyes from 01, 03, 06 | as R1 | as R1 | as R1 |

Ref 07 (flat, unimpressed mouth) was not used for a resting mouth. It feeds the planned deadpan expression, E2 (§7).

**Measured checks after the fix pass** (`work/checks.json`, each option's `NOTES.md`):

| Check | R1 | R2 | R3 | R4 | R1E |
|---|---|---|---|---|---|
| Changed px; box | 1750; x 809-882, y 445-478 | 1865; x 803-882, y 445-478 | 1615; x 812-880, y 447-478 | 1854; x 805-880, y 447-478 | R1 + 4,564 eye px in x 739-931, y 340-409 |
| Jaw and chin outline px changed | 0 | 0 | 0 | 0 | 0 |
| Px changed under the ring above y 446 | 0 | 0 | 0 | 0 | 0 |
| Upper-lip top under the ring (≥ 449.3) | 451 | 451 | 451 | 451 | 451 |
| Lower-lip bottom (≤ 472) | 470 | 470 | 470 | 471 | 470 |
| Upper / lower lip core ΔE | 1.0 / 1.62 | 1.07 / 2.04 | 1.0 / 1.62 | 1.07 / 1.47 | as R1 |
| Brightest tooth channel | 236 | 236 | 236 | 236 | 236 |

**Departures from `STUDY.md`** (each one is written up in that option's `NOTES.md`):
- **First build, R3:** the sneer arch was raised up to 1.0 px and a dark wedge was added at the lifted end, as in ref 09.
- **First build, R4:** the lower lip reached y 473, past the 472 rule. The fix pass pulled it back to 471.6.
- **Fix pass:** every option's geometry was changed by the checkers' fixes (`geo` overrides in `tools/tune.json`):
  - R2's right corner was dropped from v +6 to v +3.
  - R3's right corner was lifted to v +2, and its hump was flattened.
  - R1's right corner was lifted to v +1.95.
- **R2e** (R2 with smiling eyes, `STUDY.md` §4.5) was **not built**. R1E was built instead, on the checkers' suggestion for R1.

## 3. Checkers (two, scores out of 10)

**Both checkers reviewed the first-build versions, before the fix pass.** Every fix they listed was then applied, and R1E did not exist yet. Their scores describe the earlier versions. The readers in §4 saw the final ones.

| Option | Checker | still him | fits who he is | matches refs | shy/sulky | femme | masculine | teeth ok | bites ok |
|---|---|---|---|---|---|---|---|---|---|
| R1 Sly smirk | 1 | 9 | 8.5 | 8 | 1 | 8 | 1 | yes | yes |
| | 2 | 9 | 9 | 8 | 2 | 9 | 1 | yes | yes |
| R2 Wide smile | 1 | 8 | 7 | 8 | 0.5 | 8 | 1.5 | yes | yes |
| | 2 | 8 | 8 | 9 | 0 | 8 | 1 | yes | yes |
| R3 Sneer | 1 | 8 | 7.5 | 6.5 | 3 | 7 | 1.5 | yes | yes |
| | 2 | 8 | 7 | 6 | 4 | 7 | 1 | yes | yes |
| R4 Taunting grin | 1 | 7.5 | 7.5 | 7 | 0.5 | 7 | 2 | **no** | yes |
| | 2 | 8 | 7 | 7 | 1 | 8 | 1 | yes | yes |

**Checker 1: best R1, runner-up R2.** R1 is the most clearly still him and closest to who he is, with the fewest craft problems. R2 read warmer and sweeter than bitchy, with a tall, bright teeth band. R4 failed the teeth rule: a dark interior framed a 2 px sliver as an outlined strip.

**Checker 2: best R2, runner-up R1.** R2 was the only option that killed the sulky read at every size, including the full-body thumbnail. It also read older than the small pout. R1's teeth were a 2-3 px sliver that vanished at thumbnail size, and its full lower lip on his right kept a faint pout. R3 read as a wince at small sizes and suits an expression sheet better than the everyday mouth.

**What the fix pass changed in answer:**
- **R1:** taller teeth on the smirk half, a slimmer right lower lip, a lifted right corner, and a curved closed line.
- **R2:** a lens of teeth at most about 3 px tall with toned ends, a more lopsided right corner (v +3), and a lighter line over the teeth.
- **R3:** the hump flattened, a smooth arch, one soft canine, and the right corner lifted.
- **R4:** a 1 px soft interior, a 3-4 px teeth band, 3 px soft canines with no dark strokes, and the lower lip back to 471.6.

## 4. Readers (5 readers, the final versions)

**Setup:**
- Each reader saw the same 7 face crops (Now, M1 and R1-R4, R1E) together, under random codes. A pixel check confirms they were the final files.
- The codes were decoded afterwards with `work/vibe_key.json`.
- The readers knew the goal was an early-20s look; their notes say so.
- The scores are relative within the set.

**Mean scores out of 10:**

| Item | confident | smug | bitchy | flirty | playful | shy | sulky | femme | masculine |
|---|---|---|---|---|---|---|---|---|---|
| Now | 3.8 | 1.6 | **5.2** | 1.0 | 0.2 | 3.2 | **7.8** | 6.6 | 2.8 |
| Small smirk (M1) | 5.6 | 4.2 | 4.8 | 2.4 | 1.6 | 2.4 | 4.4 | 6.6 | 3.0 |
| R1 Sly smirk | 7.0 | 7.2 | 3.6 | 5.8 | 6.4 | 1.4 | 0.4 | 6.4 | 3.2 |
| R2 Wide smile | 7.6 | 6.2 | 2.6 | 5.0 | 6.6 | 1.0 | **0.0** | 5.4 | 4.0 |
| R3 Sneer | 6.6 | 7.0 | 3.8 | 5.6 | 6.4 | 1.6 | 0.8 | 6.4 | 3.0 |
| R4 Taunting grin | **7.8** | 6.6 | 3.2 | 5.2 | **7.8** | **0.6** | **0.0** | 5.4 | **4.2** |
| **R1E** Sly smirk + smiling eyes | 7.2 | **7.6** | 4.2 | **6.2** | 5.8 | 1.0 | 0.8 | 6.4 | 3.2 |

**Readers' words:**
- **Now:** "flat, guarded, pouty", "flat unimpressed pout", "pouty, sullen frown", "sullen, guarded, pouty", "pouty sulky frown".
- **M1:** "cool, subdued, aloof", "subtle lopsided smirk", "cool, guarded, neutral", "faint closed-lip smirk", "blank unimpressed stare".
- **R1:** "soft smug smile", "sly closed smirk", "teasing asymmetric smirk", "crooked mischievous grin", "lopsided knowing smirk".
- **R2:** "broad cheeky grin", "wide confident grin", "closed-lip confident smirk", "easy relaxed smile", "easy amused grin". Vibes include "friendly mischief", "warm smile that still has a bit of attitude".
- **R3:** "lopsided knowing smirk", "teasing parted smirk", "sly lopsided smirk", "subtle teasing smirk", "teasing lip bite".
- **R4:** "sly, toothy grin", "toothy mischievous grin", "open teasing grin", "confident toothy grin", "wide fanged grin".
- **R1E:** "sultry lazy smirk", "sly closed smirk", "teasing asymmetric smirk", "sly lopsided smirk", "sly closed smirk". One reader: "the most flirtatious of the set".

**What readers said about age** (the user's goal is early 20s, ideally 21):

| Item | Readers' age notes |
|---|---|
| Now | "the youngest in the set, around 17-19". "More late teens than 21." "Makes the face read younger than early 20s." |
| M1 | "reads young, around 18-19". "Childlike lower face." |
| R1 | "The mouth is small, so the face reads late teens, not early 20s." "Reads young and feminine." |
| R1E | "Reads younger, about late teens." Another reader: "a bit wider and more mature than J2 [Now] and helps the age read slightly." |
| R2 | "**The wider mouth helps it read older, around 20-21.**" "Helps him read older and less doll-like than the small pouty mouths." |
| R4 | "**Of the set, this wider mouth reads closest to early 20s.**" "The widest and most adult-looking mouth in the set, **though the rest of the face still reads youthful**." "The slightly more mature mouth shape of the set." |
| R3 | No age number. One reader: the full, glossy lower lip "pushes the face toward femme and slightly younger". |

**Readers also put the young read on the rest of his face**, which this job may not change: round cheeks, the short chin, big eyes and the heavy under-eye blush. No mouth alone took any reader to a clear "21".

## 5. Recommendation

**Pick: R1E, "Sly smirk + smiling eyes."**
- It is his canon "permanent smirk", and it reads as smug, flirty and knowing rather than cute.
- Among readers it scored the **smuggest (7.6)**, the **most flirty (6.2)** and the **most bitchy of the new mouths (4.2)**, with sulky 0.8 and shy 1.0.
- It stays as femme as R1 (6.4), and it is less masculine than R2 and R4.
- It answers the readers' most common complaint about R2 and R4, that "the eyes don't change, so the grin looks pasted on". The lower lids rise with the smirk, as in refs 01, 03 and 06.
- Both checkers put its mouth (R1) first or second. The fix pass then answered their two R1 notes: the teeth are taller on the smirk side, and the right lower lip is slimmer.

**Runner-up: R2, "Wide smile."**
- Checker 2's pick. It is the cleanest match to ref 01 and scored sulky 0.0.
- One reader put its age at **"around 20-21"**, the nearest to the user's target.
- It is the least bitchy (2.6), it reads "friendly"/"warm", and it is less femme (5.4) and more masculine (4.0).

**The trade-off, plainly:**
- R1E fits who he is best, but at least one reader still saw late teens.
- R2 and R4, the wider mouths, did the most for the age read, but they cost bitchiness and femme.
- If 21 matters more than the bitchy read, take R2.
- **R4** is the boldest and the most "taunting". One reader put it "closest to early 20s", but it is the least femme (5.4) and the most masculine (4.2), and two readers saw its small canines as a stray mark.
- **R3** is best kept for his app as an annoyed or bitchy expression, not as the everyday mouth.

**A middle path the user could ask for (not built):** R1E's smirk widened toward R2's 74 px, or R2 with the same smiling eyes (STUDY.md R2e). Either is about $0 of hand work.

## 6. What readers flagged as off

- **Bites near the corners:** readers said the dot touches or sits close to the corner on R1, R1E, R2, R3 and R4, mostly on the smirk side (image right). Measured skin under the lip is 3-6 px. Recheck this at 1x on the picked option, after the head is levelled.
- **R1 and R1E near-duplicates:** All 5 readers called them near-duplicates. The eye change is subtle at face-crop size. One reader noticed that the left eye's lower lid sits higher than the right's: that is the planned 3.0 vs 2.6 px smirk-side lift.
- **Upper lip faint:** on R1, R1E and R3, the upper lip looks faint on image-left (his closed right half).
- **Teeth as a strip:** on R2 and R4 the teeth read as "one flat white strip/band". On R4, two readers saw the small canine as "a stray artifact" or "a stray mark".
- **Teeth on R3:** the teeth at the corner read as "a smudge", "a glitch" or "a lip bite" to some readers.
- **Lips:** "glossy pink lips" read young or feminine to several readers. His lips are his canon dusty rose with no lipstick, so this is the user's call. The lower-lip highlight could be toned down if wanted.
- **Off-centre:** the mouth reads slightly off-centre to the right. This comes from the smirk side plus his head roll. The head-levelling job will change this read.
- **Full-body size:** at full-body thumbnail size, all the mouths are hard to tell apart (the mouth is about 70 px in a 2496 px image).

## 7. Extra expressions planned for his app (not built)

From `STUDY.md` §6:

| # | Expression | From | One line |
|---|---|---|---|
| E1 | Open laugh | 02, 05 | Wide open mouth with small canines and the tongue tip, the eyes squeezed into crescents |
| E2 | Deadpan unimpressed | 07 | Closed flat line, lids half down, looking down his nose |
| E3 | Full sneer | 09 | Upper lip hiked on his left, one canine, the brows low; R3 is its resting cousin |
| E4 | Toothy grin | 06, 05 | Wide clenched grin, the blush flaring, "smug and a little caught out" |
| E5 | Tongue-out taunt | 02 | Tongue tip out at the smirk corner with a side-eye |
| E6 | Glance-up parted smirk | 08 | Lips parted on a sliver of teeth, eyes glancing up through the lashes |

The bites move with the corners in every expression, and his app's talking cycle has to keep them outside the lip shapes (the open must-fix "lip piercing while talking").

## 8. After the pick

The picked mouth goes onto his straightened (levelled) front first, then onto his side views, his app's face pieces (expressions, visemes and blinks), and his written look.

## Files (all under `scratchpad/mouth3/`)

- **Plan and study:**
  - `STUDY.md`
  - `measure/plan_geometry.json`
  - `measure/geometry_overlay_6x.png`
- **Options:** `options/R1/`, `options/R2/`, `options/R3/`, `options/R4/`, each with `front.png`, `mouth_4x.png`, `NOTES.md`, `build_info.json`, and the previous version as `*_prefix.*`.
- **R1E:** `options/R1E/`, with `front.png`, `NOTES.md`, `face_2x.png`, `eyes_5x.png`, `mouth_4x.png` and `eyes_info.json`.
- **For the user:**
  - `drive/mouths3_faces.jpg`: face 2x and mouth 4x for Now, Small smirk (last round), Sly smirk, Wide smile, Sneer, Taunting grin, and Sly smirk + smiling eyes
  - `drive/mouths3_full.jpg`: full body, same labels, clothed
  - `FOR_THE_USER.md`
- **Work:**
  - `work/lineup.jpg`
  - `work/checks.json` (with `checks_prefix.json`)
  - `work/vibe_key.json`
  - `vibe/v1-v5/`: the crops the readers saw
  - `review_fit/`: checker 2's views
  - `../mouth3_review/`: checker 1's views
- **Tools:**
  - `tools/build3.py` and `tools/tune.json`, which rebuild any option: run `python3 -I build3.py R1 R2 R3 R4` from `tools/`
  - `tools/check3.py`, `tools/view3.py`
  - `tools/eyes_r1e.py` and `tools/eyes_r1e.json`
  - `tools/drive_sheets3.py`, which builds the two sheets in `drive/`
- **Spend:** `spend.jsonl` ($0)
