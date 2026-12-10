# Clothed back view: notes

FINAL.png = r4a.png, saved as a true PNG (the Venice output is JPEG data in a .png name). Size 1664 x 2496, the same as the canon front.

Source: `him/him_front_Apose.png` (canon A-pose front) only. I did not use any superseded image as an input. I only re-read the old r1a/r2a/r2b prompt texts for wording.
Model: seedream-v5-5-edit at 2K for every call. Calls: 8 of 8, all succeeded, none refused or blurred. Cost: 8 x 0.051 = 0.408 USD. Balance after: 56.07 USD.

## Lineage
canon front -> r1a (fresh single edit) -> r2b (fix edit) -> r3a (fix edit) -> r4a (fix edit) = FINAL

## Rounds

| Round | Input | Prompt file | Result |
|---|---|---|---|
| 1a | canon front | r1a_prompt.txt (full back-view prompt: side convention, A-pose, proportions, hair sides, off-shoulder shirt, plain back, back pockets, rips only on the front, boots from the heel) | Very good. Jeans silhouette within 1-2% of the canon at every height (hips 507 vs 499 px, thighs 479 vs 476, knees 415 vs 416). Sides correct. Defects: no head tilt; long strand lying over the ear lobe; right-ear extra stud; right sleeve slightly torn. |
| 1b | canon front | r1b_prompt.txt (= 1a + "keep the outline" + full left-ear piercing list) | Good, but hips 5% wider (527 px) and a slightly bigger figure. Not used. |
| 2a | canon front | r2a_prompt.txt (fresh, with fixes: tilt, strand under the lobe, leaf-shaped red lock, clean right sleeve, lower left hem corner, outseam, nape shade, pink-tinted white) | Hips 7% wider (536 px), thighs 509. Rejected for proportions. |
| 2b | r1a | r2b_prompt.txt (fix edit: 6 deg tilt toward image-right, strand, leaf-shaped red lock, remove right-ear top stud, clean right sleeve, nape shade) | Kept r1a's exact silhouette and added the tilt, the clear red lock and the clean right sleeve. Strand still looked threaded through the lobe hoop; right-ear top stud still there. |
| 3a | r2b | r3a_prompt.txt (strand behind the lobe; remove right-ear top stud; grey outseam line down each leg) | Stud removed and outseams added. Strand still drawn over the hoop. |
| 3b | r2b | r3b_prompt.txt (different strand wording, stud, nape shade) | Strand and nape shade fixed, but the right-ear rim hoop was lost. Not used. |
| 4a | r3a | r4a_prompt.txt (r3b's strand wording + nape shade, keep earrings and seams) | **Chosen.** Lobe hoop drawn whole in front of the strand; the strand hangs free beside the neck, white to crimson, tip curling out at the shoulder top. Nape tips in grey-mauve shadow. All earlier fixes kept, silhouette unchanged (hips 502, thighs 475, knees 412). |
| 4b | r3a | r4b_prompt.txt (strand offset from the hoop with a gap) | Strand still lay over the hoop. Rejected. |

Comparison images are in `work/` (cmp_r1/2/3.png, cmp_final.png, z_* zoom crops). Helper scripts are in `tools/` (crops.py, meas.py).

## Final check (FINAL vs canon front, same height)
- Adult reading: an adult man in his twenties. The figure is about 7.6 heads in boots with adult proportions: narrow waist, wide hips, full thighs and adult hands. No face shows.
- Height lines up with the canon: hair tip y 77 vs 81, soles y 2452 vs 2452. The choker, shoulders, hem, waistband, wrists, crotch, knees and boot collars all sit on the same rows. Hips, thighs, knees and calves match within 1%.
- A-pose: arms about 30 deg, elbows nearly straight. We see the backs of the gloved hands with thumbs out, pinkies slightly apart, and black nails. Feet are shoulder-width apart, seen from the heel. The head rolls slightly toward the image-right (his right).
- Hair:
  - warm white with a faint pink tint, short and spiky, with pointed nape tips above the choker
  - black section on the image-right (his right)
  - leaf-shaped crimson lock above the image-left ear (his left)
  - the long strand on the image-left, white turning crimson, ending at the top of the left shoulder
- Ears:
  - image-left (his left): black upper-helix ball, silver mid-rim hoop and a thick silver lobe hoop
  - image-right (his right): a silver rim hoop and a thick silver lobe hoop
- Neck: plain black choker with no hardware.
- Shirt:
  - plain back with no text
  - off the image-left shoulder (bare shoulder, freckled and blushed, with a gloss spot), with torn slits along the diagonal neckline
  - on the image-right, a strap at the neck base and a bare cold-shoulder cap
  - left sleeve torn, right sleeve hem clean
  - raw jagged hem at the bottom of the ribcage, bare lower back
- Jeans:
  - glossy near-black, low-rise, skin-tight
  - back yoke, 2 back pockets, belt loops, centre seam and a grey outseam on each leg
  - no holes on the back (all of the canon's rips are on the front), tucked into the boots
- Boots: black lace-up platform combat boots seen from the back, with heel pull tabs, block heels and lug soles. The bows peek out at the sides.
- Background and style: plain flat grey background, same cel-shaded style, no text, no props.

## Remaining defects (all minor)
1. The strand now starts right under the lobe hoop. The layering is right (the hoop is in front), but at a glance it can still look as if it hangs from the earring.
2. The grey-mauve nape shadow covers a fairly wide band of the lower back hair, not only the tips.
3. The 6 deg head roll is subtle and partly reads as a slight turn toward the image-right.
4. The jeans read a little more leather/wet-look than the canon's glossy denim.
5. The shirt's image-left hem corner is only slightly lower than the right. It has no clear single low point like the canon front's.
6. A barely visible faint pink blotch sits in the background at about (350, 1900). It has been there since r1a and is only obvious with the contrast boosted.
7. The elbow blush shows on the backs of the elbows (the canon's is on the inner elbows). It reads as the same flush wrapping round.
8. Seen from behind, the nails show only as small dark tips at the fingertips.
