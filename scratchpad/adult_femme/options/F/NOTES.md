# Option F: option E's face, with a slightly smaller head and a slightly longer neck (front and his left)

Taylor stays a small, cute, pretty femboy. His face is exactly option E's face. The only extra change is that his head and hair, taken as one piece, are 90% of their old size, and his neck is 6 px longer. The hair has the same shape, colours, black fringe, crimson lock and long strand. He has every piercing, freckle and mole, the same choker, the same outfit and the same narrow 443 px shoulders. Nothing masculine was added: no Adam's apple, no tendons, no jaw push, no wider shoulders and no stubble. Everything from y 1000 down, and every tee pixel in the chest boxes, is byte-identical to the soft-chest base. This is all pixel work. No image model was used and nothing was spent.

## What changed (on top of E)
- **Head:** the head and hair are scaled to 0.90 as one piece. The background is rebuilt behind the old head with no ghost outline. The long strand is joined back to its lower part, and the neck sides meet the smaller jaw.
- **Neck:** 6 px longer. The head and choker move up together and the neck below the choker stretches. The neck is the same width, so it reads longer and slimmer.
- **Flush:** a little less pink on the shoulders and elbows than E.
- **Face** (the same as E): almond, lidded eyes with less shine and a slightly longer wing. Blush is worn as makeup on the cheekbones, with none across the nose. The lips are relaxed with a small cupid's bow. The soft V chin is 4 px longer, there is a faint cheekbone contour, and the collarbones are a little clearer.

## Numbers (base → F)
- Height in heads: front 5.47 → 5.93 (crown y 105, chin y 501); his left 5.50 → 5.91.
- Hair mass ÷ shoulders 0.89 → 0.80. Face ÷ shoulders 0.47 → 0.43. Shoulders 443 px, unchanged.
- Iris across on the sheet: 37.4 / 36.2 → 31.7 / 30.6 px (0.94 at full size, then the 0.90 head).
- Eye openings at full size: his right 22x63 → 20x62, his left 21x65 → 19x63; profile 20x42 → 19x39. Bright eye-white pixels 164 / 113 → 0 / 0.
- Jaw at full size: chin V 127.2° → 125.9°, taper 0.301 → 0.301. At 10/25/40/50 px above the chin tip the jaw is 4 / 5 / 13 / 10 px narrower. Nothing moved outward.
- Mouth at full size: 42 → 45 px wide. The corners sit 3.5 → 1.5 px below the centre. Upper / lower lip 7 / 12 → 6 / 12.
- Profile: the lips went from 0.3 px ahead of the nose-to-chin line to 3.4 px behind it. The under-jaw line went from 9.9° to 13.9° (softer).
- Face blush: front 18.42 → 7.13 (39% kept), with 8% on the nose and 47% on the cheekbones. His left 16.16 → 6.30 (39%), with 3% on the nose.
- Flush: front shoulders 15.1 → 8.5, front elbows 13.9 → 5.9. His-left shoulder 15.6 → 7.6, his-left elbow 15.7 → 8.5.
- Neck skin width (lift undone) 147 / 166, unchanged. Throat edge count 547 → 574 (limit 575); the rise comes from the collarbone strokes, not from any throat shape.

## Checks
All femme guard rails pass for both views (see `femme_guards.json`). Face numbers are read on the full-size face; sheet numbers are read on the output. Two guards are read in a different way than the plan wrote:
- **Hair overlap:** a strict 0.98 overlap cannot be met by any resized head. The untouched base, scaled down and back, scores 0.982 (front) and 0.975 (his left) by itself. F scores 0.980 and 0.979, which is no worse than resizing alone, and 0.998 / 0.999 within 1 px.
- **Neck width and throat:** these are read with the neck lift undone. The lift moves pixels only up and down, so the neck outline keeps its sideways position.

## Known small flaws
- In profile, a tiny dark nub remains at the choker's back end, where the smaller hair now lies over the choker.
- In profile, a very faint trace of the old hair tip is left on the neck under the ear. It is only visible when zoomed in.
- In profile, with the flush lowered, the freckle clusters on the shoulder stand out as small pink spots. Option E has the same thing.
- The flaws carried from E: his right eye white reads slightly grey, and in profile a faint pink strip runs along the back of the elbow.
