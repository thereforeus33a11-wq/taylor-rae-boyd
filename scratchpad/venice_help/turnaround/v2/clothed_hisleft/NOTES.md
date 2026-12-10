# Clothed his-left view, revised face (v2)

**Result:** `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help/turnaround/v2/final/clothed_hisleft_v2.png` (1664 x 2496, the same size and framing as the old his-left view)

**Side-by-side:** `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help/turnaround/v2/clothed_hisleft/before_after.png`. It shows the old and new profile heads at 1:1 next to the new front, then enlarged face close-ups and the whole figure.

**Proof that nothing else moved:** `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help/turnaround/v2/clothed_hisleft/diffmask.png`. White pixels are the ones that differ from the old his-left view. All 47,686 of them sit inside the red box, **x 604-807, y 270-547**: the face, the front of the fringe, the jaw and the throat. Everything outside that box is pixel-identical to the old view. That covers the hair top, the ear and all its piercings, the long strand, the choker, the shoulder, the shirt, the body, the jeans, the boots and the background.

**Cost:** 2 image-model calls (about 0.10 USD). The rest was hand work.

## Adult read
It reads clearly as an adult man in his twenties in profile, and it matches the new front.
- The chin is firm and squared, with a flat front and a short flat base. It sits slightly forward of the lips instead of tucking back.
- The jaw runs in a straight line back to a defined corner below the ear.
- The nose is a little less upturned.
- The eye is a narrower almond under a heavier lid with a crease line, and less iris shows.
- The blush is clearly lighter.
- The mouth is a relaxed, closed, adult mouth, not a pout.
- A small Adam's apple bump shows on the throat just above the choker.

## Measurements in profile
All values are in pixels, at full size.

| | Old profile | New profile | Change |
|---|---|---|---|
| Nose tip to chin bottom (lower third) | 101 | 109 | about **+8%** |
| Mouth to chin bottom | 53 | 64 | about **+21%** |
| Nose tip to mouth | 48 | 45 | about -6% |

The new front changed by about +10% and +18% on the first two, so the profile now matches it.

## What changed
- **Eye:** narrower almond, heavier upper lid with a visible crease, less iris showing. It is still plum-violet, with the long black wing, the lower lashes and the deadpan, heavy-lidded look. The lid shadow came back a little beige, so I tinted it back to the canon rose-mauve by hand, keeping its lightness.
- **Lower face:** longer, with a squared, firm chin and a straight jaw line ending in a defined angle.
- **Cheek:** leaner, with lighter blush. The freckles on the nose and cheek are still there.
- **Throat:** one clean throat line now runs from the jaw corner into the choker, with a subtle Adam's apple bump. I drew it by hand, since the image model's throat did not meet the untouched choker cleanly.

## What stayed exactly the same (checked)
- All the hair: the warm off-white top, the black fringe at the front, the crimson temple lock, and the long white-to-crimson strand hanging free in front of the ear.
- The brows: low, straight and angled down.
- The black eyebrow barbell, with one ball above and one below the brow.
- Exactly 2 moles under his left eye.
- The silver septum ring.
- The near-side black vampire bite stud under the lower lip. In profile the far one is hidden.
- His left ear, untouched: the black upper-helix ball, the silver mid-helix hoop and the thick silver lobe hoop.
- The matte black choker.
- The deadpan expression and the head tilt.
- The art style and line weight.
- No teeth, no fangs, no smile.

## Method
1. I cropped the head and neck (box x 500-1180, y 40-720) and enlarged it 3 times. The image model got this crop plus the new front head, labelled as the face reference, with a short prompt. The prompt is in `work/p1.txt`.
2. I made 2 samples: `work/c1_a.png` and `work/c1_b.png`. Both read adult. I used **c1_b** because it lined up more closely with the old view: it was shifted about 2 px, against 4 px for c1_a.
3. The image model had moved the mouth up and made the lower face slightly shorter. I lengthened the area from the lips to the chin with a vertical-only warp: the lips moved down about 4 px and the chin about 12 px. The septum ring, eye and ear were not moved. The script is `work/warp_chin.py`.
4. I pasted only the face, the front of the fringe and the throat back into the old view, with a soft-edged mask (`work/comp.py`). The ear, the strand, the choker and the hair top stay as the old pixels.
5. I made two hand touch-ups without the image model:
   - the throat line and Adam's apple (`work/paint_throat.py`);
   - the lid colour (`work/tint_lid.py`).

## Small defects (minor, visible only when zoomed in)
- **Adam's apple:** it is subtle, and the long strand hangs right in front of the neck in this view, so only the front edge of the throat shows. At full-figure size it is barely visible.
- **Skin tone:** the new face is a little paler and less pink than the untouched neck skin behind the strand. This mostly comes from the lighter blush, and it reads naturally.
- **Background:** the small patch of background in front of and under the chin is about 2 levels lighter than the old background. You can't see it.
- **Nose tip:** it still has a soft pink flush, as on the new front.

## Note for the nude his-left view
Paste this exact head and neck in, from the same box, so the image model can't redraw the face. Without the choker, the throat would need drawing down to the collarbone with the same Adam's apple. The strand still has to hang free in front of the neck.
