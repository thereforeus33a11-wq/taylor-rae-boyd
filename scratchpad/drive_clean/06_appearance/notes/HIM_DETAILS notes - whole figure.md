# Global inventory: proportions, pose, rendering, palette

Source: `him_front_Apose.png` (1664 x 2496). All coordinates are original pixels (x to the right, y down).
Sides: "his right (image-left)" / "his left (image-right)".
Method: a silhouette mask against the grey background (per-row background model, threshold 22, largest component, holes filled), then per-row width runs. Colours are medians of masked pixel clusters, sampled with PIL.
Working files (crops, mask, overlay, scripts): `detail_work/global/`. The overlay with every landmark line is `detail_work/global/landmarks_overlay.png`.

## 1. Vertical landmarks (y, px)

| Landmark | y | Confidence | Note |
|---|---|---|---|
| Highest hair spike tip | 77 | high | upswept spike at x~895 |
| Main hair mass top | ~100-120 | medium | |
| Skull crown (hidden by hair) | ~200 +/-25 | low | estimated from face width and eye position |
| Brow line | ~330-340 | high | |
| Eye line (iris centroids) | his right (775, 381); his left (900, 368) | high | his left eye is 13.7 px higher (head roll) |
| Nose base / septum ring | ~430-440 | high | |
| Mouth | ~457 | high | |
| Chin | 497 | high | |
| Choker band | 508-535 | high | |
| Shoulder top (acromion line) | 552 (his right) / 551 (his left) | high | shoulders level |
| Chest apex (nipple-line equivalent, under shirt) | ~735-745 | medium | nipples not visible through the shirt |
| Under-chest fold on shirt | ~800-810 | medium | |
| Shirt hem | ~835-845 at centre, torn tabs to ~880 | high | |
| Waist, narrowest | 895-910 (min at 900) | high | |
| Navel (skull barbell) | ~983 | high | |
| Jeans waistband edge at the sides | ~1060-1090 | medium | low-rise |
| Hips, widest | plateau 1255-1300 (~1285) | high | |
| Crotch (legs separate in silhouette) | 1303 | high | |
| Crotch bulge | x 775-875, y 1210-1298 | high | |
| Mid-thigh | ~1480 | high | |
| Knee | ~1665 +/-25 | medium | narrowest leg 1680-1690; knee rip on his right shows the kneecap |
| Calf, widest | ~1790-1800 | high | |
| Lower leg, narrowest above the boot | ~1960 | high | |
| Boot collar top | ~1995-2005 | high | jeans tucked in |
| Ankle | ~2230-2260 | low | hidden inside the boot |
| Top of platform sole | ~2350 | medium | |
| Sole bottom | 2453 | high | |

## 2. Widths (px)

| Where | x range | Width |
|---|---|---|
| Hair, widest (y~260) | 622-1053 | ~431 (about as wide as his shoulders) |
| Face at cheeks, without ears (y~420) | ~740-950 | ~210 |
| Ear to ear, outer edges | ~687-1005 | ~318 |
| Neck at choker | ~800-898 | ~95-100 |
| Shoulders, bi-deltoid (y~630) | 618-1060 | ~440 |
| Chest under shirt (y~740) | ~677-1000 | ~322 |
| Ribcage under shirt (y 820) | 708-970 | 263 |
| Waist (y 900) | 732-943 | 212 |
| At navel (y 983) | ~687-976 | ~290 |
| Waistband (y 1080) | 633-1030 | 398 |
| Hips, widest (y~1285) | 580-1082 | 502 |
| Mid-thigh (y 1480) | his right 608-782 = 175; his left 878-1054 = 177 | gap between thighs 96 |
| Top of thighs (y 1320) | gap 822-842 | thighs nearly touch (gap 20) |
| Knees (y 1680) | his right 129; his left 133 | gap between knees ~183 |
| Calves (y~1790) | ~151 each | |
| Boot shafts (y 2160) | 106 / 105 | inner gap 321; 426 centre to centre |
| Boot soles (y 2360) | 211 / 207 | outer extent 474-1187 = 713 |

## 3. Ratios and head counts

- Hip to shoulder: 502 / 440 = **1.14**. His hips are wider than his shoulders.
- Waist to hip: 212 / 502 = **0.42**. This is an extreme frontal hourglass.
- Waist to shoulder: 212 / 440 = 0.48. Chest to waist: 322 / 212 = 1.52.
- Shoulders are about 2.1 face-widths and about 1.5 skull-heads wide. Hips are about 1.7 skull-heads wide.
- Head height, skull crown (estimated) to chin: about 297 px. Including the hair spike: 77 to 497 = 420 px.
- Total height:
  - Hair tip to sole: 2376 px.
  - Estimated crown to sole, in boots: 2253 px, about **7.6 heads**.
  - Estimated barefoot (crown to the top of the platform): about **7.2 heads**.
  - Counting the hair-inclusive head as the unit: 5.7 heads.
- Landmarks in skull-heads from the crown:

  | Landmark | Heads |
  |---|---|
  | Chin | 1.0 |
  | Shoulders | 1.19 |
  | Chest apex | 1.82 |
  | Waist | 2.36 |
  | Navel | 2.64 |
  | Crotch | 3.71 |
  | Knee | ~4.9 |
  | Boot collar | 6.06 |
  | Ankle (estimated) | ~6.9 |
  | Top of platform | 7.24 |
  | Sole | 7.59 |

- Legs: crotch to sole is 1150 px, 51% of crown-to-sole height. Barefoot, it is about 49%. This is a normal-to-long leg ratio.
- His lower legs look long compared with his thighs. Crotch to knee is about 362 px; knee to the top of the platform is about 685 px. Medium confidence.
- His elbows (y~880-930) line up with his narrowest waist and his wrists (y~1100) with the waistband. His fingertips (y~1290) reach the crotch line.
- Hand length (wrist ~(400,1105) to longest fingertip ~(270,1287)) is about 224 px, about 0.75 head, which is a normal adult proportion.
- Arm length, shoulder joint to wrist: about 550 px, about 1.85 heads.

## 4. Pose

- **Symmetric A-pose.** Each arm is about 30 deg from vertical, measured from the shoulder joint to the wrist.
  - Lower upper-arm centreline: 27.4 deg (his right), 26.4 deg (his left).
  - Forearm centreline: 36.2 deg (his right), 36.1 deg (his left).
- **Elbows** are almost straight, with about a 9-10 deg outward kink. The forearms angle further out than the upper arms, like a carrying angle. Outer elbow points are at about y 880 and inner creases at about y 930-940. Both elbows have a pink flush.
- **Upper arms** run close to his torso from the armpit to about y 790. The arms separate from the torso silhouette from y~800 down.
- **Hands:**
  - Palms face forward to the viewer (supinated, an open, presenting gesture).
  - Thumbs are spread outward, almost horizontal. Each points away from his body: his right thumb to image-left, his left thumb to image-right.
  - The four fingers point down and outward, slightly separated, relaxed and nearly straight.
  - The hand axis is about 29 deg from vertical, roughly in line with the forearm (the wrist is slightly straighter than the forearm).
  - Fingertips sit at about (265, 1290) on his right and (1405, 1290) on his left.
- **Stance:** feet apart in a planted A-stance.
  - Each leg angles outward about 5-6 deg from vertical, from hip to boot.
  - Thighs touch at the top. The gap opens to 96 px at mid-thigh and about 183 px at the knees.
  - Boot centres are 426 px apart, about 0.85 times his hip width.
- **Feet:** toes point forward with a slight, symmetric outward splay of about 10 deg (medium confidence).
- **Weight:** evenly on both feet, with no contrapposto.
  - Shoulders are level (551/552) and the hips are level.
  - The plumb line from his face (x~838) to the crotch gap (x~832) is vertical.
  - The figure's bounding box is centred at x 837.5 (the image centre is 832).
- **Head:**
  - Faces the viewer (yaw about 0-3 deg; his ears show about equally, ~48 vs ~50 px).
  - **Rolled about 6 deg toward his right shoulder (image-left).** The eye line rises toward image-right by 13.7 px over 125.5 px between the pupils. The face midline from the eye midpoint (837, 375) to the chin (847, 497) leans about 5 deg the same way.
  - Pitch is about level, possibly slightly chin-down (low confidence).
- **Gaze and expression:** looking straight at the viewer from under heavy, half-lowered lids. The look is neutral to sullen, with the mouth closed in a slight pout.

## 5. Rendering

- **Style:** clean 2D digital character-sheet illustration, a hybrid of anime and Western cartoon styles.
  - Large almond eyes and a small simplified nose, with a semi-realistic body and fabric.
  - Soft cel shading with airbrushed gradient edges.
- **Line art colour:**
  - Skin outlines are dark maroon-brown, **#6C3C37** (darkest about #5A2C27).
  - Hair outlines are a muted mauve-brown, **#7C605F**.
  - Clothing outlines are near-black.
- **Line weight:**
  - Outer silhouette lines are about 3-4 px at 1664 px width, slightly heavier on his left arm.
  - Interior lines (collarbones, linea alba, V-lines, fabric creases) are thinner, about 1-2 px, and lighter.
  - Hair spikes end in tapered strokes.
- **Shading:**
  - Two-step cel shading on the skin: light **#E1B9B0-#E7C2B9**, form shadow **#D2A89D**, cast shadow under the chin **#8E615A**.
  - Shadow edges are softly blended, not hard.
  - The inner surfaces of the arms are darker. The outer edges keep a thin pale rim just inside the outline.
- **Blush:** heavy, airbrushed warm pink-red flush on:
  - the cheeks and bridge of the nose
  - both shoulder caps
  - both elbows
  - the knees (seen through the rip)
  - the lower belly above the fly
  - the fingers and palms
- **Freckles:** painted speckles, #C07D78.
- **Highlights:**
  - Small white specular glints on both shoulder caps (#F6E1DF).
  - Hot spots on both boot toe caps (#B7B3B4, peaking near white). They sit on the outer side of each toe, symmetrically.
  - Metal glints on the skull barbell and the rings.
  - Long glossy streaks on the jeans (#5A545D-#6F6A73) give them a coated or wet-look finish.
  - Soft sheen on the white hair (#F4E6E6).
- **Lighting:** a soft frontal key light from slightly above, close to symmetric left to right. Cheek, abdomen and forearm luminance are about equal on both sides; the face differs only because black hair covers his right side.
  - Cast shadows fall under the chin onto the neck, under the chest onto the shirt, and from the hair onto the forehead.
  - There is no floor shadow. The figure floats on the background.
- **Background:** flat warm-neutral grey, **#B2AFAF** (range #AFACAC-#B6B3B4).
  - A very faint mottled, cloudy, paper-like grain (about +/-3 levels) is visible only when the contrast is boosted.
  - It is slightly darker toward the bottom, about 5 levels (~#ACA9A9).
  - The bottom 15 px have a lighter band, an edge artefact.
- **Framing:** full body, centred.
  - Margins: top 77 px (3.1%), bottom 42 px (1.7%, the boots almost touch the edge), left 223 px (13.4%), right 211 px (12.7%).
  - The figure fills 95% of the height and 74% of the width (1230 px fingertip to fingertip).

## 6. Palette (hex, median of masked clusters)

| Element | Hex | Range / notes |
|---|---|---|
| White hair (lit) | **#E8D8D8** | highlight #F4E6E6; shade #BFAFB0 (dark #9E8D91). A warm, slightly pink off-white, not pure white. |
| Black hair section | **#141313** | #100E0D-#1E191A; sheen about #302525 |
| Red streak, upper (by his left temple) | **#63151A** | deep crimson-maroon, #43080B-#923336 |
| Red tip of the long strand | **#8E2025** | brighter crimson |
| Iris | **#582D57** (his right), **#533254** (his left) | deep plum-violet; lighter ring #6C3B69; pupil #050105 |
| Sclera | #E9D0D0 | pinkish off-white |
| Eyeshadow | #DBA9B7 | mauve-pink |
| Eyeliner | #070404 | |
| Brows | #1F1110 | black-brown |
| Skin, light | **#E7C2B9** (chest), **#E1B9B0** (abdomen) | thigh through rips #E2B7AD |
| Skin, form shadow | **#D2A89D** | |
| Skin, deep or cast shadow | **#8E615A** | under the chin |
| Cheek blush | **#CF8B88** (his right), **#D2938F** (his left) | |
| Shoulder blush | **#DE9E94** (his right), **#DA9C92** (his left) | |
| Belly blush | #DE908E | |
| Elbow blush | #D38984 | |
| Knee blush (through rip) | #C77E7A | |
| Fingers and palm | #CA867F | |
| Freckles | #C07D78 | |
| Lips | **#D78D8C** | shadow #C26D6D, highlight #E5B8B6 |
| Shirt black | **#181619** | #0F0E11-#2B262A |
| "ERASE" print grey | **#6B656C** | #555056-#8C878C |
| Jeans | **#1D191F** | charcoal-black with a slight violet cast |
| Jeans highlight | **#5A545D** | up to #6F6A73 |
| Jeans inner fly facing | #2A2129 | |
| Fraying at the rip edges | #59535D | |
| Boots | **#121011** | sole #131112, laces #0E0D0E |
| Boot toe highlight | #B7B3B4 | peaks at #F3E6E4 |
| Gloves | #0F0E0E | highlight #393435 |
| Choker | #070505 | |
| Nails | #130A0A | black |
| Metal (silver) | **#C8C3C8** | shadow #9F9B9F, specular #F0EFF2-#FEFEFE; nose ring #D6C5C4; zipper teeth #AEA6A9 |
| Pubic hair | #351F1F | dark brown-black, tips #583330. Matches the black hair section and brows, not the white hair. |
| Skin line art | #6C3C37 | |
| Hair line art | #7C605F | |
| Background | **#B2AFAF** | |

## 7. Does he read as an adult man in his twenties?

**Adult: yes. He reads as a young adult**, from roughly late teens to mid-twenties.

What anchors adulthood:
- About 7.2-7.6-head proportions and long legs.
- Visible pubic hair at the open fly.
- A male crotch bulge.
- A defined collarbone and neck.
- Adult-length hands, about 0.75 head, with long black-painted nails.
- Adult styling: several facial, ear and navel piercings, a choker, eyeliner and eyeshadow, and an open, low-rise fly.
- A pointed, angular chin and jaw, and straight, heavy black brows.

What skews the face younger:
- Very large eyes; the distance between the pupils is about 0.6 of the face width.
- A small, simplified nose and small full lips.
- Dense freckles and a strong flush on the cheeks and nose.
- A soft, rounded jaw from the cheeks to the chin.

The face on its own could read late-teen. The body does not.

**Man: not unambiguous.** The image is strongly androgynous and feminine-coded, which fits a femboy, but a viewer without context could read the figure as a woman.

Male cues:
- The crotch bulge: a rounded mound about 100 x 88 px, centred at x~824 under the zipper pull, with a central seam crease.
- Dark pubic hair.
- An angular chin and strong straight brows.
- A flat abdomen with a visible linea alba and faint inguinal V-lines.
- Narrow, slim hands and arms (this is neutral).

Cues that weaken the male read:
- Hips (502) wider than shoulders (440).
- A tiny waist (waist to hip 0.42).
- Rounded, soft chest volume under the shirt, with a visible under-curve and a central shadow. It reads as soft chest or small-breast volume and is ambiguous.
- Full, rounded thighs that touch at the top.
- No visible Adam's apple; the throat is mostly under the choker and the chin shadow.
- No body hair on the arms or belly.
- Heavy blush, makeup and black nails.
- Sloping shoulders.
