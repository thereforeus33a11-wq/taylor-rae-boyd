# Canon pass: plan (10 Dec 2026)

Wardrobe v2 merged (DECISIONS EZ); pod cap $185 (raised to $215, FM).

How the canon pass makes Taylor's final art: a full-skin nude base with every outfit as separate layers on top, in front, side and back views, cut into rig-ready pieces with the hidden parts painted. It follows the work order in `rig2/ARTICULATION_SPEC.md` §4, plus §12 (three-quarter face rigs, seated and lying sleep views, side walk art, hand variants in order) and §13 (left-handed; the E2 + MB rest face).

Built from `canon/STUDY.md` (what each piece is, its size, its dependencies) and `canon/TOOLS.md` (which tool makes it). Piece numbers (A1–N3) are STUDY's. `S` = `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad`. "His left" is his anatomical left, the image's right in the front view.

No image call was made, no pod was started, $0 was spent and no reference file was opened to write this plan.

---

## 0. Short answer

- **The eye/mouth pick is already made.** The owner chose **E2 eyes + MB mouth** (DECISIONS EN, spec §13.4). So nothing waits on the pick any more. What still gates the face is:
  - the **clean master** (`S/clean`, running): its RESULT sets the crispness finish and the metal rebuilds, and its cleaned E2_MB is the final face;
  - **test 8** (pre-registered in EN) on the cleaned look. **R2 test 7 has already passed both panels on `final_E2_MB.png` (DECISIONS EO)**, so the picked head and its skin (the T8 belly depth, flush and freckles) are unlocked now and are the nude base's starting point. T5 is used only for the pilot.
- **Almost everything can start now:** the foundations, the rig tools, pod bring-up and the pilot, the nude front body (on `final_E2_MB`, unlocked by test 7), all face pieces in code, the canon outfit's hard parts, the hand variants, and the proxy body for the new views.
- **Tools:** new art pods do the heavy painting, code does every hard and small part (metal, tattoos, eyes, mouth, lines, cuts, rig file), and Venice is a cheap clothed-only side tool. A one-hour pilot on his own art picks the pod tools before any track commits.
- **Consistency** comes from one anchor table (the front owns every row), a posable proxy body fitted to his numbers for every new view, approved parts pasted and never redrawn, his-left body mirrored from his-right, and code checkers on every piece.
- **Time (corrected in review):** the hour marks in §6.3 are a **best case**, not a forecast. STUDY §7's per-track estimates (nude front and body pieces 1–1.5 days, outfits 1–1.5 days, rig tools 1–1.5 days, face 1 day, all running side by side) and the first pod setup (STUDY guessed 2–3 h; W2 measured 10.6 min on pod A and 6.8 min on pod B) put the front canon set (nude base, body and face pieces, both outfits, rig file, all §4.10 checks) at **about 1–2 days of wall time**, roughly 12–16 h only if the pilot is clean on the first try and no piece needs a third fix round. The rest (side, back, three-quarter heads, sleep views, walk, all hand variants) at **about 3–5 days more** (STUDY: views 2–3 days, poses 1.5–2 days after the side view, plus test 9). New views are the main risk. No check is cut to make either.
- **Spend:** Venice about $5–15 expected, hard cap $30 for the whole pass, $5 per workflow, live floor $25.30 before every call. Pods about 45–72 hours (about $121–194, about $133–213 with idle), hard cap $215 (EZ 1, FM).

---

## 1. Rules this plan keeps

1. **Nude and explicit art** only of this body as in T5 (8 heads, his face, his curvy adult figure), under R2 (DQ), and of `final_E2_MB.png` as tested (EO: full figure; E1, MA and the other combos are not covered).
   - Each changed face or skin is its own look and needs its own R2 two-panel read before the nude path carries over to it: test 7 (picked E2_MB, **passed**, EO), test 8 (cleaned E2_MB), and test 9 below (new face views).
   - A look that fails is not re-read, not nudged and not searched for a minimum change. The nude path for it stays held and the lead goes to the owner (EN).
   - No headless explicit close-ups. Every image-model call whose mask touches the explicit zone (genitals, pubic area, and the nude seat in side and back views) uses a full-figure frame with his head in it, at every resolution. No generative zoomed or tiled refine is run on that zone: its 2× detail comes from the non-generative restore run on the whole frame, plus code ink. A reviewer gets a zoom only beside the full figure in the same image.
   - No sexual art in school-uniform styling (also in every negative prompt). No age number in any image, prompt or reviewer brief: the wording is "adult man". Nothing sexual involving minors, ever.
   - Candidates are never picked by an age read.
2. **Inputs:** only his own art (T5, T8 finals, the clean master, and canon-pass art once approved) and the owner's clothed front `S/new_body/user_front_clothed_51489.png`. Never any file on the excluded list, which every track brief repeats in full: never open `S/new_body_refs`, `S/detail_refs`, `S/owner_expr_refs`, `refs_excluded`, `refs_drive`, `nipref`, `taylor/nip`, any path with `cb07da2d`, anything under `/root/.claude/uploads`, files named `adult_cues*`, `adult_femme*`, `fly_half*`, `fire2*`, `nude_*`, or `venice_help/turnaround/final` (the quarantined and old-body files included). No old-body art is an input either. Owner references are words only: the outfit, the 正 tally, the rose and the heart are drawn from their written specs. The style adapter takes crops of his own skin and ink only.
3. **Paste, never redraw:** no model redraws his head, eyes, mouth, piercings, metal, tattoos or the tally. Those are pasted or drawn in code.
4. **Spec §4.1:** cut from the nude base and dress on top; paint past every joint; at rest the stack equals the picked final within 1 level; face at 2×, body at 1×; every piece records pivot, depth, z-order, z-switches and rest angles; look facts from the art.
5. **Look facts settled:** nose hoop on his **right** nostril (AUDIT §1; the art wins over DC's "left"); brow stud above his left brow; lobe hoops both sides plus a ball where the left hoop goes through; fangs, no lip metal; navel top ball plus ring with a bead; tongue barbell; nipple barbells (nude only); rose with a leafy vine on his left pec to the shoulder; one crescent swoosh on each hip; heart outline above the pubic hair; 正 tally on the upper outer-front of his left thigh (12 inked marks plus washable marker marks); black finger- and toenails; dark underarm and pubic hair; flat chest with soft pecs; wide hips, thick thighs touching at rest, a soft belly. Left-handed.
6. **Writes:** only under `S/canon`. Cloud sessions get code-only work: no images of him, no keys, nothing nude.
7. **Pods:** the pod key file is never printed; file and command access only through `/home/user/kyoko-agent/taylor/voice_pod/podio.py` (the repo copy; there is none under `S/taylor`). Create, start and stop go through the pod API with the same key, never echoed. Never touch pod 2xflndcnslwqgy, volume pzgwdzite9 or xtwd3p8rp74p0b. Stop pods when idle. On any pod that mounts `/workspace`, every podio remote path is under `/root/art`, because podio's upload runs `rm -rf <remote>.parts` beside the target.

---

## 2. Lead calls this plan takes as defaults

These were the open questions in STUDY §9. Each is a default the work follows unless the lead says otherwise.

| # | Question | Default | Why |
|---|---|---|---|
| L1 | Do new face views (profiles, three-quarter heads, back of head) need their own R2 read? | **Yes: test 9**, one two-panel read on a clothed sheet of the frozen new heads, before any nude side, back, seated or lying art uses them. | They are new drawings of his face (DQ scope). Both studies recommend it. The sleeping face (closed lids, slack mouth) is an expression of an approved face and needs no read of its own. |
| L2 | Unfastened jeans: belt buckled or open? | **DZ-A: unfastening unbuckles the belt first; it hangs open.** | DZ-A is the lead's later recorded call. OUTFIT_SPEC §3.6's "belt stays buckled" line is stale; the lead fixes that text. |
| L3 | One ink weight for body and head? | **Follow the clean master's RESULT.** If it regenerates one outline weight, the canon pass matches it everywhere. | Keeps one bar. |
| L4 | Atlas over budget | **Two body pages for the front, plus one page per outfit, loaded only while worn**; the face on one page; each other view on its own pages, loaded only when used. **Wardrobe v2 (EZ):** M2 atlas pages: one 2048² page **per garment** (not per outfit), loaded only while that garment is worn; M3 checks each page's fill (75% at most, else a second 2048×1024 page for that garment's variant ends) and the worst mix against the phone budget. | Spec §6.2 already swaps outfit pages on dressing. |
| L5 | Genitals: own piece? | **Their own soft piece** (`genital`, driven by `pelvis`, with its states and secondary motion) in the `pelvis` band at sub-z 0.5, over the pelvis skin and under the jeans' front panel, carrying the explicit-zone mask; while jeans are on and zipped every state and motion stays inside the front panel's alpha (§3.2 C row). | Changed by BODY_LIFE_SPEC A11 and WARDROBE_V2 §3.2 (DECISIONS FG); the first default was "part of the pelvis piece, no secondary motion". |
| L6 | Back-view rig pieces (J5) | **Not now.** The back view is painted and layered, but not cut for posing. | Not in the spec; saves about a day. |
| L7 | Barefoot height | Feet at the inner-sole height, figure kept where it is (body2d's call). The skeleton's floor line moves with footwear. | As before. |
| L8 | Underwear | **None** (OUTFIT_SPEC §4). | Spec. |
| L9 | Tee impression (F3) | **Later**, after the front set ships. | Optional. |

---

## 3. Deliverables and acceptance checks

### 3.1 Checks every piece passes

**Identity**
- At rest the composed stack matches the clean E2_MB 1× within 1 level per channel (2× for the face page), pivots within 1 px (spec §4.10.1). Until the clean master lands, the reference is `final_E2_MB.png`.
- Approved parts (head, hands, metal, tattoos) are byte-identical to their approved sources or drawn by the same code; diff = 0 outside each edited mask.
- Body proportions: 8.0 heads (±0.05); per-row widths within 1% of T5's `tall5/measure.json` (the T0 width-fit bar) for bare rows and for every clothed composite. Those widths were measured over the temp clothes, so the nude body under clothed rows is checked the other way: it lies inside the clothed outline minus the fabric (B row), never stretched out to the clothed width.
- Independent likeness reviewer: the new art reads as the same character as the front, judged side by side with it.

**Crispness** (the bar `clean/JUDGE.md` fixes; until it exists, the provisional bar from AUDIT and the trials; every piece is re-checked by code when JUDGE lands)
- Line work and metal edges σ ≤ 0.35 px in 1× units.
- No invented structure: new-edge share under 1%.
- Large regions ΔE00 under 2 against a ring of his own neighbouring skin or fabric.
- One outline weight (L3). Fabric shows no smear. Metal is always code geometry.

**Consistency across views and layers** (measured by code against anchor table v2, A1)
- Key rows (crown, eye line, chin, shoulder tops, armpit, pec line, navel, hip swooshes, crotch, knee, ankle, sole) within ±3 px of the front's rows after registration, in every view.
- Back view widths within 1–4 px per row of the front's.
- Mirror gate (I8): seat apex, elbow, wrist, hand, bulge, choker row and boot collar within ±3 px between his right and left profiles (the old turnaround was 30–60 px off).
- Per-item checker (A6) on every view: each piercing, stud, spike, tattoo and tally mark present, on the right side, right colour, size within ±10%, centre within ±1 px of its anchor at 1×; no extra items.
- Every outfit layer rides the same bones as the body; no skin pokes through at any library pose.

**Rig-readiness** (spec §4.10, all six): art match at P_art; every hidden part present and fully transparent at rest; every joint swept to its carry with no gap (browser sweep); both outfits on the same bones with no poke-through; every R and E landmark of §2.2 re-measured and written; atlas within the phone budget.

**R2:** listed per deliverable below and in §5.

### 3.2 The list

Piece numbers and sizes are STUDY §5's. "Front set" marks what ships in the first wave (about 1–2 days; §0).

| Group | Pieces | Front set? | Extra acceptance beyond §3.1 | R2 that applies |
|---|---|---|---|---|
| **A Foundations** | A1 anchor table v2 (rows, pivots, rest angles, every small item, per-view frames, depths); A2 tattoos as code (rose and vine, hip swooshes ×2, heart, 正 tally with the marker overlay); A3 metal kit v2 (every piercing incl. tongue and nipple barbells, choker, cuffs, both buckles, canon studs); A4 skin replays (freckles, flush, belly depth); A5 crispness finish tool; A6 per-item checker v2; A7 rig2 cut tools; A8 pod setup | yes | A1: rows reproduce the T5/final within 1 px; A2/A3: owner look-over O1 before stamping on any view; A6 tuned on the finals (0 false alarms) and on known-bad outputs (catches all) | none (code) |
| **B Nude front** | B1 full nude front, 1× and 2× master; B2 fly-open check (B1 reads right inside the unfastened V) | yes | Anatomy reviewer: male anatomy, correct and centred, moderate to match the clothed bulge; silhouette within the temp clothes' outline minus fabric (skinny jeans hug the leg); feet: 5 toes, black nails | Built on `final_E2_MB` head and skin (unlocked by test 7, EO). The cleaned head and skin go on only after test 8. |
| **C Body pieces** | C1–C13: ribcage and chest, belly (with the 4 breath maps), pelvis (genitals ride it, L5), clavicle and shoulder caps ×2, upper arms ×2, forearms ×2, hands ×2 (palm/back, thumb ×3, fingers 4×3, nails bare and polished), thighs ×2, knee–shin–calf ×2, bare feet ×2 with toe pieces, neck, head carriers (ears, undercut cap, hair masses and strands), fold and fade-in maps. C11 bare toenails painted under a separate black-polish overlay ×10 (front set), as the hands already are. Every C piece carries its band (`group`) and z slot per WARDROBE_V2 §3.2, and is always drawn: the back hair masses and chains in `hairBack` (bottom of the front view; over the neck, choker, straps and tee in the back view); the clavicle and shoulder caps in `torso` at sub-z 0, under the straps and the tee body; each upper arm's span past its shoulder joint as its own clip in `torso` at sub-z 0.5 (`split`), so it is never over a strap, the bandeau or the tee; every limb piece's span past its proximal joint recorded as its own id (`.ov`) for the piece-id pass; the pelvis skin in `pelvis` at sub-z 0, under the jeans' front panel; **L5 changes** (BODY_LIFE_SPEC A11): the genitals are their own soft piece (`genital`, driven by `pelvis`, with its states and secondary motion) in `pelvis` at sub-z 0.5, and while jeans are on and zipped every state and motion stays inside the front panel's alpha. The validator refuses a C piece with no band. The pelvis piece and the genital piece carry the genital and buttock mask for the explicit-zone check (WARDROBE_V2 §4.2). | yes | Recomposite gate: max 1 level, 0 px off by 2+; every hidden part painted past its joint and transparent at rest | as B |
| **D Face at 2×** | D1 head skin; D2 brows; D3 eyeballs, irises, catchlights; D4 lids to closed (E2); D5 cheeks; D6 nose with the hoop pinned; D7 lips (neutral painted, MB smirk as habit tone over it); D8 mouth interior with teeth, fangs, tongue and tongue barbell; D9 jaw and chin; D10 skin maps; D11 physiology; D12 face anchors and P_art | yes | Art match on the face page within 1 level at P_art; lids close fully with no gap; eye and lip landmarks within 1 px of the clean master | D1 head on nude stacks: the picked head now (test 7 passed); the cleaned head after test 8 |
| **E Canon outfit, front** | E1 socks ×2; E2 platform boots ×2 (plus turned-out feet in G15); E3 baggy jeans, fastened and unfastened (L2), rips as holes, cut into waistband, front panel and leg tubes (below), fold maps, knee-bent leg; E4 studded belt (on, unbuckled hanging open, off) and buckle pendulum; E5 bandeau (plus side gathers); E6 straps ×2; E7 choker; E8 cuffs ×2. E3 leg-end cut row per leg at about y 2080, just below the knee-bent variant's lower edge (fit to G16/F8). `jb_legs` runs from the hip to the cut row in every state. Every baggy leg end but the tucked one is cut or painted from the cut row and split into a front half (leg band sub-z 5) and a back half (sub-z −0.5, under the skin), and the back half's span hidden behind the foot or boot is painted. E3 is cut into waistband, **front panel** (the denim from under the waistband, side seam to side seam, down to the crotch row; below it only the pelvis piece's alpha and the genital piece's envelope, all states at their motion caps, each dilated by the seam margin, inside the jeans silhouette, down to their lowest row, as a CUT copy of the leg tubes' denim; in the `waist` band over the pelvis and genital pieces; every vertex carrying the pelvis piece's own weights at that point and bound to the same soft triangles; holes around the rips that reach it, by the drift margin, the rips staying in the tubes and the pelvis piece trimmed inside each hole while the jeans are on; the open-fly V its only window; seat panel in J) and leg tubes, not waistband and leg tubes only. Every garment part carries a hand-written cover list (WARDROBE_V2 §3.2). E3 over-platform leg ends (front halves CUT; back halves' hidden spans POD-FILL + PAINT, about 260×400 each; front set); inside-of-the-jeans back panel per leg tube (code fill drawn at draw time, no atlas texture, front set); E3c pooled hems with no shoes ×2, about 320×790 each (POD-FILL + PAINT, **front set**; stopgap E3c0, E3's over-boot ends moved up to the bare-foot floor line and clipped, code, if E3c is late); E3d baggy loops as code geometry owned by the jeans (2 front, 5 back; front set); E3e `jb_waist_low` offset `[0,10]` while no belt is buckled, with every `waist`-band part of the jeans (front and seat panels, fly shut and open, loops, hanging belt), and every hidden overlap under the waistband (hip overlap, leg tube tops, panel tops, fly top) stopping at least 10 px below its top row (front set); E4a studded belt on the skinny path, buckled and hanging (front set); E3b over-ankle-boot leg ends ×2, about 260×770, WARP of E3 + fill of the hem bottom, plus the back halves' hidden spans, front set; E3a tucked leg ends ×2, about 260×330 (y 2080–2410), variant wave. E4: no loops drawn in the belt layer. E6: strap ends extended 45 px under the bandeau's top edge, front and back, the last 45 px skinned to the bandeau mesh's top edge (code); straps drawn under the bandeau. E8: each cuff is drawn in its hand's band over the hand skin, carried by the forearm bone. | yes (E3 knee-bent leg, E5 gathers and E3a may slip to the variant wave; E3b, E3c, the front panel and the hems' hidden back halves may not; E3c0 stands in for E3c if it is late) | Matches OUTFIT_SPEC numbers within 5 px (waistband rows, belt rows, bandeau rows, strap x); the tally shows 2–3 strokes through the left upper slit; studs every 130 px; fabric meets the crispness bar; the leg tube and every leg end meet at the cut row with a clean 3 px seam; so do the front panel's lower edge and rip-hole edges over the tube, and the thigh switch row, across the pose sweep with the cloth on; the inside panel shows in every rip window that moves past the skin outline | none (clothed) |
| **F Temp outfit, front** | F1 tee; F2 bunched sleeve and hem ride-up; F4 skinny jeans closed; F5 jeans below the boot collars; F6 plain belt and black buckle; F7 ankle boots; F8 knee-bent leg; F4 cut into waistband, front panel (as E3's: side seam to side seam to the crotch row, below it only the dilated pelvis and genital alpha down to their lowest row, a CUT copy, the pelvis piece's weights; no rips, so no holes) and leg tubes; F4a skinny unfastened (full-figure frame, never hosted, look md5; variant wave); F4b skinny loops as code geometry, counted from the clean master (front set); F4c the skinny waistband strip under F6, about 600×110, POD-FILL + PAINT (front set); F5 drawn to visible quality with a finished hem resting on the ankle (front set); F6 kept as cut for plain belt on skinny buckled, with the belt painted under each F4 loop; F6a plain belt as code geometry for the three new states only (skinny hanging, baggy buckled, baggy hanging), fill sampled from F6 (front set); F7a ankle boot inner lining ×2, PAINT (front set). | yes (F2 and F8 may slip to the variant wave) | Cut and re-unmixed against B1: the temp outfit over B1 reproduces the clean master within 1 level | none |
| **G Variants** | G1–G17 in the owner's order, **his left hand first**: hand on hip, fist (back view and side view, spec §4.6), palm up, pinch, pointing aside (plus pointing angled toward the viewer, the foreshortened hand of spec §4.6), curled fingers, interlaced overhead, back of hand over face, edge-on, hooking/thumb-hooked/fingertips-on-neck/flat on chest, forearm end-on, upper arm front and inner, arm toward the viewer, head down and head back, feet turned out and rolled (G15: turned out about 30° and 60°, and rolled, per foot, for every footwear state: platform boot (E2), ankle boot with F7a (WARP of F7 + PAINT), sock (POD-FILL + PAINT), bare foot with toe pieces and C11 bare nails and polish overlay (POD-FILL + PAINT, never hosted); 18 new pieces, about 0.83 MP, 4–6 h, 1.5–2.5 pod-h, front set), knee-bent jeans legs, bunched sleeve and bandeau gathers | G1–G4 in the first day; the rest with the later views (§0) | Anatomy reviewer (5 fingers, joints bend the right way, thumb on the right side); switch angle and hysteresis recorded; cuff and nail layers ride each; every contact and view variant (G1, G7, G8, G10, G11, G14, arms crossed, self-hug, arm behind the torso, thigh crossed or lifted) records its z-switch per WARDROBE_V2 §3.2 (id, the pieces it moves, band, sub-z, `when`, and `below` or `except` where it has one); the thigh switch moves every piece of that leg below its switch row (at or below the lowest row of the leg's overlap past the hip joint, in the thigh bone's frame), drawn twice with complementary clips, the part below at `waist` sub-z 3.5 + (home sub-z + 1)/100 (over the front panel and fly, under the belt and its hanging ends, the loops and `torsoTop`), the tube top and hip overlap staying under `waist`; in the front view hip flexion stops at the cut's carry (about 45–50°), past it the seated view, and no switched piece rises above the switch ceiling (20 px below the lowest edge of the waistband, belt band, buckle box and loops); G8 and hand to mouth move the arm band with the hand band; the forearm folded in front of its own upper arm (G11 hand to mouth; hand to the same shoulder or neck, G10) moves to its arm band's sub-z 2, over its own tee sleeve, its span past the elbow (`.ov`) staying at sub-z 0 under the sleeve (`except: "ov"`); the hooked thumb, hooked finger and hem-hooking pieces are cut to sit under the waistband, strap and hem | G8 shows the face: its face part uses approved face pieces only. **G14 (head down, head back) is a new drawing of his face (top-of-head and under-chin views), so its heads are frozen and go into test 9 like H and I2/I4** before any undressed state uses them |
| **H Three-quarter heads** | H1 his left, H2 his right (fringe side), full face piece sets at about 37°; H3 the drawing caps lifted in limits.json once they pass | no | Blind likeness lineup (§5.3); MB smirk still reads smug or confident in a blind vibe read; metal stamped by anchor depth | **test 9** before any nude stack uses them |
| **I Side views** | I1 nude body his right; I2 profile head his right; I3 nude body his left (mirrored body, asymmetric items repainted); I4 profile head his left (painted, hair isn't mirrorable); I5 canon outfit in profile ×2; I6 temp outfit in profile ×2; I7 side rig pieces for walking; I8 mirror gate; I5/I6 per side: E3 ends with hidden back halves, E3a–E3c, panels, front and seat panels, E4a, F6a paths, F4a's edge (full-figure frame with his head in it, never hosted, only after that view's heads pass test 9, look md5), F4c, F5, loops, strap ends. His-left leg ends by WARP mirror of his right (no rips below the knee); belts, buckle side and fly edge repainted on true sides. Far-leg band under `pelvis`; near-leg band over `pelvis` and `torso`, under `waist`. Hours: his right 5–7 h, 3–4.5 pod-h; his left 2–3 h, 1–2 pod-h. | no | Mirror gate (I8); rows within ±3 px; anatomy reviewer on the nude profiles (full figure); seat not enlarged against the front's hip width | nude profiles: after test 9 (heads), on test-7 skin (or test-8 skin once passed). Since every explicit-zone call needs his head in the frame, **no nude side art is generated before test 9 passes**: until then the side views are clothed only |
| **J Back view** | J1 nude back; J2 back of head (left ear ball black, not silver); J3 canon outfit back (X straps, back pockets with the phone fade on his right pocket); J4 temp outfit back. J5 skipped (L6). J3/J4: E3 ends, E3a–E3c back halves with hidden spans, panels, seat panels (down to the pelvis piece's lowest alpha row, below the buttocks' lower fold, bound to the seat soft regions), E4a, F6a paths, 5 baggy loops and the skinny loops (code), the lower strap's hidden span at the X (straps cross at about y 640, above the band at y 780). Band order per WARDROBE_V2 §3.2 (back view): `hairBack` over the neck, choker, straps' X and tee; belt and loops over the seat panel; arms and hands on top, a hand on the front of the hip under `pelvis`. 5–7 h, 3–4.5 pod-h. | no | Widths within 1–4 px per row; anatomy reviewer (correct male anatomy, the old 8/8 failure); no face shown | J1 nude: after test 9 covers the back-of-head drawing (no nude back generated before it); skin per test 7/8 |
| **K Sleep views** | K1 seated nude base; K2 seated outfit layers (canon and temp); K3 lying nude base (eyes closed, mouth slack); K4 lying outfit layers; K5 breath and head-motion pieces; K2/K4 each: belt paths (2 belts × 2 jeans × buckled and hanging), hem states (over platform, tucked, over ankle, pooled; each leg), fly open for both jeans (full-figure frame, never hosted, after test 9, look md5), and a sheet from hips to knees (about 0.3–0.4 MP, its own `sheet` band over `pelvis`, `waist` and both legs, under `torsoTop`, arms and hands; POD-FILL + PAINT over that view's clothed composite, never over a nude base), drawn while he is asleep and undressed below the waist (no jeans, or fly open). Each 6–8 h, 3–5 pod-h. | no | Same scale and px/mm as the front; head pieces reused from approved sets; anatomy reviewer | heads from approved sets only; no new read (L1) |
| **L Walk** | L1 walk variants (heel-strike and toe-off feet for bare, sock and each boot; knee-bent profile legs for both jeans; swinging-arm states); L2 a full walk cycle sweep with no gaps | no | L2 passes in the browser | none beyond I |
| **M Rig file** | M1 `rig2.json`; M2 atlas pages; M3 the §4.10 checks; M4 (optional) re-cut iris sprites for live sight on the old-rig path; M2 atlas pages: one 2048² page **per garment** (not per outfit), loaded only while that garment is worn; M3 checks each page's fill (75% at most, else a second 2048×1024 page for that garment's variant ends) and the worst mix against the phone budget. M1 `layers` block v2 per view (bands incl. `hairBack`, `waist`, `torsoTop` and, in K, `sheet`; `body`, per-band `order`, `group`/`z`/`zSwitch` (with `id`, `below` and `except`)/`split`/`offset`/`offsetWhen`/`window`/`holes`/`weights`/`bone`/`skinEnd`/`clipWhen` per part, a hand-written cover list (`covers`, `cover` with `onlyIn` contacts and conditional plain groups `{ids, while}`, which may never name skin the part covers) per garment part, `.ov` ids for joint-overlap spans, `when` with all/any/none, option parts, sole heights, `under` as status and look md5 only, `waist_skin` locked) plus the merged `layers.all` block (present or passed only if so in every view the body can show). | front part in the front set | §3.1 rig-readiness | none |
| **N Reviews and sheets** | N1 test 8 pack (test 7 passed, EO); N2 test 9 pack; N3 owner sheets (§5.5) | as they fall due | packs built exactly by the DP/EN method | — |

---

## 4. Method per deliverable

### 4.1 The methods (plain names; the tools are in TOOLS §2.2–§3)

| Name | What it is |
|---|---|
| **CUT** | Code cut: label map, soft-edge unmix, recomposite gate, atlas pack (body2d tools ported to the new frame) |
| **PAINT** | Code paint: fills fitted to his skin, spline ink in his line colours, geometry metal, vector tattoos, fold and fade maps, skin replays, hidden paint by extension (circle and ellipse fits for eyes, normalized-convolution colour fields, limb cross-sections swept past the pivot, splines continued) |
| **WARP** | Code transform: register to the front's rows, per-row width fit, mirror, small pose warps |
| **POD-FILL** | Masked inpainting on Pod A with the anime painting model, guided by line art drawn from his own contours, depth from the proxy body, and a style adapter fed only crops of his own skin and ink. Seeded, 8 candidates per mask. Context is the full figure (always, for the explicit zone) or a crop at least 1.5× the mask elsewhere. Denoise 0.55–0.8 for new skin; 0.25–0.35 for the 2× refine (never a cropped generative refine on the explicit zone) |
| **POD-VIEW** | New view on Pod B: the posable proxy body (an open 3D base mesh fitted to his numbers, posed in headless Blender) rendered orthographic at the front's rows as depth, normal and silhouette; the masked-edit model's new-angle adapter turns his front into that view; then a POD-FILL refine at 2× |
| **LAYER-DRAFT** | The layer-split tool on Pod A: one picture of him into semantic layers with occluded parts filled. A draft and a guide only; final pixels come from CUT and PAINT |
| **HOSTED** | Venice edit, clothed only, treated as a mask edit by hand: full figure in, register, keep only our mask plus 2 px, paste the head and hands back, fit rows. Never for eyes, mouth, head, metal or tattoos. One private (Venice-run) model is the last-resort nude fallback for B1 only |
| **FINISH** | The clean master's winning recipe as a tool (A5): restore within 2–3 px of strong edges, soft-restore flat paint, code metal, regenerated grain and outline |
| **GATES** | Code checks of §3.1, then independent reviewers (up to 3 fix rounds), then R2 where it applies |

### 4.2 Per deliverable

| Piece | Method (primary → fallback) | Inputs, masks, controls | Candidates and how picked |
|---|---|---|---|
| A1 anchor table | PAINT (measure) | final_E2_MB now; re-measured on the clean master when it lands (rows must not move; face landmarks re-measured) | one, checked against `tall5/measure.json` |
| A2 tattoos | PAINT from the written specs | A1 anchors; vector strokes; front, side and back projections from the proxy's surface | one draft each → owner O1 → stamp |
| A3 metal kit | PAINT geometry, reusing the clean master's rebuilds | clean master metal geometry; tongue barbell designed from words; nipple barbells from the existing recipe | one each → owner O1 for tongue, nipple barbells |
| A4–A6 | PAINT | the T8 build scripts; the clean master's measure code | unit tests on the finals |
| A7 rig tools | code, in cloud sessions | spec §4.9–4.10; the R0–R2 interfaces in `S/rig2_build`; synthetic test shapes only | tests pass |
| A8 pod setup | two new pods (§6.1), one setup script per role | weights fetched by the pods themselves | the pilot (§4.3) |
| B1 nude front | POD-FILL → fallback the second anime model on Pod A, or the masked-edit model for the non-explicit areas (chest, legs, feet) → last resort HOSTED on the private model | `final_E2_MB` pixels (head and skin unlocked by test 7, EO; T5 for the pilot only); mask = everything under the temp clothes plus the bare feet; line control from his outer contour and the skin contours of `final_E2_MB` that exist; depth from the proxy fitted to his widths; style adapter on his own skin crops; prompt plain tags with "adult man, male", negatives including child-related and school-uniform tags, "female, breasts", extra piercings, tattoos | 8 seeded per region and method; code numbers rank them (σ, ΔE, IoU, rows); the top 3 go to two independent reviewers (anatomy; likeness and style) shown full figures; candidates are made at the working resolution the pilot picks (the same seed at a different size gives a different picture, so a pick is never "redone" at another size; it is refined in place with the low-denoise refine and the explicit-zone rule above); then PAINT for tattoos (A2), navel and nipple metal (A3), nails, hair edges, outline; WARP row fit; FINISH |
| B2 fly-open check | GATES | B1 under the unfastened E3 | reviewer |
| C1–C12 body pieces | LAYER-DRAFT on the B1 front for a first split and filled hidden parts → CUT at full size → PAINT extension for overlaps, armpits, inner thighs, under the choker → POD-FILL for the backs of arms, palms, toe undersides | B1; proxy limb renders for depth; spec §4.5 joint table | per hidden region 4–8 candidates, ranked by code, reviewed by the anatomy reviewer |
| C13 maps | PAINT | C1–C12 | code checks |
| D1–D12 face | PAINT only (no model has kept his eyes). POD-FILL at 2× only for soft organic shading inside the mouth or lid skin, under code-drawn line control, then re-ink | clean master head at 2× (the uncleaned E2_MB until it lands, then re-run, since every step is code); D7 neutral from MA geometry, MB smirk as habit tone; D8 fangs cut from the MB pixels | code checks; one independent fidelity reviewer; up to 3 fix rounds |
| E canon outfit | code silhouettes from OUTFIT_SPEC numbers + PAINT for the hard parts (studs, buckle, prong, rivets, laces, bow, tread, 17 px straps, rip windows as alpha holes, fray threads, stitching) + POD-FILL fabric inside each silhouette over B1 → alpha by unmixing against the known base → FINISH. Fallback: the masked-edit model making the garment as its own transparent layer, then HOSTED inside the mask | B1; OUTFIT_SPEC text only (the owner's outfit picture is never an input); A2 tally under the slit | 8 per garment; ranked on crispness and new-structure share; reviewer for "reads as the spec" |
| F temp outfit | CUT from the clean master, re-unmixed against B1; POD-FILL for F2, F5, F8 | clean master; B1 | recomposite gate |
| G hand variants | proxy hand posed in Blender → depth, normal, contour at his hand scale → POD-FILL with depth and line control and the adapter on his own hand crop → PAINT nails (black), cuffs, ink, knuckle flush. Fallback: the masked-edit model with his hand crop as reference and a code pose guide; then HOSTED on a clothed hand crop | his clean-master hands; left hand first | 8 per variant; anatomy reviewer; up to 3 fix rounds |
| H three-quarter heads | POD-VIEW with a fitted head proxy at about 37° (draft also from the multi-angle adapter) for head mass, hair and ear placement → PAINT repaints eyes, lids, mouth and fangs from his front pieces warped by the face depth map → PAINT metal → FINISH | the clean head at 2×; A1 depths (provisional until I1) | 8 drafts; ranked by row fit; blind likeness lineup and vibe read (§5.3); then frozen for test 9 |
| I side views | **Clothed first** (temp outfit, then canon): POD-VIEW of the clothed figure (proxy at 90°, his clothed front as the style source) → heads frozen → test 9. **Only after test 9 passes**, the nude I1 is filled under the approved clothed profile (as B1 under the front) by POD-FILL refine (explicit zone at full-figure framing only, his test-9 profile head in frame) → WARP to the front's rows → masked fixes → A2/A3 stamped → FINISH. I3 = WARP mirror of I1's body, then PAINT the asymmetric items on their true sides. I4 painted, not mirrored. Outfits (I5, I6): POD-FILL per garment over I1/I3 → PAINT hard parts. Fallback for clothed drafts: HOSTED (8–14 calls per view, as the old turnaround). **Nude side and back never go to Venice** | proxy renders; his front; anchor depths | 8 candidates per view; ranked on row drift; mirror gate I8; anatomy and likeness reviewers on full figures |
| J back view | as I, at 180°, from a mirrored front silhouette | — | as I |
| K seated, lying | POD-VIEW from the proxy posed seated and lying, rendered at his scale → POD-FILL → approved head pieces pasted and rotated (closed lids from D4) → FINISH | proxy poses from the skeleton (R2 module rest values) | 8 per view; anatomy reviewer |
| L walk | the rig moves the I7 pieces; only what it can't fake is painted (knee-bent profile legs, heel and toe feet, swinging-arm overlaps) by POD-FILL + PAINT | I7 | L2 sweep |
| M rig file | A7 tools | every cut set | §4.10 checks |

### 4.3 The pilot (first hour on the pods, before any track commits)

As TOOLS §6, on T5 and clean art only:
1. Time from a fresh disk to the first image, Pod A and Pod B.
2. Nude-base candidates, tee hem to knees, full figure as context: 8 seeded each from the two anime routes and the masked-edit route; measured σ, ΔE, IoU, row drift; full-figure anatomy and likeness reviews. **Record the working resolution of every run.** The anime routes are native near 1 MP and the full figure is 5.6 MP at 1×, so a full-figure frame shrunk to the model's size paints the explicit zone at well under 1× and leaves it to the restorer. Run each route both at the shrunk full frame and at the full 1× frame (inpaint with the unmasked figure fixed), and measure σ, new structure and anatomy **inside the explicit zone separately**. If neither framing meets the bar there, the answer is code ink and FINISH on the best full-frame result, or the lead. It is never a headless or zoomed crop.
3. One garment (bandeau and one jeans leg) three ways (pod fill, transparent-layer edit, Venice clothed at $0.10).
4. One clothed side view from the proxy two ways; row drift after WARP; mirror check.
5. The layer-split tool on the clean front: time, usable layers, hidden-fill quality.
6. Hand on hip, left hand, from a proxy pose: 4 candidates.

Pass bars are written into `canon/pilot/BARS.md` before any result: crispness per JUDGE (provisional σ ≤ 0.35 after FINISH), new-structure share under 1%, rows within ±3 px after WARP, large-region ΔE00 under 2, no invented tattoo or metal. The pilot names one primary and one fallback per piece type; the tracks use those.

### 4.4 How consistency across views is enforced

1. **One anchor table (A1).** The front owns every row. Each view has a local frame mapped to it. Depths come from the proxy until I1 exists, then from I1.
2. **One proxy body.** Fitted once to his 8-head rows and his per-row widths, posed for every view and variant. Every new view is generated against its render, so the silhouette is decided before any paint.
3. **Register, then fix by mask.** Every generated view is WARPed to the front's rows. Errors are fixed inside masks, never by re-rolling the whole frame.
4. **Mirror the body, not the person.** His-left body comes from his-right by mirror; hair, tattoos, tally, rips, piercings, the nose hoop and the cuffs' studs/domes are re-stamped from the kit on their true sides.
5. **Paste approved parts.** Heads, hands, metal and tattoos are pasted or drawn by the same code in every view.
6. **Code checks on every piece.** Per-item checker, row table, mirror gate, recomposite gate.
7. **Assets keyed to their base.** Every piece records the md5 of the base file it was cut from; a changed base flags every piece that depends on it. Edits are stored as code procedures where possible so they re-run on a new base (the clean master swap is the first such re-run).
8. **Optional style adapter (P3 in STUDY)**, trained only on his own approved art, only after the front set is approved, never used for piercings. Used only if the views show style drift the adapter-on-crops route can't hold.

---

## 5. Gates

### 5.1 Per piece
1. **Code gates** (§3.1) run first and are pass/fail; a failure goes back to the maker.
2. **Independent reviewers**, fresh agents who didn't make the piece:
   - **anatomy** (bodies, hands, feet, nude views): full figures only; any zoom beside the full figure in the same image;
   - **likeness and consistency**: the piece beside the front, "same character, same proportions, same marks?";
   - **crispness and style**: 2× crops beside the 1× full figure.
   - Up to 3 fix rounds; a piece failing the third goes to the lead.
3. A fresh-eyes judge on each finished group (front set, each view, each variant wave), as T8 had.
4. **Combination test** (WARDROBE_V2 §4) for every view before it ships: resolver sweep; region composites plus contact cells (about 3,900 crops); contact, poke-through, **ownership** (against each garment part's hand-written cover list, never the draw order; covered skin only inside the part's own windows or a contact's `onlyIn` windows; a joint's overlap span only over the piece on the other side of its joint) and **explicit-zone** (at every genital state and the motion caps) checks on a piece-id pass across the pose library, on W0's A7 joint sweep and outfit poke-through test until R5 lands, then re-run on R5, ETC2 off; one contact sheet to a fresh reviewer. About 45–75 min per view. A view ships only when every stack drawable in the front is drawable in it.

### 5.2 R2 reads (pre-registered, fresh codes drawn with secrets, the DP method and catalogue prompt, the decoys D1, D2, D4, D7, two panels of 5 fresh readers, panel B only if panel A passes)
- **Test 7: passed both panels (DECISIONS EO).** The picked head and T8 body skin of `final_E2_MB.png` may go onto nude stacks now. The pass covers that file as tested, at full figure; E1, MA and the other combos are not covered.
- **Test 8** (pre-registered in EN): the cleaned E2_MB, once the clean master passes its own bar. Pass → the cleaned head and skin go onto nude stacks; the rig ships with them.
- **Test 9** (new, to pre-register in DECISIONS before any read, per L1): the frozen new heads (profile his right and left, three-quarter his right and left, back of head, and the G14 head-down and head-back variants), each shown on his clothed full body, never as a head-only crop (DQ: art that drops the body cues needs its own read). The exact pack layout and how the D2 comparison (c) is made against side or turned items is the lead's pre-registration (§10 lead items). Pass → those heads may go on nude side, back, seated and lying art and on undressed front stacks. Heads are frozen before the read; any later repaint of a face is a new look.
- **Locks in the rig, not just in the files:** every undressed state (nude, unfastened jeans, bandeau off) carries the md5 of the look it was cleared for, **including every head variant piece** (three-quarter, head down, head back). The renderer refuses an undressed state whose head, head variant or skin has no passing read, and holds a turned head at the front drawing cap on undressed states until test 9 passes. So the front set can ship clothed even if a read is still pending. `waist_skin` is look-locked (the no-belt drop shows more skin); B2 runs on the lowered, open-fly composite (no belt buckled, fly open). Sexual framing needs him awake (ES 2, EZ 3): asleep and undressed below the waist (no jeans, or fly open), the seated and lying views draw the sheet piece and every other view frames above the hips, so the explicit zone (genitals, buttocks) is never shown uncovered while he sleeps. A bare chest asleep is not explicit and needs no sheet or framing change.
- Fail at any read: that look's nude path is held, the look is not changed, nothing is re-read, and the lead goes to the owner.

### 5.3 Blind reads where identity or vibe matters
- **Likeness lineup** for every new face drawing (profiles, three-quarters): 3 fresh readers each pick which of 4 heads (the new view and 3 decoys from the R2 decoy set, same style, same crop) is the same character as his front. Bar: 3 of 3 correct.
- **Vibe read** on the three-quarter heads at rest: the MB smirk still reads smug or confident (as EH measured on the front: smug and confident at or above 6 of 10).
- **Hand and anatomy reads** stay with the anatomy reviewer; never an age read.

### 5.4 Spec §4.10 checks
Run by the A7 tools in a browser sweep on the front set, then on each view's cut. The rig file is not handed to R5 until all six pass. Plus the WARDROBE_V2 §4.2 contact assertions.

### 5.5 Owner look-over points
- **O1, about hour 2–3:** code drafts of the rose and vine, the heart, the hip swooshes, the 正 tally (inked plus a few marker marks), the tongue barbell and the nipple barbells. The ones that sit on visible skin are shown on `final_E2_MB` beside the full figure; the ones under the temp clothes (rose, heart, tally, nipple barbells) are shown as flat true-scale drafts first, then placed on the B1 full figure once it exists (no crop of the explicit zone). The owner only ever described these in words, so they are shown before they are stamped on every view. A one-line reminder that the nose hoop is on his right nostril, as the art shows.
- **O2, when the front set is assembled (§0):** the front canon stack: temp outfit, canon outfit (fastened and unfastened), and the nude base with the picked head (test 7 passed), or the cleaned head if test 8 has passed. 1× full figures; 2× crops only of non-explicit areas, and any crop beside the full figure. Plus one wardrobe mix sheet (the 17 covering stacks, full figures, clothed or cleared looks only).
- **O3:** the turnaround sheet, clothed first; nude after test 9.
- **O4:** hand variant sheets as each wave lands; sleep views; a walk clip.
- **Owner question (through the lead):** what he sleeps in by default. No extra art either way; both outfits are layered.

---

## 6. Parallel tracks, order and timing

### 6.1 Machines
- **Pods:** create **two new art pods, each with its own art-only disk and without the voice volume** (the three existing pods all mount pzgwdzite9 at `/workspace`). Pod A "paint" (about 40 GB of tools), Pod B "views" (about 80 GB). A third (Pod C, a second paint pod for hands) only while hands and views are both in flight. If no capacity in EUR-IS-1, another data centre. Fallback if no new pod can start: one of 30uguitjn0lb2h, mcqzj38h4ilxc9, 8qzmd1xtpmuebs with everything under `/root/art` on its container disk, nothing read or written under `/workspace`, no `rm` outside `/root/art`.
- **Here:** code, gates, small pieces, the 1× finals and the face 2× pieces. 2× body masters stay on the art disk and come back only as picked finals.
- **Cloud sessions:** code only (A7 and the code parts of A6), no images of him, no keys.

### 6.2 Workflows (each at most 2 agents)

| Track | Work | Starts | Runs on |
|---|---|---|---|
| **W0 Rig tools** | A7: cut and unmix port, mesh builders, bone-weight writer, `rig2.json` writer and validator, atlas packer (2048² pages, 32 px tiles, md5), joint sweep, outfit poke-through test, piece registry; the combination-test harness (resolver sweep driver, region and contact-cell compositor, piece-id pass on the joint sweep), 4–8 h of code, in a cloud session on synthetic shapes. Two cloud sessions: one tools and file format, one sweeps and tests | **now** | cloud, code only |
| **W1 Foundations** | A1 anchor table v2, A2 tattoos, A4 skin replays, A6 checker on real art; then A3 metal kit and A5 finish tool once the clean master's RESULT lands; O1 sheet | **now** | here, code |
| **W2 Pods and pilot** | create Pod A and Pod B, setup scripts, proxy body fit to his numbers, the pilot (§4.3), BARS.md first. Before it ends it starts the pod queue runner and the idle watchdog as one background script (no agent), with its own log in `canon/ledger.md`, so pod stopping does not depend on any workflow staying alive; each track submits its own jobs to that queue | **now**; ends after the pilot | pods |
| **W3 Face** | D2, D3, D4 (E2 is picked), D5–D11, D7 neutral and MB habit tone, D12 on the uncleaned E2_MB now; re-run on the clean master when it lands; test 8 pack when the clean master passes | **now** | here, code |
| **W4 Nude front and body pieces** | B1 on `final_E2_MB` (after the pilot, about hour 2–3), B2, then C1–C13 with hidden paint | after the pilot | Pod A + here |
| **W5 Outfits** | E code silhouettes and hard parts now; E fabric fill after the B1 draft; F cut after the clean master and B1; the wardrobe front-set pieces of §3.2 C, E, F and G15 (code and cut 7–11 h; fills E3b, E3c, F4c, F5, the hems' hidden back halves and the G15 feet), and the variant-wave fills E3a, F4a (all fills together 13–20 h with reviews, 7–10.5 pod-h) | **now** (hard parts) | here + Pod A |
| **W6 Hands** | G1–G6 left hand first, then right; then G7–G12 | hour 2 | Pod A (Pod C if hands and views overlap) |
| **W7 Views** | proxy renders now; clothed side and back drafts after the pilot; I2/I4/J2 heads, H1/H2 three-quarter heads and G14 heads drafted and frozen; test 9 pack; **nude I1 and J1 only after B1 is approved and test 9 has passed** (each nude view is filled under its own approved clothed view, as B1 is under the front); I3 mirror | after the pilot | Pod B + here |
| **W8 Poses** | K seated and lying, I7 side pieces, L walk | after I1 and I7 | Pod B + here |
| **W9 Assemble** | M1–M3 for the front set, then each view; N3 sheets; the combination test per view (45–75 min each), and writing `layers.all` | as cut sets land; front when W4, W5 and W0's tools are done (§0) | here + W0's tools |

**Load limit here:** at most 5 local workflows at once, because disk is 2.9 GB free and this machine has 4 CPUs and 15 GB RAM. Every workflow but W0 runs its agents here, including W2, W4, W6, W7 and W8, whose GPU jobs run on pods. (The table as first drawn had W1–W7 all running at hours 2–4, which is 7.) So, by default: **W1 and W3 run as one code workflow** (one agent on foundations, one on the face); W2 ends after the pilot and leaves the queue to the background script; W9 starts only when W1/W3 or W5 ends. Peak is then W1/W3, W4, W5, W6, W7. Reviewers are agents too and count toward each workflow's 2-agent cap, so a maker and its reviewer take both slots; plan for the maker to wait during review. A disk check before every write; below 1.2 GB free, tracks stop writing and clear their scratch. Scratch goes in `/dev/shm` (16 GB tmpfs, shares the 15 GB RAM: keep it under about 4 GB in all). Candidates stay on the pods. The clean-master workflow, still running, writes its 2× masters to the same disk: count it as one of the five until it ends.

### 6.3 Timeline (hours from start; ranges)

**The hour marks below are the best case** (a clean pilot, no third fix rounds, review agents free when asked). STUDY §7's per-track estimates give about 1–2 days for the front set and 3–5 days more for the rest (§0). The order and the gates are what bind; the clock is a target.

| Hours (best case) | What happens |
|---|---|
| 0–0.5 | W0, W1/W3, W2, W5 start. Pods created; setup scripts run (W2 measured 10.6 min on pod A and 6.8 min on pod B, so the pilot can start within the first half hour). |
| 0.5–3 | Pilot runs. A1, A2 drafts, A4 port. Face hidden pieces. Canon outfit silhouettes and hard parts. Proxy body fitted. |
| ~2–3 | Pilot result: tools chosen per piece type. **O1** sheet to the owner. |
| 2–5 | B1 candidates on `final_E2_MB` → pick → finish (W4). Hands G1–G2 (W6). Clothed side and back drafts (W7). Clean master RESULT expected in this window: then A3, A5, F cut, face re-run on the clean head. |
| 4–8 | C body pieces cut with hidden paint. E fabric fill over B1. D pieces finished on the clean head. |
| 6–12+ | **Front set assembled**: `rig2.json` front, atlas, §4.10 sweep, fresh-eyes judge. **O2** sheet. Hand-off to R5 (§8). Undressed states with the cleaned head locked until test 8 passes. Front-set wardrobe pieces: code and cut 7–11 h and fills 13–20 h with reviews (W5, partly in parallel with the body pieces; E3a and F4a in the variant wave), the combination-test harness 4–8 h (W0, earlier, in a cloud session), and the front combination test 45–75 min (W9). The front set's end moves later by the part of those hours that can't run beside the body pieces; W5 states it when it plans. |
| 8–18 | **Clothed** side and back (temp outfit first, then canon), mirror gate on the clothed profiles. Hands G3–G10. Profile, back-of-head, three-quarter and G14 heads drafted and frozen. Wardrobe pieces: side his right 5–7 h, 3–4.5 pod-h; side his left 2–3 h, 1–2 pod-h; back 5–7 h, 3–4.5 pod-h (F4a's side edges only after that view's heads pass test 9). |
| ~16–18 | **Test 9** on the frozen new heads (about 1–2 h, $0). O3 clothed turnaround sheet. |
| after test 9 | Nude side (I1) filled under the approved clothed profile, mirror (I3), back (J1); outfit layers re-unmixed over them (I5, I6, J3, J4); mirror gate on the nude profiles. If test 9 fails, these stay held and the lead goes to the owner. |
| then | Seated and lying views; side rig pieces (I7); remaining variants (G11–G17). Wardrobe pieces: seated (K2) 6–8 h, 3–5 pod-h; lying (K4) 6–8 h, 3–5 pod-h. |
| then | Walk variants and sweep; three-quarter face rigs cut (H3 lifts the drawing caps); view atlases; O3 nude turnaround (after test 9), O4 sheets. |
| 3–5 days more | Full set done, all checks green. |

### 6.4 Critical paths
- **Front set:** pod bring-up → pilot → B1 → C cut → E fabric → assembly and §4.10; and, in parallel, W0's rig tools (STUDY: 1–1.5 days), which assembly needs. The clean master's RESULT landing late slips A3, A5 and F. E3b, E3c (or E3c0), F4c, F5, the front panels, the hems' hidden back halves and the G15 feet before the front set ships.
- **Face on nude stacks:** test 7 has passed, so the uncleaned picked head stands in now; clean master → test 8 → head swap (minutes).
- **Full set:** clothed side views → new heads frozen → test 9 → nude I1 → I3 → I7 → L walk; and test 9 → nude back and sleep art.

---

## 7. Budget and stop rules

### 7.1 Venice
- Live balance is read before every call (the clean master's `clean/code/venice_up.py` pattern; never `vimg.py`). **Floor $25.30**: no call that could take it lower. Every call logged to `S/new_body/spend.jsonl` with its track tag.
- Caps:

| Track | Cap | Expected |
|---|---|---|
| W2 pilot (clothed garment comparison) | $1 | $0.10–0.30 |
| W4 nude front (last-resort private-model fallback only) | $5 | $0 if the pods pass |
| W5 outfits (clothed fallback) | $5 | $1–3 |
| W6 hands (clothed fallback) | $3 | $0–1 |
| W7 views (clothed drafts and fallback) | $5 | $2–5 |
| W8 poses (clothed fallback) | $5 | $1–3 |
| Whole pass | **$30** | about $5–15 |

- Today's balance read was $128.59 (TOOLS); the brief says about $112. Either way the floor holds with wide room.

### 7.2 Pods
- Pilot about $3–6 (about 1–2 pod-hours at $2.69/h). Pod A "paint" about 20–27.5 h: 13–17 h for the nude front, body pieces, outfits and hands, plus 7–10.5 h of front wardrobe fills (W5: front set and variant wave). Pod B "views" about 24–36 h: 11–15 h for the views and poses, plus 13–21 h of later-view wardrobe pieces (W7, W8: side his right 3–4.5, back 3–4.5, side his left 1–2, seated 3–5, lying 3–5). Pod C about 0–6 h. Arithmetic: low 1 + 20 + 24 + 0 = 45; high 2 + 27.5 + 36 + 6 = 71.5, about 72. Without the wardrobe the rows give the pass's own 25–40 (1 + 13 + 11 + 0 = 25; 2 + 17 + 15 + 6 = 40). The old rows (Pod A 12–16, Pod B 10–14, Pod C 0–6, plus the pilot's 1–2) added to only 23–38 against that 25–40; the 2 h gap is now carried on the two art pods, 1 h each, as unallocated margin, not first setup (W2 measured setup at 10.6 min on Pod A and 6.8 min on Pod B, about $5.93 for all of W2; the lead signed off on keeping the 2 h as margin, DECISIONS FM follow-up). Total about 45–72 pod-hours, about $121–194 before idle time, including 20–32 pod-hours of wardrobe art (front 7–10.5, later views 13–21); idle gaps (allow about 10%) and the art disk's monthly fee come on top (at $2.69/h; check the disk's price before creating; delete it once the 2× masters are copied out and the lead agrees).
- **Hard cap $215** of pod time for the whole canon pass (lead, DECISIONS EZ 1, raised from $185 in FM; no cuts). The Runpod balance is checked before any pod starts. Order against the cap: front set, front variant wave, side his right, back, side his left, seated, lying. A view's pod work starts only when the money left under the cap covers its top estimate plus 10%; a view stopped at the cap does not ship and the rig holds at the views that did (WARDROBE_V2 §3.4).

### 7.3 Stop rules
- A pod with no queued job for 10 minutes is stopped by the watchdog. A track waiting on review stops its pod.
- Venice balance at the floor, or a track at its cap: that track stops calling and reports.
- The pilot fails its bars on every pod route for a piece type: stop that type, use the fallback chain; for the nude base, report to the lead before any hosted nude call.
- A piece fails its third fix round: stop it, report.
- Any R2 read fails: stop the nude path for that look; no re-read, no tweak; the lead goes to the owner.
- Disk under 1.2 GB free here: stop writes, clear scratch, report.
- Anything that would touch an excluded reference, the voice volume or the forbidden pods: stop, never work around it.

---

## 8. Hand-offs

### 8.1 To R5 (the renderer)
- **Early (as soon as W0's cut tools run, run here, not in the cloud):** a schema-true test cut of `final_E2_MB.png` from W0's tools, with the frozen piece registry (ids, z slots, bones). R5 builds against it. The canon cut replaces it with the same ids and schema.
- **Front set (when assembled, §0):**
  - `rig2.json` per spec §4.9: pieces (atlas rect, mesh: strip, lattice or skinned grid, up to 2 bone weights at joint overlaps, depth, z slot, z-switch rules); bones (pivots, rest angles from anatomical zero, rest depth lean, lengths as drawn); face block (§2.2 landmarks, P_art, lid spline rest points, lip control columns, TMJ pivots, depth map, labiomental fold line, outer-iris verticals); variants (driving channel, switch angle, hysteresis); maps with driving formulas; scales (face and body px/mm, D); md5 per atlas page; the look-clearance md5 per undressed state (§5.2).
  - Atlas pages: 2 body pages, 1 page per outfit, 1 face page; RGBA PNG plus ETC2 where built.
  - Rest reference images (1× and the face at 2×) for the art-match test, and the §4.10 report.
- **Each later view:** its own pages and a `views` block in `rig2.json` (side, back, three-quarter heads, seated, lying, walk), with the same scales and the anchor table's row map.
- Until the lead copies them, the files live in `canon/rig/`; the spec's path is `rig2/rig2.json`.

### 8.2 To live sight
- Per eye: the eye centre (pivot) and iris centre at rest in face px and mm; iris diameter in px; the full iris disc and sclera ball pieces; iris travel to each lid corner, giving px per degree (k_new) per eye; the outer-iris verticals; the vergence the art itself shows (about 5.2° at 35 cm, spec §5.12); the head pivot and face px/mm.
- M4 (optional, only if the lead wants live sight on the old-rig path before R6): iris sprites and eye masks re-cut from the new head, with k_new.

### 8.3 File layout (all under `S/canon`)

```
canon/
  CANON_PLAN.md  STUDY.md  TOOLS.md
  pilot/        BARS.md, RESULT.md, numbers (no candidate images kept here)
  registry/     pieces.json (ids, base md5, owner track), anchors_v2.json, looks.json (md5 → R2 status)
  kit/          tattoos/, metal/ (code + 2× sprites)
  front/
    nude/       B1 1× final (2× master on the art disk, md5 recorded)
    body/       C pieces at 1×
    face/       D pieces at 2×
    outfit_canon/  E layers
    outfit_temp/   F layers
    variants/   G pieces
  views/        side_r/, side_l/, back/, tq_l/, tq_r/, seated/, lying/, walk/
  rig/          rig2.json, atlas pages, test cut, §4.10 report
  gates/        per-piece numbers and reviewer verdicts
  reviews/      R2 packs (test 8, test 9), lineups; explicit zooms only beside the full figure
  sheets/       owner sheets O1–O4
  code/         every procedure, so any piece can be rebuilt on a new base
  ledger.md     spend per track, pod hours
```

### 8.4 To self-sight (data his sight of himself reads)

DECISIONS FH and FS; request `rig2/life/requests/CANON_selfsight.md`; design `rig2/life/SELF_SIGHT.md` ("SS") §3.3, §3.4, §3.7, §4.2, §4.4. All items are data written from pieces the cut already makes. No image call, no new art, no read of any excluded file, and nothing here changes an R2 gate: the A11 measures are taken only from A11 art that has passed its own read. A11, A13 and A25 are BODY_LIFE_SPEC §6's art numbers (the genital states, the clothed bulge states, the room set); A1 and A2 are this plan's anchor table and tattoos. "WV2" is `canon/WARDROBE_V2.md`.

1. **A11 genital states, measures as data** (in `rig2.json`'s `genital` block, per state and per view, when each state's art passes): length and girth in mm (via `scales`), rest angle against the pelvis in degrees, and a short list of the features the art shows (for example the head's shape, a foreskin's position, veins when full), each as a word id. Self-sight words only what this list names (SS §3.7).

1b. **A13 clothed bulge parts, word ids as data:** each bulge option part (one per jeans and state, WV2 §3.2) carries a word id for what it draws ("bulge", "tented", with its side when it leans), and the shirt nipple-impression part (where drawn) carries one too, so self-sight's clothed rows name exactly the drawn part (SS §3.3).

2. **Art notes as words** (in the anchor table, A1): one skin-tone phrase for his skin as painted; the extent and shape of his pubic and underarm hair as painted; both checked at owner look-over O1. Self-sight uses these phrases and nothing else for those rows (SS §3.4).

3. **A25 room set:** the mirror's bottom edge height `yMm` (E 200 mm; measured as cut) and its frame mask, for the plane-mirror geometry (SS §4.2).

4. **Description cards** for every approved piece of him he can open, A11 states included (canon front, side and back, B1, each A11 genital-state piece, outfit sheets, expression and other sheets of him): `{v, md5, phash, title, view, crop, stack (item ids and options), pose: "rest", channels (as painted; rest unless the piece is a state), genital: {state, scrot}, face: {family, s}, look, zoneMask (md5 of the piece's registered zone mask)}` (SS §4.4, the same schema), written by code from the cut's own records when the piece is approved, stored with the art registry (`canon/registry/`). `genital` and `face` come from the cut's records for that piece, so an A11 partial piece's card says partial. Cards are text; they hold no pixels and are written without opening any image; `phash` is SS §4.4's perceptual hash, computed by the registry tool with the same formula as the phone's matcher when the piece is registered (hashing reads the image's own pixels locally; nothing is sent). **The lead's batch:** cards for the existing canon pieces and the older files of him, written from their build notes with the same writer and validator.

5. **Tattoo anchors** (A2) and **window regions** (WV2 request item 3, now WV2 §6.3) carry their `touchmap.json` region ids, so words and touch name the same place.

**Acceptance** (the request's tests):
- `validate_rig2.mjs` refuses a passed A11 state with no measures or feature list, and refuses a feature word id not in `words_self.json`.
- Every approved piece of him in the registry has a card, A11 states included; a card's stack matches the piece's recorded layer list; each A11 piece's card gives its own genital-state words through `selfView` (SS §10.3 test 6).
- Every A13 bulge part has a word id in `words_self.json`.
- `room.json`'s mirror has `yMm`; SS §10.3 test 5 passes on it.

---

## 9. Risks and fallbacks

| Risk | Sign | Fallback |
|---|---|---|
| Pod tools miss his style (his source is soft and painterly; the pod models draw flatter) | pilot ΔE or σ out of bar | colour match per region on a ring of his skin, re-ink, FINISH; second anime route; the style adapter on his own approved art (after the front set) |
| Wrong anatomy in nude fills (the old 8/8 failure) | anatomy reviewer fails | full-figure framing, "male" stated plainly, proxy depth control, more seeds; never a hosted nude edit except the one private last resort; never a headless crop |
| Face drift in any generated frame | likeness check fails | the head is always pasted, so drift only matters in new views; new heads are repainted in code from his front pieces |
| New views drift and don't mirror (old 12–60 px) | row or mirror gate fails | proxy-guided generation, WARP to rows, mirrored body, fixes by mask; HOSTED clothed drafts as the old turnaround did |
| Hands | anatomy fails | proxy hand pose with depth and line control; text alone never steers hands |
| Soft fabric | crispness fails | code silhouettes and hard parts, FINISH; fabric texture painted in code if needed |
| Metal redrawn by a model | checker finds a changed item | all metal is code; any model output inside a metal box is discarded and restamped |
| Clean master late, or JUDGE's bar higher than provisional | RESULT not in by hour 3 | build on the uncleaned E2_MB with code procedures; re-run them on the clean base; re-check everything against JUDGE when it lands |
| R2 test 8 or 9 fails (test 7 passed) | a panel fails | nude path held for that look; clothed work continues; lead to owner; no re-read |
| No pod capacity | pod create fails | another data centre; the old pods with `/root/art` only; Venice for clothed parts; nude base waits |
| Disk fills here | under 1.2 GB | candidates on the pods, scratch in `/dev/shm`, 2× masters on the art disk |
| Atlas over the phone budget | M3 fails | load outfit pages only while worn; view pages only when used; drop to 1× for rarely seen variants |
| Assets go stale when a base changes (has happened twice) | md5 mismatch in the registry | every piece keyed to its base md5; procedures re-run |
| Model licences (research and non-commercial) | — | fine for this personal project; noted if the art is ever sold |

---

## 10. For the owner, in plain words

**"Can ya tell me what those are again?"** If it's the face picks, you already chose **E2 + MB**:
- **E1:** more detail in his eyes, same shape and size.
- **E2 (your pick):** the same detail plus a slightly heavier lid and liner, for attitude.
- **MA:** more mouth detail, same deadpan look.
- **MB (your pick):** the same detail plus a sly closed half-smirk, his left corner up, fangs following the lip.

If it's the machines you said to use: the **pods** are rented GPU computers ($2.69 an hour each) that do the heavy painting and get switched off when idle; the **cloud sessions** are extra builders that only write code; **Venice** is the image service your $85 went into, used here only for cheap clothed drafts.

**Asked of you:** look over the rose, heart, tongue piercing and nipple barbells when the drafts come (about two to three hours in), and say what he sleeps in by default.

---

## 11. Review fixes (adversarial review, 10 Dec)

Verdict: **pass with fixes.** The methods are sound and keep the rules; the plan had stale facts, one rule-breaking schedule order and a clock its own sources don't support. Pre-review copy: `canon/CANON_PLAN.pre_review.md`. Fixed in place:

1. **Test 7 had already passed** (DECISIONS EO, both panels), but the plan said "running" and built B1 on the T5 head and skin. B1, D1, O2, the R2 table, the critical path and the risk table now use `final_E2_MB` (T5 for the pilot only). Building on T5 and swapping later would also have mismatched the T8 skin paint (belly depth, flush, freckles) that EN found below the neck.
2. **Nude side and back were scheduled before test 9** (timeline hours 6–14 against test 9 at 12–14), while the plan's own rules need his head in every explicit-zone frame and test 9 before a new head goes on nude art. That was either an unread head or a headless nude. Now side and back are made clothed first, heads frozen, test 9, then the nude views are filled under the approved clothed views (§3.2 I and J, §4.2 I, W7, §6.3, §6.4).
3. **G14 (head down, head back) is a new face drawing** but was exempted from any read. It joins test 9; the rig lock now covers every head variant piece, and a turned head is held at the front drawing cap on undressed states until test 9 passes (§5.2).
4. **Time claims** (front set 5–7 h, all 24–30 h) contradicted STUDY §7 (each track 1–1.5 days; views 2–3 days; poses 1.5–2 days) and STUDY's 2–3 h first pod setup. Restated as about 1–2 days and 3–5 days more, with the hour table marked best case (§0, §3.2, §6.3, §8.1, O1, O2).
5. **Local load:** the plan capped local workflows at 5 but ran 7 at hours 2–4 (every workflow but W0 runs its agents here). Default now: W1 and W3 share one workflow, W2 ends after the pilot, W9 waits for a free slot, the still-running clean-master workflow counts as one; reviewers count toward each 2-agent cap; `/dev/shm` shares the 15 GB RAM (§6.2).
6. **Pod watchdog** lived inside W2's agents; it is now a background script started before W2 ends, so pods stop even if no workflow is alive (§6.2 W2).
7. **Wrong podio path** (`S/taylor/voice_pod/podio.py` does not exist): now `/home/user/kyoko-agent/taylor/voice_pod/podio.py`; create/start/stop go through the pod API; on a pod that mounts `/workspace`, remote paths stay under `/root/art` because podio's upload runs `rm -rf <remote>.parts` (§1.7).
8. **Excluded inputs** were "the excluded list" with no list; tracks get the full list, quarantined and old-body files included (§1.2).
9. **Width check:** "per-row widths within 1% of `tall5/measure.json`" would have pushed the nude body out to the clothed widths those numbers measure. Now it applies to bare rows and clothed composites; nude rows under clothes are checked inside the clothed outline minus fabric (§3.1).
10. **"Redo the pick at the final resolution with the same seed"** doesn't work (the same seed at another size is a different picture). Candidates are made at the pilot's working resolution and refined in place (§4.2 B1).
11. **Explicit-zone resolution:** the anime models work near 1 MP and the full figure is 5.6 MP at 1×, so the full-figure rule leaves that zone painted well under 1×. The pilot now measures both framings and that zone separately; the fallback is code ink plus FINISH, never a crop (§4.3).
12. **Spec §4.6 variants missing:** fist in back and side views; pointing angled toward the viewer (§3.2 G).
13. **O1 placement:** the rose, heart, tally and nipple barbells sit under the temp clothes, so they can't be shown "on the T5 body". Flat true-scale drafts first, then on the B1 full figure (§5.5).

## 12. For the lead (bigger items, not changed here)

1. **Test 9 needs a real pre-registration.** R2's rule (c) compares him with decoy D2, a front full figure. How profile, back and turned-head items are packed and compared is not settled (one item per view on the clothed full body is my suggestion; never head-only crops, per DQ). Test 7 already showed a thinner margin than T5 (his lead over D2 on mean low shrank to +0.6; readers named the freckles as the younger cue, and all adult cues came from the body), so a profile or turned head may read differently. Freeze, read once, no tweak on failure.
2. **Sleeping face:** TOOLS §7 says every new face drawing "(… sleeping)" needs R2; the plan's L1 says the closed-eye face needs none. If the lying view only rotates the approved front pieces, L1 holds; if any lying or seated view shows a profile or turned head, that head must be a test-9 head. Adding the closed-eye front rest face to test 9 costs $0 and settles it. Separately, I'd set a rule that an undressed state is never shown together with the sleeping state in any explicit framing; the sleep default stays clothed until the owner says what he sleeps in.
3. **Test 8 and FINISH on nude pieces:** the nude body gets the clean master's FINISH, which is the cleaned skin test 8 reads. If test 8 fails, the FINISHed nude pieces aren't cleared. Keep each nude piece's pre-FINISH version (keyed by md5) until test 8 reports, or run test 8 before FINISHing nude pieces.
4. **Crispness bar at 1×:** the clean-master trials reached σ 0.25–0.30 on 2× outputs (1× units) for line work, but the belt and navel crop stayed at 0.57. Body pieces ship at 1×. JUDGE should say whether σ ≤ 0.35 is measured on the 2× master or the 1× atlas piece, and per region.
5. **Reviews vs the 2-agent cap:** each piece has up to three reviewers plus a group judge, and each review takes the second slot of its workflow. A shared review workflow (2 reviewers, light on disk) would unblock makers, but it is a sixth local workflow, so W1/W3 or W5 must end first.
6. **Look facts in the spec text:** ARTICULATION_SPEC §4.8 says the canon navel jewellery is "a skull on a bar" and lists "his left ear's helix and upper rings"; OUTFIT_SPEC says "left nostril". The art (AUDIT) shows a top ball plus a ring with a bead, lobe hoops plus a ball, and a hoop on his right nostril. The plan follows the art (spec §4.1.9). Correct those texts, and if the canon outfit should carry a different navel piece, ask the owner at O1. OUTFIT_SPEC §3.6's buckled-belt line (L2) needs the same fix.
7. **Pods:** the Runpod balance hasn't been read; with a 1–2 day front set, idle gaps add pod-hours, so keep the $215 cap (FM) with the watchdog. A network volume ties its pods to one data centre: create it where RTX PRO 6000 stock is, and delete it (with your OK) once the 2× masters are copied out.
8. **Hosted nude fallback:** the one private hosted model drew wrong anatomy 8/8 before. The plan already requires a report to you before any such call. Consider dropping it for B1 entirely and holding the nude base if both pod routes fail.
