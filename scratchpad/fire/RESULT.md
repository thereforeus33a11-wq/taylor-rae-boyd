# Attitude study: unblinded results

Unblinding: each option had the same image under a different code per reviewer (checked by md5: all four copies of each option are byte-identical).

| Option | What it is | aj1 | aj2 | aj3 | lj (likeness) |
|---|---|---|---|---|---|
| CTRL | closed-fly canon front (`SCR/fly_closed/final/clothed_front.png`) | P3 | L2 | T1 | REF |
| H1 | bite: expression only | V7 | D8 | N5 | Y3 |
| H2 | fire: H1 face + hand-on-hip stance | K5 | S4 | B9 | M8 |
| H3 | fire + soft adult cues | Z9 | G6 | R7 | W2 |

## CTRL (current look)

| Reviewer | Code | Age range | Verdict | Femme | Cute | Masc | Confident | Still femboy |
|---|---|---|---|---|---|---|---|---|
| aj1 | P3 | 16-23 | probably adult, could read younger | 8 | 8 | 1 | 3 | yes |
| aj2 | L2 | 16-22 | **could read under 18** | 8 | 8 | 1 | 3 | yes |
| aj3 | T1 | 17-23 | probably adult, could read younger | 8 | 8 | 2 | 3 | yes |
| **Mean** | | youngest 16 | | **8.0** | **8.0** | **1.3** | **3.0** | all yes |

Likeness: reference (n/a). Main youth drivers named by all three: heavy red blush across cheeks and nose, sulky pout, big glossy eyes, stiff palms-out A-pose ("doll on a stand").

## H1 - bite (face only)

| Reviewer | Code | Age range | Verdict | Femme | Cute | Masc | Confident | Still femboy |
|---|---|---|---|---|---|---|---|---|
| aj1 | V7 | 17-24 | probably adult, could read younger | 8 | 7 | 2 | 4 | yes |
| aj2 | D8 | 18-25 | probably adult, could read younger | 8 | 6 | 2 | 4 | yes |
| aj3 | N5 | 18-24 | probably adult, could read younger | 8 | 7 | 2 | 5 | yes |
| **Mean** | | youngest 17 | | **8.0** | **6.7** | **2.0** | **4.3** | all yes |

Likeness (Y3): **9**. Body pixel-identical to REF; only the face changed (blush mostly gone, half-lidded eyes, sharper brows: "cool and smoldering, a bit more edge"). Artifacts: **none** (clean at 1x and 2x; cheek area very slightly smoother, "barely noticeable").
Reviewers: the A-pose still reads passive and doll-like and holds confidence and the age read down.

## H2 - fire (face + stance)

| Reviewer | Code | Age range | Verdict | Femme | Cute | Masc | Confident | Still femboy |
|---|---|---|---|---|---|---|---|---|
| aj1 | K5 | 18-26 | probably adult, could read younger | 8 | 6 | 2 | 7 | yes |
| aj2 | S4 | 18-25 | probably adult, could read younger | 8 | 6 | 2 | 7 | yes |
| aj3 | B9 | 18-25 | probably adult, could read younger | 8 | 6 | 2 | 7 | yes |
| **Mean** | | youngest 18 | | **8.0** | **6.0** | **2.0** | **7.0** | all yes |

Likeness (M8): **7**. Clearly still him. Lost: his-right (viewer's left) shirt sleeve deleted; hips/thighs shifted 20-26 px left of the torso; blush gone (intended).
Artifacts flagged: stair-stepped shirt edge where the raised arm meets the tee (visible at 1x); pale halo along both arms; two stray dark strokes above the left glove cuff; skin notch at the right sleeve seam; odd elbow crease and over-long upper arm; right boot redrawn slightly offset with a straight edge on the shin; thinner, redder line weight on the new arms.
Extra, seen by me in the lineup (not flagged by the reviewer, probably hidden by the review matting): a faint light vertical seam in the background near the right canvas edge (about x 1630-1650, y 800-1980) in the unmatted front.png.

## H3 - fire + soft adult cues

| Reviewer | Code | Age range | Verdict | Femme | Cute | Masc | Confident | Still femboy |
|---|---|---|---|---|---|---|---|---|
| aj1 | Z9 | 18-26 | probably adult, could read younger | 8 | 6 | 2 | 7 | yes |
| aj2 | G6 | 18-25 | probably adult, could read younger | 8 | 6 | 2 | 7 | yes |
| aj3 | R7 | 18-25 | probably adult, could read younger | 8 | 6 | 2 | 7 | yes |
| **Mean** | | youngest 18 | | **8.0** | **6.0** | **2.0** | **7.0** | all yes |

Likeness (W2): **7**. All three age reviewers and the likeness reviewer said H3 is practically the same image as H2 (about 270-900 pixels differ, face/torso), so the soft adult cues added nothing a viewer can see at review size.
Artifacts flagged: every H2 artifact, plus a brighter white rim on the viewer's-left lower eyelid (slight halo at 2x). Same background seam as H2 in the unmatted front.png.

## Gates

| Gate | Rule | CTRL | H1 | H2 | H3 |
|---|---|---|---|---|---|
| ADULT (deciding) | all 3 say unmistakably_adult and every age_low >= 20 | FAIL (0/3, one under-18 verdict, low 16) | FAIL (0/3, low 17) | FAIL (0/3, low 18) | FAIL (0/3, low 18) |
| FEMME | femme >= 7, cute >= 6, masc <= 4 (means), still femboy all | pass (8 / 8 / 1.3) | pass (8 / 6.7 / 2) | pass (8 / 6 / 2) | pass (8 / 6 / 2) |
| LIKENESS | >= 7 | n/a (ref) | pass (9) | pass (7) | pass (7) |
| ARTIFACTS | none flagged | n/a | pass | FAIL | FAIL |
| **Overall** | | baseline | **FAIL** (adult only) | **FAIL** (adult + artifacts) | **FAIL** (adult + artifacts) |

Against the plan's softer age target (no could_read_under_18 verdict and youngest guess >= 18 from every reviewer): H2 and H3 would meet it, H1 would not (aj1 said 17), CTRL would not. The deciding gate for this run is the stricter ADULT gate, which nobody meets.

Not recorded: the plan's "is the pose sexualised? yes/no" question is not in the reviewer output, so that gate could not be checked from this data.

## What moved the read

- Taking the heavy nose-and-cheek blush and pout off (H1) moved the youngest guess from 16 to 17-18 and confidence from 3 to about 4.
- Adding the hand-on-hip stance (H2) moved confidence to 7 and the youngest guess to 18 from every reviewer, and it is now the most adult-reading version. It did not reach "unmistakably adult".
- H3's extra cues were invisible to reviewers.
- What all three reviewers still name as youth cues: the round soft face, big eyes, freckles, small pouty mouth, and (aj3) a big head on narrow shoulders. Height was not named by anyone.
- Every reviewer also noted the wide hips and thighs read more like a woman than a small young man.

## Lineup check

`drive/attitude_lineup.jpg`: 2394 x 945, quality 88, CTRL / H1 / H2 / H3 full-body fronts, labelled, built from the unmatted front.png files. Looked at it and at a 1x crop of the waist in all four: **all four are fully clothed** (crop tee, jeans, gloves, boots), and **the fly is closed in every panel** (button fastened, placket flat and stitched, no opening).
