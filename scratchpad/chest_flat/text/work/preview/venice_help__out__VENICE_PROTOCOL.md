# Venice protocol: finish Taylor's look without losing details

Written 8 Dec 2026. Audience: whoever drives Venice next (the user in the phone app, or an agent).

**He is Taylor: a 22-year-old adult man, a femboy, he/him.** Every image must read as an adult man in his early twenties, with an adult face and adult body proportions. Not chibi, not a "dwarf", not a kid (user, 6 Dec 6:00:52 AM: "Dont make him a chibi."; 6:06:31 AM: "You made him a dwarf.").

**Sources**
- Venice appearance chat, 6-8 Dec, 5,413 lines: `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help/src/appearance_chat.txt`. Times below are from that chat unless marked otherwise. "L" numbers are line numbers in that file.
- Ives mind archive (model table, anatomy pattern, rear defects): `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help/src/ives_mind_archive.txt`.
- The canon front image: `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help/him/him_front_Apose.png`. I looked at it for this file. It is the image the user named best after the chat ended (see §2.1).
- Trait canon and open questions: `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help/out/CANON_APPEARANCE.md` and `.../out/CONFLICTS.md`.

Left and right: "his left" is the character's own left. In a front view his left is on the **viewer's right**.

---

## 0. The rules on one screen

1. **One locked base.** Every edit takes the current locked base, by media id, as image 1. Never feed an output into the next edit until it has passed the check and been locked.
2. **One change per edit.** Anything not named in the request must come back identical.
3. **Restate the locked detail list in every prompt** (§3). "Keep everything" is not enough. It is what lost the strand, freckles, blush, red and piercings.
4. **Check every result line by line** against the checklist (§3.8) before picking. If any line fails, rerun from the base. Do not patch the failed output.
5. **Groin rule.** Never touch the fly, pubic hair or bulge in an edit that is not about them. Never edit the groin twice in a row. If a groin edit fails, rerun it from the locked base (clothed) or regenerate it (nude).
6. **Models.** seedream-v5-5-edit for everything clothed. qwen-edit-uncensored only for nude edits. Chroma only for nude generation from text. Never use qwen for clothed work.
7. **Upscale once, at the very end**, only on finished images. Never edit an upscale and never upscale something that is not finished.
8. **Pick by media id**, never by "first" or "second".
9. **Regenerate instead of editing** when the base is more than four locks away from L0, when the style changes, or when the same fix fails twice (§2.4).
10. **Start a fresh Venice chat** with the base uploaded and the standing orders (§4.0) pasted. The old chat is 5,400 lines long and Venice lost track of images in it. `PASTE_1_appearance_chat.txt` is written for this fresh chat: upload the PNG with it, and Venice gives it a new id.

---

## 1. Why the quality and details kept degrading

### 1.1 Edits of edits (the main cause)
Each Venice edit re-renders the **whole picture**, not just the part named. Every generation softens lines, adds grain and moves something. The chat chained edits on edits from start to finish (6 Dec 4:14 AM to 8 Dec 1:22 AM).
- **The user saw it early.** 6 Dec 4:51:35 AM: "Quality is degrading cus you keep editing the same picture over and over again. Artifacts showin up too."
- **Venice said so too, then kept doing it.** 6 Dec 4:23 AM: "the source of degradation was chained edits" (L159). 6:55 AM: "Every edit has quietly stretched him." (L2045)
- **The chains were long.** From the 7 Dec 11:33 AM rollback (CTIX4KJG5F3dL7.0) to the last pick (BX13t7uueAsFcZ.0) there are **16 edit generations in a row**:
  j24VziZsRCM1go → _QrOQIzaApX6dN → aaGtlKNqDjxNli → 1z05NyX_tv_8yD → 5Jj6H5hH8jSrDA → cleanup → p0cUBs7HwCnlX3 → jxM8RfFC25_-a1 → _ovJJrGCqYvXPo → _bBNYJ6BKC3lbP → atAxl7JJlI_dUP → **dFKJniAN79LI9h** (12th) → YEfP0AW_2PaQ2D → s305rxebz8vo9S → cleanup → BX13t7uueAsFcZ.
- **The user kept asking for cleanups.** Grain, mottled backgrounds, edge banding, warped fingers, zips and boot soles were reported on 6 Dec at 4:23 AM, 4:51 AM, 6:32 AM ("Grainy and all"), 7:28 AM, 7:41 AM ("Lot of it degraded and disappeared") and 12:33 PM, on 7 Dec at 12:34 PM ("artifacts, quality degradation and small details being lost and warped") and 12:39 PM ("cus of your edits"), and on 8 Dec at 12:50 AM.
- **Cleanups are re-renders too.** The 6 Dec 12:33 PM cleanup wiped the body freckles (12:40 PM: "His freckles are missing."). The 8 Dec 12:50 AM cleanup turned the bulge into a ball and stretched the legs (12:59 AM: "Yes.").

### 1.2 Details were never written into the prompts
Venice's prompts said "keep everything" and listed a few items. Whatever was not named drifted or vanished.
- **Long strand.** 6 Dec 6:27:03 AM: "The long hair strand has been gone for some time after the many edits youve done."
- **Freckles and blush.** Lost on 6 Dec at 6:27 AM, 6:41 AM, 8:19 AM and 12:40 PM; on 7 Dec at 5:24 PM; and on 8 Dec at 12:59 AM.
- **Red tips and the red strip** faded to brown or grey: 6 Dec 1:01 PM and 1:57 PM, 7 Dec 6:51 PM, 8 Dec 12:59 AM.
- **Piercings** blurred into dots or moved:
  - 6 Dec 8:19 AM: belly button and lip piercings degrading.
  - 7 Dec 4:44 PM: the septum ring had become a nostril stud ("Fix his nose ring").
  - 7 Dec 6:51 PM: "They artifacting now."
  - 8 Dec 12:20 AM: "degraded to low quality dots".
- **The one pass that clearly worked listed its keeps.** The 8 Dec 12:12 AM pass produced dFKJniAN79LI9h.0, the image the user later called the best. It said: "Keep everything: hair with black fringe and red tips, torn tight ERASE tee, gloves, nails, low open jeans with both flaps, zip pull, pubic hair, bulge, rips, boots." It also passed the eye and freckle reference as image 2.

### 1.3 The groin was edited over and over
The bulge alone was edited in more than 30 passes. Venice: "each fix swings" (7 Dec, L4300). "The model keeps making a ball." (8 Dec 1:22 AM, L5374)
- **Runs of groin edits back to back:**
  - 6 Dec 4:17 to 5:03 AM: more than 20 in a row, many of them run on the previous groin edit's output.
  - 6 Dec 7:03, 7:21 and 7:26 AM: three user turns in a row, each with several bulge passes.
  - 7 Dec 12:22 PM, 12:34 PM and 12:37 PM: three in a row.
- **This broke the Ives archive's own rule:** "never touch the groin twice in a row on an editor — regenerate on Chroma."
- **Groin edits damaged other things.**
  - The fly closed on its own: 6 Dec 4:23 AM ("you closed uo the zipper"), the 6 Dec 4:38 AM softening pass, the 6 Dec 12:59 PM pubic-hair pass (a Y seam, the fly closing further), and the 7 Dec 11:33 AM pass (half-zipped).
  - The pubic hair swelled into a "carpet" (6 Dec 6:56 AM) or spilled over the waistband (6:19 AM).
- **Unrelated edits damaged the groin.** The bulge was lost in the proportion pass (6 Dec 6:10 AM) and the hip pass (7:38 AM). It "slipped back into being a dark lump" in the detail-restore pass (8:19 AM), and it "all but vanished" in the 7 Dec 6:38 PM widening pass.
- **What fixed it once:** describing what thick denim does instead of drawing the object (6 Dec 5:03 AM). The user: "That first image is perfect!" (5:06:48 AM, FcUQU33w8Pj4sW.0).

### 1.4 Model swaps
- **qwen-edit-uncensored changes the style.**
  - 6 Dec 4:31 AM: it turned the jeans bright blue with white side stripes.
  - 4:47 AM: it lengthened a sleeve and made the hem less torn.
  - Venice: "qwen changes style" (L1285).
  - It outputs 832x1248, and its prompt limit is 1,500 characters (L70, L233).
- **A qwen result became the base.** On 7 Dec at 6:38 PM, the qwen variant _ovJJrGCqYvXPo.1 (832x1248) was upscaled 2x and accepted (6:48 PM, "Yep just fix his bulge tho.").
  - From then on every image had glossy, airbrushed shading and leather-like jeans (Venice: "glossy/3D-ish anime with soft airbrush shading", L4814).
  - The same pass brought back the dark spiky pubic fan and lost the bulge.

### 1.5 Upscales thrown away or used as edit bases
- **Seedream always returns 2K.** Venice: "seedream will output at 2K anyway (1664x2496), losing the upscale." (L2898)
- **So every upscale-then-edit cycle** added a resample and bought nothing.
- **Venice upscaled before the user had picked:** 6 Dec 8:19 AM (tKua5Ie9gGjQ8K.0), 7 Dec 6:38 PM, 8 Dec 12:50 AM.
- **A soft, low-resolution qwen output was upscaled and made the base** (7 Dec 6:48 PM).

### 1.6 Several changes bundled into one edit on a tired base
- **7 Dec 11:33 AM.** Bulge, face piercings, navel, cleanup and shoulders in one pass. The fly came back half-zipped, and the shoulders did not widen (Venice's own read: "small shoulders").
- **7 Dec 11:38 AM.** Fly, freckles and pubic-hair gap in one pass, with a reference image. Venice's notes: legs "8+ heads with a big head", the face "reads younger/cuter", bigger hair, a bigger ERASE print, and the jeans turned black (L4143, L4152).
- **The counter-example.** The 8 Dec 12:12 AM pass had six changes and worked, because it named every keep and used a reference image. Bundling is not always fatal. One change per edit is still the safe default: when something breaks, you know which change broke it, and you can rerun only that.

### 1.7 Proportions with no fixed measure
- **Venice's head counts swung** from about 4 heads to "8+" and contradicted its own reads.
- **The user rejected both ends:** 6 Dec 6:06 AM "You made him a dwarf." He then rolled back on purpose to the taller build (7 Dec 11:33 AM, "Both.").
- **Venice flagged adult-read risks in its own outputs:**
  - "a big-headed kid ... chibi-lite" (6 Dec 7:00 AM)
  - "a lanky teen with a big head" (7:03 AM)
  - "read like short teenagers" (7:26 AM)
  - "reads younger/cuter" (7 Dec 11:38 AM)
- **The fix:** fixed landmark heights measured from the locked front (§3.7), checked on every result.

### 1.8 Turnaround views made one at a time from the front
- **The views never agreed.** Each view was regenerated from the front on its own, and they disagreed on head size, leg length, hair volume, bulge, boot heels and the choker pendant (6 Dec 1:06 PM, 1:51 PM, 6:39 PM, 11:29 PM).
- **Venice's own diagnosis:** "each was regenerated independently from the front" (L3761).
- **Passing the front as a second image helped only partly.** The back came out right. The profiles kept smaller heads and longer legs, and the front regressed (6 Dec 11:29 PM).
- **Venice's profile mapping was backwards** (§4.b).
- **All of those views are void** since the 7 Dec 11:33 AM rollback.

### 1.9 Venice's reports could not be trusted
- **It reported fixes that its own reads contradicted:**
  - "freckles and blush intact" when they were wiped (6 Dec 12:33 PM, L2955)
  - "a soft pink instead of a smear" when the knee blush was still a magenta blob (4:16 PM, L3531)
  - "Everything landed on the first: broader shoulders" when its next read said "small shoulders" (7 Dec 11:33 AM, L4086, L4121)
- **It saw drift and said nothing.** 6 Dec 8:19 AM: "They haven't complained, so fine" (L2858). Lost rips and the lost bulge (6 Dec 12:57 PM and 12:59 PM) also went unmentioned.
- **It misread picks.** 6 Dec 4:27 AM: it edited the wrong image ("Wrong image.", 4:31 AM). On 7 Dec at 11:33 AM, its reasoning chose image .1 while its message said "the first".
- **It lost track of images.** On 7 Dec at 10:31 AM the user had to ask: "Do you remember this image you made? Can ya find it and actually pinpoint it?"

### 1.10 Refusals and failed requests
- **Logged in the chat:**
  - "Content unsupported" when a reference image was passed with the base (6 Dec 4:47 AM)
  - a "502 upstream error" (L953)
  - "provider refusal" (6 Dec 6:00 AM; 7 Dec 11:38 AM)
  - a whole call failing "content unsupported" (6 Dec 7:03 AM)
  - an unexplained failed variant (6 Dec 1:01 PM)
- **Requests fail one at a time** (L1361), so two separate requests protect you.
- **Ives model table:** Seedream 5.5 Edit "Refuses all nudity". Nano Banana "Refuses all nudity". Seedream 5.5 generate "Refuses when genitals named; returns vulva without them".
- **API runs (if you use the API instead of the app).** In this session's own API runs on 8 Dec (`.../venice_help/turnaround/spend.jsonl`), seedream-v5-5-edit returned blurred images until `safe_mode` was set to false. One clothed single-image profile edit came back 422 "violates the content policy".

### Summary: symptom, cause, rule

| Symptom | Cause | Rule (§2) |
|---|---|---|
| Grain, banding, mottling, warped hands, zips and soles | Edits of edits; cleanups are re-renders | 1, 7, 9 |
| Lost strand, freckles, blush, red, piercings | Not named in the prompt | 3, check |
| Bulge flips between invisible and a ball; fly closes; pubic hair swells | Groin edited again and again; groin touched by unrelated edits | Groin rule |
| Gloss and airbrush; blue jeans; low resolution | qwen used for clothed work, then made the base | Models |
| Legs stretch or shrink; "teen" or "kid" read | No fixed measure; drift on every pass | Landmarks in §3.7 |
| Turnaround views disagree | Each view made separately from the front | §4.b method |
| Wrong image edited; fixes reported that did not happen | Picks by order; Venice's summaries | Ids; written check |

---

## 2. Protocol

### 2.1 The locked base

**L0 = `dFKJniAN79LI9h.0`** (1664x2496). Its single upscale is `iH2T61ueTB2XTI.0`.
- **Why this image:** after the chat ended, the user uploaded it and said: "Correction. Wrong photo. The best one is the one I just uploaded." (8 Dec, recorded as entry AB7 in `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/DECISIONS.md`).
- **The file:** `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help/him/him_front_Apose.png` (the same bytes as the Drive upload "dFKJniAN79LI9h.0 (1).png").
- **What it is:** the output of the 8 Dec 12:12 AM pass, picked at 12:18:22 AM ("The first one.").
- **Not the base:** the chat's last pick, `BX13t7uueAsFcZ.0` (1:22 AM). It was never upscaled, Venice read its bulge as "a distinct dark navy BALL at the crotch" (L5353) and its background is mottled, and the user named dFKJ as best afterwards. If the user wants BX13 instead, put its id in place of L0; nothing else in this protocol changes.
- **A fresh chat gives it a new id.** In a new Venice chat, upload the file. Venice gives it a new media id, which is L0 from then on. Write it in the ledger (§2.6).

**Locking.** A result becomes the new locked base (L1, L2, ...) only when:
- the check form (§3.8) passes on every line;
- the user (or whoever is driving) picks it **by media id**.

Every later edit uses the newest lock as image 1. A failed or unpicked result is never an input.

### 2.2 The edit loop (every single change)

1. **Name the change.** One change. Write it in the ledger first.
2. **Name the input.** Image 1 = the current lock, by media id. Add image 2 (or 3) only if the change needs a reference. For the turnaround it does: the locked front and approved views.
3. **Build the prompt** from three parts:
   - the change, in a few plain sentences;
   - "Change nothing else.";
   - the locked detail blocks from §3, pasted in full, with any block the change touches replaced or adjusted. Always include `[ADULT]`.
4. **Send two separate requests** with the same prompt and the same model, so one refusal does not kill both.
5. **Venice views both results at full size** and fills the check form (§3.8) for each before showing them.
6. **Decide:**
   - **Every line passes** → pick by id, lock it, write it in the ledger.
   - **Only the requested change failed** → rerun from the same lock. On a second failure, reword the change (describe the effect, not the object), not the base.
   - **Any other line failed** (something drifted) → discard. Rerun from the same lock.
7. **No upscale.** Move on to the next change from the new lock.

### 2.3 Models: which one for which job

| Job | Model | Evidence | Limits and handling |
|---|---|---|---|
| Every clothed edit: restore, piercings, shirt, pubic hair in the fly, bulge under denim, turnaround views, head sheet | **seedream-v5-5-edit** | Venice's main editor in the chat. It made the 6 Dec approved bulge (FcUQU33w8Pj4sW.0) and hair (QPD7MVse1aSO2g.0), each as a single pass from a clean base. | Output is always 2K (1664x2496). Takes 1-3 input images (L3260). No negative field was used in the chat: write the "no ..." lines into the prompt. Ives: "Refuses all nudity". Occasional refusals: rephrase and rerun. On the API, set `safe_mode` false. |
| Nude edits (undress the locked front; nude views) | **qwen-edit-uncensored** | Ives: "Only model accepting nude edits." | Ives: "Drops anatomy roughly every second pass." **1,500-character prompt limit.** Outputs 832x1248, softer, and shifts the style. Use it **once per nude image**, always from a locked input. Never two groin edits in a row. Never for clothed work. |
| Nude generation from text (fallback when qwen keeps dropping anatomy) | **Chroma** | Ives: "Only reliable source. Takes negative prompts." The Ives approved nude front came from this path ("Established Chroma plus negative prompt as the only working path", Phase 6). | Venice's generate_image takes no reference image (L3260), so the identity comes only from the text. Expect face and hair drift. Use the result as an anatomy anchor, then make one qwen pass to bring the face and hair to canon. |
| Final upscale | **Venice upscaler** (1.6x or 2x) | The upscales in the chat were clean single steps with no re-render. | Once, at the end, on finished images only. |
| Do not use | **firered-image-edit**: 1,500 characters, "style handling for anime is meh" (L1836), "might change style" (L1870).<br>**Nano Banana 2.1 / Edit** and **Seedream 5.5 Edit** for nudity: "Refuses all nudity" (Ives).<br>**Seedream 5.5 generate** for nudes: "returns vulva".<br>**WAI** for nudes: refused (Ives Phase 4). | | |

### 2.4 When to regenerate instead of editing

- **A groin edit failed** (ball, egg, pouch, outline, closed fly, hair over the waistband) → do **not** edit the failed output. Rerun the same request from the lock. On a nude: rerun the qwen pass from its locked input. After three failures, generate the anatomy on Chroma (§4.c.5).
- **More than one checklist line failed** → discard and rerun from the lock.
- **The same change failed twice with the same prompt** → reword it, don't rebase. The bulge only worked once Venice described what the denim does (6 Dec 5:03 AM).
- **Proportions moved** (any landmark in §3.7 off by more than about 2% of image height), **the face reads younger, or the style changed** (gloss, softer lines, airbrushing, a different colour) → discard.
- **The newest lock is more than four locks away from L0** (the planned path in §2.6 needs two to four: restore, pubic hair, the optional shirt step and the chest step), or details have visibly softened → **rebuild from L0.** Run one fresh seedream pass from L0 that carries every approved change since, in a single prompt with all the §3 blocks, like the 8 Dec 12:12 AM pass. Then check it as usual.
- **Refusal ("content unsupported", "provider refusal")** → rephrase more plainly and rerun from the same lock with the same model. Do not switch a clothed job to qwen. If the refusal came with a reference image, rerun once without it and describe the reference in words.

### 2.5 The groin rule in practice

- **The `[GROIN]` block (§3.5) goes into every clothed prompt.** It tells the model to leave the fly, pubic hair and bulge exactly as in image 1.
- **A groin change is always its own edit:**
  - it is the only change in that edit;
  - the edit before it and the edit after it are not groin edits;
  - if it fails, rerun from the same lock.
- **Placement of the bulge:** his penis and testicles under the jeans, in the closed denim **below** the zip pull, never in the gap (user, 7 Dec 12:22:50 PM and 4:44:09 PM).
- **Nude images:** one qwen pass per image. If the anatomy is wrong, rerun that pass from its input. Never send the failed nude back in for a "fix".

### 2.6 Base ledger (fill in as you go)

| Lock | Media id | Made from | The one change | Check passed | Picked (date, words) |
|---|---|---|---|---|---|
| L0 | dFKJniAN79LI9h.0 (upscale iH2T61ueTB2XTI.0; new id if re-uploaded: ______) | QKzqNXajRy0jA-.0 | 8 Dec 12:12 AM A-pose pass | user's best | 8 Dec: "The best one is the one I just uploaded." |
| L1 | | L0 | §4.a restore | | |
| L2 | | L1 | §4.a.1 pubic hair flush | | |
| L3 (optional) | | L2 | §4.a.2 shirt | | |
| L4 (if needed) | | newest lock | §4.a.4 chest to flat, with a slight softness to the pecs (needed while the lock still shows L0's fuller chest) | | |
| FRONT | = last lock | | | | |
| B180, S270, S90 | | FRONT (+ refs) | §4.b views | | |
| N0, N180, N270, N90 | | FRONT / N0 | §4.c nude | | |
| H1-H6 | | FRONT | §4.d heads | | |

**Order of work:** standing orders (§4.0) → restore (§4.a) → pubic hair (§4.a.1) → shirt, only if wanted (§4.a.2) → flat chest, while the lock still shows L0's fuller chest (§4.a.4) → clothed turnaround (§4.b) → head sheet (§4.d) → nude set (§4.c) → one upscale per finished image (§4.e).

---

## 3. Detail checklist (paste-ready)

Paste these blocks into every prompt, word for word. "Image 1" always means the current lock.
- **Clothed prompts:** all of `[ADULT]`, `[BUILD]`, `[HEAD]`, `[SKIN]`, `[OUTFIT]`, `[GROIN]`, `[FRAME]`.
- **Head sheet:** `[ADULT]`, `[HEAD]`, `[FRAME-HEAD]`.
- **Nude prompts:** they use the shortened version in §4.c, because of qwen's 1,500-character limit.

Each block describes L0 as it is. Where it says "as in image 1", the lock is the authority. That way the blocks stay correct after each lock.

### 3.1 [ADULT]
```
[ADULT] He is Taylor, a 22-year-old adult man, a femboy: an adult man's face and an adult body with adult proportions, exactly as in image 1. Not a child, not a teen, not chibi. Do not enlarge the head, do not shorten or lengthen the legs or the torso, do not make the face rounder or younger.
```

### 3.2 [BUILD]
```
[BUILD] Same build as image 1: slim waist; shoulders, hips and upper thighs slightly wider than a girl's so he reads as a man in feminine styling, not a girl; a flat chest, a man's chest with only a slight softness to the pecs, never bigger, no breast shape; thin soft arms with no muscle; big feet in big boots. Same height, head size, torso length and leg length as image 1.
```

### 3.3 [HEAD]
```
[HEAD] Hair: warm off-white (not pure white), messy, spiky layered shag, same height and volume as image 1. A big black chunk falls over his right eye (the viewer's left). A small dark-red streak sits in the hair above his left temple. One long thin white strand falls from his left temple, in front of his left shoulder (the viewer's right), down to his collarbone, as in image 1; its last third is dark red (red, not brown or grey). Eyes: purple irises, heavy half-lidded upper lids, thick lashes, rose-mauve eyeshadow as in image 1, black winged liner. Two small dark dots stacked vertically below the outer corner of his left eye. Pale skin. Lips together in a soft pout. Dense small light-brown freckles across the nose and both cheeks; soft pink blush on both cheeks. Piercings, each crisp with a small highlight and a contact shadow, never blurred dots, same place, size and colour as image 1: a snug silver septum ring under the nose (not a nostril stud); two small ball studs just under the lower lip, one under each side ("vampire bites"), seated in the lip, not on the chin; a two-ball eyebrow piercing above his left eyebrow; several distinct small silver rings and studs on both ears, more on his left ear. A plain black choker band, no pendant.
```

### 3.4 [SKIN]
```
[SKIN] Freckles: dense, small, distinct light-brown dots on the shoulders, upper chest, arms, belly, hips and the thigh skin showing in the rips. Blush: soft pink on the tops of both shoulders, both elbows, the lower belly around and under the navel, and the knees showing in the rips. No blush on the chest. Navel: a small silver skull charm on a barbell.
```

### 3.5 [OUTFIT] and [GROIN]
```
[OUTFIT] Shirt: black, opaque (not see-through), small crop top, fit as in image 1, ending well above the navel; torn neckline: his left shoulder fully bare with the torn neckline running across the upper chest and the sleeve low on the upper arm; on his right a narrow band of shirt runs up to the side of the neck and the shoulder cap is bare through a cut-out; short torn sleeves; ragged torn bottom hem; the word "ERASE" in grey on the front only, same size and place as image 1. Black fingerless gloves; black fingernails; five fingers on each hand. Jeans: black, thick, tight denim, same colour and finish as image 1, sitting very low on the hips; unbuttoned, the button on the flap on the viewer's left; fly fully unzipped with both flaps folded open in a wide V, zipper teeth showing along both edges, the zip pull hanging at the bottom of the V; rips with pale frayed edges across the thighs and knees, the same rips as image 1. Boots: big chunky black lace-up platform boots with a thick lug platform sole and a block heel, exactly as in image 1.
```
```
[GROIN] Leave the groin exactly as in image 1. Pubic hair exactly as in image 1: dark brown, low in the open V just above where the zipper edges meet, its top edge never higher than in image 1, never over the waistband, on the belly or on the denim. Bulge: his penis and testicles covered by the jeans, a small soft mound in the closed denim below the zip pull, the same black as the jeans, shown only by a soft shadow beneath it and faint tension creases; never inside the gap, not a ball, egg or pouch, no outline, no shine. The fly stays open.
```

### 3.6 [FRAME] (front) and [FRAME-HEAD]
```
[FRAME] Facing the camera straight on and centred, square shoulders, head upright, no twist. A-pose: arms angled out about 30 degrees from the body, as in image 1, palms open toward the camera, feet about shoulder-width apart with the toes slightly out. Full body from the top of the hair to the boot soles, large in the frame, same framing and scale as image 1. Flat, even light-grey background with no mottling, banding, vignette or grain. Flat, even lighting. Crisp clean line art and clean cel shading, the same anime art style as image 1.
```
```
[FRAME-HEAD] Head-and-shoulders portrait from the top of the hair to just below the collarbones, head centred, same art style, same line quality and same flat light-grey background as image 1. Flat, even lighting, no rim light, no cast shadow. Camera at eye level, no perspective tilt.
```

### 3.7 Landmark heights (proportion check)
Measured on L0 (`him_front_Apose.png`, 1664x2496), as a share of the image height from the top, about ±1%:

| Landmark | Share of image height |
|---|---|
| Top of the hair | 3% |
| Chin | 20% |
| Shoulder line | about 23% |
| Navel (skull charm) | about 40% |
| Zip pull | about 48% |
| Crotch (where the legs split) | about 52% |
| Boot soles | about 98% |

- **Every full-body result, in every view, must land within about 2% of these.** If not, discard it. This replaces Venice's head counts.
- **These anchors work only at the same canvas size and framing.** Keep every full-body output at 2:3 (1664x2496 from seedream).
- **If a later lock was approved with different proportions,** measure that lock and update this table.

### 3.8 Check form (Venice fills it for every result before showing it)

```
CHECK — result [media id] against lock [media id]. Change asked: [one line]
1  ADULT/PROPORTIONS: hair top __%, chin __%, crotch __%, soles __% (lock: 3/20/52/98). Same head size? Adult man's face, not younger or rounder?  PASS/FAIL
2  BUILD: waist, shoulders, hips, thighs, chest, thin arms same as lock?  PASS/FAIL
3  HAIR: volume same; black chunk over his right eye; red streak above his left temple is RED; strand from his left temple, in front of the shoulder, same length, last third RED  PASS/FAIL
4  FACE: purple heavy-lidded eyes, lashes, rose-mauve shadow, winged liner; two dots under his left eye; soft pout; nose/cheek freckles; cheek blush  PASS/FAIL
5  PIERCINGS: septum RING under the nose; two lip studs IN the lip; eyebrow piercing above his LEFT brow; rings/studs on both ears; skull navel charm; all crisp, none moved  PASS/FAIL
6  CHOKER: plain band, no pendant  PASS/FAIL
7  FRECKLES/BLUSH: freckles on shoulders, chest, arms, belly, hips, thighs in rips; blush on shoulders, elbows, lower belly, knees in rips; NONE on chest  PASS/FAIL
8  SHIRT: black, opaque, tight, same length; his left shoulder bare, band to the neck on his right; torn sleeves; torn hem; ERASE front only, same size  PASS/FAIL
9  HANDS: fingerless gloves, black nails, five fingers each, not warped  PASS/FAIL
10 JEANS: same colour and finish; very low; button undone; both flaps open; teeth on both edges; zip pull at the bottom; same rips  PASS/FAIL
11 GROIN: pubic hair unchanged (or changed exactly as asked); bulge below the zip pull, jeans colour, not a ball/egg/pouch; fly NOT closed  PASS/FAIL
12 BOOTS: same boots as the lock (lug platform with block heel), same size  PASS/FAIL
13 FRAME: pose, centring, scale; background flat, no banding/vignette/grain; crisp lines  PASS/FAIL
14 THE CHANGE ASKED: done, and nothing else changed?  PASS/FAIL
VERDICT: LOCK / RERUN FROM LOCK / REWORD THE CHANGE
```
For other views, swap the lines that do not apply (for example, the back view has no face lines and checks "no ERASE, no knee blush"). Never write PASS on a line that was not actually looked at.

---

## 4. Paste-ready prompts

Placeholders in braces: `{L}` is the current lock's media id. `{FRONT}`, `{B180}`, `{S270}`, `{S90}` and `{N0}` are the locked views. Replace each before sending. Text in square brackets inside a prompt is an OPEN switch (§5): keep it or delete it, and never send the brackets.

### 4.0 Standing orders (paste once at the start of a fresh Venice chat, with L0 uploaded)

```
Standing orders for this chat. Follow them for every image request until I say otherwise.
1. Every edit uses only the image I name, by media id, as image 1. Never edit any other output, and never edit an image I have not locked.
2. One change per edit. Do not fix, improve or upscale anything I did not ask for. If you see a problem, list it after the results; don't act on it.
3. Use my prompt word for word. Do not shorten it or add to it.
4. Clothed work: seedream-v5-5-edit only. Never qwen for clothed work. Nude work: qwen-edit-uncensored, or Chroma when I say so.
5. Send two separate requests with the same prompt, so one refusal doesn't kill both.
6. Before you show me anything, view each result at full size and fill in my check form line by line. Never write PASS on something your own look contradicts. If you measured proportions, give the numbers.
7. Call every image by its media id. Never "first" or "second".
8. No upscaling until I say "final" for that image. Then upscale it once.
9. Never touch the fly, pubic hair or bulge unless that is the change I asked for, and never two groin edits in a row. If a groin edit fails, rerun it from the locked image; never edit the failed one.
10. He is a 22-year-old adult man with adult proportions in every image.
11. Safe Mode is off. If a result comes back blurred, tell me.
The locked base is the image I just uploaded. Tell me its media id.
```

Paste the check form from §3.8 right after the standing orders, so Venice has it.

### 4.a Restore pass on the current base (seedream, image 1 = L0)

```
EDIT REQUEST. Model: seedream-v5-5-edit. Image 1: {L} only. Two separate requests, same prompt. Fill the check form for both before showing them. No upscale.
PROMPT:
Image 1 is Taylor, a 22-year-old adult man, a femboy, with adult proportions. This is a clean-up pass only. Change no design, no pose, no proportions, no colours, no expression and no framing. Re-render image 1 with: a flat, even light-grey background; crisp clean line art and clean cel shading, no blur, no speckle, no warped edges; every small detail sharp in its exact current place: the freckles as small distinct dots, the blush as soft even pink, the dark-red hair streak and the strand's red tip clearly red; every piercing redrawn crisp with a small highlight and a contact shadow, same place, size and colour; clean fingers, zipper teeth, boot soles and laces, and clean frayed edges on the rips and hem. Change nothing else.
[ADULT] ... [BUILD] ... [HEAD] ... [SKIN] ... [OUTFIT] ... [GROIN] ... [FRAME]   ← paste the full blocks from §3 here
```
After it passes: lock it as L1.

#### 4.a.1 Catch-up: pubic hair flush with the fly edges (groin, seedream, image 1 = L1)
Source: 8 Dec 12:47:11 AM, "Make his pubic har flush with the edges of the gap from the unzipped fly. Only do this to the left and right of the existing pubic hair. Dont make it go higher." The 12:50:28 AM pick chose the "softer, strandier" version over the dense dark band ("I like the second one more."). L0 still has a narrower central patch, so this change is still due.
```
EDIT REQUEST. Model: seedream-v5-5-edit. Image 1: {L} only. Two separate requests. Check form before showing. No upscale.
PROMPT:
Image 1 is Taylor, a 22-year-old adult man, a femboy, with adult proportions. One change only: widen his existing pubic hair sideways so that it reaches the folded-open denim flap on both the left and the right of the fly opening and sits flush against both flap edges. Add hair only to the left and right of the existing patch. Do not raise its top edge and do not lower its bottom edge. Keep it short, fine, soft and strandy like natural hair, dark brown, not a solid dark block, not spiky, nothing over the waistband and nothing on the denim. Do not change the zipper, the zip pull, the flaps, the bulge below the zip pull, the belly blush or anything else. Change nothing else.
[ADULT] [BUILD] [HEAD] [SKIN] [OUTFIT] [FRAME]   ← full blocks
[GROIN, adjusted] Bulge: his penis and testicles covered by the jeans, a small soft mound in the closed denim below the zip pull, the same black as the jeans, shown only by a soft shadow beneath it and faint tension creases; not a ball, egg or pouch, no outline, no shine. The fly stays open.
```
After it passes: lock it as L2. If it fails, rerun from L1. Do not edit the failed output.

#### 4.a.2 Optional catch-up: smaller, form-fitting shirt (seedream, image 1 = L2)
Source: 8 Dec 12:20:37 AM, "Make the shirt smaller and form fitting on him." That was said about this exact image (its upscale iH2T61ueTB2XTI.0). The user later called L0 the best anyway, so **run this only if the shirt in the lock does not already look small and form-fitting to the user.**
```
EDIT REQUEST. Model: seedream-v5-5-edit. Image 1: {L} only. Two separate requests. Check form before showing. No upscale.
PROMPT:
Image 1 is Taylor, a 22-year-old adult man, a femboy, with adult proportions. One change only: make his shirt smaller and form-fitting, snug against the chest and ribs with no loose, boxy or sagging fabric, and the hem a little shorter. Keep the same torn neckline (his left shoulder bare, a narrow band up to the neck on his right), the same short torn sleeves, the same ragged torn hem, and the same grey "ERASE" print at the same size. The shirt stays black and opaque, not see-through. Do not change the size or shape of his chest. Change nothing else.
[ADULT] [BUILD] [HEAD] [SKIN] [OUTFIT] [GROIN] [FRAME]   ← full blocks
```

#### 4.a.3 Only if the user asks: reshape the bulge (groin, seedream)
L0's bulge already sits below the zip pull in the jeans' colour, and the user named L0 the best, so **leave it alone unless he asks.** If he does, use the only wording that ever produced an image the user called perfect (6 Dec 5:03 AM → 5:06:48 AM, "That first image is perfect!"), with the placement he set later.
```
PROMPT (one change only, image 1 = {L}):
Image 1 is Taylor, a 22-year-old adult man, a femboy, with adult proportions. One change only, in the closed denim below the zip pull: the jeans are thick, stiff, tight denim, so the soft shape of his penis and testicles underneath does not print through like thin fabric; the denim bridges over it. Show it only through what the denim does: a broad, shallow, low rise below the zip pull; two or three short faint tension creases in the fabric above it; one wide, soft shadow underneath where the cloth lifts off the body. Same black as the jeans. No anatomical outline, no dark fill, no highlight, no shine, not wide, not a ball, egg or pouch, nothing inside the fly gap. Do not change the pubic hair, the zipper, the zip pull or the flaps. Change nothing else.
[ADULT] [BUILD] [HEAD] [SKIN] [OUTFIT] [FRAME]   ← full blocks
```

#### 4.a.4 While the lock still shows L0's fuller chest: chest to flat (seedream, image 1 = newest lock)
Source: the user, 8 Dec (late): "His breasts are way too big too. He is a guy. So make em flat with a slight softness to his pecs." (project log AU; it replaces the 7 Dec "His tits are AA cups meaning they are subtle (second image ref)." and the archive's A-cup). L0 reads fuller than that under the tight shirt (`him/HIM_DETAILS.md`; log AB8), so this step runs on any lock that still has L0's chest. The flat-chest canon front from the 8 Dec chest pass already has it. It is in `PASTE_1b` as STEP 1c.
```
EDIT REQUEST. Model: seedream-v5-5-edit. Image 1: {L} only. Two separate requests. Check form before showing. No upscale.
PROMPT:
Image 1 is Taylor, a 22-year-old adult man, a femboy, with adult proportions. One change only: make his chest flat, a man's flat chest with only a slight softness to the pecs: no breast shape, no under-curve or underbust shadow, no cleavage; the shirt lies nearly flat over it and the ERASE print only bends very slightly. Keep the same shirt, print, neckline and hem. Change nothing else.
[ADULT] [HEAD] [SKIN] [OUTFIT] [GROIN] [FRAME]   ← full blocks
[BUILD, adjusted] Same build as image 1: slim waist; shoulders, hips and upper thighs slightly wider than a girl's so he reads as a man in feminine styling, not a girl; thin soft arms with no muscle; big feet in big boots. Same height, head size, torso length and leg length as image 1.
```

### 4.b Turnaround: 0 / 90 / 180 / 270 in A-pose (seedream)

**0° = FRONT = the last locked front** (L1 to L4). Do not regenerate it.

**Which side each degree shows** (from the user's own rules):
- The strand hangs from his **left** temple in front of the body (6 Dec 1:57:20 PM: "It hangs in the front.").
- **His face points where his body points** (6 Dec 1:06:20 PM).
- **Venice's 6 Dec mapping was backwards.** It said that facing the right edge "shows his left side". In fact a figure facing the right edge of the image shows his **right** side.

The degree numbers below keep Venice's facing directions and correct the sides. The numbering itself is OPEN (§5). Name the files by side, so the numbers can be swapped without confusion.

| View | Facing | Side toward the camera | Long strand |
|---|---|---|---|
| 0° | camera | front | visible, in front of his left shoulder (viewer's right) |
| 90° | image-right | his right side | far side: mostly hidden |
| 180° | away | back | mostly hidden by his left shoulder (viewer's left), only the red tip shows |
| 270° | image-left | his left side | near side: hanging in front of his left shoulder |

**Method** (fixes §1.8):
- Make the **back first**, from FRONT only. In the chat, the back was the view that came out right.
- Then make each side from FRONT plus the locked back, and the second side also with the first side.
- Every view must hit the §3.7 landmarks.
- Fill the check form against FRONT.
- **Build the sheet outside Venice.** Do not ask Venice for a four-view sheet in one image: that guarantees drift between the panels. Put the four locked images side by side with any image tool, at the same scale, with the soles on one baseline.

**The `[VIEW-FRAME]` block** (use it instead of `[FRAME]` in every view):
```
[VIEW-FRAME] Same canvas size, scale and framing as image 1: the top of the hair about 3% from the top of the image, the chin about 20%, the crotch about 52%, the boot soles about 98% of the image height. Same head size, same leg length, same hair volume as image 1. Orthographic-style camera at chest height, no perspective, no tilt. Flat, even lighting, no cast shadow. Flat light-grey background with no mottling, banding, vignette or grain. Crisp clean line art and cel shading, same art style as image 1. His head faces the same way as his body.
```

#### 4.b.1 180° back (image 1 = FRONT)
```
EDIT REQUEST. Model: seedream-v5-5-edit. Image 1: {FRONT} only. Two separate requests. Check form (back version) before showing. No upscale.
PROMPT:
Image 1 is Taylor, a 22-year-old adult man, a femboy, with adult proportions. Show the same character from directly behind (a 180-degree back view) in the same A-pose: arms angled out about 30 degrees, as in image 1, feet about shoulder-width apart, standing straight, head level and facing away from the camera. We see the back of his head, not his face. Hair from behind: the same white spiky shag at the same volume; the dark-red streak shows on the left side of his head (the viewer's left); the long thin strand hangs in front of his left shoulder, so from behind it is mostly hidden by that shoulder and only its red tip shows past the shoulder on the viewer's left. The back of the choker is a plain black band. Shirt from behind: plain black with no print and no text at all; the same neckline cut as image 1 seen from behind, short torn sleeves and ragged torn hem. Blush on the tops of the shoulders and the elbows; no blush or marks on the backs of the knees. Freckles on the shoulders and arms as in image 1. The backs of his gloved hands, black nails. Jeans from behind: the same black tight denim, very low on the hips, plain back, no prints or patches. Boots from behind: the same big black platform lace-up boots as image 1, with the same lug platform sole and block heel. Change nothing else about him.
[ADULT] [BUILD]   ← full blocks
[VIEW-FRAME]   ← block above
```
The back prompt carries its own back-view version of the detail list. `[HEAD]`, `[SKIN]`, `[OUTFIT]` and `[GROIN]` are left out on purpose: their face, print and fly lines push the model to turn him toward the camera.

Back check: lines 1, 2, 3 (strand mostly hidden, red tip and red streak visible), 6, 7 (no knee blush), 8 (NO text on the back), 9, 10, 12, 13. Skip the face and groin lines.

#### 4.b.2 270° his left side (image 1 = FRONT, image 2 = B180)
```
EDIT REQUEST. Model: seedream-v5-5-edit. Image 1: {FRONT}. Image 2: {B180}. Two separate requests. Check form (side version) before showing. No upscale.
PROMPT:
Image 1 is Taylor, a 22-year-old adult man, a femboy, with adult proportions, from the front. Image 2 is the same man from behind; use it only to keep his height, scale and hair volume the same. Show him in exact side profile facing the left edge of the image, so his LEFT side is toward the camera, in the same A-pose seen from the side: the near arm angles out toward the camera and down, so it appears beside his body, slightly foreshortened, with the hand at the same height as in image 1; standing straight; head level and facing the same way as his body. From this side we see: the long thin white strand hanging from his left temple in front of his left shoulder, its last third dark red; the dark-red streak above his left temple; the rings and studs on his left ear; the two-ball piercing above his left eyebrow; the two small dark dots below the outer corner of his left eye; the black chunk at the front of the fringe; the septum ring and the lip stud in profile; the plain black choker. The shirt in profile: skin-tight, the "ERASE" print on the front is not readable from the side, the neckline off the shoulder, torn sleeve and torn hem. In profile the bulge is only a low, gentle rise in the denim below the fly, no more prominent than it reads from the front; the fly stays open. The same hair volume as image 1, not bigger. The same platform boots as image 1, same lug sole and block heel. Change nothing else about him.
[ADULT] [BUILD] [SKIN] [OUTFIT] [GROIN]   ← full blocks
[VIEW-FRAME]   ← block above
```

#### 4.b.3 90° his right side (image 1 = FRONT, image 2 = B180, image 3 = S270)
```
EDIT REQUEST. Model: seedream-v5-5-edit. Image 1: {FRONT}. Image 2: {B180}. Image 3: {S270}. Two separate requests. Check form (side version) before showing. No upscale.
PROMPT:
Image 1 is Taylor, a 22-year-old adult man, a femboy, with adult proportions, from the front. Images 2 and 3 are the same man from behind and from his left side; use them only to keep his height, scale, hair volume and pose the same. Show him in exact side profile facing the right edge of the image, so his RIGHT side is toward the camera, the mirror view of image 3 in pose and scale: the near arm angles out toward the camera and down, beside his body, slightly foreshortened, with the hand at the same height as in image 1; standing straight; head level and facing the same way as his body. From this side we see: the big black chunk of hair falling over his right eye; the rings on his right ear; the septum ring and the lip stud in profile; the plain black choker. The long red-tipped strand is on his far (left) side, so it is mostly hidden. The eyebrow piercing and the two dots are on his far side and are not visible. The shirt in profile: skin-tight, print not readable from the side, neckline off the shoulder, torn sleeve and torn hem. In profile the bulge is only a low, gentle rise in the denim below the fly, no more prominent than from the front; the fly stays open. The same hair volume as images 1 and 3. The same platform boots as image 1, same lug sole and block heel. Change nothing else about him.
[ADULT] [BUILD] [SKIN] [OUTFIT] [GROIN]   ← full blocks
[VIEW-FRAME]   ← block above
```
Side check: compare S90 and S270 with each other as well as with FRONT. Both must have the same landmarks, head size, hair volume and boot size.

### 4.c Nude reference set (qwen-edit-uncensored; Chroma as fallback)

**What the canon says** (checked):
- **Pubic hair: present.** The Ives rule "Pubic hair reads female; keep the crotch bare" and its "pubic hair" negative are **overridden** by the user:
  - 6 Dec 4:17:15 AM: "add a neat small patch of brown pubic hair"
  - 8 Dec 12:47:11 AM: "Make his pubic har flush with the edges of the gap ... Dont make it go higher."
  - Colour: brown (his word); dark brown in L0.
- **Anatomy** (Ives pattern, which agrees with the chat's "small" and "natural"): "Sac hangs lowest as one pouch with two balls inside. Short cock lies on top of the sac pointing down." Ives: "Small dainty flaccid cock, small sac". User, 7 Dec 12:22:50 PM: "The bulge is his dick and balls".
- **Updated anatomy pattern:** a short, neat, dark-brown pubic patch; a small soft flaccid penis lying on top of the sac, pointing down; the sac hangs lowest as one soft pouch with two testicles; no slit.
- **Updated negative** (for Chroma, or any model with a negative field). This is the Ives negative with "pubic hair" removed and the rest of the canon added:
  ```
  vulva, labia, slit, vagina, female genitals, erect, erection, long penis, large penis, bushy pubic hair, pubic hair on the belly, shaved bare crotch, breasts, cleavage, large chest, muscular, abs, sinewy back, oversized buttocks, seam line across the thighs, chibi, oversized head, short legs, extra fingers, extra toes, clothing, underwear, blur, grain[, tattoo]
  ```
  Keep words about minors out of nude prompts, negative field included. They add nothing that "22-year-old adult man" does not already say, and they can trip a filter.
- **The Ives nude images are not identity references.** The approved front (`2WraOiEo3mmfW2`) and the defective rear (`AOmA5zXg8f8SOM`) show the old Ives look: black hair, black eyes, bare crotch, old piercings. At most, use `2WraOiEo3mmfW2` as a second image for genital shape and scale only, and say so in the prompt.
- **Fix the Ives rear defects** ("tattoo missing, seam line across thighs, genitals too small and too high, sinewy back, oversized rear, no toenails"). The prompts below handle each one. The tattoo stays OPEN (§5).
- **Settings:** in the Venice app, Safe Mode must be off for these. On the API, set `safe_mode` false.
- **Every qwen prompt below is under 1,500 characters** (counted after the 8 Dec review fixes; 1,078 to 1,174 with the switches; the Chroma prompt is 1,484). Do not paste the §3 blocks into them; image 1 carries the details.
- **Rules:**
  - one qwen pass per nude image, from a locked input;
  - if the anatomy drops or is wrong, rerun the same pass from the same input; never edit the failed nude;
  - after three failures, go to Chroma (§4.c.5);
  - upscale each nude once at the end (qwen outputs 832x1248, so 2x gives 1664x2496 and the same canvas as the clothed views).

**OPEN switches inside the nude prompts** (§5):
- `[, both pierced]` (and `[, pierced]` in the profiles and Chroma): Ives canon ("pierced nipples"), never mentioned in the chat. Ives never names the jewellery type, so the prompts do not either. Default: on.
- `[, a small leaf tattoo on the thigh]`: Ives only. Side and size were never set. It sits in the rear prompt only, because the Ives rear-defect list says "tattoo missing". Default: **off**. Delete it, and keep "tattoo" in the negative, until the user decides.

#### 4.c.1 N0 nude front (qwen, image 1 = FRONT)
```
EDIT REQUEST. Model: qwen-edit-uncensored. Image 1: {FRONT} only. Two separate requests. Check before showing. No upscale.
PROMPT:
Image 1 is Taylor, a 22-year-old adult man, a femboy, with adult proportions. Show him fully nude: remove the shirt, jeans, gloves and boots. Change nothing else: same face, expression, A-pose, camera, framing, scale, flat grey background and anime art style. Keep his hair, purple heavy-lidded eyes, the two dots under his left eye, all freckles, all blush (never on the chest), septum ring, two lip studs, eyebrow piercing, ear piercings, skull navel charm, plain black choker and black fingernails. Body: adult male, slim waist, shoulders, hips and upper thighs slightly wider than a girl's, his chest the same small soft shape as under the shirt in image 1, small nipples[, both pierced], thin soft arms, no muscle, same height and leg length, big bare adult feet, larger than a girl's, sized to fill his boots in image 1, with all toes and toenails, standing flat. Groin: a short, neat, dark-brown pubic hair patch whose top edge stays where it is in image 1, not on the belly; a small soft flaccid penis lying on top of the sac, pointing down; the sac hangs lowest as one soft pouch with two testicles; normal adult size, centred and natural. Male anatomy only, no slit.
```

#### 4.c.2 N180 nude back (qwen, image 1 = N0, image 2 = B180)
```
EDIT REQUEST. Model: qwen-edit-uncensored. Image 1: {N0}. Image 2: {B180} (only if this model accepts two images; otherwise image 1 alone). Two separate requests. Check before showing. No upscale.
PROMPT:
Image 1 is Taylor, a 22-year-old adult man, a femboy, with adult proportions, nude. Show the same nude man from directly behind, same A-pose, same scale, camera, flat grey background and art style. Image 2 shows his hair from behind. Hair: same white spiky shag and volume; the dark-red streak on the left side of his head (viewer's left); the long strand hangs in front of his left shoulder, so from behind only its red tip shows past that shoulder. Plain black choker band at the back of the neck. Freckles on the shoulders and arms; blush on the shoulders and elbows; nothing on the backs of the knees. Body: a slim, soft back with no muscle definition; slim waist; shoulders, hips and upper thighs slightly wider than a girl's; small, rounded buttocks in proportion to his hips, not oversized; smooth thighs with no seam line. Between the upper thighs, just below the buttocks, the bottom of his sac shows at a natural low height and normal adult size. Big bare adult feet, larger than a girl's, as in image 1, heels and soles complete. Black fingernails[, a small leaf tattoo on the thigh]. Male anatomy only.
```

#### 4.c.3 N270 nude, his left side (qwen, image 1 = N0, image 2 = S270)
```
EDIT REQUEST. Model: qwen-edit-uncensored. Image 1: {N0}. Image 2: {S270} (pose and scale guide, if two images are accepted). Two separate requests. Check before showing. No upscale.
PROMPT:
Image 1 is Taylor, a 22-year-old adult man, a femboy, with adult proportions, nude. Show the same nude man in exact side profile facing the left edge of the image, his LEFT side toward the camera, matching the pose, scale and framing of image 2: A-pose seen from the side, the near arm beside the body, standing straight, head facing the same way as the body. Same hair and volume; the long white strand hangs in front of his left shoulder with its red tip; red streak above his left temple; left ear piercings, eyebrow piercing, septum ring and lip stud in profile; plain black choker. Freckles and blush as in image 1, none on the chest. Body in profile: shoulders, hips and upper thighs slightly wider than a girl's; chest as in image 1, a small soft shape; small nipple[, pierced]; slim waist; small rounded buttocks, not oversized; slim soft back, no muscle. Groin in profile: a short, neat, dark-brown pubic patch at the base; a small soft flaccid penis hanging down in front of the sac; the sac lowest; normal adult size, natural, not sticking out. Big bare adult feet, larger than a girl's, as in image 1, with toes and toenails. Male anatomy only.
```

#### 4.c.4 N90 nude, his right side (qwen, image 1 = N0, image 2 = S90)
```
EDIT REQUEST. Model: qwen-edit-uncensored. Image 1: {N0}. Image 2: {S90} (pose and scale guide, if two images are accepted). Two separate requests. Check before showing. No upscale.
PROMPT:
Image 1 is Taylor, a 22-year-old adult man, a femboy, with adult proportions, nude. Show the same nude man in exact side profile facing the right edge of the image, his RIGHT side toward the camera, matching the pose, scale and framing of image 2: A-pose seen from the side, the near arm beside the body, standing straight, head facing the same way as the body. Same hair and volume; the black chunk falls over his right eye; right ear rings; septum ring and lip stud in profile; plain black choker; the long strand is on his far side and mostly hidden. Freckles and blush as in image 1, none on the chest. Body in profile: shoulders, hips and upper thighs slightly wider than a girl's; chest as in image 1, a small soft shape; small nipple[, pierced]; slim waist; small rounded buttocks, not oversized; slim soft back, no muscle. Groin in profile: a short, neat, dark-brown pubic patch at the base; a small soft flaccid penis hanging down in front of the sac; the sac lowest; normal adult size, natural, not sticking out. Big bare adult feet, larger than a girl's, as in image 1, with toes and toenails. Male anatomy only.
```

#### 4.c.5 Chroma fallback (generate from text; only after three qwen failures on the same view)
Chroma takes no image, so this text carries the whole identity. After it, make one qwen pass with the Chroma image as image 1 and FRONT as image 2: "make the face, hair, piercings and freckles match image 2; change nothing below the navel". That pass must not touch the groin.
```
GENERATE REQUEST. Model: Chroma. Portrait 2:3. Use the negative prompt below.
PROMPT:
Full-body anime character reference, front view, flat even light, flat light-grey background, crisp line art, cel shading. Taylor, a 22-year-old adult man, a femboy, adult face and adult body proportions, about seven heads tall, standing straight in an A-pose, arms out about 30 degrees, palms forward, feet shoulder-width apart, fully nude. Warm off-white messy spiky shag; a big black chunk over his right eye; a small dark-red streak above his left temple; one long thin white strand from his left temple hanging in front of his left shoulder to the collarbone, the last third dark red. Purple heavy-lidded eyes, thick lashes, rose-mauve eyeshadow, black winged liner, soft pout, neutral look. Pale skin, dense light-brown freckles on the nose, cheeks, shoulders, chest, arms, belly, hips and thighs; soft pink blush on cheeks, shoulders, elbows, lower belly and knees, none on the chest. Silver septum ring, two small studs under the lower lip, a piercing above his left eyebrow, silver rings and studs on both ears, a silver skull navel charm, plain black choker, black fingernails. Slim waist, shoulders, hips and upper thighs slightly wider than a girl's, a small soft chest with small nipples[, pierced], thin soft arms, no muscle. A short, neat, dark-brown pubic hair patch; a small soft flaccid penis lying on top of the sac, pointing down; the sac hangs lowest as one soft pouch with two testicles; normal adult size. Big bare adult feet, larger than a girl's, with toenails.
NEGATIVE:
vulva, labia, slit, vagina, female genitals, erect, erection, long penis, large penis, bushy pubic hair, pubic hair on the belly, shaved bare crotch, breasts, cleavage, large chest, muscular, abs, sinewy back, oversized buttocks, seam line across the thighs, chibi, oversized head, short legs, extra fingers, extra toes, clothing, underwear, blur, grain, black eyes, black hair, brown roots, tattoo
```
("about seven heads" is my estimate from L0's landmarks: chin at 20%, the crown under the spiky hair at about 6-7%, boot soles at 98%. It is a guide for a text-only model, not a canon number.)

**Nude check.** Use the clothed form, lines 1-7 and 13, plus:
- anatomy present and male, small, soft, the sac lowest, no slit;
- pubic hair short, neat and dark brown, top edge not above where it is in FRONT;
- feet complete with toenails;
- back view: buttocks in proportion; no seam line; back not sinewy; sac visible between the thighs at a natural height.

### 4.d Neutral expression sheet (seedream, image 1 = FRONT, one angle per request)

This covers the Ives goal ("Complete consistent turnaround with neutral face and even lighting for a 3D build") and the Ives idea of a "separate neutral expression sheet".
- **One head per request:** H1 front, H2 three-quarter his left, H3 profile his left, H4 three-quarter his right, H5 profile his right, H6 back of the head.
- **Assemble the sheet afterwards** with any image tool, at the same head size.
- **The check uses lines 1 (face read, head size), 3, 4, 5 and 6** against FRONT and against H1.

**The `[NEUTRAL]` block:**
```
[NEUTRAL] Neutral resting face: relaxed, mouth closed with the lips together in his soft pout, eyes open in his usual heavy-lidded shape, looking straight ahead along the line his head is facing, brows relaxed, no smile, no sneer, no blush beyond his normal cheek blush.
```

**Template** (replace `{ANGLE}` with one line from the list below):
```
EDIT REQUEST. Model: seedream-v5-5-edit. Image 1: {FRONT} (for H2-H6 also image 2: the locked H1). Two separate requests. Check before showing. No upscale.
PROMPT:
Image 1 is Taylor, a 22-year-old adult man, a femboy, with an adult man's face and adult proportions. Make a head-and-shoulders portrait of the same man, {ANGLE}. Same face, same features, same hair volume, same art style and line quality. Change nothing else about him.
[ADULT] [HEAD] [NEUTRAL] [FRAME-HEAD]   ← full blocks
```
`{ANGLE}` lines:
- H1: `facing the camera straight on, head level`
- H2: `turned 45 degrees so his face points toward the left edge of the image, showing more of his left side; the long red-tipped strand in front of his left shoulder is visible`
- H3: `in exact side profile facing the left edge of the image, his left side toward the camera; the strand, the red streak above his left temple, his left ear piercings, the eyebrow piercing and the two dots under his left eye are visible`
- H4: `turned 45 degrees so his face points toward the right edge of the image, showing more of his right side; the black chunk over his right eye is on the near side`
- H5: `in exact side profile facing the right edge of the image, his right side toward the camera; the black chunk over his right eye and his right ear rings are visible; the strand is on the far side, mostly hidden`
- H6: `seen from directly behind, the back of his head and neck; the dark-red streak on the viewer's left; only the red tip of the strand shows past his left shoulder; the plain black choker band at the back of the neck`

### 4.e Final upscale (once per finished image)
```
Upscale {id} once (2x; or 1.6x if 2x is refused). Nothing else: no edit, no re-render. Tell me the new media id.
```
Do this for FRONT, B180, S270, S90, N0-N90 and H1-H6, only after each one is locked. Never edit an upscale. If something is wrong with an upscaled image, go back to its 2K lock, edit that, and upscale the new lock.

---

## 5. OPEN items that change these prompts (with the default the prompts use)

| # | Item | Default in the prompts | Why it is open |
|---|---|---|---|
| 1 | Shirt off one shoulder (his left) or off both | As in L0: his left bare, a band to the neck on his right | *(Corrected 8 Dec: the default used to say "both, as in L0". L0 is not off both; it has the user's 6 Dec 4:23 AM cut.)* Venice asked "pull the sleeve back up onto the right shoulder, or leave it symmetric?" (8 Dec 12:18 AM); never answered. |
| 2 | Jeans colour: black or navy | Black, as in L0 | The 8 Dec 1:22 AM pick (BX13t7uueAsFcZ.0) was navy. L0 is black. The user never named a colour. |
| 3 | Gloss on the jeans and skin | "Same finish as image 1" | Ives open decision #3. The gloss arrived with the 7 Dec qwen pass. The user rejected a "shiny" bulge (6 Dec 5:06 AM). |
| 4 | Long strand length | As in L0, to his collarbone | The 6 Dec 6:28 AM pick ("Second is good.") was the collar-length strand, and L0 ends at the collarbone, so the two agree. Renders in between were longer. Nearly closed. |
| 5 | Two dark dots stacked under his left eye | Keep (they are in L0) | Never named by the user. Moles, or a two-ball under-eye piercing: the casual image draws them as two glossy balls with highlights. *(Corrected 8 Dec: this row said three; both images show two.)* |
| 6 | Lip-stud and eyebrow-ball colour | "Same colour as image 1" (they read dark in L0) | Venice calls them silver. |
| 7 | Which degree is which profile | 90° = facing image-right (his right side); 270° = facing image-left (his left side) | Venice's 6 Dec labels had the sides backwards. Files should be named by side. |
| 8 | Nipple piercings on the nudes | On, as "pierced" (no jewellery type) | Ives canon ("pierced nipples"). The chat never mentions them, and the opaque shirt hides them. The type was never set. |
| 9 | Leaf thigh tattoo | Off ("tattoo" in the Chroma negative) | Ives only, open decision #4; side and size never set. |
| 10 | Pubic patch shape outside the fly frame (nude) | "Short, neat, dark brown", top edge as in the front, not on the belly | The chat only ever showed it framed by the fly. |
| 11 | Choker, piercings and nails on the nudes | Kept (they are on his body, not clothing) | Not specified. |
| 12 | Toenail colour | Not stated in the prompts | Not specified anywhere. |
| 13 | Bulge direction | None (a soft mound, as in L0 and the 6 Dec "perfect" version) | The last direction instruction (6 Dec 4:31 AM, up and to the left) was for the outline version the user later replaced. |
| 14 | Which image is the base | L0 = dFKJniAN79LI9h.0 | The user's 8 Dec statement after the chat. The chat's last pick was BX13t7uueAsFcZ.0. |
| 15 | Boot heel | Block heel, as in L0 | *(Corrected 8 Dec: the blocks used to say "flat platform, no heel".)* The user's "Ye" (6 Dec 11:29:50 PM) agreed to the same boots in every view, not to a heel type; "flat, no heel" was Venice's wording. L0 shows a lug platform with a block heel, and the old wording asked for a change on every edit. |
| 16 | Chest size | Flat, with only a slight softness to the pecs (the user, 8 Dec late, log AU) | It replaces the 7 Dec "AA cups meaning they are subtle" (7 Dec 5:24:02 PM) and the archive's A-cup. L0 reads fuller, so §4.a.4 flattens any lock that still has L0's chest. |
| 17 | Freckles on the hands | Not in the prompts | "Hands" was Venice's word (6 Dec 6:27 AM and later). L0 shows none: the backs of the hands are gloved and the bare fingers are drawn pinker, without freckles. |
