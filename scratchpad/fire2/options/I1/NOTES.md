# I1 "bite+": H1's face, pushed so it reads at full-body size (front)

Built on H1's front (the closed-fly base with the H1 face). Clothed, fly closed: everything from the choker down is
the base's own pixels, byte for byte (0 px changed in the tee, the jeans, the fly box and every row from y 538 down).
1664 x 2496, same grey background, soles at y 2453. Pixel work only: no image generation, $0 spent.

## What changed (on top of H1)

| Part | H1 | I1 |
|---|---|---|
| Smirk | corners lifted about evenly (his right 2.5 px, his left 3.5 px); reads flat at 1/3 and 1/6 | his left corner lifted **5.5 px more** and 1 px out; his right corner eased **1 px down**. Corners (his right / his left) now (818, 460) / (865, 450.5): the mouth tilts up **9.5 px** to his left (base 2.5, H1 2.5, so +7 px of lopsidedness). The lip parting line hooks up past the lifted corner (short tapered line in the lip-line colour, 80 %), plus a soft smirk fold just outside it (45 %). Mouth closed, no teeth, no gap. Both lip bites kept round (re-placed, not stretched); the his-left bite rides up 3.8 px with the lip |
| Cheek (smirk side) | bunched 1 px | raised **2.5 px** (soft, centred under his left eye at (890, 424)); freckles move with the skin, not repainted (86 -> 82 counted spots in that box, within the 10 % limit) |
| Upper lids | lowered 4 px | **1.5 px heavier** again: openings 22 / 21 (base) -> 18 / 17 (H1) -> **16 / 15** px. Lid crease lines, liner, wing and lower lashes untouched; the iris below the new lid edge is H1's pixels exactly |
| Brow | his left brow lifted 3 px | kept as H1 |
| Blush | faint flush, nose band gone | kept as H1: 23 % of the base redness, nose share 4.4 % (base 27.7 %), 54 % of it inside the small cheekbone ovals (the rest is the soft edge of the same flush). Only on the cheekbones |
| Head | upright | **turned 3 deg** about the neck (pivot (846, 509), at the chin/choker), crown toward image left, his left side (the smirk side) up. Scale exactly 1.00 (iris-to-iris 125.3 -> 125.3 px; measured turn 3.2 deg). Hair, face, ears and earrings move as one rigid piece; the turn fades out over the background and the bit of neck between the jaw and the choker, so there is no seam and no gap. The choker, throat, shoulders and strand end below y 538 do not move |

Kept: hair shape and colours (crimson hue shift 0.02 deg, black fringe lightness +0.04), makeup, every piercing,
freckles, both moles, head size (1.00), narrow frame and shoulders, small hands and nails, hips, soft chest, the
whole outfit with the fly closed. Nothing masculine added: jaw outline moved 0.01 px outward at most (face frame,
before the turn), no width change at any height above the chin tip, throat and neck rows untouched, no stubble.

About "chin up": in a straight front view a 3 deg turn of the head reads as a cocky head tilt with the smirk side
raised, not as a nod; the chin itself barely moves (it sits on the pivot). A true upward nod would change the face
shape and cost likeness, so it was not faked.

## Guards (`guards.json`)

All pass. Round 1's femme guard set, re-measured with this folder's own code (same names and limits; the
measuring code is new, so a few base values differ from round 1's, e.g. mouth width base 44 here vs 42 there, and the
limits that depend on the base are taken relative to this code's base value):

| Guard | Value | Limit |
|---|---|---|
| Jaw outward (rows 440-457) | 0.01 px | <= 0.5 |
| Jaw width change at equal height above the tip | 0.0 | <= 0.5 |
| Chin V angle | 118.9 deg (base 121.6) | 105-129 |
| Taper w10/w40, jaw smoothness, flat chin | 0.806 (base 0.806); 11.6 (base 13.5); 7 (base 12) | <= base |
| Adam's-apple zone, throat and neck rows, choker, shoulders, tee, y >= 1000, fly box | 0 px changed | 0 |
| Nose outline px changed | 0 | <= 3 |
| Lower / upper lip | 2.45 (base 1.71) | >= 1.1 |
| Mouth width (lip colour) | 48 (base 44, H1 47) | <= base + 5 |
| Lip colour | -1.1 % | +-10 % |
| Small dark spots, lower face | 8 (base 8) | <= base |
| Head scale | 1.00 | 1.00 +- 0.01 |
| Heads tall | 5.42 (crown 72, chin 511, soles 2453) | <= 6.3 |
| Hair overlap (turned back) | 0.991 | >= 0.98 |
| Changed px outside the head + fade zone (x 500-1169, y 0-547) | 0 | 0 |
| Brow dark px vs H1 | 493 -> 493 | +-3 % |
| Eye opening | 16 / 15 px (H1 18 / 17) | >= 15 and below H1 |
| Iris below the lid edge identical to H1 | 100 % / 100 % | >= 98 % |
| Liner wing, lower lashes vs H1 | 164 -> 164; 105 -> 105, 80 -> 80 | >= 95 % |
| Smirk lopsidedness added vs base | +7.0 px (9.5 total) | 5-8 px |
| Mouth closed (dark run between lips) | 2 px (H1 2) | <= 3 |
| Blush: nose share / inside cheekbones | 4.4 % / 54 % (H1 the same) | nose <= 6 %, inside >= H1 |
| Turn angle measured | 3.24 deg | 2.5-3.5 |
| Turn rigidity (turned back vs before) | mean 0.92 levels | <= 3 |
| Background around the head | grain 0.917 -> 0.918; mean level -0.002; worst local 1.8 levels | no halo, no seam |

## Looked at

1x, 2x, 6x (mouth), 4x (eyes, jaw/neck seam), full body at 1/3 and 1/6, next to the base, H1 and H2.

- **2x / 1x:** a clear one-sided smirk with a raised cheek and heavy, knowing lids; the head tilt adds to the
  cocky read. Still him.
- **1/3:** the smirk reads (lip line tilted up to his left, the small upturn visible).
- **1/6:** the mouth is about 8 px wide; the tilt of the mouth line is just visible as an upward slant to his left,
  the head tilt is visible. Clearly more than H1 (flat), but still small at this size.
- **Seams:** none found at the jaw, the chin, the neck between the jaw and the choker, the hair tufts behind the
  neck, the long strand, the earrings, or around the hair outline. Background grain unchanged.

## Flaws and honest read

- **At 6x the upturn past the corner looks like a drawn tick** (a thin tapered line with a small pink point of
  upper lip above it), and the smirk fold is a faint short line. Both read correctly at 1x-2x; a close-up viewer may
  see them as drawn-on marks.
- **The mouth is wider by 4 px than the base** (lip colour 44 -> 48) because the lifted corner is also pulled out 1 px.
- **The lids now cover the top half of both pupils**, which hides part of the eye shine. Reads
  sultry/bored at 2x; some viewers may read it as sleepy.
- **One resample of the whole head** (the turn): line art is very slightly softer than H1 (round-trip error 0.92 levels
  mean, 8 levels at the 99th percentile, at outline edges).
- **Inherited from H1:** face paler than the still-pink shoulders and elbows; freckles a little greyer on the pale
  cheeks.
- **Turn is 3.2 deg as measured** (target 3.0; the measurement uses iris centres that the heavier lids partly cover).
- **Likeness** is for the blind reviewer; my read is that he is clearly the same character (same pixels everywhere
  except the mouth corner, cheek, lid edges and the tilt).
- His-left view: not made.

## Files

- `front.png`: I1 front, 1664 x 2496.
- `face_before_turn.png`: the I1 face before the head turn (canon coordinates), for I2's head layer.
- `diff_front_vs_base.png`, `diff_front_vs_H1.png`: changed pixels (white); 218,985 px vs base, all inside x 521-1114,
  y 5-537 (head, hair and the background the hair moves through).
- `diff_face_vs_H1_x6_before_turn.png`: face changes x6 (face crop x 660-1030, y 250-540).
- `diff_turn_weight_map.png`: how much of the turn each pixel gets (white = full, black = none), crop x 500-1160, y 0-620.
- `check_face_2x_base_H1_I1.png`, `check_head_shoulders_1x_base_H1_I1.png`, `check_mouth_6x_H1_I1.png`,
  `check_neck_jaw_seam_4x.png`, `check_fullbody_third_base_H1_H2_I1.png`, `check_fullbody_sixth_base_H1_H2_I1.png`,
  `check_head_at_sixth_enlarged.png`, `check_head_at_third_enlarged.png` (the head after the full-body downscale,
  enlarged with hard pixels).
- `build_log.json`, `guards.json`.
- Built by `fire2/tools/build_i1.py` (edits and turn in `fire2/tools/i1lib.py`).
