# REVIEW: does the fix17 chest target look like her original breasts?

Reviewer lens: I looked at the originals first (58a6821a, 6df88b20, 7570699c, 9a2d88df top-right = 0d02bfb4, 12798f63; the f0e82b9e sitting panel is the same drawing as 58a6821a), then the target. cb07da2d was not opened. Renders were not used.

**Verdict: NOT YET. The front is close. The side-view default fails.**
- **Front.** Painted roughly and seen at 1x, the target reads like the frontal original 7570699c: a straight red hem just under the bumps, a closed round U under each breast, and skin showing between them. That is much closer than v14 or v16. Three small items remain (F1-F3).
- **Side (herleft / herright).** The default P1 keeps a bust that projects no further forward than the stomach, and the new deeper fold makes the stomach read bigger. No original looks like that. Change the default (S1).
- **Evidence for the user.** The sheet shows thin lines over faded v14 art. The user has rejected twice by eye, and lines cannot answer "is that her?" Show a painted preview next to her drawings (P1).

## What I see in her originals (my own readings)

All originals are measured on raw pixels and then scaled to @333 (one head height = 333 px).

**7570699c, the only truly frontal bust.** I measured HH 408 myself (crown y 73, chin y 481), which matches the studies' 405-410.

| Landmark | Raw | @333 |
|---|---|---|
| Her-left nipple bump (849, 706), 26 x 21 | | |
| Balls (818, 709) and (877.5, 719): the outer ball sits 13 px lower | 13 | 11 |
| Hem top at the nipple column, y 722 (16 below the nipple) | 16 | 13.0 |
| Band | 12.5 | 10.2 |
| Gap from the bump bottom down to the hem top | 4.5 | 3.7 |
| Lowest point (844.5, 768.5), 4-5 px medial; NF (nipple to fold) | 62.5 | 51 |
| Exposed (hem bottom 735 to 768.5), 0.53 NF | 33.5 | 27 |
| Gap between the medial ends (704 to 772) | 68 | 55 |
| Lateral arm: 46 px lateral of the lowest point it is still this far below the hem bottom, then hidden by hair | 11-13 | |

**How they read at a glance.** The hem bridges straight across, just under the barbell row, and the bumps sit on it or nearly so. Each breast below the hem is a round cup that closes into the hem on the inner side. There is a crisp pale strip under the hem. The near-front and 3/4 panels (58a6821a, 6df88b20, 9a2d88df) also show grey form shading on the shirt over each breast. The frontal 7570699c shows only the lateral grey; its centre shirt is plain white. In every 3/4 panel the far breast sticks out past the flank and stomach line below it (9a2d88df: 24-32 px raw, about 20-26 @333, at an 18 degree turn).

## What I checked against the target

`lineup_front_1x.jpg` puts 7570699c, 6df88b20 and 58a6821a at 1 HH = 333 px, aligned on the nipple row, above a rough paint of the target (crisp and soft tan) and v14. The paint is a judging aid only, made by `tools/mock_front.py` from target.json; it is not production art.

| Item (@333) | Target | Frontal original 7570699c | Other originals | Read |
|---|---|---|---|---|
| Hem straight across, centre dip 3, falls laterally | yes | yes (dip 2-4) | A and B arch only because of yaw | match |
| Hem top below nipple | 17 | 13-14 | A 10, B 19, TR 20-23 | 3-4 px lower than the frontal |
| Bump bottom to hem top | 7.5 | 3.7-4.5 | A 0, B about 8, TR 10-12 | bumps float a little |
| NF (nipple to fold) | 64 | 51 | B 62, R 58, TR 71-78, A 77 | in range (mean), deeper than the frontal |
| Exposed / NF | 0.55 | 0.53 | 0.51-0.71 | match |
| Lowest point, medial of nipple | 6 | 4 | 5-8 | match |
| Sternum gap at hem | 56 | 55 (52-58.5 across readings) | B 52, TR 54 | match |
| Chord / NS | 0.61 | 0.58+ (lateral end hidden) | | match, maybe 0.03-0.05 narrow |
| Lateral arm rise 46 px from lowest | 18 | 11 | | target closes laterally sooner |
| Under-curve ink red-brown, thin, one lost gap | yes | yes | yes | match |
| Lune area | 2735 (v14 2783) | about 2000 | B 2327; 3/4 views 4156-5585 | between frontal and 3/4 |
| Shirt form over breasts (front) | lateral wedges only | lateral grey only | A, B, TR: medial crescent too | defensible; see F3 |
| Profile bust projects past stomach | no (apex 663, stomach 661) | n/a | far breast 20-26 past flank in 3/4 | **mismatch (S1)** |

At 1x the painted target (bottom-left of the lineup) and 7570699c (top-left) read as the same chest. The remaining differences need a closer look to see: the bumps sit a little high above the hem, the lateral arm closes slightly sooner, and the lune is a little deeper than in the frontal drawing, which goes in the "fuller" direction the user asked for. The crisp pale strip (option O) reads more like her drawings than the soft default does. That stays the user's call (Q1).

## Problems (worst first)

**S1 (high): the side-view default P1 does not look like her.**
- In P1 the apex is at x 663 and the stomach at x 661 (y about 790).
- The target also moves the fold to 690, 10 px behind the v14 outline (about 680) just under the bust. That deepens the notch under the breast, so the stomach reads as a second bump that is as far forward as the breast.
- In every 3/4 original the bust clearly projects past the flank and stomach.
- **Fix:** make P3 (pull the stomach line back 10-15 px in the outline pass; the nipple x rule is kept) the recommended default, with P2 as the alternative. If neither is chosen, do not carve the extra 10 px notch: keep the v14 under-bust line at about 680 until the stomach moves. Say plainly on the sheet that P1 leaves the side view still unlike her drawings.

**P1 (medium): the user cannot judge the target from lines.**
- The evidence sheet and overlays draw 1-2 px coloured lines over faded v14 art. Thin pink circles over the old chest do not show how the new chest will look. The 1x overlays are hard to read.
- **Fix:** before asking Q1-Q3, show a painted preview (rough is fine; `tools/mock_front.py` is a starting point) beside 7570699c and 6df88b20 at the same head size, nipple-aligned, as in `lineup_front_1x.jpg`. Do the same for the side with P1 and P3.

**F1 (low-medium): the hem sits 3-4 px lower under the nipple than in the frontal drawing.**
- The result is a 7.5 px white gap under the bumps, against 3.7-4.5 in 7570699c and 0 in 58a6821a.
- The lead's note (a) said the bumps sit just above the hem, and that is a strong "her" cue.
- **Fix:** hem top at N+14 or 15 (y 593-594), with the band and the tan line moving with it. The bump gap becomes 4.5-5.5. Exposure becomes 37-38 = 0.58-0.59 NF, still inside 0.51-0.71. NF stays 64.

**F2 (low): the lateral arm closes into the hem about 6 px too soon.**
- In 7570699c the arm is still 11-13 raw below the hem bottom 46 px lateral of the lowest point, then runs under the hair. The target meets the hem 55 px lateral of the lowest point, at 48 lateral of the nipple, and rises 18 against 11 over the first 46.
- **Fix:** flatten the lateral branch slightly so the lateral end lands at about 52-54 px lateral of the nipple (x about 655-657 / 943-945), still inside the torso side at 638/962. The chord becomes about 0.64 NS.

**F3 (low, option): no form shading on the shirt over the breasts in the front view.**
- The target follows 7570699c, which has none in the centre. But 58a6821a, 6df88b20 and 9a2d88df all show a grey crescent or form shadow on the shirt, 18-30 px wide @333, starting 19-27 px above the nipple and running into the hem. That shading is much of why those panels read "fuller and rounder", and they are the panels the user and the lead point to.
- **Fix:** offer a faint version, lighter than 6df88b20's, that follows the bare outline under the shirt. Show it on the preview as an option. Never a slab (the slab was rejected before).

**F4 (low, already asked as Q3): the outer K5 ball.**
- In 7570699c the outer ball sits 11 px @333 lower than the nipple bump, following the curve. The target keeps the balls level per G2.
- **Fix:** none needed; the user decides in Q3. The preview should show both.

**F5 (low, low confidence): perkiness in the bare view.**
- The target puts the nipple at 0.64 of the breast height. The 58a6821a and 6df88b20 crescent tips suggest 0.76. The far silhouette of 9a2d88df starts about 44 @333 above the nipple, which suggests a taller upper pole.
- **Fix:** none now. The evidence conflicts, and the target already flags it.

## Not problems (checked)

- The front geometry is the consensus U from five drawings. In NF units it falls inside their spread: chord 1.73 NF against 1.6-1.97.
- The medial closure and sternum gap match every original.
- The ink colour and taper match.
- The pale strip position matches (9 / 4).
- The back stays unchanged, correctly.
- Rebuilding herright as an exact mirror is right.
- The renders were not used.

## Files

All in `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix17/chest_study/verify_originals/`:
- `lineup_front_1x.jpg`: originals and the rough target paint at 1 HH = 333, 1x.
- `tools/mock_front.py`: the rough paint plus the lineup.
- `grid.py`: gridded zooms used for the readings. The zoom images were deleted because the disk is full.

**Disk:** the volume had 0.5 MB free at the end. Something outside this task keeps filling it, so the next image-heavy step will fail until space is freed.
