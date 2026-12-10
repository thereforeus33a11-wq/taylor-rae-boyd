# Option G: one step past F (front and his left)

Taylor is still clearly a small, cute, pretty femboy, with a calmer, more knowing look. The hair has the same shape, colours, black fringe, crimson lock and long strand. He has every piercing, freckle and mole, the same choker, the same outfit and the same narrow 443 px shoulders. Nothing masculine was added: no Adam's apple, no tendons, no jaw push, no wider shoulders and no stubble. Everything from y 1000 down, and every tee pixel in the chest boxes, is byte-identical to the soft-chest base. This is all pixel work. No image model was used and nothing was spent.

## What changed (compared with F)
- **Head:** the head and hair are scaled to 0.86 as one piece, and the neck is 8 px longer. As in F, the background is rebuilt with no ghost outline and the strand is re-joined.
- **Eyes:** the iris is 0.90 size. The outer lower lid rises 2 px for a calm, knowing near-squint, the shine is down a little more, and the visible wing is 5 px longer.
  - Front: the upper lid is 2 px lower, the same as E and F. At 3 px it notched the liner, so it was set back to 2.
  - Profile: the upper lid is 3 px lower.
- **Mouth:** a slightly flatter lower lip and a slightly clearer cupid's bow. The corners lift 2.5 px on his right and 3.5 px on his left, which gives a faint one-sided, knowing curve. No teeth show and it is not an open smile.
- **Lower face:** the chin is 6 px longer at full size and the lower cheeks taper 3 px inward, which gives a more tapered soft V. The cheekbone contour is at 10%. There is still no flat or square chin.
- **Blush and flush:** a little less of both than F. The collarbones are at 60% strength, kept out of the throat itself.

## Numbers (base → G)
- Height in heads: front 5.47 → 6.14 (crown y 119, chin y 499); his left 5.50 → 6.12.
- Hair mass ÷ shoulders 0.89 → 0.76. Face ÷ shoulders 0.47 → 0.41. Shoulders 443 px, unchanged.
- Iris across on the sheet: 37.4 / 36.2 → 29.0 / 28.0 px.
- Eye openings at full size: his right 22x63 → 20x59, his left 21x65 → 19x63; profile 20x42 → 17x39. Bright eye-white pixels 164 / 113 → 0 / 0.
- Liner thickness over the iris: his right 7.55 → 7.82 px, his left 9.37 → 9.11 px.
- Jaw at full size: chin V 127.2° → 118.4°, taper 0.301 → 0.302. At 10/25/40/50 px above the chin tip the jaw is 6 / 7 / 18 / 16 px narrower. Nothing moved outward.
- Mouth at full size: 42 → 44 px wide. The corners sit 3.5 → 1.0 px below the centre. Upper / lower lip 7 / 12 → 6 / 12.
- Profile: the lips sit 2.8 px behind the nose-to-chin line (base 0.3 ahead). The under-jaw line went from 9.9° to 19.8° (softer). The chin stands forward 1.4 px (base 2.4).
- Face blush: front 18.42 → 6.67 (36% kept), with 8% on the nose and 47% on the cheekbones. His left 16.16 → 6.02 (37%), with 4% on the nose and 46% on the cheekbone.
- Flush: front shoulders 15.1 → 7.6, front elbows 13.9 → 5.2. His-left shoulder 15.6 → 6.2, his-left elbow 15.7 → 6.9.
- Neck skin width (lift undone) 147 / 166, unchanged. Throat edge count 547 → 547.

## Checks
All femme guard rails pass for both views (see `femme_guards.json`). Hair overlap and the neck and throat guards are read the same way as in F (see F's notes). The hair overlap is 0.978 / 0.976 against a resize-only control of 0.981 / 0.978, and 0.998 / 0.999 within 1 px. The profile eye opening is 17 px, right at the 17 px limit.

## Known small flaws
- The same as F: a tiny dark nub at the choker's back end in profile, a very faint trace of the old hair tip under the ear, and the shoulder freckle clusters standing out a little in profile.
- The profile eye is at the lower limit of how lidded it may be. If it reads as sleepy, a 2 px profile lid would match the front.
