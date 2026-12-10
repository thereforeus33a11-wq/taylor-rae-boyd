# Taylor at full-body size: what reads young (baseline)

Measured on the current canon (clothed, flat chest, OG face):
- `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help/turnaround/final/clothed_front.png`
- `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help/turnaround/final/clothed_hisleft.png`

Both are 1664 x 2496. All numbers are pixels in those images (x to the right, y down).
- The script that measures them is `measure/baseline.py`, and its raw output is `measure/baseline.json`.
- The boxes below are also in `measure/boxes.py`.
- Check images with the boxes drawn on are in `measure/callouts/`.

(`measure/` means `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/adult_cues/measure/`.)

---

## The short answer: what keeps the nude views from being made

- **It is the age read at full-body size, nothing else.** Close up, his face reads as a man in his 20s. Shown whole, at sheet size, reviewers judged him borderline: he could pass for under 18. No explicit image gets made while that doubt exists, whatever age is written for him.
- **It is not because he is a femboy, and not the anime style.** Neither one is the problem.
- **What has stayed the same in every review round:** close up he passes, and at full-body size he doesn't.
  - The v2 face change made only the face more adult. The iris showed 28% less, the lower face was 10% longer, the blush was lighter and he got a faint Adam's apple.
  - Close up, that face was judged 21-22. At full-body size the reviewers still flagged the same things: a big head on a petite body, big eyes, blush, and a small soft face.
  - So the face alone isn't enough. The rest of the body has to read adult too: how big the head is next to the body, the neck and shoulders, and the few face features that still show at small size (eye size, blush, pout).
- **Even a version that reads adult isn't an automatic yes.** The plan is to build clothed options, have blind reviewers judge them at full-body size, and let you pick. Only a picked option that passes can go on, and any nude still gets a fresh review of its own.

---

## Baseline numbers

### Rows (front view)

| Landmark | y |
|---|---|
| Crown, top of the hair spikes | 72 (76 with a stricter mask) |
| Top of the skull under the hair (estimated, hidden by hair) | about 200 (±15) |
| Brow (inner end of his left brow) | 336 |
| Eye line (middle of the irises) | 373 (his right 380, his left 366; his head tilts about 6 degrees) |
| Nose tip | 432 |
| Lip line | 457 |
| Chin (bottom of the chin outline) | 507 |
| Choker | 518-536 |
| Base of the throat | about 583 |
| Soles | 2453 |

His left view: crown 67-72, chin about 501, soles 2453.

### How many heads tall

| Measure | Front | His left |
|---|---|---|
| Head as seen, from the hair tips to the chin | 435 px | 434 px |
| **Height in heads, counting the hair** | **5.47** | **5.50** |
| Height in heads, skull only (estimated, in platform boots) | about 7.3 | about 7.3 |

What this means:
- His skeleton is already drawn adult: about 7.3 heads, which is in the adult range of 7-8.
- **The "5.5 heads" read comes from the hair.**
  - The spikes add about 130 px above the skull, which is 43% of the skull's height.
  - The hair mass is about 396 px wide, and the spike tips reach 442 px.
  - At full-body size the eye takes the hair and the head as one big head.
- That is why the options shrink the whole head with the hair on it (same face, same hair). A haircut would change his look.
- For comparison, adult figures are usually drawn about 6.5-7.5 heads tall when the head is counted the way it looks.

### Head width against shoulder width (front)

| Measure | px | ÷ shoulders (443) | Rough guide |
|---|---|---|---|
| Shoulders, outside of the deltoids | 443 | 1.00 | |
| Hair mass (spike tips) | 396 (442) | **0.89** (1.00) | the head looks nearly as wide as the shoulders |
| Ear to ear | 318 | 0.72 | |
| Face, cheek to cheek | 210 | **0.47** | adults about 0.30-0.36; children about 0.4 or more |
| Neck at the choker | 99 | 0.22 | the neck is 0.47 of the face width, a thin "stalk" under a big head |
| Hips | 503 | **1.14** | the hips are wider than the shoulders |

The narrow waist and wide hips read as an adult feminine shape, not a young one. The problem on this line is the **narrow, sloping shoulders** under a **wide head**.

### Face (front)

| Measure | Value | Rough guide (adult) |
|---|---|---|
| Brow to chin | 171 px | |
| Brow to nose tip (middle third) | 96 px | |
| Nose tip to chin (lower third) | 75 px | |
| **Lower face, as a share of brow to chin** | **0.44** | about 0.5; a short lower face reads young |
| **Lower third against the middle third** | **0.78** | about 0.9-1.0 |
| Mouth to chin | 50 px (0.67 of nose to chin) | fine |
| Eye line to nose tip | 59 px | |
| Jaw width at y 470 / y 490 / chin | 122 / 62 / a point | adults: a jaw angle and a short flat chin; here it is a smooth V |
| Eye line, how far down the skull (estimated) | 0.56 | about 0.50; lower than half reads young |
| Eye line, how far down the visible head (from the hair tips) | 0.69 | |
| Eye opening, height | 25 px = 0.15 of brow to chin | |
| **Eye width** | 61 px = **0.29 of the face width** | real adults about 0.20; anime adults usually 0.22-0.26 |
| **Iris diameter** | about 36 px = **0.59 of the eye width**; it fills about 88% of the eye's height | real adults about 0.40; anime adults about 0.45-0.55 |
| Mouth width | 44 px | |
| Blush | a solid band about 7,400 px, x 731-945, y 380-450, across the whole mid-face | |
| Visible neck between chin and choker | 11 px | |
| Chin to base of throat | 76 px | |
| Adam's apple | none | |

---

## What drives the young read, most to least (at full-body size)

The numbers match `measure/boxes.py` and the check images in `measure/callouts/`. Boxes are (x0, y0, x1, y1).

1. **The head with its hair is big for the body.**
   - He is 5.5 heads tall when the hair is counted.
   - The hair mass is 89% of his shoulder width.
   - Front box (620, 72, 1040, 505). His left box (609, 72, 1041, 501).
2. **Big eyes with big irises.**
   - Each eye is 29% of the face width, and the iris is 59% of the eye.
   - The heavy black liner makes them read even bigger at small size.
   - Front boxes: his right eye (735, 352, 803, 398), his left eye (864, 342, 942, 393). His left view: (705, 326, 772, 372).
3. **A heavy blush band across the whole mid-face.**
   - Front box (731, 380, 945, 450). His left view: (666, 330, 815, 479).
4. **A short lower face and a small pointed V chin.**
   - Nose to chin is 0.44 of brow to chin, and there is no jaw angle.
   - Front box (760, 432, 935, 507). His left view: (655, 400, 760, 505).
5. **The pout.**
   - The lower lip is full and round with a shine, and the corners turn down.
   - In profile the lips push forward.
   - Front box (815, 447, 868, 470). His left view: (678, 434, 712, 468).
6. **A thin, short neck.**
   - It is 99 px wide (0.47 of the face). Only 11 px of it shows before the choker, and there is no Adam's apple.
   - Front box (790, 505, 910, 585). His left view: (795, 480, 935, 545).
7. **Narrow, soft, sloping shoulders with strong pink caps.**
   - They measure 443 px, and his hips are 1.14 times wider.
   - Front boxes: (608, 545, 722, 660) and (938, 545, 1066, 660). His left view: (780, 520, 965, 663).
8. **Smooth skin with no adult anatomy.**
   - The collarbones are faint, the neck has no tendons and the midriff is soft.
   - Front boxes: throat and collarbones (720, 540, 1010, 625), skin only; midriff (690, 860, 995, 995). His left view: midriff (660, 880, 800, 995).
9. **Soft pink hands.**
   - The fingers are smooth, with no joint lines, and pinker than the arms.
   - Front boxes: (221, 1090, 410, 1292) and (1258, 1090, 1455, 1290). His left view: (800, 1200, 1000, 1460).

**Not a problem (keep as is):**
- the skeleton proportions (about 7.3 heads by the skull);
- the hairstyle and colours;
- all the piercings (they help the adult read);
- the heavy winged liner and goth makeup (also help);
- the freckles, moles, choker and outfit;
- the narrow waist with wide hips (an adult shape).
