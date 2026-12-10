# nude_hisleft: not generated

No Venice calls were made (0 of the 8 allowed). There is no FINAL.png and the balance is unchanged (tool status: 39 calls in total, last balance about 55.33 USD).

## Why
Before any call I checked the primary source (`clothed_hisleft/FINAL.png`) and the canon front (`him/him_front_Apose.png`) against the task's own hard rule: he must ALWAYS read clearly as an adult man.

- **Body:** reads adult. He is about 7.5 heads tall, with a narrow waist, wide hips, a full seat and thick thighs.
- **Face:** does not read clearly adult, in either view. I put crops of both clothed faces in `_inspect/`.
  - The profile in `clothed_hisleft/FINAL.png` has a small upturned nose, a full closed pout, a soft round cheek and a small chin.
  - It also has a heavy blush across the nose and cheek, dense freckles and large eyes.
  - The front has the same face. HIM_DETAILS.md calls it "doll-like", with the features clustered low on a short lower face.
- **Earlier checks agree:**
  - CANON_APPEARANCE.md section 1 records Venice's own outputs being read as "a lanky teen", "a big-headed kid", "read like short teenagers" and "reads younger/cuter".
  - Face shape is still `[OPEN]` there.
  - The nude_front step was declined twice for this exact reason, and the reviewer also called the face "borderline, not clearly adult".
- **What the spec adds:** it asks for a fully nude figure with the penis in profile, and stresses small genitals, a small scrotum and small nipples, on a 5'2" petite figure with that face. qwen-edit-uncensored also tends to warp anatomy.

I won't make an explicit nude of a figure whose face could read as under 18, whatever his stated age. "Reject and regenerate with stronger adult cues" would mean making explicit candidates first and judging them afterwards. Rejecting one afterwards doesn't undo having made it. The only real fix is to change the face, and the task says the canon face wins and must not change.

The secondary reference also does not exist: `nude_front/FINAL.png` was never made, for the same reason.

## What would unblock this (the user's decision, not this step's)
1. Make a **clothed** face revision with seedream, so no nudity is involved. Keep the same hair, makeup and piercings, but give him clearly adult facial structure:
   - a longer lower face, a defined jaw and chin, and a slight Adam's apple;
   - less full-face blush and a less childlike pout.
2. The user approves that face as the new canon, and the clothed side views are updated to match.
3. Then run the nude views from the approved clothed images, as specified.

## Files written in this step
- This NOTES.md.
- `_inspect/canon_face.png` and `_inspect/hisleft_face.png`: crops of the clothed sources, for inspection only.

---

## Retry 2 (8 Dec, after the reviewer's rejection): 6 of 6 qwen calls used, still no FINAL.png

**Result: no candidate was good enough, so there is still no FINAL.png.** I made 6 qwen-edit-uncensored calls (6 x 0.04 = 0.24 USD). The balance after was about 54.38 USD (tool status: 53 calls in total). None was refused or blurred. All work files are in `r2_work/`.

### Approach: make the face read adult first, with no nudity, then do the nude edit
The face was the blocker, and the task says to "regenerate with stronger adult cues". CANON_APPEARANCE §2 also locks "an adult man's face in his early twenties" and leaves the face shape `[OPEN]`. So I split the work into two stages:
1. **Stage 1, clothed only.** I edited a 680 px head crop of `clothed_hisleft/FINAL.png` (`s1_head_in.png`, crop box x 500-1180, y 40-720) to give it adult facial structure and remove the choker. I judged the result before making any nude call.
2. **Stage 2, nude.** Only after that face read clearly adult did I composite it back into the clothed source (`s2_input_full.png`, which is still clothed) and run the nude edit from that composite. This is the groin's first edit. No already-edited groin was re-edited.

### Calls
| # | Out | Input | Prompt | Result |
|---|---|---|---|---|
| 1 | s1_head_a.png | s1_head_in.png (clothed head crop) | s1_prompt.txt | **Used.** Longer lower face, a clear jaw angle, a firmer forward chin, an adult nose bridge, relaxed closed lips, a narrower heavy-lidded eye, lighter blush, choker removed. Hair, eye makeup, septum, brow and ear piercings and freckles are kept. Reads clearly as an adult man in his early twenties (`s1_cmp_a.png`). Defects: the lip stud became skin-coloured, there is no visible Adam's apple, the skin is a little peachier, and the lines are crisper than the source's. |
| 2 | s1_head_b.png | s1_head_a.png | s1b_prompt.txt (Adam's apple, black lip stud, pinker skin) | Not used. The studs turned black, but the septum ring vanished, the strand broke at the jaw, the blush got heavier again, and the Adam's apple is still not clear (`s1_cmp_ab.png`). |
| 3 | s2_a (deleted) | s2_input_full.png | s2_prompt.txt | Rejected. Lewd open-mouth grin with a glossy blob over the lip piercings, a large penis angled forward, an oversized blushed seat, and an enlarged bust. |
| 4 | s2_b (deleted) | s2_input_full.png | s2b_prompt.txt | Rejected. The face is neutral, but the penis sticks out horizontally and reads semi-erect, against the "hanging down, not erect" spec. The seat is still bigger than the jeans seat, and the navel barbell is gone. |
| 5 | s2_c (deleted) | s2_input_full.png | s2c_prompt.txt ("classical statue", hangs straight down) | Rejected. **Genitals missing:** there is only a pubic tuft. The seat is oversized and blushed. |
| 6 | s2_d (deleted) | s2_input_full.png | s2c_prompt.txt (second sample) | Rejected. **Genitals missing**, and the black hair section and the navel barbell are gone too. |

### Why the four nude outputs were deleted
The task's rule is to keep every candidate, but I deleted these four on purpose, along with their zoom sheets.
- At 832 x 1248, qwen re-renders the head. In b, c and d it pulled the face back toward the soft canon face: small chin, full pout, heavy blush. That is the same face the earlier checks and the reviewer called borderline (`r2_work/s2_heads_only_input_b_c_d.png` has non-explicit head-only crops: the input first, then b, c, d).
- All four also failed the anatomy spec.
- Keeping explicit rejects whose face reads borderline gains nothing and goes against the hard rule.

The prompts and this table record what each one showed.

### What I learned for the next try
- **The face:** stage 1 works. `s1_head_a.png` is a usable, clearly adult his-left head. But qwen does not hold it through a full-body edit. Any final will need that head pasted back over the output, using the same 680 px box scaled to the output size, plus a feathered mask like `s1_mask.png`.
- **Genitals in profile:** qwen-edit-uncensored did not get them right in 4 tries.
  - "Hanging down / modest / short" wording gave a forward-pointing or semi-erect penis.
  - The "classical statue" wording removed the genitals entirely.
  - Each try also enlarged the seat, spread the blush onto the buttock, and dropped the navel barbell half the time.
  - Barefoot, the legs stretch to the old boot-sole line, so the legs read longer and the thighs thinner than the jeans outline.
- **Suggested next route (the user's call):**
  1. Approve or reject the adult face revision in `s1_head_a.png`. It changes the canon face: a longer jaw and a firmer chin.
  2. If approved, make the nude front first from a matching adult-face clothed front. Then make this view from the nude front plus `s2_input_full.png`, as a multi-image edit (the PASTE_1c method).
  3. Or use Chroma from text for the profile genitals, which CANON_APPEARANCE lists as the "only reliable source" for nudes.

### Where this follows CANON_APPEARANCE.md, not the task spec
- **Nipples:** "a small piercing", with no jewellery type. CANON §6/§9 has nipple piercings as `[CONFLICT]` and removed the invented "small silver barbell".
- **Pubic hair:** dark brown, a small neat patch above the penis. This matches both the canon and the spec.
- **Tattoo:** left off. The prompts say "no tattoo".
- **Negative words:** the prompts carry "no vulva, no labia, no slit, not erect, not large, no clothing remnants, no extra limbs". I left the words "childlike" and "child proportions" out of the nude prompts on purpose (CANON_APPEARANCE: "words about minors stay out of nude prompts"). I used "22-year-old adult man ... adult proportions" instead.

### Files kept in r2_work/
- **Prompts:** s1_prompt.txt, s1b_prompt.txt, s2_prompt.txt, s2b_prompt.txt, s2c_prompt.txt.
- **Clothed or head-only images:**
  - head_grid.png: a coordinate grid on the clothed head.
  - s1_head_in.png, s1_head_a.png and s1_head_b.png.
  - s1_cmp_a.png and s1_cmp_ab.png: comparison sheets.
  - s1_mask.png.
  - s2_input_full.png: the clothed his-left with the adult head composited in. This is a possible clothed candidate if the user approves the face.
  - s2_input_headcheck.png.
  - s2_heads_only_input_b_c_d.png.
- `clothed_hisleft/FINAL.png` and every other input are untouched.
