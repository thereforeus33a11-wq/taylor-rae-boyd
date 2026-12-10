# Taylor's human limits: face, eyes, speech, body

Research for the 2D rig rebuild (rig2). One table of human limits that drives his 2D face and body now, written in real units (degrees, millimetres, milliseconds) so a later 3D body can use the same numbers.

Date: 2026-12-10. Scope: read-only research. No pictures were opened for this file except a pixel-bounds check of his own art, `new_body/detail/v4/T8_E2.png`, used for the scale below.

## 0. How to read this file

**Confidence column (C):**

| Code | Meaning |
|---|---|
| **V** | Checked in this pass against the cited source, or against a search summary of it. |
| **T** | A standard textbook or clinical reference value. It is well known but was not re-checked online in this pass, because the network blocked the full-text hosts (pmc.ncbi.nlm.nih.gov, archive.cdc.gov). |
| **E** | An engineering estimate for the rig. It is worked out from V/T numbers, and the working is given. Treat it as a default to tune, not as a measured fact. |

**Ranges:**
- **Max** is the active maximum a healthy person reaches on purpose.
- **Comfort** is what people actually use in daily life and idle motion.
- **Rig cap** is what Taylor's rig should allow. It is the max, adjusted for his build (§0.2).
- Idle and conversational behaviour should live inside **Comfort**. Only strong emotion, effort or a stretch goes toward **Max**.

### 0.1 Scale on his art

| Measure | Value | How |
|---|---|---|
| Figure height in T8_E2 (head top to sole) | ≈ 2793 px (y 58 to 2851 on the 1936×2903 canvas) | Non-background bounds of the image |
| His height | 6'1" = 185.4 cm | Canon |
| **Body scale** | **≈ 1.51 px per mm** (0.66 mm/px) | 2793 / 1854 |
| Iris-centre distance in the art | 103.9 px (irises at (1002,339) and (898.5,348)) | `detail/mouth/MOUTH_SPEC.md` |
| Real adult male interpupillary distance | ≈ 64 mm (typical 60–70) | T: Dodgson 2004, *Variation and extrema of human interpupillary distance*, Proc. SPIE 5291 |
| **Face scale** | **≈ 1.62 px per mm** | 103.9 / 64 |
| Mouth width at rest in the art | ≈ 78 px (37.5 + 40.5 half-widths) ≈ 48–52 mm | MOUTH_SPEC; a typical adult male mouth is about 50–55 mm (T) |

The two scales agree within about 7%. Use **1.6 px/mm on the face** and **1.5 px/mm on the body** at full art resolution, and scale with the rig's draw size. His head has about 5° of roll in the art (MOUTH_SPEC), so measure face moves along the head axis, not along screen axes.

### 0.2 Where Taylor sits in human ranges

| Factor | Effect | Basis |
|---|---|---|
| Age 22 | Range of motion is at or near its lifetime peak. Neck range falls about 4° per decade from here. | V: cervical review summary (Youdas et al. 1992 and later reviews: active ROM falls ~4°/decade, women > men) |
| Male | Slightly less range than women at most joints, except neck flexion. Elbow carrying angle is smaller (≈ 5–10° versus 10–15° for women). | V: Youdas 1992 (women more for all neck motions except flexion). T: Norkin & White, *Measurement of Joint Motion* |
| Slim and flexible | Put him in the **upper third** of male ranges. Where soft tissue is what stops a joint (elbow flexion, knee flexion, hip flexion), a slim frame reaches the top of the range. | T: end-feel by soft-tissue approximation (Norkin & White; Kapandji, *The Physiology of the Joints*) |
| Curvy hips, thighs and seat | This partly cancels "slim" at the hip and knee. Thick thighs and calves meet earlier in deep knee flexion and deep hip flexion, so cap those at the male mean, not above it. | E, from the same soft-tissue rule |
| Not hypermobile by default | Use normal end ranges. Elbow and knee may extend to about −5° (slight hyperextension). Don't give him party-trick joints unless canon later says he is hypermobile (a Beighton score of 4 or more). | T: Beighton score; elbow/knee hyperextension 0–5° is common, >10° counts as hypermobile |
| Expressive face | A young face has full skin elasticity. Smile excursion sits at the high end of normal; crow's feet are shallow folds, not deep lines. | E |

---

## 1. Face: FACS action units

FACS (Facial Action Coding System; Ekman & Friesen 1978, revised by Ekman, Friesen & Hager 2002) breaks every visible face move into **action units (AUs)**. Each AU is one muscle or muscle group.
- **Intensity** is scored **A (trace) – B – C – D – E (the maximum that person can do)**. V: [FACS, Wikipedia](https://en.wikipedia.org/wiki/Facial_Action_Coding_System); [FACS Visual Reference, UCSD](https://facsref.ucsd.edu/).
- For the rig, map A–E onto 0–1 roughly as A 0.1, B 0.3, C 0.5, D 0.75, E 1.0 (E).
- **E is the person's own max.** So "his E" is the rig cap, and cartoon extremes past E are what get clamped.

### 1.1 The action units his face needs

**Uni** says whether a person can do the AU on one side only. "Yes" means it occurs one-sided naturally. "Hard" means most people can't do it one-sided on purpose.

**Brows and forehead**

| AU | Name | Muscle | What visibly moves | Uni | Range on a young man (E = max) | C |
|---|---|---|---|---|---|---|
| 1 | Inner brow raiser | Frontalis, medial part | Inner brow ends go up. Horizontal forehead lines appear in the middle. | Hard | Inner brow rise ≈ 5–10 mm | T (FACS 2002); mm is E |
| 2 | Outer brow raiser | Frontalis, lateral part | Outer brow goes up and arches. | Yes, and many people can do it on purpose (the "one eyebrow" raise) | Outer brow rise ≈ 8–15 mm | T; mm is E |
| 4 | Brow lowerer | Corrugator supercilii, depressor supercilii, procerus | Brows go down and pull together. Vertical lines form between the brows; procerus makes a horizontal line on the nose root. | Yes (weaker) | Brow drop ≈ 3–8 mm; inner ends move ≈ 3–6 mm toward the midline | T; mm is E |

**Lids and eyes**

| AU | Name | Muscle | What visibly moves | Uni | Range on a young man (E = max) | C |
|---|---|---|---|---|---|---|
| 5 | Upper lid raiser | Levator palpebrae superioris | Upper lid lifts. White shows above the iris. | Hard | +2–4 mm above the rest lid position; at E, 1–3 mm of white shows above the iris | T (levator excursion 12–17 mm overall, Beard 1981 *Ptosis*); E for the show |
| 6 | Cheek raiser | Orbicularis oculi, orbital part | Cheeks lift. The lower lid bags and narrows from below. Crow's feet appear at the outer corners. The brow's outer end comes down slightly. | Yes | Lower-lid rise ≈ 2–4 mm; cheek rise ≈ 3–6 mm | T (FACS); E for mm |
| 7 | Lid tightener | Orbicularis oculi, palpebral part | Both lids tighten and straighten. The lower lid rises most. The eye narrows without the cheek lifting. | Yes | The fissure narrows by up to ≈ 40–50% | T; E for % |
| 41 / 42 / 43 | Lid droop / slit / eyes closed | Levator relaxing | Upper lid lowers: 41 droop, 42 slit, 43 closed. | Yes | Covers 0–100% of the fissure | T |
| 44 | Squint | Orbicularis oculi, inner palpebral part | A narrowed, focusing squint. | Yes | — | T |
| 45 | Blink | Levator off, orbicularis on | Fast full closure and reopening (§2.4). | No: both eyes | — | T |
| 46 | Wink | Orbicularis oculi, one side | One eye closes on purpose. AU6 on that side often comes along. | Yes (by definition) | — | V (WPI FACS list) |

**Nose, upper lip and lip corners**

| AU | Name | Muscle | What visibly moves | Uni | Range on a young man (E = max) | C |
|---|---|---|---|---|---|---|
| 9 | Nose wrinkler | Levator labii superioris alaeque nasi | Nose wrinkles. The nostril wings lift. The upper lip rises some. The inner brows are pulled down. | Hard | Nostril wing rise ≈ 2–4 mm | V (iMotions FACS guide); E for mm |
| 10 | Upper lip raiser | Levator labii superioris | Upper lip lifts and the nasolabial fold deepens. At strength the upper teeth and **canines (his fangs)** show and the lips part. | Yes (the sneer) | Upper lip rise ≈ 3–6 mm at the canine | V (lower-face FACS guide: lips part when strong); E for mm |
| 11 | Nasolabial deepener | Zygomaticus minor | Deepens the fold beside the nose. | Yes | Small | T |
| 12 | Lip corner puller | Zygomaticus major | Corners go up and out. Strong AU12 raises the cheeks and bags the lower lid on its own. | **Yes**: one-sided AU12 is the smirk | See §1.3 | T; §1.3 V |
| 13 | Sharp lip puller | Levator anguli oris (caninus) | Corners pull up sharply, puffing the cheeks. | Yes | Small | T |
| 14 | Dimpler | Buccinator | Corners tighten inward and a dimple forms. One-sided AU14 is the classic **contempt** sign. | **Yes** | Small: corner moves inward ≈ 1–3 mm | V (iMotions: AU12+AU14 in contempt); E for mm |
| 15 | Lip corner depressor | Depressor anguli oris (triangularis) | Corners pull down. | Yes | Corner drop ≈ 2–5 mm | T |

**Lower lip and chin**

| AU | Name | Muscle | What visibly moves | Uni | Range on a young man (E = max) | C |
|---|---|---|---|---|---|---|
| 16 | Lower lip depressor | Depressor labii inferioris | Lower lip pulls down and shows the lower teeth. | Yes | 2–6 mm | T |
| 17 | Chin raiser | Mentalis | Chin boss pushes up. The lower lip pushes up and out (the pout). The chin skin wrinkles. | No | — | T |

**Lip shape**

| AU | Name | Muscle | What visibly moves | Uni | Range on a young man (E = max) | C |
|---|---|---|---|---|---|---|
| 18 | Lip pucker | Incisivii | Lips purse forward. The mouth narrows. | No | Width ≈ −20 to −35% | T; E for % |
| 20 | Lip stretcher | Risorius with platysma | Corners pull straight out sideways and the lips flatten (fear, the teeth-bared strain). | Yes | Corner outward ≈ 3–8 mm per side | T; E for mm |
| 22 | Lip funneler | Orbicularis oris | Lips funnel forward and out, as in "sh" or "oo". | No | Lips protrude forward ≈ 3–8 mm | T; E for mm |
| 23 | Lip tightener | Orbicularis oris | Lips go thin and tight. | No | Red lip shows ≈ 30–60% less | T; E for % |
| 24 | Lip pressor | Orbicularis oris | Lips press together. | No | — | T |
| 28 | Lip suck | Orbicularis oris | Lips pull in over the teeth. | Yes | — | T |

**Mouth opening, tongue and jaw**

| AU | Name | Muscle | What visibly moves | Uni | Range on a young man (E = max) | C |
|---|---|---|---|---|---|---|
| 25 | Lips part | Relaxed mentalis, orbicularis oris, or depressor labii | Lips part with the jaw nearly closed. Teeth can show. | No | 0–8 mm gap at the lips | T; E for mm |
| 26 | Jaw drop | Masseter and temporalis relaxing, gravity, mild digastric | Jaw drops relaxed. | No | Incisor gap 0 to ≈ 25 mm (relaxed); see §3 | T; §3 |
| 27 | Mouth stretch | Lateral pterygoid, digastric (active) | Jaw is pulled wide open, as in a yawn, scream or crying out. | No | Up to the maximum opening, ≈ 48–51 mm (range 39–70) | V (§3) |
| 19 | Tongue show | Genioglossus | Tongue comes forward and out. | Yes (it can point to one side) | See §1.4 | T |
| 29 | Jaw thrust | Lateral pterygoids | Lower jaw pushes forward. | No | ≈ 7–10 mm | T (Okeson, *Management of Temporomandibular Disorders and Occlusion*) |
| 30 | Jaw sideways | Lateral pterygoid, one side | Jaw shifts to one side. | Yes | ≈ 8–12 mm each side | T (Okeson) |
| 31 | Jaw clencher | Masseter, temporalis | Teeth clench. The masseter bulges at the jaw angle. The jaw stays closed. | No | — | T |

**Cheeks and nostrils**

| AU | Name | Muscle | What visibly moves | Uni | Range on a young man (E = max) | C |
|---|---|---|---|---|---|---|
| 33 / 34 / 35 | Cheek blow / puff / suck | Buccinator, air | Cheeks blow out, puff, or suck in. | 34 yes | — | T |
| 38 / 39 | Nostril dilate / compress | Nasalis | Nostrils flare or narrow. Flaring comes with effortful or aroused breathing. | No | Nostril width ≈ +10–25% | T; E for % |

**Neck**

| AU | Name | Muscle | What visibly moves | Uni | Range on a young man (E = max) | C |
|---|---|---|---|---|---|---|
| 21 | Neck tightener | Platysma | Neck cords stand out. It comes with AU20 when straining or crying out. | Yes | — | T |

Head and eye position codes 51–64 (head turn, tilt, up/down, forward/back; eyes left/right/up/down) are in FACS too. Their limits are in §2 and §4.

Sources: Ekman, Friesen & Hager (2002), *Facial Action Coding System: Investigator's Guide*, Research Nexus; [FACS, Wikipedia](https://en.wikipedia.org/wiki/Facial_Action_Coding_System); [FACS Visual Reference](https://facsref.ucsd.edu/); [iMotions FACS guide](https://imotions.com/blog/facial-expression-pictures/); [WPI FACS summary](https://web.cs.wpi.edu/~matt/courses/cs563/talks/face_anim/ekman.html). The millimetre figures are E. FACS defines the AUs by visible change, not by millimetres, so the millimetres are worked out from the eye fissure (≈ 9–10 mm tall and 28–30 mm wide in adult men; T: Farkas, *Anthropometry of the Head and Face*, 1994) and the commissure data in §1.3.

### 1.2 How AUs pull together: coupling rules

Each row is a rule the rig must apply, so that a move never looks like a lone plate.

**Smiles and cheeks**

| Rule | What happens | Why (anatomy) | C |
|---|---|---|---|
| **Real smile = AU6 + AU12** (the Duchenne smile) | Cheeks rise, lower lids push up and narrow, crow's feet show, and the outer brows dip slightly. | Orbicularis oculi (orbital part) fires with zygomaticus in felt smiles. | V: Duchenne; Ekman & Friesen 1982, "Felt, false and miserable smiles" |
| **A strong AU12 lifts the cheek by itself** | Even without AU6, AU12 at D–E pushes the cheek up and bags the lower lid. | The cheek's soft tissue is pushed upward. | T (FACS 2002 notes this) |
| **AU6 without AU12** | This is a pained or squinting face, not a smile. | — | T |
| **AU12 pulls up and out at an angle** | The corner moves along a line about 40–45° above horizontal (side view) and backward toward the ear. In front view it moves up and out, roughly diagonally. | Zygomaticus major runs from the corner to the cheekbone. | V: Fishman et al.: commissure azimuth ≈ 44°, elevation ≈ 37° |

**Mouth and jaw**

| Rule | What happens | Why (anatomy) | C |
|---|---|---|---|
| **AU26/27 jaw opening stretches the lips** | As the jaw drops, the lip corners move in and down, the lower lip thins, and the upper lip stays nearly level. | The lips are attached to the jaw by soft tissue. | T |
| **The jaw drops by rotating, then slides** | The first ≈ 20–25 mm of incisor opening is the condyle turning in place. Beyond that the condyle slides forward too, so the chin moves down and slightly back with a forward slide. | Temporomandibular joint mechanics. | T (Okeson) |
| **AU31 jaw clench + AU10 + AU20 + AU25 = bared clenched teeth** (x03, x05, x06, x11) | The lips part while the teeth stay together. The masseter bulges at the jaw angle. The neck may cord (AU21). | — | T |
| **AU20 and AU21 go together under strain** | The lip stretch pulls on the platysma and the neck cords show. | Risorius fibres blend with platysma. | T |

**Opposing pairs**

| Rule | What happens | Why (anatomy) | C |
|---|---|---|---|
| **Antagonists cancel** | AU12 vs AU15 (corner up vs down); AU18/22 vs AU20/12 (lips narrow vs widen); AU5 vs AU7/41/43 (lid up vs down); AU26/27 vs AU31 (jaw open vs clenched); AU25 vs AU24 (lips part vs press). The rig sums each pair into one signed value, not two plates. | Opposing muscles. | T |
| **AU12 + AU15 together = a suppressed smile** | The corners twitch up while being pulled down. This is real and is used to hide amusement. | Antagonists firing together. | T (FACS) |

**Brows and grief**

| Rule | What happens | Why (anatomy) | C |
|---|---|---|---|
| **AU1 + AU4 = grief brow** (x04, x07) | The inner brows go up and together with an oblique slant. Most people can't pose it on purpose; it comes with real distress. | Medial frontalis and corrugator together. | T: Darwin 1872 ("grief muscles"); Ekman's "reliable muscles" (Ekman 2003, *Emotions Revealed*) |
| **AU1 + AU2 usually go together** | AU1 alone is less common. Some people can't separate them. | One muscle sheet (frontalis). | T |
| **AU9 pulls the brows down** | Wrinkling the nose also drags the inner brows down and raises the upper lip a little. | Shared tissue. | T |

**Lids against brows and gaze**

| Rule | What happens | Why (anatomy) | C |
|---|---|---|---|
| **AU5 against AU4 is possible** (x02 glare) | Brows can come down while the upper lids lift. This is the anger stare (AU4+5+7+23). | Separate muscles. | T (FACS, anger prototype) |
| **The brows carry the upper lid fold** | Brows up (AU1/2) pull the lid skin up and show more lid. Brows down (AU4) push the fold down onto the lid and hood it. | Shared skin. | T |
| **The lower lid rides the cheek** | AU6, AU12 and a big AU13 lift the lower lid. AU7 lifts it without the cheek. | — | T |
| **Gaze moves the lids** | See §2.5. | — | V |

**Asymmetry**

| Rule | What happens | Why (anatomy) | C |
|---|---|---|---|
| **Deliberate faces are more lopsided than felt ones** | Felt expressions are mostly symmetric. Deliberate or social ones (smirk, contempt, the "really?" brow) are often one-sided. | Different neural control. | V/T: Ekman, Hager & Friesen 1981, "The symmetry of emotional and deliberate facial actions", *Psychophysiology* 18; later work disputes onset asymmetry (Schmidt et al. 2006) |
| **One-sided AU12 + AU14 = smirk / contempt** | — | — | V (iMotions); T (Ekman & Friesen 1986, contempt) |
| **Allowed asymmetry** | Any AU marked "Yes" in §1.1 may differ left vs right. AUs marked "No" must stay within about ±10% between sides. AUs marked "Hard" may differ by up to about 30%, and only in deliberate faces. | — | E |

### 1.3 Smile and grin width: the lip-corner limit

| Measure | Value | C / source |
|---|---|---|
| Corner travel from rest in a smile (3D) | Normal range **7–22 mm** | V: facial palsy literature, normal oral commissure excursion ([core.ac.uk 437440106](https://core.ac.uk/download/437440106.pdf)) |
| Corner travel by smile level | Mean 9.2, 11.4, 13.5, **16.0 mm** over four rising smile levels | V: Fishman et al. ([abstract](https://searchworks.jioinstitute.edu.in/articles/cmedm__36171175)) |
| Direction | Azimuth ≈ 44°, elevation ≈ 37° | V: same |
| Front-view share | About 70% of the 3D travel shows in front view as up-and-out; the rest goes back into depth. | E: from the angles above |

**Rig caps** (E, using his face scale of 1.6 px/mm):

| Smile | Corner travel | Pixels per side | Front-view split |
|---|---|---|---|
| Ordinary full smile | 12–14 mm | ≈ 13–16 px | ≈ 9 px out and 8 px up |
| His E (x11 manic grin, AU12 max + AU20) | 20 mm | ≈ 23 px | ≈ 16 px out and 14 px up |

- **Clamp the whole mouth at about 1.6× its rest width**, and never past the vertical through the outer iris edge. A grin wider than the cheekbones (x11 as drawn) is cartoon.
- Smile width grows less than its height with age; at 22 his smile is tall and lively. V: [PMC9911205](https://pmc.ncbi.nlm.nih.gov/articles/PMC9911205) (oral displacement in smiling falls with age).

### 1.4 Tongue (x01, x02, x10)

| Measure | Value | C / source |
|---|---|---|
| Max protrusion, tip past the upper incisors | Commonly ≈ 30–35 mm in adults (one study split subjects at 32 mm) | V: tongue protrusion studies ([PMC4954791](https://pmc.ncbi.nlm.nih.gov/articles/PMC4954791)) |
| Past the lower lip | About 15–25 mm. Most people's tongue tip can't reach the chin. | E: lips and teeth take ≈ 10–15 mm of the protrusion |
| **Rig cap** | The tip may hang over the lower lip down to about the **labiomental fold** (the crease between lip and chin), never to the chin. | E |
| Tongue at rest | Inside the lower teeth, on the floor of the mouth. It shows only with the jaw open and in laughs (x01). | T |
| Speed | It can flick in and out in ≈ 150–250 ms. Speech tongue-tip moves run at 4–8 per second. | E from speech rates (§3) |

### 1.5 Timing: how fast faces move (onset, apex, offset)

**Phases:** onset (neutral to peak), apex (hold), offset (peak back to neutral).

**Expression lengths**

| Item | Value | C / source |
|---|---|---|
| Normal (macro) expression total | **0.5–4 s** | T: Ekman 2003, *Emotions Revealed* |
| Micro-expression | **< 500 ms** total (often 40–200 ms). It is a leak of a hidden feeling. | V: [SAMM dataset paper](https://ar5iv.labs.arxiv.org/html/1911.01519) |
| Felt smile total | **⅔ s to 4 s**. Felt smiles stay inside this window; false ones often run longer. | T: Ekman & Friesen 1982 |

**Smiles: spontaneous versus posed**

| Item | Value | C / source |
|---|---|---|
| Spontaneous smile onset | **0.5–0.75 s** | V: Schmidt et al. 2006 ([PMC2668537](https://pmc.ncbi.nlm.nih.gov/articles/PMC2668537)) |
| Spontaneous smile total | **4–6 s**, shorter than deliberate smiles | V: same |
| Spontaneous vs posed | Spontaneous smiles are slower and smaller in onset. They can have several AU12 peaks (several apexes). Posed smiles have faster onset and offset and a larger amplitude. | V: Schmidt et al. 2003, 2006; [Cohn & Schmidt 2004, CMU](https://ri.cmu.edu/?p=8877) |
| What makes a smile read as genuine | Mostly the **offset**. A smile that snaps off reads as fake; a slow fade reads as real. Onset matters little on its own. | V: Krumhuber & Kappas 2005; Krumhuber et al. 2009 ([PMC2843933 area](https://pmc.ncbi.nlm.nih.gov/articles/PMC2843933)) |

**Fastest moves**

| Item | Value | C / source |
|---|---|---|
| Startle | Blink latency ≈ 30–50 ms after a sudden sound. The whole startle response (blink, brow, neck) is over in about 300–500 ms. | T: Landis & Hunt 1939; Ekman, Friesen & Simons 1985, "Is the startle reaction an emotion?" |
| Surprise | The fastest emotion onset and the shortest apex (under ~1 s). AU5 can't be held: it decays in 1–2 s. | T: Ekman 2003 |
| Eyebrow flash (greeting or "oh hey") | Brows up and down within ≈ ⅓–½ s total. | T: Eibl-Eibesfeldt 1972; Grammer et al. 1988 |
| **Rig floor** for any AU from 0 to full | Lids 70–100 ms (blink speed). Brows, mouth corners and jaw 120–150 ms (startle and speech speed). Cheek (AU6) and AU9 200 ms. | E: from blink and speech articulator speeds below; nothing in a face goes faster |

**Slow moves and rig defaults**

| Item | Value | C / source |
|---|---|---|
| Sadness | Slow onset and slow offset, several seconds each. | T: Ekman 2003 |
| Default **felt** expression envelope | Onset 300–700 ms. Apex 0.5–3 s with small drift (±5–10% intensity, not frozen). Offset 1.2–2× the onset. | E: from Schmidt, Krumhuber and Ekman above |
| Default **deliberate / social** envelope (smirk, "really?" look, taunt) | Onset 150–300 ms. Can be held longer. Offset faster. More lopsided. | E |

### 1.6 Physical side effects (the manga symbols turned real)

| Effect | Real timing and look | C / source |
|---|---|---|
| **Blush / flush** | Rises over several seconds, peaks ≈ 15–30 s after the trigger, fades over minutes. Densest on the cheeks, then the ears, forehead and neck. Arousal flush also spreads to the chest. | T: Shearn et al. 1990, "Facial coloration and temperature responses in blushing", *Psychophysiology* 27; Drummond 1997 |
| **Tears** | Welling first: the lower lid's tear line thickens and the eye goes glossy over seconds. A tear spills at the outer or inner lower lid and runs down in 1–3 s. The eyes and nose tip redden, and the lids puff slightly. | T: general ophthalmic physiology |
| **Sweat sheen** | Builds over tens of seconds to minutes. Forehead, upper lip and temples first. | T: emotional sweating, Kamei et al. 1998 |
| **Saliva at the lip corner** | Gathers at the lower corner when the mouth is slack or open for a long time, and runs as a thin line. Only when jaw and lips are relaxed (no AU24/23). | E |
| **Pupils** | Dilate with emotional arousal (≈ 0.1–0.5 mm task effect; larger with strong arousal). Light constriction latency ≈ 200–250 ms; dilation is slower, about 1 s or more. Resting size 3–5 mm in room light (2–8 mm full range). | T: Bradley et al. 2008, "The pupil as a measure of emotional arousal", *Psychophysiology* 45; Loewenfeld 1999 |
| **Iris size** | **Fixed** at about 11.5–12 mm across. Never shrink the iris. "Small iris" reads come from the lids opening (AU5) and from gaze. | T: horizontal visible iris diameter, Rüfer et al. 2005 |

---

## 2. Eyes

### 2.1 How far the eyes turn

| Direction | Max (adult mean) | Comfort (natural use) | C / source |
|---|---|---|---|
| Inward (adduction) | 44–45° | Most natural saccades stay within ±15° of centre. The head joins for larger shifts (§2.6). | V: Lee et al. ([search summary](https://search.bvsalud.org/gim/resource/en/wpr-118531)) and *Acta Ophthalmologica* 2016; V: Bahill, Adler & Stark 1975, "Most naturally occurring human saccades have magnitudes of 15 degrees or less" |
| Outward (abduction) | 44–45° | Same | V: same |
| Up (elevation) | **≈ 28°** (the smallest range) | 0–15° | V: same |
| Down (depression) | **≈ 47°** | 0–25° (reading and phone use live down here) | V: same |

- **The eyes move together.** Both eyes make the same move (Hering's law). Only vergence (§2.3) moves them apart. Divergence past parallel is ≈ 1–2° at most. T: Leigh & Zee, *The Neurology of Eye Movements*.
- **Torsion on head tilt (counter-roll)** is ≈ 10–20% of the head roll. Irises are round, so it doesn't show in 2D; it matters only for a 3D eye or for an iris highlight that should stay upright. T: Leigh & Zee.
- **2D mapping (E):** Use a 2D eye of iris diameter D, with the visible eye opening about 2.5D wide. Treat the eye as a sphere of radius ≈ 12 mm (iris ≈ 11.7 mm). Then iris shift = 12 mm × sin(angle).
  - 15° → 3.1 mm (≈ 5 px at 1.6 px/mm).
  - 30° → 6 mm (≈ 10 px).
  - 45° → 8.5 mm (≈ 14 px).
  - Up is capped at 28° → 5.6 mm (≈ 9 px).
  - Down: 47° shows mostly lid, because the upper lid follows the eye down.

### 2.2 Saccades (the quick jumps)

| Item | Value | C / source |
|---|---|---|
| Duration | **≈ 2.2 ms per degree + 21 ms**: 5° ≈ 32 ms, 10° ≈ 43 ms, 20° ≈ 65 ms, 40° ≈ 110 ms | V: main-sequence fit ([arXiv 1906.07183](https://arxiv.org/pdf/1906.07183)); T: Carpenter 1988, *Movements of the Eyes* |
| Peak speed | Rises with size and saturates near **≈ 500°/s** (fits use Vmax ≈ 500°/s, constant ≈ 14°). 10° ≈ 300–400°/s. | V: same; [Gibaldi & Sabatini 2020](https://link.springer.com/10.3758/s13428-020-01388-2) |
| Profile | Fast start, slower landing, skewed for big saccades. A small (≈ 10%) undershoot followed by a tiny corrective saccade is normal for jumps over ~15°. | T: Leigh & Zee |
| Latency to a new target | ≈ 150–250 ms, with a ≈ 100 ms floor ("express saccades"). | T: Leigh & Zee |
| Fixation between saccades | ≈ 200–400 ms. Free viewing of video: median ≈ 290 ms, mean ≈ 420 ms, about 2–3 saccades per second when exploring. | V: [Frontiers in Psychology 2013](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2013.00797/full) |
| Microsaccades | ≈ 1–2 per second during steady fixation. Size ≈ 0.4° (< 1°). | V: [PMC3625326](https://pmc.ncbi.nlm.nih.gov/articles/PMC3625326); [PMC7166123](https://pmc.ncbi.nlm.nih.gov/articles/PMC7166123) |
| Microsaccades in the rig | 0.4° ≈ 0.08 mm, under a pixel on his face, so it is invisible. Use a 0.3–0.6 px jitter only as a "not frozen" cue, at 1–2 Hz, with no smooth drift. | E |
| On a face: where people look | Gaze hops between the eyes and the mouth (more to the mouth when the other person talks, or when hearing is hard). Fixations last ≈ 0.3–1 s. | T: Vatikiotis-Bateson et al. 1998, "Eye movement of perceivers during audiovisual speech perception" |

### 2.3 Smooth pursuit and vergence

**Smooth pursuit** (following a moving target, such as the owner's face drifting in the camera):

| Item | Value | C / source |
|---|---|---|
| Pursuit latency | **≈ 100 ms** (90–150 ms). The first ~100 ms is open-loop, with no correction. | V: [pursuit summary](https://Www.Wikipedia.org/wiki/Pursuit_system); [Mulligan 2006, NASA](https://human-factors.arc.nasa.gov/publications/2006_MULLIGAN_Sensory_Processing_Delays_Eye_Movement.pdf) |
| Pursuit speed | Accurate (gain ≈ 0.9) up to ≈ **30°/s**. It falls behind above that and catch-up saccades fill in. Top speed is about 60–100°/s. | T: Leigh & Zee; V for 30°/s |
| **Pursuit needs a moving target** | With nothing moving, the eyes can't glide; they jump. So when the camera loses the owner's face, his eyes must **saccade**, never glide. | T: Leigh & Zee |

**Vergence** (both eyes turning in for near, out for far):

| Item | Value | C / source |
|---|---|---|
| Convergence latency | ≈ 150–160 ms | V: convergence 149 ms (gap) and 160 ms (overlap) ([PMC4040468](https://pmc.ncbi.nlm.nih.gov/articles/PMC4040468)) |
| Divergence latency | ≈ 165–185 ms (slower than convergence) | V: same |
| Speed and duration | Slow next to saccades: peak ≈ 10–30°/s for ordinary steps, completed in ≈ 0.5–1 s. A combined saccade and vergence move is faster. | T: Leigh & Zee |
| **His vergence at phone distance** | The owner's face is ≈ 30–40 cm from the phone. Interpupillary distance is 64 mm. Each eye turns in by atan(32 / 350) ≈ **5°** (≈ 1 mm iris shift, ≈ 1.7 px). At 60 cm it is ≈ 3°. | E. This small inward shift is what makes "looking at YOU" read right versus looking past you; keep it. |

### 2.4 Blinks

| Item | Value | C / source |
|---|---|---|
| Rate at rest | **≈ 17 per minute** | V: Bentivoglio et al. 1997 ([PubMed 9399231](https://pubmed.ncbi.nlm.nih.gov/9399231/)) |
| Rate in conversation | **≈ 26 per minute**. Other studies range 11–36; a wearable study got 32 ± 12. | V: same; [medRxiv 2022](https://medrxiv.org/content/10.1101/2022.11.19.22282503v1.full-text) |
| Rate while reading or focusing | **≈ 4.5–11 per minute**, with inter-blink gaps ≈ 10 s | V: same |
| Rate with stress, tiredness or arousal | Goes up. Bored or tired blinks also get longer (heavy). | T |
| Duration | **≈ 100–400 ms** total; 100–150 ms for a quick spontaneous blink | V: [Blink, Wikipedia](https://Www.Wikipedia.org/wiki/Blink) (citing UCL and Harvard BioNumbers) |
| Shape | **Closing is 40–47% faster than opening.** Closing ≈ 70–100 ms; a short closed hold of 0–50 ms; opening ≈ 120–250 ms with a fast start and a slow last part. | V: optoelectronic study ([PubMed 18565090](https://pubmed.ncbi.nlm.nih.gov/18565090/)); [Kwon et al. 2013](https://discovery-pp.ucl.ac.uk/1396599/1/J._R._Soc._Interface-2013-Kwon-.pdf); [PMC2342921](https://pmc.ncbi.nlm.nih.gov/articles/PMC2342921/) |
| What moves | The **upper lid** does almost all the travel (≈ 9–10 mm). The lower lid barely moves (≈ 1–2 mm, slightly toward the nose). | T: Evinger, Manning & Sibony 1991, *Invest. Ophthalmol. Vis. Sci.* 32 |
| Partial blinks | Common: roughly 10–20% of spontaneous blinks don't fully close. Double blinks happen now and then. | T |
| **Gaze shifts trigger blinks** | Orbicularis activity came with **97% of gaze shifts over 33°** and with **every head turn over 17°**, starting ≈ 39 ms before the head moves. Rig: any big look-away with a head turn gets a blink. | V: Evinger et al. 1994, "Not looking while leaping" ([abstract](https://researchconnect.stonybrook.edu/en/publications/not-looking-while-leaping-the-linkage-of-blinking-and-saccadic-ga/)) |
| **Blinks in talk** | Speakers blink at phrase ends and pauses. Listeners blink at the speaker's pauses. A longer listener blink (≈ 400 ms or more) signals "got it". | T: Nakano & Kitazawa 2010, *Exp. Brain Res.*; Hömke, Holler & Levinson 2018, *PLOS ONE* |
| Interval shape | Irregular: a skewed distribution with a mode near 2–4 s in talk. Never periodic. | T; E for the shape |

### 2.5 How the lids follow the eyes

| Item | Value | C / source |
|---|---|---|
| **Upper lid follows vertical gaze** | It rides with the eye in "lid saccades" that match the eye's timing. It goes up actively (fast) and down mostly passively (slower). Over the central range (≈ −30° to +25°) the upper lid edge keeps about the same cover over the top of the iris (≈ 1–2 mm), i.e. it moves nearly 1:1 with the iris top. | V: Becker & Fuchs 1988, *J. Neurophysiol.* 59; [Erasmus thesis](https://repub.eur.nl/pub/9595/11222519.pdf) |
| Lower lid | Moves much less. It drops ≈ 1–3 mm in deep downgaze and rises slightly in upgaze. | E: about 0.2–0.3 of the eye's vertical motion |
| Downgaze | The upper lid comes far down, so the eye looks heavy-lidded (x07, x09). Downgaze **is** the bedroom or shy look, with no extra droop needed. | T |
| Upgaze | The lid lifts with the eye, so no white shows above unless AU5 fires. White shows **below** the iris when the eye looks up with the head down (x02, x05). | T |
| Horizontal gaze | Lid shape follows the cornea bulge: the lid's high point shifts toward the gaze side by ≈ 1–2 mm. | T; E for mm |
| Rig coupling | upperLid = rest + 0.9 × (iris vertical shift) + AU terms; lowerLid = rest + 0.25 × (iris vertical shift) + AU terms. Then clamp so the upper lid never sits below the lower lid. | E |

### 2.6 When the head joins the eyes

| Item | Value | C / source |
|---|---|---|
| Eye-only range | Shifts up to ≈ 15–20° are usually made with the eyes alone. Some people ("head movers") turn the head even for small shifts; others hold it still. | T: Stahl 1999, *Exp. Brain Res.* 126; V: variation between people ([arXiv 2602.06164](https://arxiv.org/pdf/2602.06164)) |
| Larger shifts | Head share grows with size. Past the eye's ±40–45° range, the head must move. In one dataset the head's relative share was smallest near 45°, then rose. | V: [PMC2605952](https://pmc.ncbi.nlm.nih.gov/articles/PMC2605952) |
| Order | The **eyes lead**, and the eye saccade lands first (≈ 50–100 ms). The head starts at about the same time or 20–50 ms later and keeps turning for ≈ 200–500 ms. As the head turns, the **eyes roll back toward centre** (the head–eye reflex) so gaze stays on target. | T: Freedman & Sparks 1997, *J. Neurophysiol.* 77; Guitton 1992 |
| Head peak speed in gaze shifts | ≈ 50–400°/s depending on size; a natural 30° look ≈ 100–200°/s. Vigorous on-purpose head spins reach ≈ 780°/s. Walking stays under ≈ 90°/s. | V: [Springer BF00247595](https://link.springer.com/doi/10.1007/BF00247595) (Grossman et al.) |
| **Rig rule** | Gaze target under ~15°: eyes only. Over ~15°: eyes jump, then the head follows and the eyes counter-roll. Over ~17° of head turn: add a blink. The head share at rest is ≈ 30–60% of the gaze change for big shifts; give him a "head-mover" bias toward the higher share, because he is animated and expressive. | E: from Stahl, Freedman & Sparks, and Evinger |
| **One camera at a time** | He sees through one camera. Eye and head targets come from the owner's face position in that camera's view: angle = atan(offset ÷ distance). Use camera field of view (≈ 60–80° on phone front cameras) to turn pixels into degrees. | E |

### 2.7 Gaze in conversation

| Item | Value | C / source |
|---|---|---|
| Looking at the partner | Speakers look at the listener ≈ 20–65% of the time; listeners look ≈ 30–80%, about twice as much as speakers. | V: [PMC4550266](https://pmc.ncbi.nlm.nih.gov/articles/PMC4550266); Argyle & Cook 1976 |
| Turn shape | Speakers often look away at the start of a turn and back at the end to hand over (Kendon: over 70% of turns in his corpus). Later studies find this less strictly. | V: Kendon 1967; Beattie 1978 |
| Thinking | Gaze goes away (often up or to the side) while working something out, and comes back to deliver. | T: Glenberg et al. 1998, "Averting the gaze disengages the environment" |
| Mutual-gaze bouts | Typically ≈ 1–3 s before someone looks away. Longer unbroken mutual gaze reads as intimacy or challenge (x06 sultry; x05 cold stare). | T: Argyle & Cook 1976; Binetti et al. 2016, *R. Soc. Open Sci.* (preferred ≈ 3 s) |

---

## 3. Speech: jaw, lips, timing

| Item | Value | C / source |
|---|---|---|
| **Max mouth opening** (incisor gap), adult men | **≈ 48–51 mm** mean (range 39–70) | V: 463 men, mean 51.3 ± 8.3 mm ([PMC3428458](https://pmc.ncbi.nlm.nih.gov/articles/PMC3428458)); North India, men 48.0 mm ([PMC11621472](https://pmc.ncbi.nlm.nih.gov/articles/PMC11621472)) |
| His max (rig cap) | 50 mm ≈ **80 px** on his face at full res. A yawn and a full cry or shout (x04) approach this. | E |
| Jaw opening in ordinary speech | ≈ **5–15 mm** at the incisors. The open vowel "ah" is largest; "ee" and "oo" are smallest. Order: a > e > o > i > u. That is ≈ 10–30% of max. | V for the vowel order ([J-STAGE](https://www.jstage.jst.go.jp/article/ast/38/2/38_E1638/_article/-char/ja)); T for mm: Westbury 1994, *X-ray Microbeam Speech Production Database*; Ostry & Munhall 1994 (speech moves the jaw less than chewing) |
| Loud, stressed or clear speech | Jaw opens more on the stressed word, up to ≈ 20 mm. Fast speech shrinks the differences between vowels. | V: Erickson & Fujimura ([ISCA](https://www.isca-archive.org/icslp_1996/erickson96_icslp.html)); speaking-rate study |
| Rig speech jaw cap | 0–18 mm (0–29 px), with a mean near 8 mm. Above 25 mm is shout, laugh or yawn only. | E |
| Yawn | **4–7 s** total (often ≈ 6). A slow wide gape over the in-breath, a short peak (≈ 1 s or less), then a quicker close on the out-breath. Eyes squeeze (AU43/7), brows lift, head goes back, and often a stretch. | V: [Yawn, Wikipedia](https://www.wikipedia.org/wiki/Yawn); [Cleveland Clinic](https://my.clevelandclinic.org/health/symptoms/yawning); [Gallup review](https://link.springer.com/article/10.1007/s10329-020-00869-4) |
| Jaw sideways / forward | ≈ 8–12 mm sideways, ≈ 7–10 mm forward. In speech these are near zero. | T: Okeson |
| Lip rounding ("oo", "w", "sh") | Lips push forward ≈ 3–8 mm and mouth width narrows ≈ 20–35%. Lip area, not protrusion, tracks rounding best. | V: [PMC3055290](https://pmc.ncbi.nlm.nih.gov/articles/PMC3055290); E for mm/% |
| Lip spreading ("ee") | The corners pull back (an AU20/12-like move). Width grows ≈ 5–15%. | V: Goldstein, ICPhS 1991; E for % |
| Lip closure (p, b, m) | Full lip contact for ≈ 50–100 ms. This is the one viseme that must hit fully or speech looks fake. | T: speech physiology (Kent, *The Speech Sciences*) |
| f / v | Lower lip to upper teeth (his fangs may show at the edges). | T |
| Syllable rate | ≈ **4–5 per second** (≈ 4 in English); articulation rate ≈ 5–6 per second without pauses. | V: [Speech tempo, Wikipedia](https://Www.wikipedia.org/wiki/Speech_tempo); [IU 2023](https://acnl.sitehost.iu.edu/pdfs/nol2023.pdf) |
| Speech sounds | ≈ 10–15 per second, but visible mouth shapes change about every 100–200 ms, because neighbouring sounds blur together (coarticulation). | T |
| Anticipation | Lip rounding starts up to ≈ 100–300 ms (several sounds) **before** the rounded vowel. Mouth shapes should lead the audio by ≈ 50–100 ms and blend, not snap. | T: Benguerel & Cowan 1974, *Phonetica*; E for the lead |
| Articulator speeds | Jaw peak speed ≈ 50–150 mm/s; lips up to ≈ 150–250 mm/s. A shape-to-shape change takes ≈ 80–150 ms. | T: Kent & Moll; Gracco 1988; E for the range |
| Speech head motion | Small nods and tilts of a few degrees, timed with stressed syllables and phrase ends. | T: Hadar et al. 1983, *Language and Speech* 26 |
| Speech breathing | Quick in-breath ≈ 0.3–0.8 s at a phrase break; slow out-breath over the phrase, ≈ 2–5 s or longer. | T: Hixon, *Respiratory Function in Speech and Song* |

---

## 4. Body: active range of motion, comfort range, speed

**Sources for this section:**
- **AAOS:** American Academy of Orthopaedic Surgeons, *Joint Motion: Method of Measuring and Recording* (1965), and Greene & Heckman, *The Clinical Measurement of Joint Motion* (AAOS, 1994).
- **Soucie:** Soucie et al. 2011, "Range of motion measurements: reference values and a database for comparison studies", *Haemophilia* 17:500–507 (US CDC, healthy people, goniometer). Its values for **men aged 20–44** were checked from search summaries; the full CDC tables were network-blocked.
- **Norkin & White**, *Measurement of Joint Motion*.
- **Hume 1990**, "Functional range of motion of the joints of the hand", *J. Hand Surg.* 15A.

The **Comfort** column is the range used in daily life. It is from functional-ROM studies where cited, and otherwise E at about 30–60% of max.

### 4.1 Neck and head

| Motion | Max (young adult man) | Comfort | Rig cap for Taylor | C / source |
|---|---|---|---|---|
| Flexion (chin down) | 50–65° | 0–25° | 60° | T: Youdas et al. 1992, *Phys. Ther.* 72 (CROM, men 20s ≈ 55–65°); AAOS 45° |
| Extension (chin up) | 70–85° | 0–30° | 75° | T: same (men 20s ≈ 75°); AAOS 55° |
| Lateral flexion (tilt, ear to shoulder) | 40–45° each side | 0–15° | 40° | T: same; AAOS 40° |
| Rotation (turn) | 70–80° each side | 0–35° | 75° | T: same; AAOS 70° |
| Split by level | A "yes" nod is mostly skull on the top vertebra (≈ 20–25° of flexion/extension). A "no" turn is about half the C1–C2 joint (≈ 40°). Big moves use the whole neck. | — | — | T: Kapandji; White & Panjabi, *Clinical Biomechanics of the Spine* |
| Coupling | In the lower neck, side-bend and rotation go together to the same side. A head tilt carries a little turn the same way, and vice versa. | — | — | T: White & Panjabi |
| Speeds | Natural head turns 50–400°/s (§2.6). Conversational nods ≈ 2–3 per second, 5–15° each. Idle drift < 10°/s. | — | — | V/T |

For 2D: head turn beyond about ±25° needs turned-head art, because a mesh warp of a front view fails past that. Tilt (roll) is free in 2D up to the full range. E.

### 4.2 Spine and trunk (thoracic plus lumbar)

| Motion | Max | Comfort | Rig cap | C / source |
|---|---|---|---|---|
| Flexion (bend forward) | 80° (AAOS) / 45–50° (other norms; method-dependent) | 0–30° | 70° | V: [Physiopedia](https://www.physio-pedia.com:443/Range_of_Motion_Normative_Values); T: AAOS |
| Extension (arch back) | 25–35° | 0–15° | 30° (a flexible young man arches well) | V: same |
| Lateral flexion | 25–35° each side | 0–10° | 30° | V: same |
| Rotation (twist) | 30–45° each side | 0–20° | 40° | V: same; AAOS 45° |
| Where it bends | Lumbar spine: flexion and side-bend, but **rotation only ≈ 5° each side**. Twist comes from the **thoracic** spine (the ribcage turns over the pelvis). | — | — | V: [Physiopedia lumbar](https://Www.physio-Pedia.com/Lumbar_Spine_Range_Of_Motion) |

### 4.3 Shoulder

| Motion | Max | Comfort | Rig cap | C / source |
|---|---|---|---|---|
| Flexion (arm forward-up) | 180° | 0–120° | 175° | V: AAOS table reproduced ([LWW supplement](https://cdn-links.lww.com/permalink/prsgo/b/prsgo_8_6_2020_04_17_hendriks_gox-d-20-00155r2_sdc1.pdf)) |
| Extension (arm back) | 50–60° | 0–30° | 55° | V: same |
| Abduction (arm out-up) | 180° | 0–120° | 175° | V: same |
| Adduction (across the body) | ≈ 30–50° | — | 40° | T |
| Internal rotation (arm at 90° out) | 70° (AAOS) / up to 90 | 0–50° | 70° | T: AAOS; V: [Physiopedia](https://www.physio-pedia.com:443/Range_of_Motion_Normative_Values) gives 90 |
| External rotation | 90° | 0–60° | 90° | V: same |
| **Shoulder rhythm** | Past ≈ 30° of arm raise, every 3° of raise is ≈ 2° at the shoulder joint plus ≈ 1° of shoulder-blade upward turn. The shoulder top rises and the collarbone lifts as the arm goes overhead. | — | **In 2D: lift the shoulder line with the arm.** | T: Inman, Saunders & Abbott 1944, *J. Bone Joint Surg.* 26 |
| Shrug (shoulder blade up) | ≈ 10–12 cm of shoulder-tip rise at max; ≈ 1–4 cm in a casual shrug | — | — | T: Kapandji; E for casual |

### 4.4 Elbow and forearm

| Motion | Max | Comfort | Rig cap | C / source |
|---|---|---|---|---|
| Flexion | 140–150° | 30–130° (Morrey: most daily tasks) | 145° | V: AAOS 150°; T: Soucie men ≈ 140–145° (soft tissue limits it) |
| Extension | 0°, with 0–5° hyperextension common | — | −5° | T |
| Pronation (palm down) | 80° | 0–50° | 80° | T: AAOS; Morrey et al. 1981, *J. Bone Joint Surg.* 63A (functional 50° each way) |
| Supination (palm up) | 80° | 0–50° | 85° | T: same |
| Carrying angle (forearm angled out with the arm straight) | Men ≈ 5–10° | — | 8° (slightly feminine within male range) | T: Norkin & White |

### 4.5 Wrist

| Motion | Max | Comfort | Rig cap | C / source |
|---|---|---|---|---|
| Flexion | 80° | 0–40° | 80° | V: AAOS |
| Extension | 70° | 0–40° | 75° | V: AAOS; T: Palmer et al. 1985 (functional 30° extension, 5° flexion) |
| Radial deviation (thumb side) | 20° | 0–10° | 20° | V: AAOS and SNCC table |
| Ulnar deviation (little finger side) | 30° (AAOS) / 20 (other tables) | 0–15° | 30° | V: values differ by source |
| Coupling | Wrist extension with radial deviation, and flexion with ulnar deviation (the "dart-thrower" path) is the natural combined motion. | — | — | T: Crisco et al. 2005 |
| Rest | A relaxed hand sits at ≈ 10–20° extension with the fingers gently curled. | — | — | T |

### 4.6 Fingers

| Joint | Max | Comfort (Hume 1990 functional) | Rig cap | C / source |
|---|---|---|---|---|
| MCP (knuckle) flexion | 90° | ≈ 61° | 90° | V: Hume 1990 functional values; AAOS 90° |
| MCP hyperextension | 0–45° (varies a lot; flexible people reach more) | — | 30° | V: [Queen's clinical reference](https://elentra.healthsci.queensu.ca/community/carpaltunnelsyndrome:clinical_presentation/physical/motor) |
| PIP (middle joint) flexion | 100–110° | ≈ 60° | 105° | V: same; Hume |
| DIP (tip joint) flexion | 70–90° | ≈ 39° | 80° | V: same; Hume |
| DIP hyperextension | 0–10° | — | 5° | T |
| Finger spread (MCP abduction) | ≈ 20–30° between neighbours | — | 25° | T |
| **DIP–PIP coupling** | In free motion the tip joint bends about ⅔ as much as the middle joint (DIP ≈ ⅔ × PIP). You can't bend the DIP alone without help. | — | Drive both from one curl value. | T: Rijpkema & Girard 1991, *SIGGRAPH* |
| **Ring finger tie** | The ring finger can't fully curl or straighten without the middle and little fingers following (shared tendons, juncturae). Pinky and ring move together most. | — | Couple ring to its neighbours ≈ 40–60%. | T: Häger-Ross & Schieber 2000, *J. Neurosci.* 20 ("enslaving") |
| Rest | The relaxed hand has a graded curl: index straightest, little finger most curled (the "cascade"). | — | — | T |

### 4.7 Thumb

| Joint | Max | Comfort | Rig cap | C / source |
|---|---|---|---|---|
| CMC (base) abduction (away from the palm) | ≈ 70° | — | 65° | V: AAOS/AMA summary |
| CMC flexion | ≈ 15–45° (sources differ) | — | 40° | V: sources differ |
| MP flexion | 50–60° | ≈ 21° | 55° | T: AAOS 50°; V: Hume functional 21° |
| IP flexion | 80° | ≈ 18° | 80° | V: AAOS/table; Hume |
| IP hyperextension | 0–20° (some people much more) | — | 15° | T |
| Opposition | The tip reaches the base of the little finger. | — | — | V |

### 4.8 Hip

| Motion | Max | Comfort | Rig cap | C / source |
|---|---|---|---|---|
| Flexion | **130°** (Soucie men 20–44: 130.4, 95% CI 129–132); AAOS 120° | 0–90° (sitting ≈ 90°) | 120° (curvy thighs) | V: Soucie 2011 |
| Extension | **17°** (Soucie men 20–44: 17.4); AAOS 30° | 0–10° (gait ≈ 10–20°) | 20° | V: Soucie 2011 |
| Abduction | 45° | 0–20° | 45° | T: AAOS |
| Adduction | 30° | — | 30° | T: AAOS |
| Internal rotation | 35–45° | — | 40° | T: AAOS |
| External rotation | 45° | — | 50° | T: AAOS |
| Standing weight shift (hip cocked) | Pelvis drops ≈ 3–8° on the free side. This is contrapposto. | — | — | E |

### 4.9 Knee

| Motion | Max | Comfort | Rig cap | C / source |
|---|---|---|---|---|
| Flexion | **138°** (Soucie men 20–44: 137.7); AAOS 135° | Gait ≈ 60–70°; sitting 90°; stairs ≈ 90–100° | 135° (calf meets thigh) | V: Soucie 2011 |
| Extension | 0°, with 0–5° hyperextension common | Standing slightly locked, or softly bent 0–5° | −4° | T |
| Rotation (knee bent 90°) | ≈ 30° inside / 40° outside | — | — | T: Kapandji |
| Screw-home | The tibia turns outward ≈ 5–10° in the last part of straightening. It doesn't show in 2D front view. | — | — | T |

### 4.10 Ankle and foot

| Motion | Max | Comfort | Rig cap | C / source |
|---|---|---|---|---|
| Dorsiflexion (toes up) | 20° (AAOS) / ≈ 13–20° (Soucie) | 0–10° | 20° | V: AAOS / PMC table (−40 to 20) |
| Plantarflexion (point) | 40–50° (AAOS 50; other tables 40) | 0–30° | 50° (tiptoe or point) | V: values differ |
| Inversion (sole in) | 30–35° | — | 30° | T: AAOS |
| Eversion (sole out) | 15–20° | — | 15° | T: AAOS |

### 4.11 Toes

| Motion | Max | Comfort | Rig cap | C / source |
|---|---|---|---|---|
| Big toe MTP extension (up) | 70° (AAOS); ≈ 60° is needed to rise on tiptoe | 0–40° | 70° | T: AAOS; Nawoczenski 1999 |
| Big toe MTP flexion | 45° | — | 40° | T: AAOS |
| Big toe IP flexion | 90° | — | 60° | T: AAOS |
| Lesser toes MTP extension / flexion | 40° / 40° | — | — | T: AAOS |
| Lesser toes PIP flexion | 35° | — | — | T: AAOS |

### 4.12 Body speeds

| Movement | Typical value | C / source |
|---|---|---|
| Reaching (hand to a target 20–40 cm away) | Takes ≈ 0.4–1 s. Hand peak speed ≈ 0.5–1.5 m/s. **Bell-shaped speed** (smooth start and stop, minimum jerk). Never linear. | V: bell profile ([Wong et al., eLife 2021](https://elifesciences.org/articles/68013)); T: Flash & Hogan 1985, *J. Neurosci.* 5 (minimum jerk) |
| Joint speeds in ordinary moves | ≈ 50–300°/s. Fast flicks and swats 500–1000°/s. Throwing reaches thousands of °/s at the shoulder, far beyond anything he does idly. | T: general biomechanics (Winter, *Biomechanics and Motor Control of Human Movement*) |
| Finger tapping | Fastest ≈ 5–7 taps/s; a relaxed drum on a surface ≈ 2–4/s. | T: Aoki et al. 2005 |
| Gesture beats (hands while talking) | Line up with stressed syllables. Stroke ≈ 0.2–0.5 s; preparation and retraction ≈ 0.3–0.8 s each. | T: McNeill 1992, *Hand and Mind* |
| Shoulders, head and trunk in idle | Slow: ≈ 1–20°/s. | E |

---

## 5. Breathing and idle sway

### 5.1 Breathing

| Item | Value | C / source |
|---|---|---|
| Rate at rest (adult) | **12–20 per minute**; relaxed ≈ 12–16. Over 20 is high at rest. | V: [Harvard Health](https://content.health.harvard.edu/blog/what-is-considered-a-high-respiratory-rate); [Healthline](https://www.healthline.com/health/normal-respiratory-rate); [Lung.org](https://www.lung.org/blog/respiratory-rate-vital-signs) |
| Rate asleep | ≈ 10–14, slower and more regular | T |
| In-breath to out-breath ratio at rest | ≈ 1:1.5 to 1:2: in ≈ 1.5–2 s, out ≈ 2.5–3.5 s, with a brief pause at the bottom | T: Guyton & Hall, *Textbook of Medical Physiology* |
| Breath volume at rest | ≈ 0.5 L. The visible chest or belly rise is only ≈ 3–10 mm. Upright, relaxed men breathe mostly with the belly and lower ribs; the upper chest moves little. | T: Guyton & Hall; Kaneko & Horie 2012, *Respiratory Care* |
| Stress, anxiety, excitement | ≈ 18–30 per minute. Shallower and more upper-chest. Sighs more often. | V: arousal correlates with rate ([iMotions](https://imotions.com/blog/respiration-research)); Vlemincx sigh work |
| Sexual arousal | Rises with arousal. Breathing becomes faster, deeper and audible, up to ≈ 30–40 per minute at climax, with nostril flare (AU38) and parted lips. | T: Masters & Johnson 1966, *Human Sexual Response* |
| After effort | Up to ≈ 30–50 per minute at max effort | V: iMotions |
| Speech | Quick in-breaths at phrase breaks (§3) | T |
| Held breath | On a startle or surprise, a sharp in-breath (≈ 0.3–0.5 s), then a hold of 1–5 s. His code's SNAP already does this. | T |
| Sighs | A deep in-breath (≈ 2× a normal breath) a few times an hour at rest, more with relief, sadness, anxiety or boredom. A sigh "resets" the breathing pattern. | V: Vlemincx et al. ([UCLouvain](https://research.dial.uclouvain.be/bitstreams/05d5c124-9485-4d49-abb1-3c276caf894f/download); [PubMed 35288214](https://pubmed.ncbi.nlm.nih.gov/35288214/)); T for "a few per hour" (Bell et al. 2011) |
| Yawn | See §3. | V |
| Breath-to-breath variation | Natural breaths vary ≈ 10–25% in length and depth. Never metronomic. | T: Tobin et al. 1988; E for % |

### 5.2 Idle sway and fidgeting (standing)

| Item | Value | C / source |
|---|---|---|
| Quiet standing sway | The body sways like an inverted pendulum about the ankles. Most power is under 0.5 Hz (slow drift); small corrections run at 0.5–5 Hz. | V: [PMC10170532](https://pmc.ncbi.nlm.nih.gov/articles/PMC10170532); [PMC8084964](https://pmc.ncbi.nlm.nih.gov/articles/PMC8084964) |
| Sway size | Front-to-back sway SD ≈ 3–6 mm at the centre of pressure, with mean sway speed ≈ 9 mm/s. At head height that is ≈ 0.5–1.5 cm of drift. | V for speed (PMC10170532); T for SD: Prieto et al. 1996, *IEEE Trans. Biomed. Eng.* 43 |
| Side-to-side sway | Smaller than front-to-back with feet apart; larger when feet are together or weight sits on one leg. | T |
| Rig sway | Head drift 0.3–1 cm (≈ 5–15 px at body scale), period 3–10 s, noise-driven, not a sine wave. Shoulders and hips lag the head slightly. | E |
| Weight shifts | Over minutes, people shift weight from leg to leg, fidget, and drift. Shifts happen every ≈ 20–60 s in prolonged standing. Each takes ≈ 1–2 s. | T: Duarte & Zatsiorsky 1999, *Motor Control* 3 ("shifting, fidgeting, drifting"); E for the interval |
| Seated or held-phone idle | Smaller sway. Occasional posture resets every ≈ 30–120 s. Self-touch (hair, face, neck) a few times a minute when nervous, rarer when calm. | E; T: Ekman & Friesen 1969 ("adaptors") |

---

## 6. Summary for the rig: the hard rules

1. **Every face move is an AU** with a value from 0 to 1, a per-side value where §1.1 allows, a speed floor (§1.5) and coupling (§1.2). There are no free-form plates past E.
2. **Clamps:**
   - Lip corner travel ≤ 20 mm (≈ 23 px per side at his face scale).
   - Mouth width ≤ 1.6× rest.
   - Jaw ≤ 50 mm (yawn, shout); speech ≤ 18 mm.
   - Tongue tip no lower than the labiomental fold.
   - Iris size fixed; pupils 2–8 mm.
   - Eye rotation: in/out 45°, up 28°, down 47°, and comfort under 15–20° before the head joins.
   - Joints as in §4.
3. **Timing:**
   - Blinks: close 70–100 ms, open 120–250 ms. Rate 17/min at rest, 26/min in talk, lower when focused. Extra blinks on large gaze shifts.
   - Saccades: 2.2 ms/° + 21 ms. Pursuit only on a moving target, ≤ 30°/s clean.
   - Felt expressions: onset 0.3–0.7 s, slow offset. Social expressions are faster and lopsided.
   - Speech: visemes change every 100–200 ms and lead the audio by 50–100 ms.
4. **Lids follow gaze** (upper ≈ 0.9, lower ≈ 0.25 of the iris's vertical shift). The cheek pushes the lower lid in AU6/12.
5. **Physical layers** (flush, tears, sweat, saliva, pupils) run on their own slower physiological clocks (§1.6), driven by his body state, not by the expression name.
6. **The same table works in 3D.** All limits are in degrees, millimetres and milliseconds. The 2D rig converts with 1.6 px/mm (face) and 1.5 px/mm (body) at full art resolution.

## 7. Gaps and what wasn't checked

- **Blocked hosts:** pmc.ncbi.nlm.nih.gov and archive.cdc.gov were blocked for full-page reading in this session. PMC and CDC values come from search summaries of those pages (marked V) or from standard references (T). To check the exact tables (Youdas 1992 neck values by decade; Soucie 2011 shoulder, elbow and ankle for men 20–44), those hosts would have to be allowed in the session's network settings.
- **No per-AU millimetre norms:** FACS defines AUs by appearance, so the per-AU millimetres are E, scaled from the eye fissure and commissure data. Fishman, Weeden et al. 2001 (*Angle Orthod.*) and the Tanikawa & Takada 3D facial-motion work have per-landmark displacements to refine them.
- **No per-AU speeds:** Published per-AU onset times in milliseconds are scarce outside smiles. The floors in §1.5 are E.
- **Lid-follow ratios:** The lid-follow ratios (0.9 / 0.25) are E. Becker & Fuchs 1988 has the measured curves.

## 8. The owner's eleven references against these limits

Each reference is checked against the limits from `OWNER_EXPRESSIONS.md`. "OK" means the AU set is humanly possible as described.

| # | AU set (from OWNER_EXPRESSIONS) | Inside human limits? | Clamp or physiology to apply |
|---|---|---|---|
| x01 | 6+12+26 (medium), teeth, tongue on the floor | OK | Jaw ≈ 15–25 mm (laugh). The tongue stays behind the lower teeth. |
| x02 | 4 strong + 5 + 6 + 12 strong (one side wider) + 26 + 19, chin down, gaze up and to the side | AU4+AU5 together is OK (the anger stare). | Irises stay full size. White shows **under** the iris because of upgaze with the chin down, plus AU5. Tongue tip no lower than the labiomental fold. Grin corner ≤ 20 mm. |
| x03 | 4 + 7 + lid lowered + 10 + 20 + 25 + 31 | OK | Bared clenched teeth: lips part ≈ 4–8 mm while the teeth stay together. Masseter bulge. Optional AU21 neck cords. |
| x04 | 1+4 (grief) + 26/27 + 15 + 20, tears | OK | Jaw up to ≈ 35–45 mm when crying out. Tears per §1.6. Grief brow is involuntary, so slow onset. |
| x05 | Lids slightly lowered + 25 + light 10, head tilted, chin down | OK | No slit pupils or shrunken irises: "dead eyes" = lowered upper lid + inferior white from the chin-down upgaze + no AU6. Hold a long unbroken stare (≥ 3 s) with few blinks. |
| x06 | 6 + 12 (asymmetric) + 25 with the jaw closed + 43 partial, flush | OK | Wet lip corner per §1.6. No slit pupils. Pupils slightly dilated (arousal). |
| x07 | 1+4 light, heavy lids, downgaze + 25 + 26 light, flush, tears | OK | The heavy lids come mostly from downgaze (§2.5). Flush peaks over 15–30 s. |
| x08 | 4 light + lowered upper lid + 15 light, sidelong | OK | Sidelong ≤ 30° with the eyes alone, head slightly down. Long, slow blinks (bored). |
| x09 | 4 + half lid + slack mouth + saliva, heavy flush, sweat, breath | OK | Breathing 20–30 per minute, nostril flare (AU38), lips parted with the jaw slack 3–8 mm. |
| x10 | 1+2 relaxed + 6 + 12 + 26 + half lid, head back | OK | Smiling eyes = AU6 lower-lid push + slight upper-lid lower. Head extension ≤ 20°. |
| x11 | 6 + 7 + 12 max + 20 + 25 + 31 | **Width clamped** | Corner ≤ 20 mm (≈ 23 px per side), mouth ≤ 1.6× rest width, corners not past the outer-iris verticals. Cheeks high and round from AU6 + strong AU12. |
