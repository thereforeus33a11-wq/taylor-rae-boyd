# Taylor's eyes: detail spec, E1 "detail" and E2 "his look"

Source: tall5/T5.png (1936x2903). The head is the owner's original pixels; only the eye regions may change.
Viewing crops (not deliverables): detail/eyes/head2x.png, eyes_pair.png (4x), eyeL_his.png and eyeR_his.png (8x).
"His left" = image-right; "his right" = image-left, under the fringe. D = iris diameter. In T5, D is about 35 px.

## 1. What his eyes are now (measured in T5)

| Part | Now |
|---|---|
| Placement | Iris centres at about x 902 (his right) and x 1003 (his left), y about 340. They are 101 px apart. |
| His left eye | Inner corner about (973, 345). The lid line runs to a pointed outer tip at about (1056, 323). The eye is about 80 px wide, and the opening is at most about 25 px tall. |
| Iris | About 35 px wide (x 986-1020). The upper lid already covers about the top third of it (0.30-0.35D), and the bottom touches the lower lid. The colour is a flat, smeared crimson: darks #2B0000-#610C1D, mid-tones #700D20-#881F34, the brightest #953549. There is no limbal ring, no fibres and no inner ring. |
| Pupil | A soft, dark, slightly tall smudge, about 6x9 px (0.17D x 0.25D), with a lighter vertical streak on its image-left side. The edge is blurred. |
| Catchlight | One small dull pink dot, about 2-3 px, at the lower image-left of the iris, about (997, 347). Colour #B15A6A, so it is not a true highlight. His right eye has the same dot, but it is even duller (#380A10 to pink). |
| Sclera | Flat grey-white, about #DED6D9. Under the lid it turns muddy grey #858A8C, and the inner corner reads grey (#A8A6A4) with no pink. |
| Upper lid | A thick, solid, warm-black stroke (#1A0C09), about 5 px at its thickest. It is thinner at the inner corner, with a small downward flick there. At the outer end it splits into a pointed tip plus a second stroke that curves down to close the sclera, a built-in mini wing. There are no lashes, only a smooth band. |
| Lower lid | A thin brown line (#6E4B47) from about x 986 to 1036. It stops before the outer corner and does not meet the upper line. There are no lashes and no waterline. |
| Crease | A faint warm line about 8-10 px above the lid line (y about 316-320). It is barely visible. There is a pink blush under the inner brow. |
| Brows | Thick, dark (#2A2521) and tapered, with a gentle arch. The silver brow stud is above his left brow at about (1034, 284). |
| His right eye | Foreshortened by the head turn (about 0.85x as wide). Two or three dark fringe strands cross it vertically, and the iris shows between them. It has the same lid structure and the same dull lower-left dot. |
| Gaze | Forward, irises a touch toward the inner corners, with clear sclera on the outer side of his left eye. The look is level and slightly lidded. |

What is flat or missing: the iris is one smeared tone with no depth, the pupil edge is soft, and there is no real catchlight. The eyes look less sharp than the crisp linework around them (brows, nose, fangs). The sclera is grey and flat, with no shading under the lid. There are no lash shapes and no waterline, and the crease is almost lost. Overall the eye reads slightly blurred next to the rest of the face.

## 2. Who he is: what the eyes must say (from Taylor_ID.txt)

1. "Heavy-lidded eyes", with "a sharp black wing" and "rose-mauve shadow". The lid is the main feature, not a wide-open stare.
2. Proud, mischievous, "a permanent smirk or sneer". He is "cute and you know it", and the cuteness is "a weapon you use on purpose".
3. The read is "bitchy... dominant and manipulative". The look is in charge and judging you, never startled or pleading.
4. He looks "bored even when you aren't", "never look[s] like you're trying", and wants "to be looked at". The eyes are lazy and assessing, and they know they're being watched.
5. "Warmth exists... but it comes out sideways." A small live glint, never soft or wide-eyed sweetness.

Doc against image (for the owner; this spec follows the image, as instructed): the doc's look section says plum-violet eyes, two small dark moles under his left eye, and low, straight brows angled down with no arch. T5 has red eyes, no moles and gently arched brows. This spec keeps red, adds no moles and leaves the brows alone. Whether to add the moles or flatten the brows is the owner's call.

## 3. E1 "detail": same eye, more detail

Nothing about shape changes. The eye size, the lid line path, the opening, the iris size and position, the gaze and the expression all stay pixel-for-pixel where they are. Only the rendering inside and along the existing lines changes.

**Iris (D about 35 px; layers from outside in)**
- Limbal ring: a dark rim 0.08-0.10D wide (3 px), #3A0610 blending to #4A0A14. Its inner edge is soft and its outer edge is crisp against the sclera.
- Lid shadow: the upper 40% of the visible iris goes from #2A050B under the lid to #5A0C1A. This is the shadow the heavy lid casts.
- Body: mid crimson, #7A0F22 to #8E1A30.
- Lower light pool: a crescent in the bottom 30% of the iris, #B0263E brightening to #C9384E at its lowest point, kept inside the limbal ring. This is the main source of "glow" in a red eye.
- Inner ring (collarette): a slightly jagged, broken ring about 0.45D across, centred on the pupil, #C2404F to #D04A5C. It is 1 px at T5 scale, and brighter in its lower half.
- Flecks: 3-5 tiny flecks just outside the collarette, #E06A72. At most 2 may be ember #D9603F, a warm accent that stays in the red family. No gold, no other hues.
- Radial fibres: 16-20 fine spokes from the collarette to the limbal ring. Alternate lighter #A51E35 and darker #5A0A18 at 30-50% opacity, with slightly uneven spacing and length. They are about 0.5-1 px wide at T5 scale.

**Pupil**
- Same place and same proportion: a slightly tall oval, 0.18D wide and 0.27D tall (about 6x9-10 px). It is not a thin cat slit; that would change who he is.
- Fill #12020A, with a crisp edge and a 1 px #3A0610 rim fading into the iris. Remove the light vertical streak, or reduce it to a faint reflection.

**Catchlights** (the face is lit from the upper image-right, so both eyes use the same placement)
- Main catchlight: sharp, #FFF6F4, a rounded rectangle about 0.18D x 0.14D (about 6x5 px). It sits at the upper image-right of the pupil (about 1 to 2 o'clock), overlapping the pupil edge, just below the lid shadow band. Its edges are hard. It should be the brightest pixel in the face after the piercings' highlights.
- Secondary catchlight: the existing lower image-left dot stays where it is, cleaned up. It is a soft oval about 0.10-0.12D, #F2B8C0 at 60-70%, with a soft edge.
- His right eye gets both catchlights in the same relative places. Wherever a fringe strand crosses the spot, the hair wins and the catchlight is hidden. Never paint over the hair.

**Sclera**
- Base: a warm clean off-white #ECE5E4. It must not be pure white; that makes the eyes look bug-eyed and loud.
- Under the upper lid: a cool mauve-grey shadow band about 30% of the opening height, #B9AEB4 at the lid fading to the base. It replaces the muddy #858A8C.
- Inner corner: a small pink caruncle wedge, #DDA19C, 2-3 px.
- Outer corner: a slight shadow #CFC4C8 where the wing strokes meet.

**Upper lash line and liner**
- Keep the lid stroke's path and thickness, but crisp up its edges. Use warm black #140808, about 5 px (0.15D) at the thickest point over the outer half of the iris, tapering to 0.06D at the inner corner. Keep the small inner-corner flick.
- Lash clumps: on the outer third, 4-5 sharp, tapered clumps grow out of the top edge of the line, pointing outward and slightly up. They are 0.15-0.25D long and get longer toward the outer corner. Over the middle third the line gets a slightly ragged top edge (tiny serrations, no separate lashes). The inner third stays clean.
- Liner: a tightline the same black as the lid stroke, plus a 1-2 px smudge of #2A1414 just above the line. The existing pointed outer tip and the downward closing stroke stay exactly as drawn now (same length and angle), only crisper.

**Lower lash line, waterline, crease**
- Lower lid: keep the path. The line becomes broken, not continuous: #4A2A2A, 1 px (0.03D), darker and slightly thicker over the outer third. Let it nearly meet the closing stroke at the outer corner, leaving a gap of 1-2 px.
- Lower lashes: 3-4 tiny lashes on the outer third, 0.06-0.10D long, pointing down and out. They are sparse and subtle.
- Waterline: a 1 px pale pink line #F3C9C6 just inside the lower lid line along the inner two-thirds, plus a tiny wet glint at the inner corner, #FFFFFF, 1-2 px.
- Crease: a single thin line #C79A90 about 0.30D above the upper lid line, following its curve. It is strongest over the outer third and fades out at both ends. Add a soft warm shadow #E8BBB0 between the crease and the brow, and keep the existing pink under the inner brow.

**Style:** match the head's existing look, which is clean anime linework with soft cel-paint shading. No photoreal texture, no veins in the sclera, no glossy 3D "doll eye".

## 4. E2 "his look": E1 plus a lid change that carries his attitude

Everything in E1, plus the following. Every change is to the lids and liner, never to the eyeball, iris or gaze.

**Heavier, half-lidded upper lid ("bored even when you aren't")**
- Lower the upper lid line by 0.08-0.10D (about 3 px) over the iris centre, tapering to 0 at the inner corner and about 0.04D at the outer corner. The iris stays the same size and in the same place; the lid simply covers more of it (from about 0.32D to about 0.40-0.42D).
- Flatten the lid's arch slightly over the iris, so the top line runs straighter. That reads as lazy and assessing rather than open.
- Move the lid shadow band on the iris down with the lid, and keep it as dark.
- Move the main catchlight down with the lid (it stays just under the lid shadow) so it is never cut by the line.

**Smug lower lid ("a permanent smirk")**
- Raise the lower lid by 0.03D (1 px) over the outer third only, giving the faint tension of a smirk. The inner two-thirds stay put. Do not raise it more, or the look turns into an angry squint.

**Sharp black wing**
- Lengthen the existing outer tip by about 0.15D (5 px), angled about 15-20 degrees upward from the line of the lower lid. Give it a crisp needle point.
- The downward closing stroke stays where it is. Fill the small triangle between it and the wing solid black, so the outer corner reads as one sharp winged shape.
- Same on his right eye, foreshortened (0.85x). Most of it is hidden under the fringe; never paint it over the hair.

**Rose-mauve shadow (from his own look section)**
- A soft wash of #B77E8C at 30-40% on the mobile lid, densest at the outer third and fading out before the crease line. A touch of it, at 15%, runs along the outer third under the lower lash line.
- It must read as makeup on his skin, not as a bruise or tiredness. Keep it off the inner corner.

**Lashes:** same clumps as E1. On the outer third, they may lengthen by up to 0.05D to balance the longer wing. No new lash shapes.

## 5. Must not change (both variants)

- Eye size, opening width, spacing (the irises stay 101 px apart), height on the face, and tilt. In E2 the opening may only get smaller (the lid lowers), never larger or rounder.
- Iris diameter (about 35 px) and iris centre positions; gaze direction; colour family red, with no violet, gold or orange eyes.
- The fringe over his right eye, every strand on top of the eye exactly as now. The brows' shape, thickness and position (neither variant touches the brows). The brow stud above his left brow. The nose, the nostril piercing and all other piercings.
- Face shape, skin tone, the blush, the expression of the mouth and fangs. The head's outline and every pixel outside the two eye regions.
- Edit regions in T5 coordinates (with soft masks; everything outside is locked): his left eye x 962-1064, y 306-364; his right eye x 864-936, y 318-364, excluding the hair strand pixels. The brow pixels above y about 303 on his left are excluded.

## 6. At full-figure scale

In T5 the head is 336 px tall in a 2903 px canvas: the eye is about 80 px wide and the iris about 35 px. On a phone showing the whole figure about 900 px tall (about 0.31x), the iris is about 11 px and the eye about 25 px. In a 400 px thumbnail the iris is about 5 px.

| Survives at full figure | Close-up only (head crops, 2x and up, the face-sized rig layer) |
|---|---|
| Lid line weight and outline; the wing (E2's longer wing reads clearly) | Radial fibres, collarette, flecks |
| E2's heavier lid: the eye reads half-lidded and bored even in a thumbnail | Secondary catchlight |
| The iris value split (dark upper part under the lid, bright red pool at the bottom). This is what makes the eye read "red and alive" at small size | Individual lash clumps (at full figure they only make the outer edge look a bit spikier) |
| The main catchlight, if it is at least about 5x4 px in T5 (about 1.5 px at 0.31x) | Lower lashes, waterline, inner-corner glint |
| The pupil as one dark mass | The crease line and the sclera shading under the lid (these only make the eye look less flat) |
| The rose-mauve wash as a faint warm darkening at the outer corner (E2) | The caruncle pink |

Rule: no detail may be added that relies on more contrast than the lid line, so the eye never looks noisy or "dirty" when downscaled. Check both variants at 0.31x and at 400 px tall before accepting them.

## 7. Canon text for his look docs (no age numbers)

**E1 "detail"**
- Red eyes with depth: a dark limbal ring, a crimson body that glows brighter at the bottom, a fine inner ring and radial fibres, and a crisp tall-oval pupil.
- One sharp white catchlight at the upper outer pupil, plus a soft pink one low and inside.
- A thick warm-black upper lash line with clumped lashes on the outer third and a short pointed tip. The lower line is thin and broken, with a faint wet waterline.
- Same eyes, same lids and same level gaze as always, just finished.

**E2 "his look"**
- Everything in E1, with a heavier, half-lidded upper lid that sits low over the iris: bored even when he isn't.
- A sharp black wing flicked up from the outer corner, and a rose-mauve wash on the lid, deepest at the outer corner.
- The faintest lift of the lower lid at the outer corner, the smirk reaching the eyes.
- Same size, same red, same gaze. The difference is attitude, not anatomy.
