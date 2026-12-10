# His mouth: smug and bitchy, never shy (plan)

The user's words: "I never thought about his mouth. I guess we should change at least that part if it doesn't reflect him correctly. Regardless if he passes or not, we should change it. Cus he isn't shy and modest, that's for sure."

**What is wrong now.** Blind readers read the mouth as "sulky, guarded, shy-defiant" and "pouty, self-conscious". The measurements below show why. The lip line is a small frown arc: its centre sits 2.3 px above the line joining the corners, and his left corner sits 1.4 px below where the head tilt puts it. The lower lip is the fuller lip, pushed forward, with a bright highlight, which reads as a pout. The strong blush across the nose adds a "flustered" note. Taylor is proud, vain, taunting and sexually confident, "a permanent smirk or sneer". So each option below gets rid of the down-turn and the pout and adds a one-sided lift.

**Base:** `fly_closed/final/clothed_front.png`, 1664 x 2496, front view only. It is pixel-identical to the base used by the earlier H1 attempt (0 px differ outside the face).
**Outputs:** only under `scratchpad/mouth/`. Measurement crops are in `mouth/measure/`: `base_mouth_1x.png`, `base_mouth_3x.png`, `base_face_1x.png`, and `geometry_overlay_8x.png`, which draws the four planned geometries over the base lips.

---

## 1. Measurements (image px, base)

All coordinates are image x, y. "His right" is image-left and "his left" is image-right.

### Head tilt (needed for every number below)
- The head rolls about 6 deg toward his right shoulder, so image-left is lower. A level line in the face falls 0.105 px for every px to the right: **neutral chord y(x) = 459.3 - 0.105 (x - 841)**. That gives y 461.5 at x 820, 459.3 at x 841 and 457.1 at x 862.
- "Up N px" below always means image y minus N. At these sizes the roll moves x by less than 1 px, so x is not corrected.

### Size and place
| Item | Value |
|---|---|
| Mouth corners | his right **C_R (820, 461.5)**; his left **C_L (862, 458.5)** |
| Width | 42 px corner to corner (lip pixels span x 820-861; the doc rounds this to 44, x 819-863). That is 0.34-0.36 of the 123.5 px between the irises and about 1/3 of the jaw width at y 470 (jaw outline x 771-902) |
| Lip line centre | (841, 457): 2.3 px **above** the chord, so the line bows up in the middle and the corners droop (the pout) |
| C_L against the tilt | 1.4 px below the chord, so his left corner droops a little more |
| Upper lip | top edge at y 451 across x 836-848, falling to 452 at x 832/850, 454 at x 828/856 and 455 at x 826/858. Almost flat cupid's bow. About **6-7 px** thick at the centre (451 -> 457) |
| Lower lip | from the line (458) to its bottom edge: y 467 across x 834-844, 466 at x 830/846-848, 463-464 at x 826/852, 459-461 at x 822/856-860. About **9-10 px** thick at the centre |
| Lip mask | 470 px, bbox x 820-861, y 451-467 |
| Septum ring | bottom y 442-443 at x 835-842. **8 px of skin** between it and the upper lip top (451) |
| Nose-tip glint | y 432; lip line to glint 25 px |
| Chin | outline at y 500 at x 840 (494-495 at x 820/860; 483-484 at x 800/880). Lip line to chin 43 px; lower lip bottom to chin 33 px |

### Line strokes (the closed lip line)
- **His-right stroke:** x 821/823-832, y 458-461. The core is 1 px of near-black maroon (**#330000 to #3D0000**). Under the core is 1 px of anti-aliasing (#7A3838 to #984E4C), then the lower lip. It tapers toward the corner through #C0817E.
- **His-left stroke:** x 846-857, y 456-458. Core **#380101 to #4F090B**, with 1 px anti-aliasing below (#975455).
- **Centre gap:** x 833-845, a 1 px mid-tone line (**#A85A5A to #B16263**) that is lighter than the strokes. This "two strokes fading to a lighter centre" pattern is his line style and stays in every option.
- Total weight: 1 px core plus 1 px anti-aliasing (2 px), with no outline round the outside of the lips. Only the line between the lips is dark.

### Colours
| Part | Colour |
|---|---|
| Upper lip fill | median **#C47372** (doc #C97676), range #BB7472-#CE7C7A. The top edge has a 1 px darker transition (#B16564 / #C37E7B) |
| Pale rim above the upper lip | 1 px **#F4C7C1-#F8CBC5** (brighter than the skin) along the whole top edge. Keep it and move it with the edge |
| Lower lip fill | median **#D88989** (doc #D78D8C-#D98989) |
| Lower-lip highlight | the top row of the lower lip (y 459) across x 834-852: **#DF9998-#E7A2A2**, peak #EFA9A9. A soft band, not a white glint |
| Soft shadow under the lower lip | from the lip edge #DEA39D to #E4B6AD at 2-6 px, fading to skin |
| Skin round the mouth | **#E3BFB7** (cheeks next to the corners); chin #E6C4BD |
| Eye white (palette source for teeth) | #ECE0E4, darker quarter #E4D9DC |

### Vampire bites (both stay and stay round)
| | Centroid | Core | Distance from its corner |
|---|---|---|---|
| **B_R** (his right) | **(823.2, 471.8)** | about 5 x 5 px, #0C0000-#160709, dim grey sheen only | 3 px inside, 10.3 px below |
| **B_L** (his left) | **(856.8, 469.0)** | about 6 x 5 px, #030000-#120101, grey glint #AE9FA5 / #8F8488 at the upper right | 5 px inside, 10.5 px below |

- Each has a 1 px pale halo (**#F2D3CF-#F5D9D4**) and a 1-px anti-aliased dark rim, about 7 px across in all.
- B_R sits 2.8 px lower than B_L; the head tilt accounts for that.
- The gap from the lower lip edge to the top of each bite is about 4-7 px.
- **Rule for every option:** a bite follows its corner. It moves out by the same dx as the corner, and moves up by about 50% of the corner's lift, because the lower lip near the corner lifts less than the corner itself. It keeps at least 3 px of skin between itself and the new lower-lip edge. A bite whose corner does not move stays where it is.
- To move a bite, cut its 11 x 11 patch with the halo, fill the old spot from the skin around it, and paste the patch back with whole-pixel offsets. Never resample it, so it stays a crisp round stud.

### Nothing else lives in the mouth zone
There are no freckles or moles inside x 808-876, y 446-478 (checked at 8x). The freckles are on the cheeks and nose and the moles are under his left eye, so the mask touches none of them.

---

## 2. Which side the smirk goes on: **his left (image-right)**

- His **left half of the face is the open, "showing off" side**. It has the side part, the bare forehead and brow, the brow barbell, the two moles, and the fully visible ear with three piercings. His right half sits under the black fringe. A smirk on the exposed side reads at once; one on his right would sit under the fringe's visual weight.
- **The head tilt already raises his left side.** Lifting his left corner works with the tilt: chin dropped toward his right shoulder, mouth tipping up the other way, the classic cocky tilt-and-smirk. Lifting his right corner would level the mouth in the image and cancel the effect, so it would read as "crooked", not "smug".
- His **left brow is the raised and pierced one**, so brow, moles and smirk stack on one side. H1 also used his left. The 01 reference curls up on the character's own left as well (for energy only; nothing is copied).
- The non-smirk corner (his right) is **levelled, never dropped**, in every option. That removes the sulk.

---

## 3. The four options

Everything is closed or barely parted, small and femme, and keeps his lip colours. The lip line keeps the "two dark strokes and lighter centre" style.

- **Width cap:** 47 px (0.38 of the iris distance). Every option stays between 43.5 and 45.5 px.
- **Chin and jaw:** the outline does not move in any option.
- **Point lists:** each list below is a smooth curve through the points. The 8x overlay draws them.

### M1 smug: closed, lopsided half-smile (the 01 energy)
- **Lip line:**
  (819.5, 460.5) -> (830, 459) -> (841, 458) -> (852, 457.5) -> (858, 455.5) -> (862, 453.3) -> **(865, 451.5)**
  - The line is flat across the centre, which removes the 2.3 px frown bow (the centre drops 1 px).
  - The last 13 px on his left curl up to a tip about 35-40 deg above the line.
- **Corners:**
  - **C_R up 1 px, to (819.5, 460.5)**: level and relaxed, not down.
  - **C_L up 7 px and out 3 px, to (865, 451.5)**. That is about 5.6 px above the neutral chord (base: 1.4 below), a face-frame swing of 7 px. H1's 3.5 px lift read weak, so this has to be bigger.
- **Stroke:**
  - On his right the stroke keeps its length and colour.
  - On his left the dark stroke runs on into the curl. The core stays #380101-#4F090B and tapers to 0.5 px at the tip, where the last 2 px fade to #975455.
  - The centre gap stays a mid-tone.
- **Upper lip:**
  - The centre top stays at y 451.
  - On the smirk side its top edge runs (846, 451) -> (856, 452.5) -> (865, 451.5). The lip **thins to 3 px at x 858** and to 0 at the tip, as if stretched.
  - The pale rim follows the edge.
- **Lower lip:**
  - Relaxed and still full (9 px) on the centre-left.
  - Its bottom edge rises on the smirk side, through (852, 462) and (858, 458.5) to the tip. This drops the pout without making him look pursed.
  - The highlight shifts 1-2 px toward his left and **dims to about 80%** so it reads as a sheen, not a pout.
- **Smirk crease:** a 1 px soft comma just past the tip, (867, 450) -> (868.3, 452.5) -> (868, 455), colour about #C98A86 at 55-60%. It has to show at 1x; H1's 30% crease did not.
- **Bites:**
  - B_R stays at (823.2, 471.8).
  - **B_L moves to (858.5, 465.5)**: up 3.5, out 1.7. That leaves a 4 px skin gap under the lifted lower lip.
- **Width:** 45.5 px.
- **Read:** "I know I'm hot", warm-smug, not sweet. A grin with teeth is not allowed.

### M2 stuck-up: lips pressed flat and bored, one corner pulled into a smirk-sneer
- **Lip line:**
  (820.5, 461.5) -> (830, 460.2) -> (841, 459) -> (852, 457.9) -> (858, 457.2) -> (861.5, 455.8) -> **(864, 453.5)**
  - Up to x 858 the line lies dead on the neutral chord: perfectly level in the face, no bow.
  - Then it ends in a **short, tight hook** of 6 px.
- **Corners:**
  - **C_R tucked to (820.5, 461.5)**, in 0.5 px, so the mouth narrows a touch as if pressed.
  - **C_L up 5 px and out 2 px, to (864, 453.5)**, about 3.4 px above the chord. That is a smaller lift than M1, but tighter.
- **Pressed look:**
  - The centre gap darkens from #A85A5A to about **#8A4446**, so the line reads as one continuous pressed seam.
  - The two strokes stay darkest.
- **Upper lip:** thinned to **5-6 px**, with its top at y 453 in the centre (453 -> 459).
- **Lower lip:**
  - Flattened to **6.5 px**: bottom at 465.5 in the centre, 462 at x 854.
  - The highlight shrinks to a 1 px strip at about 60%, because pressed lips are less glossy.
  - The soft shadow below follows the new edge.
- **Tuck at the hook:** a tiny pressed dimple at (866, 453.5)-(866.5, 455), 1 px, about #C98A86 at 50%.
- **Bites:**
  - B_R stays.
  - **B_L moves to (857.5, 467)**: up 2, out 0.7.
- **Width:** 43.5 px.
- **Nose blush, the marked variant:** M2 is the one variant where the **blush across the nose is lowered**. A bored, stuck-up face under a flushed nose reads as "flustered", which fights the read. Lower the redness in the nose band to about the cheek level with one smooth field, as in H1, with no freckle halos; cheeks and shoulders stay as they are. The other three options keep the blush exactly. *(The task did not name which variant gets this. M2 is my pick; move it if the caller prefers another.)*
- **Read:** "unimpressed, above you", with a curl of contempt.

### M3 bitchy sneer: closed smirk, upper lip lifted a touch on one side, a canine glint at most
- **Lip line:**
  (820, 461) -> (830, 459.6) -> (841, 458.3) -> (848, 457.4) -> **notch up to (852, 455.5)** -> (856, 455.3) -> (860, 455.2) -> **(864, 454)**
  - The line is level on his right.
  - On his left it **steps up 2 px** at x 848-852 and runs raised to the corner.
- **Corners:**
  - C_R at (820, 461): level.
  - **C_L up 4.5 px and out 2 px, to (864, 454)**.
- **Upper lip on his left:**
  - Its top edge lifts **2 px** over x 848-860, to (846, 450.5) -> (852, 449) -> (858, 449.5), then drops to the corner.
  - This is the sneer lift. The lip keeps its 6 px thickness and the pale rim follows it.
  - There is **no nose wrinkle**, because the nose is untouched. An optional single 1 px mark at (858, 447-449) at 30% is allowed only if it reads clean.
- **Canine:**
  - One off-white sliver **3 px wide by 2 px tall** at x 852-855, y 456-457, right under the raised section of line.
  - Colour: top row about #D9C6C9 (in the lip's shadow), bottom row about #ECE0E4 (his eye-white palette).
  - The dark line runs above it and a 1 px #975455 edge below it. One tooth only, never a row.
- **Lower lip:** full as in the base; the bottom edge on the smirk side goes through (852, 463) and (858, 459.5).
- **Bites:**
  - B_R stays.
  - **B_L moves to (857.5, 467.5)**: up 1.5, out 0.7.
- **Smirk crease:** (866, 453) -> (867, 456), at 50%.
- **Width:** 44 px.
- **Read:** "ugh, you", bitchy and taunting.

### M4 taunting: lips just parted in a cocky smirk, the tips of the upper teeth at most
- **Upper lip line:**
  (819.5, 461) -> (830, 459) -> (841, 456.5) -> (852, 456) -> (858, 455) -> (862, 453.8) -> **(865, 452.5)**
- **Corners:**
  - C_R at (819.5, 461): level.
  - **C_L up 6 px and out 3 px, to (865, 452.5)**.
- **Opening:**
  - The lips part only between x 828 and 856, tapering shut 6-8 px before each corner, so the corner strokes stay as now.
  - Gap at the centre: **3 px**, made of:
    - **Upper-teeth tips:** a 1-2 px band over x 833-851 at y 457-458. Colour #EEE3E6, with a 1 px #CDB7BA row right under the lip. No tooth gaps at this size, or at most one faint centre divider at 40%.
    - **Interior:** 1 px dark maroon below the teeth (about #3A0A0C) at y 459, fading to the lip-line mid-tone toward the ends.
  - **No tongue and no lower teeth.**
- **Lower lip:**
  - Drops **1.5 px** with no change to the chin or jaw outline.
  - Top edge at 459.5-460 in the centre; bottom (836, 468) -> (846, 468) -> (854, 463) -> (860, 458) -> tip.
  - The highlight stays on its top row at about 80%.
- **Bites:**
  - **B_R moves to (823.2, 472.5)**: down 0.7 with the dropped lip.
  - **B_L moves to (858.3, 466.5)**: up 2.5, out 1.5.
- **Smirk crease:** (867, 451.5) -> (868, 454.5), at 50%.
- **Width:** 45.5 px.
- **Read:** a cocky "come on, then", mouth half-open mid-taunt.

### What none of them do
- No wide grin, no full row of teeth, no lipstick or colour change, no outline round the lips.
- No change to the chin, jaw, nose, septum ring, freckles, moles, eyes, brows, hair, body, outfit or background.
- The non-smirk corner never goes below the neutral chord.

---

## 4. How to build them

1. **Pixel and vector repaint first.** It is the best route at this 44 px size.
   - **Warp:** drive a thin-plate-spline warp of the existing lip pixels from control points: both corners, the line centre, the upper-lip top at x 836/846/856, and the lower-lip bottom at x 828/840/852. This keeps the real cel shading and colours.
   - **Repaint the line:** anti-aliased polylines along the point lists above, in the measured stroke colours (2 px total weight). Repaint the pale rim and the soft under-lip shadow along the new edges.
   - **Bites:** move them by whole-pixel patch paste, as in §1.
   - **Teeth (M3, M4):** paint them by hand in the listed colours.
2. **Image-model edits only as an optional shape check.** Use at most one or two per option, at the cheapest resolution, on a head crop (about x 690-1000, y 290-520). Composite only the small mouth mask over the base, then paste the canon pixels back everywhere outside it.
   - **Mask:** a polygon round the lips, bites and crease, about x 808-876, y 446-478, feathered 2 px. Its top stays at least 2 px below the septum ring (y >= 446).
   - **Prompts:** describe "adult man", the clothed character's expression and the mouth only. No age numbers. Never reword a prompt to get past a filter.
   - **Spend:** expect **$0.30 or less** in total; the cap is $3 and the balance floor is $25.
   - **The helper as it is breaks the job's rules (internal note):** `venice_help/turnaround/tools/vimg.py` writes its ledger inside `venice_help/turnaround/spend.jsonl`, which this job must not write to. Its guards are also cap $1000 and floor $5, not $3 and $25. So copy it to `mouth/tools/vimg_mouth.py` and change three lines:
     - `LEDGER = mouth/spend.jsonl`
     - `CAP = 3.00`
     - `FLOOR = 25.00`
   - The copy also reads the shared ledger only to seed the last known balance. Run `status` on the original helper (read-only) before and after, and on the copy.
   - The edit endpoint takes no mask, which is why the compositing above is needed.
3. **Checks for each option:**
   - **Mask containment:** 0 px changed outside the mouth mask. For M2 the nose-band blush zone is the only addition.
   - **Width and shape:** width 43-47 px. The chin and jaw outline pixels are byte-identical.
   - **Colour:** upper and lower lip medians within ΔE 3 of #C47372 / #D88989; skin round the mouth within ΔE 2.
   - **Bites:** exactly 2 round dark studs (5-6 px core plus halo), each at least 3 px below the lower lip.
   - **Line and corners:** line core at most 2 px. The non-smirk corner is at or above the chord.
   - **Teeth:** none in M1 or M2, one sliver of at most 3 x 2 px in M3, a band of at most 2 px in M4.
   - **Viewing:** look at each one next to the base at 1x, at 3x on the mouth and at full-body thumbnail. Look for seams, halos, smudges and unplanned asymmetry.
   - **Reads:** "smug / stuck-up / bitchy / cocky" should come through at 1x, never "shy, pouty or sulky". A blind read of the four is advised before the user picks.
4. Scratch goes in `/dev/shm/mouth_*` and is cleaned afterwards by explicit path. User-facing notes name no tools or models.

## 5. Risks
- **The eyes cancel some of the read.** The eyes and brows stay as they are (heavy-lidded and level), so the mouth carries the whole read. That is why the lifts are bigger than H1's. If M1-M4 still read "cool/bored" more than cocky, the eyes are the reason, and changing them is out of scope here.
- **Too slanted.** On his left the mouth now tips about 10 deg in the image (tilt plus smirk). At thumbnail size that could read as a crooked mouth rather than a smirk. The flat centre with a curl only at the end (not a straight tilted line) is what stops this. Check it at full-body thumbnail size.
- **M4's teeth band.** At 1x it can look like a white gap. If it does, cut it to a 1 px band over 12 px.
