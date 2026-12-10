# Option E: adult-femme face cues, light (front and his left)

Taylor stays a small, cute, pretty femboy. The head and hair are the same size and shape. Nothing masculine was added: no Adam's apple, no tendons, no jaw push, no shoulder change, no stubble. Everything from y 1000 down is byte-identical to the soft-chest base, and so are the tee pixels in both chest boxes. All of it is pixel work. No image model was used and nothing was spent.

## What changed
- **Eyes:**
  - Almond and lidded. The iris is 0.94 size, the upper lid is 2 px lower over the iris and the inner corners are 2 px in.
  - The outer third of the lower lash line is 1 px higher.
  - Less shine. The brightest whites are pulled halfway to the eye-white tone, and the white is 4% darker.
  - The visible wing (his left) is 3 px longer. His right wing is under the fringe, so it was left as it is.
  - Liner thickness, lashes and the purple shadow are kept.
- **Blush:** worn as makeup on the cheekbones. The band across the nose is gone and the nose tip is less red.
- **Mouth:** relaxed instead of pouting. The corners are lifted 2 px, the mouth is 45 px wide (was 42), the lower lip is 0.88 as tall, a small cupid's bow is added with a faint upper-lip line, and the lower-lip shine is halved. Lip colour and both bites are kept.
- **Lower face:**
  - The chin is 4 px longer and the lower cheeks taper 2 px inward, giving a slightly more tapered soft V.
  - A very faint cheekbone contour (7%).
  - In profile, the lips sit 2 px back and the chin point is a touch forward.
- **Head:** the whole head and hair moved up 4 px with no resampling, so the longer chin sits where the chin was and the neck is unchanged.
- **Body:**
  - Less pink flush on the shoulders and elbows. The freckles are kept.
  - The collarbones are a little clearer (half strength).

## Numbers (base → E)
- Height in heads: front 5.47 → 5.43; his left 5.50 → 5.46.
- Shoulders: 443 px, unchanged.
- **Eye openings (front):**
  - His right went from 22x63 to 20x62 px; his left from 21x65 to 19x63 px.
  - Eye-white lightness went from 208 to 194 (his right) and from 210 to 201 (his left).
  - Bright specular pixels went from 164 and 113 to 0 and 0.
- **Eye (profile):** the opening went from 20x42 to 19x39 px, and eye-white lightness from 216 to 203.
- **Jaw:**
  - Chin V angle 127.2° → 125.9°; taper 0.301 → 0.301.
  - At 10/25/40/50 px above the chin tip the jaw is 4 / 5 / 13 / 10 px narrower.
  - Nothing moved outward.
- **Mouth:**
  - The corners sit 3.5 → 1.5 px below the centre.
  - Cupid's bow dip 0 → 2 px.
  - Upper / lower lip 7 / 12 → 6 / 12 px.
- **Profile:**
  - The lips went from 0.3 px ahead of the nose-to-chin line to 3.4 px behind it.
  - The under-jaw line went from 9.9° to 13.9° (softer).
  - Throat bump 1.96 px, unchanged.
- **Face blush:**
  - Front: the score went from 18.42 to 7.13 (39% kept). The nose holds 24% → 8%, and 47% sits inside the cheekbone shapes.
  - His left: the score went from 16.16 to 6.30 (39%). The nose holds 15% → 3%, and 46% sits on the cheekbone.
- **Flush:**
  - Front shoulders 15.1 → 9.3; front elbows 13.9 → 7.0.
  - His-left shoulder 15.6 → 9.0; his-left elbow 15.7 → 9.2.

## Checks
All femme guard rails pass for both views (see `femme_guards.json`), along with the protected-area, tee-pixel and y≥1000 checks. Four of the guards are measured differently from what the plan wrote; `femme_guards.json` records how each one is measured.

## Known small flaws
- In profile, a faint pink strip is left along the back outline of the elbow, where the reduction stays off the outline.
- His right eye white now reads a little grey.
- In profile, the choker's back end is a touch softer where the nape was patched.
- A few 1-2 px light specks remain in the grey hair beside the neck (front). They are only visible when zoomed in.
- The throat edge count is 574 against a limit of 575. The extra comes from the collarbone strokes, not from any throat shape.
