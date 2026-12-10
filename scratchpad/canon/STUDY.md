# Canon pass: study (10 Dec 2026)

What the canon pass has to make for Taylor's final art, how each piece could be made, what each piece depends on, and what can start before the owner picks his eyes and mouth.

`S` = `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad`. "His right" = image-left in the front view. All sizes are in pixels of the new frame unless a line says otherwise.

**Read for this study:**
- `S/taylor/fix14/DECISIONS.md`, sections DA to EL, plus AB, AF, AS, AT, AU, AV, AZ, BC, CB, CC, CF, CX and CY. I searched for the consistency study, layers, R2, DQ, canon, outfit, tally, heart tattoo, nude and quarantine.
- `S/rig2/ARTICULATION_SPEC.md` §0, §2.2, §4 (all), §7.5, §9, §12 and §13, and `S/rig2/STUDY_RIG.md` Part 2–3.
- `S/new_body/outfit/OUTFIT_SPEC.md` (all).
- `S/clean/AUDIT.md`, `S/clean/trial_A/TRIAL.md` and `S/clean/trial_B/TRIAL.md`. JUDGE.md and RESULT.md don't exist yet.
- `S/body2d/PLAN.md` §0–3 and FOR_THE_USER.md, `S/layers/RECOMMENDATION.md`, and `S/venice_help/turnaround/TURNAROUND.md`.
- `S/new_body/RESULT.md`, `S/new_body/test/BUILD.md`, `S/new_body/tall5/BUILD.md`, and the live rig (`taylor/live/rig/rig.json`, `js/bodies/body2d.js`).

**Not opened:** any reference folder or file on the excluded list (owner refs, detail refs, expression refs, the excluded and Drive refs, nip refs, uploads, adult-cue/adult-femme/half-fly/fire2/nude_* files, venice_help/turnaround/final). No image call, no pod, $0.

---

## 0. Short answer

- **What exists:** one front picture of the new body, in four variants (`new_body/detail/mouth/final_E{1,2}_M{A,B}.png`, 1936×2903). They differ only in the eye box and the mouth box. He wears the **temporary** outfit in all four: black crop tee, black skinny jeans, plain belt, ankle boots.
- **What doesn't exist yet:**
  - no nude base of this body;
  - no side, back, three-quarter, seated or lying art of this body;
  - no canon-outfit art at all;
  - no layer cut of the new body.
  - The live phone rig is still the old body in the old 1664×2496 frame.
- **So the canon pass is mostly painting, not cutting.** About 85% of the figure under the temp outfit has never been drawn bare: chest, sides, hips, groin, seat, thighs, knees, calves and feet. Every view after the front is new art. The spec's hidden parts (mouth interior, whole eyeballs, lids to closed, palms, backs of arms, skin under hair) come on top of that.
- **What worked before:**
  - code for everything it can do: geometry, metal, tattoos, re-ink, warps, cuts, recomposite gates;
  - image models only inside one layer's mask, with the approved head and hands pasted back, then registered and checked by code and independent reviewers.
- **What failed before:**
  - letting a model redraw a head or a piercing;
  - text-only control of hands;
  - generated side views that didn't mirror each other;
  - nude edits that drew the wrong anatomy or drifted the face;
  - model-made fabric, which came out soft.
- **Nearly everything can start before the eye/mouth pick:**
  - the four finals differ only in two small boxes;
  - the clean master cleans the shared base once;
  - the nude body, hidden body paint, both outfits, hand variants, the side and back bodies, tattoos, metal and the rig tools don't touch those boxes.
- **What waits for the pick:**
  - the final lid and lip pieces;
  - P_art (the face rest values);
  - the art-match test;
  - the R2 two-panel re-read on the picked, cleaned face;
  - after that read passes: swapping the picked head onto the nude stacks, and the three-quarter face rigs.

---

## 1. What exists today, and how each step was made

| Art | Size | How it was made | What it taught us |
|---|---|---|---|
| Owner's clothed front `new_body/user_front_clothed_51489.png` | 1664×2496 | The owner's own picture: A-pose, the old outfit and breasts (not canon). | The source of his head, hands, choker and cuffs. It is natively soft (face edge σ ≈ 0.65 px, AUDIT §2). The owner designated it as the base for edits (DB). |
| **T0** `new_body/test/T0.png` | 1664×2496 | Hosted single-image edits from the owner's front into the temp outfit and a flat chest. No single model got both a flat chest and a closed fly, so the result is a composite of several passes. Head, hands, choker and cuffs are pasted byte for byte. A per-row width fit kept the hips and thighs within 0–1.3%. | **Models fight a combined ask.** One kept the breasts, one opened the fly and showed hair, one invented belly tattoos, one thinned the legs 14–37%, and one refused. Model-made fabric came out soft (σ 1.3–1.5 against 0.65 for the face). Paste-back and width-fit by code saved it. |
| **T5** `new_body/tall5/T5.png` | 1936×2903 | Code only: everything below the neck scaled ×1.215 about the neck base, the head pasted pixel-identical, the choker spikes pasted rigid, the outline redrawn. 7.997 heads. $0. | **Code geometry changes are safe and exact.** Two costs to fix in the canon pass: bicubic left 1-px fringes on internal edges, and body ink is 1.215× thicker than head ink. **R2 passed two panels on this body (DQ)**, which unlocks nude and explicit art of it. |
| **T8 / finals** `new_body/detail/mouth/final_E{1,2}_M{A,B}.png` | 1936×2903 | Code paint over T5, $0: eyes v3/v4 (E1 detail only; E2 detail plus a small lid/liner change), clustered freckles, flush, deeper belly, line fixes. Mouth MA (detail) or MB (detail plus a closed lopsided smirk, his left corner up). Each item had independent checks and up to 3 fix rounds, then a fresh-eyes judge. | **Code paint beat the image model on the face.** No model kept his eye shape or gaze (EA). The first freckles read stamped, so it took two rounds to look natural. Independent checks caught a defect no fix round had touched. |
| **Clean master** (running, `S/clean`) | 2× = 3872×5806, plus 1× | Trials so far: an edge-sharpening restore model (crisp, about 35 dB faithful), a soft restore model (about 56 dB, keeps the smears), the hosted upscaler (crisp but about 8 dB less faithful; it invents structure on the belt and jeans), and code re-ink with geometry rebuilds. | **No model rebuilds metal.** Every piercing, spike, stud, ring and buckle gets rebuilt as code geometry. The sharpening model invents a hard line at the tee hem and kinks the navel ring, so it stays off those boxes. Suggested build: sharpen within 2–3 px of strong edges, soft-restore the flat paint, then code metal, regenerated grain and a regenerated outline. **The crispness bar is set in JUDGE.md, which isn't written yet.** |
| **Old-body turnaround** (8 Dec, old body, obsolete) | 1664×2496 ×4 | Side and back made with hosted single-image edits from the canon front: 3, 8 and 14 calls; his-right also needed a hand-made paint-over guide and a composite. Then aligned to the front's crown and sole. | **Usable clothed, but the two profiles didn't mirror each other:** the torso, elbow and seat sat 30–60 px apart, the hands differed and one bulge was missing. That needed a later fix job (CF). Heads sat 12–50 px off the front's rows and chokers 14–36 px. The back drew the helix ball silver and one ear gained a dot. |
| Old-body nude tries (AF, AT) | — | A nude-capable hosted edit model. | **All failed:** 8 of 8 back tries drew the wrong (female) anatomy; side tries drifted the face back, drew genitals wrong or not at all, and enlarged the seat. That was also under the old age gate, which R2 replaces for this body. **Lessons:** paste the head, mask to the body, state male anatomy plainly, and check anatomy by review. Those images were deleted. adult_cues/adult_femme stay quarantined and are never reused (BV). |
| **Consistency study** (AZ, `S/layers/RECOMMENDATION.md`) | — | Three routes compared on evidence. | **The layers route wins.** It is layers plus an accessory kit, plus one anchor table (the front owns the rows, depth comes from a profile, twins are mirrored), plus approved parts pasted and never redrawn, plus an automatic per-item checker. The image model is only a helper inside one layer mask. Model-only locking fixed a stud 0 times in 15. Text prompts didn't move hands in 5 of 5 tries. |
| **Layered 2D body** (CC, CX; `S/body2d`, installed in live) | old frame | Cut with `seg2.py`/`split.py`, held by a recomposite gate (max 1 level, 0 px off by 2+). Underlayers: procedural for ears, navel, nails and neck; masked hosted edits for hands and feet, registered and colour-matched on a ring of his own skin. Tee and jeans underlayers were never built (gated). Atlas of 32-px tiles, about 50 layer slots in `rig.json`. | **The cutting tools and gates work.** Port them to the new frame and the new nude-first order. The old layers' pixels don't carry over (spec §4.1.8). |
| Flat chest, level head, piercing recipe (BC, CY, AZ) | old frame | Pixel work in code, 0 px changed outside each box, $0. | The template for every small fix: masked, measured, reversible. |
| R2 rule (DP, DQ) | — | Two panels of 5 fresh readers, decoys D1/D2/D4/D7, the same catalogue prompt, codes drawn with secrets. | It passed on T5. **Scope:** a changed face or skin (the E/M pick, the T8 skin pass, the clean master) needs its own two-panel re-read before the nude path carries over. Art that drops the body cues (a softer version, a face-only crop) needs its own read too. |

**Where the rig code stands:**
- R0–R4 (the governor, face solver, skeleton, speech and gaze modules) are building in `S/rig2_build` (pure modules).
- R5, the renderer that reads `rig2/rig2.json` and the atlas, is built after the canon cut. It can develop against a test cut of T8_E2 before then.
- The live `js/bodies/body2d.js` wraps the old one-mesh rig. Rig2 replaces what sits under it; the body interface names stay.

---

## 2. Rules that bind the pass (from DECISIONS and the work order)

1. **Nude and explicit art** are unlocked only for this body as in T5 (8 heads, his face, his curvy adult figure).
   - The picked, cleaned face and the T8 skin get one R2 two-panel re-read, on the clothed final as before, before the nude path carries over to them.
   - Until then, nude work uses the T5 head and skin, which are unlocked.
   - No headless explicit close-ups as a workaround:
     - any image-model call that touches an explicit region uses a full-figure frame with his head in it;
     - explicit-region zooms never go to an image model;
     - a reviewer gets a zoom only beside the full figure in the same image.
   - No minimum-change search aimed at any gate.
   - No sexual art in school-uniform styling.
   - No age number in any image, prompt or reviewer brief. The wording is "adult man".
2. **Edit inputs:**
   - Allowed: the owner's clothed front (51489), and his own T5, T8 and clean art, including art the canon pass makes once it is approved.
   - Never: anything on the excluded list.
   - Owner references are described in words only. The outfit, the 正 tally, the rose and the heart are drawn from their written specs.
3. **Spend:**
   - Venice balance is about $112. It never goes below $25 in any workflow. Each workflow gets its own cap and its own ledger tag in `new_body/spend.jsonl`. Use the clean master's caller pattern (`clean/code/venice_up.py`); `vimg.py` has floor 5 and isn't safe.
   - Pods are about $2.69/h each. Use or start 30uguitjn0lb2h, mcqzj38h4ilxc9 or 8qzmd1xtpmuebs, or create new ones.
   - Never touch 2xflndcnslwqgy, volume pzgwdzite9 or xtwd3p8rp74p0b. Stop pods when idle. Never print the key.
4. **From the spec (§4.1):**
   - Cut from the nude base and dress on top; nothing is baked into skin.
   - Paint past every joint.
   - At rest the stack equals the picked final within 1 level.
   - Face pieces at 2×, body pieces at 1×.
   - Each piece records its pivot, depth, z-order, any z-switch and its rest angles.
   - Look facts come from the art, not the old text.
   - He is left-handed (§13): one-handed variants are painted on his left hand (image-right) first.
5. **Look facts settled by the art and decisions:**
   - the nose piercing is a **hoop on his right nostril** (AUDIT §1 settles this; the art wins over DC's "left");
   - brow stud above his left brow;
   - ear: lobe hoops on both sides, plus a ball where the left hoop goes through;
   - fangs, and no lip metal;
   - navel: top ball plus a ring with a bead;
   - tongue piercing (DD; never drawn yet);
   - nipple barbells (nude only, from the existing recipe);
   - tattoos: rose with a leafy vine on his left pec up to the shoulder, one crescent swoosh on each hip, a heart outline above the pubic hair, and the 正 tally on the upper outer-front of his left thigh (12 inked marks plus washable marker marks);
   - black finger- and toenails;
   - dark underarm and pubic hair;
   - flat chest with soft pecs;
   - wide hips, thick thighs that touch at rest, a soft belly.
6. **Disk: 2.0 GB free** on the volume that holds `/tmp` (98% full). One 2× RGBA layer is about 90 MB uncompressed and 5–40 MB as PNG.
   - Heavy candidate generation stays on the pod's own disk.
   - Scratch goes in `/dev/shm` (16 GB of RAM disk; copy out what must persist).
   - Only picked finals land in `S/canon`.

---

## 3. Frames, scale and the crispness bar

- **Front frame:** 1936×2903 at 1× (the T5/T8 frame), and the 2× master at 3872×5806.
  - Face pieces are kept at 2×. Body pieces are kept at 1× in the atlas, and their 2× masters are kept on disk for later close-ups and the 3D body.
- **Units:**
  - h (one head) ≈ 339 px;
  - face ≈ 1.6 px/mm;
  - landmarks from OUTFIT_SPEC §0: chin 480, shoulder tops 560, armpit 740, pec line 810, navel 1072, hip swooshes 1110–1180, crotch 1500, knees 1926, soles 2851.
- **Other views use the same scale and the same rows as the front.** Crown, chin, shoulder, waist, crotch, knee and sole fall on the front's rows: the front owns the rows (consistency study). This holds for:
  - the side, back and three-quarter heads;
  - the seated and lying views, so one px/mm table serves every view and the 3D body later.
- **Atlas budget (spec §4.9):**
  - body, hidden paint and outfits: about 5 MP in 2048² pages;
  - face: one 2048² page.
  - My estimate for the front stack alone is 5–7 MP: nude body about 1.6, two outfits about 2.0, hand and limb variants about 1.5, maps about 0.5. **It may need a third body page**, or the current outfit may load only when he wears it. That is a lead call against the phone budget (§6.2).
- **Crispness bar:**
  - The binding bar is whatever `clean/JUDGE.md` fixes. It isn't written yet.
  - Provisional, from the audit and trials:
    - line work and metal edges at σ ≤ about 0.35 px in 1× units (the original face is 0.65);
    - metal always as clean geometry;
    - no invented lines (new-edge share under 1%);
    - round-trip faithfulness per region at the level the winning method reaches;
    - one outline weight everywhere;
    - fabric with no smear.
  - Every new piece goes through the same finishing recipe as the clean master (item A5).

---

## 4. Methods (what could make each piece)

| Code | Method | Good for | Known limits |
|---|---|---|---|
| **C1** | **Code cut**: label map, soft-edge unmix, recomposite gate, atlas pack (body2d `seg2/split/proof2/atlas`, ported to the new frame and to rig2 pieces) | cutting pieces that already exist as pixels: head, hair, arms, hands, the temp outfit | needs hand-tuned polygons (about 1 h per view) |
| **C2** | **Code paint**: procedural fills fitted to his skin, spline ink in his line colours, geometry metal, tattoos drawn as vector strokes, fold and fade-in maps, freckle and flush replays | metal, tattoos, nails, body hair edges, lids, lips, mouth interior, eyeballs, irises, fold maps, physiology layers, small refills | slow for large organic areas (a whole thigh or a back); limited for new poses |
| **C3** | **Code transform**: warp, mirror, scale, register, per-row width fit | his-left from his-right (body only), fitting a generated view to the front's rows, small pose adjustments | can't invent what isn't there |
| **H1** | **Hosted single edit inside one mask** (Venice), full-figure frame, approved head and hands pasted back, ECC registration, colour match on a ring of his own skin, keep only inside the mask plus 2 px | large organic refills on the front (under the jeans and tee), a garment over the nude base, feet | unseeded and not repeatable; content filters on some models; soft output; drifts anatomy and faces. About $0.03–0.08 per call. |
| **P1** | **Open-weight inpainting on a pod with structural guidance**: line art, depth and pose maps taken from our own art and anchor table; seeded; 4–8 candidates per piece; his own art as the style reference | the same as H1, plus new hand poses, backs of arms, palms and feet. Repeatable, and the explicit regions can be done in full-figure frames without a hosted filter. | setup time (about 2–3 h the first time); style match needs care; still needs C2 cleanup and the crispness finish |
| **P2** | **Open-weight new-view generation on a pod**, guided by a posed proxy: the silhouette, depth and pose from the anchor table and the front, plus his front (head and outfit) as the reference image | side, back, three-quarter head, seated, lying, walk poses | the riskiest step. Old views drifted 12–60 px and didn't mirror, so everything gets registered to the rows and fixed by mask afterwards. |
| **P3** | (optional, later) **A small style adapter trained on his own approved art only** (front plus approved new views), on a pod | consistency across many new views and poses | about 1 agent-day plus 2–3 pod hours. Only after the front stack is approved. Never trained on reference images. Never used to draw piercings. |
| **CL** | **Crispness finish** = the clean master's winning recipe as a tool | every new piece | defined by `clean/RESULT.md` |
| **G** | **Gates**: recomposite, per-item checker, independent fidelity, anatomy and likeness reviewers (up to 3 fix rounds), the spec §4.10 checks, R2 where a face or skin changes | every deliverable | reviewers see full figures; explicit zooms only beside the full figure |

Default for each piece:
- C1 or C2 if code can do it.
- Otherwise P1, with H1 as the fallback, or H1 first where it already worked (feet, garments).
- P2 only for new views and poses.
- Every piece then goes through CL and G.

---

## 5. Every piece the canon pass must deliver

Columns:
- **Size** is the approximate box at 1× in the front frame (±20%), including the overlap past the joint (about 35 px). 2× doubles each side.
- **Pick?** says whether the piece waits for the E1/E2 + MA/MB pick: no, partly, or yes.
- **Clean?** says whether it needs the clean master's pixels or recipe first.

### A. Shared foundations (first, mostly code)

| # | Deliverable | Size / form | Method | Depends on | Pick? | Clean? |
|---|---|---|---|---|---|---|
| A1 | **Anchor table v2**. Front rows; every pivot (eye centres, TMJ, neck ×2, shoulder balls, elbows, wrists, knuckles, hips, knees, ankles); rest angles from anatomical zero (head roll about 5°, a slight right turn, arms about 30–34° out); every small item (piercings, spikes, studs, tattoos, moles, rips); per-view local frames; depths (provisional until the side view exists). Also settles whether the short upper arm is style or a forward angle (§7.5). | JSON plus a sheet | C2 (measure) | T5/final geometry (the same in the clean master) | partly: face landmarks are re-measured after the pick | no |
| A2 | **Tattoos as code**: rose with a leafy vine (left pec to shoulder), hip swooshes ×2 (vectorised from the art), heart outline, 正 tally (12 inked marks as vector strokes in brushy black ink; a marker overlay layer with N marks driven by look state). Each as front, side and back projections. | rose about 200×330; swoosh about 40×70 each; heart about 70×60; tally about 110×330 | C2, from the written specs only | A1 | no | no |
| A3 | **Metal kit v2**: brow stud; nose hoop on his right nostril; lobe hoops ×2; left ear ball; navel top ball, ring and bead; tongue barbell (new design, from words); nipple barbells (nude, from the existing recipe); choker band, 4 spikes and stud; cuffs (his right: 2 side spikes plus 3 studs; his left: 2 side spikes plus 2 domes); canon buckle (about 150×100, scratched silver) and prong; canon belt studs (about 32×17, every 130 px); old black temp buckle. Each piece is an RGBA sprite at 2× with pivot, contact shadow and lit faces per view. | 10–150 px each at 1× | C2 geometry (as the clean master rebuilds it) | clean master metal geometry, A1 | no | yes (reuse its rebuilds) |
| A4 | **Skin replays**: the T8 freckle clusters (face, plus light body freckles heavier toward his left), the flush map (cheeks, nose, ears, neck, chest, elbows, knuckles, fingertips, knees), belly depth shading, all as code that can be re-run on any new skin piece | code | C2 (port the T8 scripts) | T8 build code | no | no |
| A5 | **Crispness finish as a tool** (CL) | code | the clean master's winner | `clean/RESULT.md` | no | yes |
| A6 | **Per-item checker v2**: present, side, colour, size and row per item, per view; diff = 0 outside the edited mask. Tuned on the finals and on known-bad outputs. | code | C2 | A1, A3 | no | no |
| A7 | **Rig2 cut tools**: port `seg2/split/proof2/atlas` to the new frame; mesh builders (strip, lattice, skinned grid); bone-weight writer; `rig2.json` writer and validator; the joint-sweep browser test; the both-outfits-on-the-same-bones test | code | C2 (**code only: can run in a cloud session without any art**) | spec §4.9–4.10, the R0–R2 interfaces | no | no |
| A8 | **Pod setup**: open-weight inpainting and new-view models with structural guidance, seeded runner, mask-in/mask-out wrapper with registration and colour match, spend log | — | P1/P2 | a pod and its own disk | no | no |

### B. Front nude base (the bottom of every stack)

| # | Deliverable | Size / form | Method | Depends on | Pick? | Clean? |
|---|---|---|---|---|---|---|
| B1 | **Full nude front**, 1× plus 2× master. Head, hair, arms, hands and midriff come from his art. Painted new: chest and nipples (flat, soft pecs; the rose sits here), sides under the arms, the full lower body (hips, groin and genitals, centred and moderate to match the clothed bulge; dark pubic hair with the heart tattoo above it; hip swooshes in full; thighs touching at rest, with the tally on the left; knees; calves; ankles; bare feet with toes and black toenails, sitting at the inner-sole height with the figure kept where it is). Armpit hair (dark). Silhouette held to the temp clothes' outline minus the fabric (skinny jeans hug the leg), with the per-row width fit as in T0. | 1936×2903; the new paint is about 1.1 MP at 1× | **P1** in a full-figure frame (recommended: seeded, repeatable, no filter), or **H1** in a full-figure frame. Then C2 for the tattoos (A2), nipple barbells and navel (A3), nails, hair edges and outline; A4 skin replays; CL. | A1, A2, A3, A4, A8 (for P1), the clean-master body (shared base) | **no**: built with the T5 head (unlocked). The picked, cleaned head goes on after its R2 re-read passes. | body: yes (shared base); head swap: yes |
| B2 | **Fly-open state check**: the jeans' unfastened state shows B1's own skin, so B1 must look right inside a V from the waistband down (no separate art). | — | G | B1 | no | — |
| B3 | **Underwear**: the spec has none under the canon outfit, and the temp outfit had a slot. Lead call: no underwear layer unless the owner asks. | — | — | — | — | — |

### C. Body pieces cut from the nude base, with their hidden paint (spec §4.5)

All are painted past the joint. Each records its pivot, depth, z and rest angle. "Hidden" parts are fully transparent in the rest composite.

| # | Piece (front) | Size at 1× | Hidden paint | Method | Depends on |
|---|---|---|---|---|---|
| C1 | Torso: ribcage and chest | about 640×330 (y 600–930) | sides under the arms; skin where a top rides up | C1 cut + C2/P1 paint | B1 |
| C2 | Torso: belly | about 540×320 (y 900–1220) | — (plus the 4 breath deformer maps) | C1 + C2 maps | B1 |
| C3 | Pelvis (with the groin and pubic area) | about 600×380 (y 1150–1530) | hip crease; the fly-open V | C1 | B1 |
| C4 | Clavicle and shoulder cap ×2 | about 200×170 each | shoulder top and armpit for arms up or down | C1 + P1 | B1 |
| C5 | Upper arm ×2 (front, plus the triceps back) | about 190×360 each | the back and inner arm; armpit | P1 (new view of the arm) + C2 | B1, A8 |
| C6 | Forearm ×2 (front and back, for palm turns) | about 180×360 each | back of the forearm; elbow point | P1 + C2 | B1 |
| C7 | Hand ×2: palm/back, thumb (3 pieces), 4 fingers × 3 segments, nails on the tips (bare-nail and polished states) | hand about 280×240; segments 30–60 px | the palm side; knuckle overlaps; bare nail plates | C1 + P1 (palms) + C2 (nails) | B1 (the clean-master hands) |
| C8 | Thigh ×2 | about 330×520 each (y 1450–1970) | inner thighs where they touch | C1 + P1 | B1 |
| C9 | Knee overlap, shin and calf ×2 | about 240×480 each (y 1900–2400) | back of the knee | C1 + P1 | B1 |
| C10 | Bare foot ×2, plus a toe piece (big toe and lesser toes) | foot about 190×230; toe piece about 130×60 | toe undersides for a big-toe lift | C1 + P1/H1 (feet worked with masked edits before) | B1 |
| C11 | Neck: front, both sides, throat | about 220×140 (y 470–610) | above and below the choker; under the jaw for chin-up | C2 (the body2d neck method) + P1 | B1 |
| C12 | Head carriers: ears ×2 (his right under the hair), undercut cap, hair masses (back mass, top spikes, 3–5 fringe strands, the long strand by his left ear) | head and hair about 420×520; strands 60–120 × 200–400 | forehead, temple, his right brow, eye and cheek under the fringe; hair behind the neck and shoulders | C1 + C2/P1 | the clean-master head |
| C13 | Fold and fade-in maps: elbow crease, knee drag, hip drag; flush, sweat sheen (body) | maps over the pieces | all | C2 | C1–C12 |

### D. Face pieces at 2× (spec §4.2–4.4)

The face box is about 250×370 at 1×, about 500×740 at 2×; the whole head with hair is about 840×1040 at 2×. Everything goes on one 2048² face page.

| # | Piece | Size at 2× | Method | Pick? |
|---|---|---|---|---|
| D1 | Head skin base (with the freckles in the texture) | about 840×1040 | C1 from the clean master + C2 refill under the brows, the fringe and the piercings | head swap after the pick; the skin refill can start now |
| D2 | Brows L and R (2×5 strips), forehead skin under them, brow stud pinned at 0.8 | brow about 170×50 | C1 + C2 | no |
| D3 | Eyes ×2: the whole sclera ball, the full iris disc, pupil, main and second catchlight, lid shadow band, caruncle, outer-corner shading, tear film. His right eye is fully painted under the fringe. | ball about 200×110; iris about 70 | C2 (as in the eye passes) | **no**: iris and gaze are the same in E1 and E2 |
| D4 | Lids ×2: upper lid skin painted to closed (lash line, lashes that flip as it closes, his left eye's wing), crease map, lower lid (waterline, lower lashes), AU6 bulge map | about 220×100 each | C2 | **yes**: E1 vs E2 lid and liner (or paint both, about 1.3× the work) |
| D5 | Cheeks ×2: 4×4 lattice, the contour at full raise, puff and suck outlines, nasolabial maps (2 depths per side), crow's feet, dimples | about 170×150 each | C2 | no |
| D6 | Nose: tip, wings, nostril openings (hidden), the ring pinned to the wing vertex | about 110×130 | C2 + A3 | no |
| D7 | Lips: upper lip, lower lip (two draw slots for the fang z-switch), inner wet edges, corner pits; the full lip shapes at each extreme. The **neutral** mouth's corners are painted in every case. MB's smirk is habit tone over neutral. | about 200×100 | C2 | **partly**: the neutral comes from MA geometry and can start now; the rest pose and P_art wait |
| D8 | Mouth interior: throat, palate, cheek insides, 4 upper incisors and upper gum (incisor edge 3 px below the upper-lip edge with the lips apart), fangs (cut from the art), lower teeth and gum, the floor of the mouth; tongue in 3 sections plus the tip underside, a wet highlight and the **tongue piercing** | about 180×140 | C2 (painted for the largest opening) | no (but MB shears the fangs: cut them from the picked variant) |
| D9 | Jaw and chin: lower-face piece painted with the longer jawline and stretched cheek, chin piece with the AU17 boss, depth map, TMJ pivots, under-chin and neck to the choker | about 440×260 | C2 + P1 | partly (the jawline at rest follows the picked mouth) |
| D10 | Skin maps (all invisible at rest): forehead, glabella and procerus lines, lower-lid bulges, masseter bulges, neck cords, AU24 lip-press bulges, AU35 cheek hollows, mentalis dimpling, nose wrinkle | maps | C2 | no |
| D11 | Physiology: flush (cheeks, nose, ears, forehead, neck, chest), tears (pool, spill path ×2), tear reddening and lid puff, sweat (forehead, upper lip, temples), saliva (corner pool, string, wet sheen). Breath isn't painted. | maps plus small animated sprites | C2 | no |
| D12 | Face anchors: every R and E landmark of §2.2 re-measured, P_art, lid spline rest points, lip control columns, labiomental fold line, outer-iris verticals | JSON | C2 | **yes** |

### E. Canon outfit layers, front (OUTFIT_SPEC §4 order, riding the same bones)

| # | Layer | Size at 1× | Variants and states | Method | Depends on |
|---|---|---|---|---|---|
| E1 | Socks L and R (black crew, slouched, worn grey heel) | about 200×510 each (y 2340–2851) | — | H1/P1 in the foot and calf mask + C2 | B1 (C10) |
| E2 | Boots L and R (chunky black platform combat, lace-up to mid-calf, domed toe cap, lug tread, block heel, pull loop, criss-cross laces with a floppy bow, rivets) | about 230×500 each (y 2360–2851); each boot about 2× the ankle width at the forefoot | foot turned out about 30° and about 60° (§4.6); toe break | P1/H1 per boot + C2 (rivets, bow, laces, tread) | B1, E1 |
| E3 | Baggy jeans (slate grey-blue; waistband about y 1190 at the hips and 1230 at the centre; slouched rolled waistband with a shank button; scoop pockets; straight wide legs to a frayed hem stacked over the boot; rips: his right thigh two-window, a lower slash and the open right knee; his left an almond slit with 2–3 tally strokes showing, a mid-thigh slit, and a slit above the knee) | about 760×1670 (y 1180–2851) | **fastened** (default) and **unfastened** (button undone, zip down, flaps folded out, belt still buckled per §3.6; DZ-A says the belt is unbuckled first, so the lead settles which). Cut into waistband (pelvis) and leg tubes (thigh plus shin). Fold maps (crotch drag, knee). Knee-bent leg variant past about 45°. Rips are holes in the layer. | P1/H1 over B1 (one garment, full-figure frame) + C2 (fray, weft threads, stitching, rivets, double-stitched pockets) + CL | B1, A2 (tally under the slit), A1 |
| E4 | Studded belt (58 px strap, single row of domed studs, big scratched silver square buckle and prong, sagging U, tilted about 15 px higher on his left, loops) | about 700×160 (y 1210–1370); buckle about 150×100 | on; unbuckled hanging open; off (jeans 10 px lower). Buckle as a pendulum sprite. | C2 (strap and loops as geometry over a painted leather fill) + A3 metal | E3 |
| E5 | Grey bandeau (top about y 765 at the sides and 775 at the centre; hem about 945; rolled top edge; sternum tension lines; side gathers; low swell over each pec, no cleavage) | about 680×190 | side-gathers variant for arms up (§4.6). It covers the nipples and the lower third of the rose. | P1/H1 in the mask, or C2 (simple band) + C2 folds | B1 (chest), A2 (rose) |
| E6 | Straps ×2 (17 px matte black, from the band's top edge over the trapezius at about x 815 and 1105) | 17×about 230 each | rope pieces with two end anchors | C2 | E5, A1 |
| E7 | Choker | about 180×40 | rides neckLow | A3 (sprite) | clean master |
| E8 | Cuffs L and R | about 160×130 each | slide spring on the forearm | A3 | clean master |

### F. Current (temp) outfit layers, front (spec §4.1.1 and §4.7: it rides the same bones until the canon outfit ships)

| # | Layer | Size at 1× | Method | Depends on |
|---|---|---|---|---|
| F1 | Cropped black tee (body, collar rib, sleeves that ride the upper arms, hem) | about 740×520 | C1 cut from the clean master, re-unmixed against B1 | clean master, B1 |
| F2 | Bunched-sleeve variant (arm past about 80° ± 8°); hem ride-up for arms overhead | about 200×160 each | P1 + C2 | F1 |
| F3 | Tee impression slot (subtle nipple and barbell relief, IMPRESSION_SPEC): optional | displacement and shading | C2 | F1, A3 |
| F4 | Black skinny jeans, closed fly (waistband, pockets, fly stitching, knees, hems) | about 700×1230 (y 1240–2470) | C1 cut + re-unmix | clean master, B1 |
| F5 | Skinny jeans below the boot collars, down to the ankle (hidden while the boots are on) | about 200×400 each | P1/H1 + C2 | F4, B1 |
| F6 | Plain belt and black buckle | about 565×100; buckle about 83×78 | C1 + A3 | clean master |
| F7 | Black ankle boots L and R | about 170×395 each | C1 cut | clean master |
| F8 | Knee-bent skinny-jeans leg | about 260×520 each | P1 + C2 | F4 |

### G. Painted variants (spec §4.6; the hand order per §9, §12.9 and §13)

Every hand variant is made for his **left** hand first (dominant; image-right), then his right. Cuff and nail layers ride each one. Each needs a palm or back, finger segments where they show, and a bare-nail state. Size: hand variants about 280–360 × 240–360 at 1×.

| Order | Variant | Switch | Method |
|---|---|---|---|
| G1 | Hand on hip (back toward the viewer, fingers wrapped) | pose contact | **P1 with a hand pose and depth guide** (text alone doesn't steer hands, 5/5) + C2 re-ink + anatomy gate |
| G2 | Fist, back view and side view | MCP past about 60° | P1 + C2 |
| G3 | Palm toward the viewer (palm up / palm forward) | forearm twist past the boundary, ±8° | P1 + C2 |
| G4 | Pinch (thumb and index) | pose | P1 + C2 |
| G5 | Pointing to the side; pointing angled toward the viewer (foreshortened) | pose; past 45° | P1 + C2 |
| G6 | Curled fingers seen from the back (nail check) | pose | P1 + C2 |
| G7 | Interlaced hands overhead (with the arms up: shoulder-rhythm pieces, armpits, sleeve or bandeau variants) | pose | P1/P2 + C2 |
| G8 | Back of the hand over the face | pose | P1 + C2 |
| G9 | Hand edge-on (thumb toward the viewer) | twist −40° to +30° | P1 + C2 |
| G10 | Hooking hand, thumb-hooked hand, fingertips-on-neck hand, flat hand on chest | pose | P1 + C2 |
| G11 | Forearm end-on (elbow toward the viewer) | forearm over 60° out of plane | P1 + C2 |
| G12 | Upper arm front and inner | shoulder rotation, elbow straight | P1 |
| G13 | Arm toward the viewer | shoulder flexion 60–120° | P2 |
| G14 | Head pitched down; head back (under-chin view) | neck past about 25° / 20° | P2 + C2 (face pieces re-projected) |
| G15 | Foot turned out about 30° and about 60°; rolled foot (bare, sock and both boots) | hip rotation; inversion past about 15° | P1 + C2 |
| G16 | Knee-bent jeans leg (both jeans) | knee past about 45° | P1 + C2 (= E3 and F8) |
| G17 | Bunched tee sleeve (F2); bandeau side gathers (E5) | arm past about 80° | P1 + C2 |

None of G depends on the eye/mouth pick except G8 and G14, which show the face; their face part goes on after the pick.

### H. Three-quarter face rigs (spec §12.1)

| # | Deliverable | Size | Method | Depends on | Pick? |
|---|---|---|---|---|---|
| H1 | Three-quarter head, his left: the full face piece set (as D1–D12, foreshortened in the head frame) plus three-quarter hair masses, ears and piercings placed by anchor depth. It covers turns of 25–50°, drawn at about 37°. | about 840×1040 at 2× | **P2** (a head proxy from the A1 depths, his front head as the reference) → C2 repaint and re-ink → A3 metal stamped → CL | A1 depths (from the side view, or provisional), D-set methods, clean head | **yes** for the final eyes and lips. Hair, ears and skull shape can start on the T5 head. |
| H2 | Three-quarter head, his right (the fringe side) | same | same | same | yes |
| H3 | Drawing caps in limits.json lifted from ±25° to the three-quarter range once H1 and H2 pass | — | code | H1, H2 | — |

### I. Side views: his right (image-left profile) and his left

| # | Deliverable | Size | Method | Depends on |
|---|---|---|---|---|
| I1 | **Profile body, nude**, his right: same rows and scale as the front; arm hanging as in the front's rest; bulge and seat matched to the front; the soft-pec bow about 8–9 px; feet bare. | 1936×2903 frame; figure about 600×2800 | **P2** with a proxy (front silhouette and rows, depth from A1, pose) → C3 register to the front rows → masked fixes → A2 and A3 stamped → CL | B1 approved, A1, A8 |
| I2 | Profile head, his right (fringe side, red locks), face in profile | about 400×520 at 1× (2× master) | P2 + C2 | I1. Final face waits for the pick. |
| I3 | Profile body, his left: C3 mirror of I1's body, then the asymmetric items repainted (rose and vine on the near side, tally on the near thigh, brow stud, ear ball, undercut side, his left cuff's 2 domes) | as I1 | C3 + C2 + A2/A3 | I1 |
| I4 | Profile head, his left (undercut side, long strand) | as I2 | P2 + C2 (hair is not mirrorable) | I2 |
| I5 | Canon outfit layers in profile (bandeau wrap and gather, strap down to the X, belt round the hip with the buckle edge-on, jeans outseam with the slouched back waistband, rips as edge notches, the knee notch on his right, the tally peek on his left, hem stacked at the front and dragging at the heel, boots with arch gap, heel and pull loop) ×2 sides | as the body | P1/H1 per garment over I1/I3 + C2 | I1, I3 |
| I6 | Temp outfit layers in profile ×2 | as the body | P1/H1 + C2 | I1, I3 |
| I7 | **Side rig pieces** (for walking): torso, pelvis, near and far thigh, shin and foot, near and far upper arm, forearm and hand, head, neck, hair chains; painted past the joints, with the far limbs fully painted | per piece, as in C | C1 + P1 + C2 | I1–I6 |
| I8 | Mirror-consistency gate: seat apex, elbow, wrist, hand placement, bulge, choker row and boot collar within tolerance between I1 and I3 (the old turnaround's failures) | — | G (code) | I1, I3 |

### J. Back view

| # | Deliverable | Size | Method | Depends on |
|---|---|---|---|---|
| J1 | Back body, nude: shoulder blades, spine, the two lower-back dimples, full seat, backs of the thighs and knees, calves, heels and soles; armpit edges. Rows on the front's rows; widths match the front within 1–4 px per row. | 1936×2903 | P2 (proxy from the front silhouette, mirrored) → C3 register → masked fixes → CL | B1, A1 |
| J2 | Back of the head: undercut side, hair masses, ear backs, lobe hoops, the left ear ball black (not silver), choker back | about 420×520 | P2 + C2 + A3 | J1 |
| J3 | Canon outfit back: bandeau back with centre seam (y 780–935); straps crossing in an X at about y 640, hooked about 0.3h either side of the spine; belt studs all round, no buckle; jeans yoke, centre seam, gaping back waistband about y 1180, 5 loops, patch pockets (the phone-shaped fade on his right pocket, image-right here); drop folds; hems walked down at the heels; boot heel counters and pull loops | as the body | P1/H1 per garment + C2 | J1 |
| J4 | Temp outfit back | as the body | P1/H1 + C2 | J1 |
| J5 | Back rig pieces, if the lead wants him to turn his back as a pose (not in spec §4; optional) | — | C1 | J1–J4 |

### K. Seated and lying views for sleep (spec §12.8)

| # | Deliverable | Size | Method | Depends on |
|---|---|---|---|---|
| K1 | **Seated view**, nude base: front or slight three-quarter, the same scale; hips about 90°, knees bent, hands resting; head pieces reuse the front set | about 1936×2300 frame | P2 (posed proxy from the skeleton) → C3/C2 → CL | B1, I1 (depth), A1 |
| K2 | Seated outfit layers: canon (baggy jeans folded at the hip and knee, belt, boots, bandeau) and temp | as K1 | P1/H1 + C2 | K1 |
| K3 | **Lying view** for sleep (on his side or back, eyes closed, mouth slack: the anatomical neutral of §5.3), nude base | about 2903×1300 frame (landscape, same scale) | P2 → C2 → CL | B1, I1, D (closed lids) |
| K4 | Lying outfit layers (what he sleeps in is a look-state choice; both outfits are layered anyway) | as K3 | P1/H1 + C2 | K3 |
| K5 | Pieces for breathing and head motion in K1 and K3 (torso breath deformers, head, hair) | — | C1 + C2 | K1, K3 |

### L. Side walk art (spec §5.13, §12.8)

| # | Deliverable | Size | Method | Depends on |
|---|---|---|---|---|
| L1 | Walk-specific profile variants: heel-strike and toe-off foot (bare, sock, each boot), knee-bent leg in profile for each jeans (baggy cloth lag, hem drag), swinging-arm forearm and hand states | per piece, as I7 | P1 + C2 | I7 |
| L2 | A walk check: the skeleton drives I7 and L1 through one cycle with no gaps (browser sweep) | — | code | I7, L1, R5 |

### M. Rig file, atlas and checks (spec §4.9–4.10)

| # | Deliverable | Method | Depends on |
|---|---|---|---|
| M1 | `rig2/rig2.json`: pieces (atlas rect, mesh, up to 2 bone weights, depth, z slot, z-switch rules), bones (pivots, rest angles, depth lean from the side view, lengths), face block (D12), variants (channel, angle, hysteresis), maps (driving formulas), scales (face and body px/mm), md5 per page | A7 tools | all cut sets |
| M2 | Atlas pages: body pages at 2048² (estimate 2–3 pages for the front stack), one 2048² face page, ETC2 with an RGBA fallback; separate pages per view (side, back, seated, lying), loaded only when used | A7 | all cut sets |
| M3 | Checks: art match at P_art (within 1 level, pivots within 1 px); every hidden part present and transparent at rest; every joint bent to its carry with no gap; both outfits on the same bones with no skin poking through at any library pose; landmarks written; atlas fits the phone budget; per-item checker on every view; crispness bar | A6, A7, browser tests | M1, M2 |

### N. Review and owner material

| # | Deliverable | Method |
|---|---|---|
| N1 | R2 two-panel re-read pack on the picked, cleaned, clothed final (the same method as DP: fresh codes, decoys D1/D2/D4/D7, the same prompt, rules (a)–(c)) | as test 6, $0 |
| N2 | My recommendation on new views (lead call): one R2 two-panel read on a **clothed** sheet showing the new profile heads and three-quarter heads, before nude or explicit side, back, seated or lying art carries over. Those are new drawings of his face (DQ scope: art that changes the face). The back view shows no face, but stays under the same body unlock. | as N1 |
| N2b | The sleeping and lying faces (eyes closed, slack) count as expressions of the same face, not a redesign, and need no read of their own. Lead call. | — |
| N3 | Sheets for the owner: front stack (nude, temp, canon) at 1× and 2×; turnaround sheets; variant sheets; before/after against the final | C2 |

---

## 6. Dependencies, and what can start now

```
clean master RESULT ──► A5 crispness tool ──────────────┐
clean master metal ──► A3 metal kit ──┐                 │
A1 anchor table ──► A2 tattoos ───────┼─► B1 nude front (T5 head) ──► C body pieces ──► E canon outfit
A4 skin replays ──────────────────────┘        │                    └─► F temp outfit (from clean pixels)
A8 pod setup ──► G hand variants (left first)  │
                                               ├─► I side views ──► I7 side pieces ──► L walk
                                               ├─► J back view
                                               └─► K seated / lying
owner pick ──► clean variant face ──► N1 R2 re-read ──► head swap onto nude stacks; D4/D7/D12 final; H three-quarter faces
A7 cut tools (code, cloud) ──► M rig2.json, atlas, checks ◄── every cut set
```

**Can start right now, before the pick and before the clean master's RESULT:**
1. A1 (anchor table), A2 (tattoos), A4 (skin replays), A6 (checker) and A7 (cut tools, code only).
2. A8: pod setup and calibration on non-explicit pieces of his own art (backs of arms, palms, feet).
3. G1–G6 hand variants, left hand first. These are the first hand variants in the owner's order.
4. B1 nude front body on the T5 head (unlocked), with the silhouette fit. Explicit-region generation is done only in full-figure frames.
5. D2, D3, D5, D6, D8, D10 and D11 face hidden pieces, plus D7's neutral mouth from MA geometry.
6. The profile proxy for I1 and J1: silhouettes, rows and depths from A1. No art needed.

**Starts once the clean master's RESULT and metal are in:** A3, A5, C12, the CL finish on everything made so far, F (temp outfit cut), E7 and E8.

**Starts after the pick:**
- D4 (or both lid sets earlier), D7 rest, D9 rest, D12, D1 head swap;
- N1 R2 re-read, about 1–2 h at $0;
- then H1/H2 three-quarter faces, the final faces in I2/I4/J2/K, and the art-match test.

---

## 7. Parallel tracks (each workflow capped at 2 agents)

| Track | Work | Starts | Runs on | Rough time |
|---|---|---|---|---|
| **T1 Foundations** | A1, A2, A4, A6 | now | here, code | 0.5–1 day |
| **T2 Rig tools** | A7 (cut and unmix port, mesh and bone writers, rig2.json validator, joint-sweep and outfit-poke tests, atlas packer); works against a test cut of T8_E2 | now | **cloud session, code only**: no images of him go there | 1–1.5 days |
| **T3 Pod and hands** | A8 setup, then G1–G10, left hand first | now | pod (one pod; stop when idle) | setup 2–3 h; about 1–2 h per variant pair with checks |
| **T4 Nude front** | B1, then C body pieces with hidden paint | now (T5 head) | pod (P1) or hosted (H1), plus here for C2 and gates | 1–1.5 days |
| **T5 Face** | D hidden pieces now; D4/D7/D12 after the pick; N1 read | now / after the pick | here, code | 1 day plus the read |
| **T6 Outfits** | E (canon) after B1; F (temp) after the clean master and B1 | after T4's B1 draft | pod or hosted plus code | 1–1.5 days |
| **T7 Views** | I side (proxy now; art after B1), J back, then H three-quarter faces after the pick and N2 | after B1 | pod (second pod in parallel with T3) | 2–3 days |
| **T8 Poses** | K seated and lying, L walk | after I | pod plus code | 1.5–2 days |
| **T9 Assemble** | M rig2.json, atlas, checks; sheets (N3) | as cut sets land | here, plus the cloud for code | ongoing |

At most 3–4 workflows at a time is realistic with 2.0 GB of disk. Pods carry the heavy files.

---

## 8. Spend estimate (to be capped per workflow)

- **Venice (hosted edits, if used as the main or fallback route):**
  - nude front about $1–3;
  - each garment layer about $0.3–1;
  - feet and socks about $1;
  - side and back views about $2–5 (the old turnaround spent about $1.7 on three clothed views);
  - total about **$8–20**.
  - Suggested caps: $5 per workflow, $30 for the whole pass. The $25 floor always holds.
- **Pods:**
  - setup plus hands about 6–10 h;
  - nude front and body pieces about 4–6 h;
  - views about 8–12 h;
  - poses and walk about 6–10 h;
  - total about **24–38 pod-hours ≈ $65–100** at $2.69/h, spread over 1–2 pods.
  - The optional style adapter (P3) adds about 3 h.
  - Pods stop whenever a track waits on review.
- R2 reads, reviewers and code: $0.

---

## 9. Risks and open questions

**For the lead:**
1. The **unfastened jeans** state. OUTFIT_SPEC §3.6 says the belt stays buckled across the waistband; DZ-A says unfastening unbuckles the belt first. The spec's own text conflicts.
2. **Whether new face views need their own R2 read (N2).** My recommendation is yes, one clothed two-panel read covering the profile and three-quarter heads.
3. **Body ink weight.** It is 1.215× thicker than the head's since T5. Unify it in the canon pass (one weight at body scale), or keep it as is to stay faithful?
4. **Atlas over budget.** Possibly 2–3 body pages for the front alone. Load only the worn outfit's pages, or accept a third page?
5. **Genital piece.** The spec doesn't list one. Recommendation: it rides the pelvis piece, with no separate secondary motion.
6. **Back rig pieces (J5)** are not in the spec. Paint them only if a turned-back pose is wanted.
7. **Barefoot height.** Feet sit at the inner sole and the figure stays where it is (body2d's call). Confirm it for the new body.
8. **Tee impression on the temp outfit (F3).** Optional.

**For the owner (asked through the lead, words only):**
1. **The rose** (left pec, vine to the shoulder), **the heart**, **the tongue piercing** and the **nipple barbells** have only ever been described in words. A code-drawn draft of each should go to the owner early, before it is stamped on every view.
2. What he sleeps in (lying and seated views): the canon outfit, the temp outfit or less. Both outfits are layered anyway, so this is a look-state default, not extra art.

**Technical:**
- New views are the biggest risk. Old generated views drifted 12–60 px and the profiles didn't mirror. Mitigations:
  - proxy-guided generation;
  - registration to the front's rows;
  - his-left body derived by mirror;
  - the mirror-consistency gate (I8);
  - fix by mask, never by re-roll of the whole frame.
- Model-made fabric comes out soft, so every garment goes through C2 re-ink and CL.
- Hands need structural guidance; text alone has never worked.
- A model may draw the wrong anatomy or drift the face (old nude tries):
  - paste his head;
  - mask to the body;
  - pick candidates by checkers (anatomy and likeness);
  - never pick by an age read.
- Assets go stale when a base changes (it has happened twice). Key every piece to its base file's md5, and store edits as code procedures where possible.
- Disk: 2.0 GB free. Keep pod outputs on the pod and pull only picked finals; scratch goes in `/dev/shm`.
