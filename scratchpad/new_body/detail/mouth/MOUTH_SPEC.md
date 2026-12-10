# MOUTH_SPEC: mouth touch-up on the new body (MA "more detail", MB "more detail + his look")

Owner, 10 Dec: "Can ya touch up his mouth too?" Earlier, 9 Dec: "we should change at least that part if it doesnt reflect him correctly ... he isnt shy and modest, thats for sure." Decisions CN, CQ, CW, EA, ED, EE.

Both variants are painted in code (numpy/PIL/scipy) on T5's own mouth, matched to his painted style, the same way the v3 eyes were done (BUILD_EYES3.md: work at 8x nearest-upsampled, paint/warp, area-average back, so untouched pixels return exactly). No image model is planned; nothing in this spec needs one.

All coordinates are full-image pixels in the 1936x2903 files. "His right" = image left; "his left" = image right.

---

## 0. Read this first: the "lip piercings" are his fangs

- T5's mouth box has **no lip-piercing metal**. The two pale triangles hanging from the lip line at the corners are his **fangs** (teeth): warm grey-white fill (#BDA5A1 in shadow, #DECEC7 lit) inside a dark warm-brown outline (#5E3E37 / #5D4B44). There is no metallic gradient, no ball and no ring.
- That matches the decisions log: DB "The head comes with the new body: black/red undercut, red eyes, **fangs**, its piercings"; DC/DD "The new head's piercings replace the old septum ring and vamp bites". A blind reader of T5 also named "the cute fangs" (log line ~1970). The old "vampire bites" (black ball studs) belong to the old head and are gone.
- The new head's face piercings are the brow stud, the nose stud/ring (nostril, about x 922-935, y 389-406) and the ear hoops. All of them are outside the mouth box.
- **This spec therefore applies the task's piercing rules to the fangs.** Their pixels are locked in MA. In MB they ride with the lip, and nothing about their shape, colour or outline is redrawn. If the lead really meant metal on the lip, there is none to keep. Adding lip piercings would be a design change for the owner to ask for.
- The identity file §1 still says "two black studs just under your bottom lip" and "a closed dusty-rose pout". That text predates the new head. The art wins here, and fixing the canon text is a later job, not this one.

---

## 1. Study: his mouth as T5 paints it

Crops are in `mouth/study/`: `T5_face_2x.png`, `T5_mouth_4x.png`, `T8_mouth_4x.png`, `T8_mouth_8x_grid.png`, `T8_lowerface_4x.png`, `T8_nose_mouth_6x.png`, `T8_chin_6x.png`, the stretched-lightness views `T8_mouth_Lstretch_6x.png`, `T8_mouth_litstretch_8x.png` and `T8_mouth_shadowstretch_8x.png`, and `geometry_overlay_8x.png`. Numbers come from `tools/measure.py`, which writes `measure/measure.json`.

**The mouth box is untouched T5.** T5, T7_E1, T7_E2, T8_E1 and T8_E2 differ by 0 px inside the mouth box (14 px differ in the 6 px ring around it, from round 3's freckle and flush pass). One mouth patch therefore serves both T8_E1 and T8_E2.

**Head axis.** The iris centres are (1002, 339) and (898.5, 348), so the eye axis slope is -0.087 (head roll of -5.0°). The level line through the mouth centre is
`y_lev(x) = 433.9 - 0.087·(x - 950)`.
The mouth centre and cupid's-bow dip are at **x 950**. The centre dash of the line (x 947-953) sits there. The face is turned slightly toward image-left: the chin tip is at about (950, 493) and the nose tip at about (930, 400).

**The line.** One soft painted mouth line, with no separate lip outlines. Its centre path, smoothed (`tools/geom.py: yA`), is:

| x | 913 | 916 | 919 | 922 | 925 | 928 | 931 | 934 | 937 | 940 | 943 | 946 | 949 | 952 | 955 | 958 | 961 | 964 | 967 | 970 | 973-988 | 990 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| y | 444.3 | 443.6 | 442.7 | 441.4 | 440.9 | 439.7 | 438.1 | 437.3 | 436.4 | 436.4 | 435.9 | 434.8 | 434.0 | 433.0 | 432.2 | 431.6 | 431.3 | 431.1 | 431.1 | 431.2 | 431.6 | 431.9 |

- **Corner tips:** his right at (912.5, 444.5); his left at (990.5, 432.1). Width is 78 px.
- **Against level:** his right corner is **7.2 px below level** and his left corner 1.5 px below. The mouth is an arch with a strong droop on his right side, and that droop is what read as "sulky, sullen, guarded" on the old head. It does not fit him (§9: "a permanent smirk or sneer"; CN).
- **Weight and colour along the line** (vertical FWHM; min L = mean of RGB):

  | x | FWHM | min L | colour | what it is |
  |---|---|---|---|---|
  | 913-922 | 3-5 px | 59-95 | #754942 | Line merges with the left fang's top: a dark blob |
  | 928-936 | 2-3 px | 73-132 | #804B3F | |
  | 938-946 | - | ≥150 | | **Break.** The lit lower-lip lobe touches the line here. This is a style feature: keep it. |
  | 947-953 | 3 px | 92-128 | #7C5E4F | Centre dash |
  | 954-969 | 2-3 px | 146-182 | #C0A097 | Very faint. Readers' "faint upper lip" complaint lives here. |
  | 970-989 | ~3 px | 92-120 | #5F4F47 to #937E75 | Line over the right fang; its top edge is the fang's top |

- **Face line work for comparison.** Chin/jaw outline: 2.5-3 px, near-black red-brown (#2x0x0x), at y 471-493 below the box. Lower eyelid strokes: 0.95-1.6 px. The nose has no outline (cel shading only). Paint softness everywhere is about σ 0.45-0.5 px at 1x (about 2 px transitions).

**The fangs** are masks in `measure/fang_left_mask.npy` and `measure/fang_right_mask.npy`, plus `measure/fangs_T5.png`. Each unit is outline + fill + the line segment over it, dilated 1 px for anti-aliasing; 517 px in all.

| fang | bbox (dilated) | top edge | tip | in light |
|---|---|---|---|---|
| left (his right) | x 912-935, y 436-459 | from (914, 444) to (933, 437.5): slopes with the drooping line | (924, 458) | in cel shadow |
| right (his left) | x 968-991, y 429-452 | level at y 431-432 | (980, 451) | lit |

Both hang vertically and both sit at the corners. The outer top of the left fang is at the corner tip (0.5 px clearance), and the right fang's outer edge is 0.5-4 px from the corner. That is the same "crowding the corners" readers flagged on the old bites.

**Lips as painted.** There is no lip colour: the lips are skin. The **lower lip** exists only as a lit lobe:
- it spans x 937-958 and y 437-446, at L 225-230;
- its pointed left end pokes into the cel shadow at x 937;
- a cel **under-lip shadow** (L ~176-183, #D7A699) sits under it at x 936-952, y 446-456, with its edge curving down-left to (942, 465).

On the lit side (x > 958) there is no under-lip shading at all. The **upper lip** is not painted: above the line is flat skin, with a faint bright rim at y 429-431.

**Skin and cel shading.**

| | colour | Lab |
|---|---|---|
| Lit skin | #FAE0D3 | L 90.9, a 6.9, b 9.6 |
| Shadow skin | #D9A497 | L 71.9, a 17.8, b 14.4 |

- The cel boundary runs down from the nose at x 935-942 (y 405-437), crosses the line at x ~937, then follows the lobe and under-lip shadow edge to the chin.
- Grain (high-pass std per channel): lit about 1.0, chin about 1.5, shadow about 1.9.

**His flush family**, for the lip colour:

| area | colour | Lab |
|---|---|---|
| Lit cheek | #E5ADA1 | L 75.6, a 18.8, b 14.0 |
| Shadow cheek | #D79085 | L 66.8, a 25.2, b 17.1 |
| Nose | #D29D96 | |

**Philtrum and nose.** The philtrum zone is lit, flat skin at x 942-960, y 412-429 (#FAE4D5). There is no groove painted. The nostril and the nose piercing end at y ≤ 406, and the hair-strand tip ends at about (958, 404).

**What the earlier rounds teach** (mouth/RESULT.md, mouth3/RESULT.md, DECISIONS CN/CQ/CW):
- A small closed downturned mouth read "flat sulky pout / sullen, guarded" (sulky 7.8-8.0).
- A closed sly lopsided half-smile, with one corner up about 5 px above level and the other level, read "sly half smile / lopsided knowing smirk": smug 7.0-7.6, sulky ≤2, femme kept. That is the pick for MB.
- Flagged:
  - piercings crowding the corners;
  - a faint upper lip on the closed half;
  - teeth as a flat strip (MB shows no teeth band);
  - glossy pink lips (both variants stay matte, in his skin/flush family, with no white specular).
- At full-figure size the mouth difference is small. The read lives in the face crops.

---

## 2. The mouth box and what must not change (both variants)

**Mouth box** = `measure/box.png` (255 = editable, 5,343 px):
- columns x 902-999 and rows y 412-466;
- clipped so every pixel is at least 5 px above the chin/jaw outline core.

  Bottom row per column:

  | x | 902-985 | 990 | 995 | 999 |
  |---|---|---|---|---|
  | bottom row y | 466 | 465 | 461 | 458 |

- **0 px may change outside the box.** Inside the box, every change fades to 0 over the 3 px next to the box edge, except the drawn line and fang pixels, which do not reach the edge.

**Locked in both variants (0 px change):**
- Everything outside the box:
  - nose, nostril and nose piercing;
  - the hair strand;
  - brows, eyes and freckles above y 412;
  - cheeks outside x 902-999;
  - chin and jaw outline, face outline, neck, choker.
- The nose's cel-shadow edge above the lip: x 930-942, y 412-428. This keeps T5's light/shadow boundary.
- T5's under-lip **cel shadow shape** at x 936-957, y 446-466. Its boundary pixels stay where they are; in MA they may be tinted, see below.
- In MA only:
  - the fang units, `measure/fangs_T5.png`, 517 px;
  - the corner tips' positions, (912.5, 444.5) and (990.5, 432.1), within ±0.3 px.
  - `measure/lock_MA.png` = outside box ∪ fangs ∪ nose edge.
- In MB: `measure/lock_MB_static.png` (outside box ∪ nose edge). The fangs are not locked in place. They move by the displacement field in §4, and their colours and outline are kept (see the MB checks).

**General rules for all new paint:**
- Paint at 8x (nearest upsample), then area-average to 1x.
- Layer softness σ 0.5-0.8 px at 1x. No hard edge anywhere except the existing line and fangs.
- Re-add grain to painted skin and lip pixels at the local std: about 1.0 lit, 1.9 shadow, per channel.
- **Matte:**
  - no lip pixel lighter than the local skin (lit lip L* ≤ 90.5);
  - no pixel with a channel above 252;
  - lip chroma C* ≤ 26;
  - no white or specular dot anywhere in the box.
- Lip colour is a **tint over his own pixels**, not a fill: his cel shading and grain must show through. Each tint layer below gives its colour for the lit side and the shadow side. They are mixed by T5's own cel lightness per pixel:
  - `lit = clip((blur(L,0.8) - 185)/(222 - 185), 0, 1)`, with L = mean RGB of T5;
  - colour = lit·C_lit + (1 - lit)·C_shadow.

---

## 3. MA "more detail": same expression, finished

Same line, same corners, same fangs, same expression. Only tone layers are added, plus one line touch. The heights below are `tools/geom.py: hu(x)` and `hd(x)`. They are measured perpendicular to the line, which here is vertical within 0.5 px. t = distance from the centre as a fraction of the half-width: (950 - x)/37.5 on his right, (x - 950)/40.5 on his left.

### 3.1 Upper lip (defined, soft cupid's bow)
- **Shape:** the band from the line's top edge (line centre - 0.6 px) up to the top edge U(x) = yA(x) - hu(x), where
  `hu(x) = 0.8 + 3.6·cos(t·π/2)^0.9 + bow(x)`
  `bow(x) = 0.55·g(x, 944.5, 2.2) + 0.55·g(x, 955.5, 2.4) - 0.45·g(x, 950, 1.6)`, with g a Gaussian of the given centre and σ.

  | | x | hu |
  |---|---|---|
  | bow peak | 944.5 | 4.6 |
  | dip | 950.0 | 4.1 (0.5 px below the peaks) |
  | bow peak | 955.5 | 4.9 |
  | his right corner | 913 | 0.9 |
  | his left corner | 990 | 0.9 |

  The dip sits under the philtrum groove.
- **Top edge:** a tone edge, **not an outline**. Soft over 0.7 px (σ ≈ 0.6).
- **Colour:** lit **#EBB8AF** (L 79, a 17, b 11.5); shadow **#CA8B83** (L 64, a 23, b 14).
- **Opacity:**
  - 0.78 in the middle (|t| < 0.15), falling linearly to 0.40 at the corners;
  - 0 within 4 px of each corner tip, faded in over those 4 px, so the corners are carried by the corner shading, not by colour.
- **Bow rim light** (the pale roll above the lip): a 1 px line along U(x) - 0.9 for x 941-962 only (lit side). Colour **#FBE5D9**, peak 0.35, σ 0.55 px, fading out over 3-4 px at each end. Never lighter than L* 92.5.

### 3.2 Lower lip (volume, matte highlight)
- **Shape:** from the line's bottom edge (centre + 0.8) down to D(x) = yA(x) + hd(x), where `hd(x) = 11.2·(1 - t²)^0.8`.

  | x | 940 | 950 | 958 | 985 |
  |---|---|---|---|---|
  | hd (px) | 10.6 | 11.2 | 10.9 | 3.7 |

  Near the centre this puts D on T5's own lobe bottom and under-lip shadow edge (y 446-447 at x 940-955).
- **Body tint:**
  - colour lit **#F5C7BD** (L 84, a 14.5, b 11); shadow **#D6988E** (L 68.5, a 22, b 14.5);
  - opacity 0.72 from the line down to 0.78·hd, fading to 0 by about 0.78·hd + 1.6 px;
  - 0 within 4 px of each corner.

  The lower lip ends up lighter than the upper (it faces the light), which is what gives it volume.
- **Lower-lip roll** (the rounded lower half): a band centred at 0.62·hd below the line, with σ = 0.16·hd + 0.6 px. Colour lit **#EDBFB4**, shadow **#CF9188**, opacity 0.40, scaled by min(1, hd/4).
- **Matte highlight:** one soft ellipse on the lit side of the lower lip.
  - Centre (957.0, yA(957) + 3.6) ≈ (957.0, 435.4); semi-axes 5.5 x 1.5 px, tilted -5° (along the lip); Gaussian falloff.
  - Colour **#FBDBD0** (L 89.8, a 9, b 9.5), peak 0.60, multiplied by the lit factor.
  - It must stay at or below the lit skin's lightness: no white and no crisp dot.
- **Under-lip shadow, lit side:**
  - a soft band centred at D(x) + 0.8, σ 1.2 px, for x 951-985;
  - fade in over x 951-955 and out over x 980-985;
  - colour **#EDCABC** (L 84, a 10, b 11.5), peak 0.42;
  - at x 951-957 it must meet T5's cel under-lip shadow with no step;
  - it must not touch the right fang's pixels, which are locked.
- **Shadow side** (x 913-936, below the line): the lip sits inside T5's cel shadow. Only the body tint at its shadow colour applies. Keep T5's cel shadow shape at x 936-957: tint across it, never move its edge.

### 3.3 Corners
- **Corner pits:** a soft ellipse of 2.4 x 1.4 px semi-axes at each corner tip, set 0.5 px inside the tip.
  - his right: (913.0, 444.5), colour **#B87C72** (L 58, a 22, b 15);
  - his left: (990.0, 432.1), colour **#CC9A8F** (L 68, a 17, b 13);
  - both at peak 0.50, falloff exp(-1.5r²);
  - they sit under the line ends and never cover fang pixels.
- **No corner ticks, no extensions, no lift** in MA. The expression must stay identical.

### 3.4 Philtrum
- One faint groove from the cupid's-bow dip up toward the nose base: centre x ≈ 950.0 at its bottom (U(950) - 1, about y 428.8), drifting to 949.0 at y 413.
- Gaussian across, σ 1.3 px; colour **#F6D8CC** (L 88.5, a 8.5, b 10); peak 0.45; fades in over y 413-418 and out over the 2 px above U(x).
- Faint ridges: a 0.30 rim of **#FBE5D9** along x ≈ 954.5, y 418-428 on the lit-facing ridge. No ridge paint on the cel-shadow side (x < 943).
- ΔE to T5 ≤ 4 everywhere in the philtrum.

### 3.5 Line touch (the only line change in MA)
- **Faint lit segment, x 954-969:** deepen it in place so its min L sits at **140 ± 8** (now 146-182), keeping FWHM 2-2.5 px.
  - Multiply toward T5's own line colour at x 970-972 (#89726A to #5F4F47) along T5's own path. Do not draw a new stroke.
  - Fade the deepening to 0 over x 954-957 so the centre dash stays separate.
- **Centre break, x 938-946:** keep it. It is his painted light hit.
- **Left fang root blob, x 914-922:** leave it. It is part of the locked fang unit.

### 3.6 MA targets and checks
- 0 px change outside the box. 0 px change on `fangs_T5.png` and the nose-edge lock. Line path within ±0.3 px of yA.
- Lip core ΔE, measured at the band middles against T5:
  - upper lip 6-12;
  - lower lip 3-7;
  - highlight area against the surrounding lower lip: lighter by 2-5 L*.
- Max chroma in the box ≤ 26. No pixel lighter than the local skin.
- Reads at 4x (Lanczos) as a defined upper lip with a soft bow, a fuller and lighter matte lower lip, and soft corners. Not lipstick: no outline round the lips and no band edge harder than T5's own cel edges.
- **Size of change:** about 1,800-2,600 px. The rough preview touched 2,478, though it did not yet respect every lock.

---

## 4. MB "more detail + his look": sly lopsided half-smirk

**Look:**
- closed lips;
- **his left corner (image right, the lit side) up** in a sly curl, **his right corner flat** on the level line;
- smug and confident: not sulky, not shy, not a wide grin, no teeth band;
- the fangs stay visible, as canon, riding with the lip.

This is the shape readers picked on the old head (M1 / R1E), on his own line.

**Method:**
1. **One displacement field**, Δ(x) per column, vertical. It moves T5's own line, lip shading **and both fang units** together. Warp at 8x (nearest), then area-average.
2. Inside the band from yA(x) - 7 to yA(x) + 20 the weight is 1. It fades to 0 over 4 px above and 5 px below, so the chin outline (≥ 471) is never reached.
3. The fangs are **sheared** with the lip: each fang column moves by that column's Δ. They are not cut, rotated, redrawn or recoloured.
4. Then only two new strokes are added, the his-left **flick** and the his-right **tail**.
5. Then all of MA's tone layers (§3), re-evaluated on the new path yB and with the MB adjustments below.

Code reference: `tools/geom.py` (yB, delta) and `tools/mock_mb2.py` (rough warp preview).

### 4.1 Geometry (`tools/geom.py`, defaults)
**His right half (x ≤ 946): flatten to level.**
- Δ_R(x) = b(x)·(y_lev(x) + 0.9·(946 - x)/33.5 - yA(x)), with b = 1 for x ≤ 934, smoothstep to 0 at x 946.
- New corner tip at **(910.0, 438.0)**. That is **0.6-0.9 px below level**, so it reads flat. Window: 0 to 1.5 px below level, never above.

**Centre (x 946-955):** Δ = 0. The centre dash and the light break stay put.

**His left half: the smirk.**
- RISE_IN = 1.7 px over x 955-970 (smoothstep);
- then a further RISE_FANG = 1.9 px across the fang, x 970-990.5, with power 1.2;
- then the **flick**, a new stroke past the old corner from x 990.5 to **x 995.5**, rising FLICK = 5.0 px with power 1.25.
- New corner tip at **(995.5, 423.3)**: **6.6 px above level**.

**Target table, yB:**

| x | 910 | 913 | 919 | 925 | 931 | 937 | 943 | 946-955 | 958 | 964 | 970 | 976 | 982 | 988 | 990.5 | 992 | 994 | 995.5 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| yB | 438.0 | 438.0 | 437.3 | 436.6 | 436.0 | 435.5 | 435.7 | = yA | 431.5 | 430.0 | 429.5 | 429.5 | 428.9 | 428.4 | 428.2 | 427.2 | 425.1 | 423.3 |
| Δ | (tail) | -6.3 | -5.4 | -4.3 | -2.2 | -1.0 | -0.2 | 0 | -0.2 | -1.1 | -1.7 | -2.1 | -2.7 | -3.3 | -3.6 | (flick) | (flick) | (flick) |

**Tuning windows, if the checkers or readers ask:**

| setting | range | default |
|---|---|---|
| His-left corner above level | +4.5 to +7.0 px | +6.6 |
| FLICK | 4.0-5.5 | 5.0 |
| XE (flick end) | 994.5-996.5 | 995.5 |
| RISE_IN + RISE_FANG | 2.8-4.0 | 3.6 |
| His-right corner | 0 to -1.5 px against level | |

- Asymmetry between the corners must be **≥ 5 px** against level.
- Do not lift his right corner above level: both corners up reads as a smile or grin, not a smirk.
- Do not exceed +7.0 on his left: beyond that it reads as a grin or a sneer.

**Fangs in MB:**
- **Left fang:** sheared by Δ at its own columns: -6.3 at x 913 to -1.7 at x 934. Its tip goes from (924, 458) to about (924, 453.7). Its top edge comes out level with the new line, and its walls and fill keep their pixels.
- **Right fang:** sheared by -1.7 (x 969) to -3.5 (x 990). Its tip goes from (980, 451) to about (980, 448.6).
- **No horizontal move of either fang** (dx 0).
- **Corner clearance** (the old "crowding" complaint):
  - his right: tip x 910.0 against the fang's outer edge at x 913, so ≥ 3.0 px;
  - his left: tip x 995.5 against the fang's outer edge at x 990, so ≥ 5.0 px.
  - The flick starts at the fang's outer edge and curls away from it.
- **Fang checks**, MB against T5, with the pixels compared along the warp:
  - outline min L within ±10;
  - outline FWHM within ±0.3 px;
  - fill median ΔE ≤ 3;
  - fang pixel count within ±6%;
  - no fang pixel above the new line's top edge, and no gap of skin between a fang top and the line.

### 4.2 New strokes (match T5's line, no harder than it)
- **Flick, his left, x 989.5 to 995.5:**
  - one tapered stroke along yB, a smooth curve with no kink (the rough preview's 8x kink is a preview fault);
  - FWHM 2.6 px at the root (equal to T5's line there), 2.4 at x 991.5, tapering to 0.8 px at the tip;
  - colour from #5F4F47 at the root to **#8A6E64** at the tip;
  - opacity 0.95 at the root, 0.80 until 0.5 px from the tip, 0.35 at the tip;
  - the root must overlap T5's warped line by ≥1 px with no step in lightness or width.
- **Smirk dimple** (the cheek bunching past the curl):
  - a soft crescent centred (996.7, 425.7), semi-axes 2.2 x 3.8 px, only for x ≥ 994.5;
  - colour **#D8A89C** (L 73, a 16, b 13), peak 0.28;
  - no line;
  - it must stay ≥ 3 px from the box edge (x ≤ 996.9 + 2.2 < 999).
- **Tail, his right, x 910.0 to 913.0:**
  - level at y 438.0;
  - FWHM from 2.4 px at x 913 to 0.7 px at x 910;
  - colour **#754942** (T5's own line colour at that corner);
  - opacity from 0.9 to 0.35.
- **No other new strokes:** no lip outline, no teeth, no second crease.

### 4.3 Tone layers in MB
These are MA §3.1-3.5 with the same colours, opacities and widths, evaluated on yB with corner tips 910.0 and 995.5, plus:
- **Upper lip on the smirk side** is stretched thinner: hu × (1 - 0.25·k), with k = clip((x - 965)/(995.5 - 965), 0, 1). Its top edge follows the curl and rises with it.
- **Lower lip on the smirk side:** hd × (1 - 0.20·k). Its bottom edge and under-lip shadow rise with the corner.
- **Lower lip on the flat side:** unchanged from MA. T5's cel shadow shape stays (it moves only by the warp's own Δ there, which is 0-1 px at x 936-946).
- **Corner pits:**
  - his right pit at (910.5, 438.0), with MA's colour and size;
  - his left pit is **replaced by the dimple**. The flick tip carries the corner, so do not add a pit at (995, 423).
- **Philtrum:** as in MA. The centre does not move.
- **Line touch:** the faint lit segment x 954-969 is deepened as in MA §3.5, on its warped position.
- **Fangs:** locked against tone layers. Tint never paints over moved fang pixels.

### 4.4 MB targets and checks
- 0 px change outside the box; 0 px on the nose-edge lock.
- Corner positions within ±0.5 px of §4.1, and asymmetry ≥ 5 px.
- The fang checks in §4.1.
- The same matte limits as MA.
- No new pixel with L < 55 except along the line, flick and tail cores.
- **Reads:**
  - at 1x and 2x: a closed, sly, lopsided smirk, one corner up and the other flat;
  - smug and confident, fangs present;
  - not sulky, shy, pouty or grinning, and not "lipstick";
  - at 4x and 8x: the flick reads as his own line curling, not a pasted tick, and the fangs read as the same fangs.
- **Size of change:** about 3,000-3,800 px.

---

## 5. Process notes for the build

- **Base:** build on T8_E2's pixels inside the box (identical to T5 there), and write the same patch into T8_E1 and T8_E2. Write only under `new_body/detail/mouth/`.
- **Look:** at 1x, 2x and 4x (Lanczos) and at 8x (nearest), both variants against T8. Also the face at portrait size and the 900 px full figure.
- **Independent checkers:** one for likeness and craft, one for character fit, with up to 3 fix rounds (EE). Then the blind vibe read: 3 context-free readers rating confident, smug, shy, sulky and femme, with no age questions.
- **Image model:** none planned. If one were ever used for a part code cannot do:
  - cap 0.30 USD through `venice_help/turnaround/tools/vimg.py`;
  - check status before and after; floor 25 USD;
  - only T5/T7 crops go in;
  - the prompt says "adult man" and never an age number.
- **Refs:** none of the owner's reference folders were opened for this study, and none are needed.

## 6. Rough previews made for this spec (not the build)

These are in `mouth/preview/`. They exist only to check that the numbers above read right. They are not candidates.
- `T8_MA_MB_rough_{1x,2x,4x,8x}.png`: T8 | MA tone rough | MB warp + tone rough.
- `MA_tone_*.png`, `MB_tone_*.png`, `MBw_full.png`, plus `MB_rough_*` and `MB2_rough_*` (earlier geometry tries with cut fangs, rejected because the left fang lost about 4 px of its top).
- **What they showed:**
  - MA reads as a finished mouth with a soft matte upper lip and a faint lower-lip volume. It stays the same expression.
  - MB reads as a sly half-smirk at 1x and 2x, the droop is gone, and both fangs stay whole when sheared.
- **Known preview faults the build must not copy:**
  - the flick has a kink at 8x;
  - the upper-lip band's top edge is too even (the build gives it the bow);
  - the MA preview tinted the fangs' 1 px anti-alias ring (121 px), and both previews change a few px outside the box (MA 12, MB 108);
  - the MB preview's line on his right side is my Gaussian stroke in the first tries; `mock_mb2.py` warps T5's own stroke, which is the method to use.

## 7. Files

- `mouth/MOUTH_SPEC.md`: this file.
- `mouth/measure/`:
  - `measure.json`;
  - `fang_left_mask.npy`, `fang_right_mask.npy`, `fangs_T5.png`;
  - `box.png`, `lock_MA.png`, `lock_MB_static.png`.
- `mouth/tools/`:
  - `measure.py`, `geom.py` (all MA/MB geometry, with env overrides MB_RIN, MB_RF, MB_FL, MB_XE and MB_XT);
  - `masks.py`, `gridcrop.py`, `overlay.py`;
  - `mock_ma.py`, `mock_mb.py`, `mock_mb2.py` (rough previews).
- `mouth/study/`: the study crops listed in §1, plus `geometry_overlay_8x.png`. In the overlay: yellow = T5 line, pink = MA upper-lip top, orange = MA lower-lip bottom, green = MB line, white = level, blue = fang lock, dark = outside box.
