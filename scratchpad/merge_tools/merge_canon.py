import sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()
def rep(old, new):
    global s
    n = s.count(old)
    assert n == 1, (n, old[:80])
    s = s.replace(old, new)

# top line
rep("# Canon pass: plan (10 Dec 2026)\n\n", "# Canon pass: plan (10 Dec 2026)\n\nWardrobe v2 merged (DECISIONS EZ); pod cap $185.\n\n")

# §0 spend line (item 18)
rep("hard cap $130 unless the lead raises it.", "hard cap $185 (EZ 1).")

# L4 (item 8, first sentence)
rep("each other view on its own pages, loaded only when used. | Spec §6.2",
    "each other view on its own pages, loaded only when used. **Wardrobe v2 (EZ):** M2 atlas pages: one 2048² page **per garment** (not per outfit), loaded only while that garment is worn; M3 checks each page's fill (75% at most, else a second 2048×1024 page for that garment's variant ends) and the worst mix against the phone budget. | Spec §6.2")

# item 1: C pieces
rep("fold and fade-in maps | yes | Recomposite gate",
    "fold and fade-in maps. C11 bare toenails painted under a separate black-polish overlay ×10 (front set), as the hands already are. Every C piece carries its band (`group`) and z slot per WARDROBE_V2 §3.2, and is always drawn: the back hair masses and chains in `hairBack` (bottom of the front view; over the neck, choker, straps and tee in the back view); the clavicle and shoulder caps in `torso` at sub-z 0, under the straps and the tee body; each upper arm's span past its shoulder joint as its own clip in `torso` at sub-z 0.5 (`split`), so it is never over a strap, the bandeau or the tee; every limb piece's span past its proximal joint recorded as its own id (`.ov`) for the piece-id pass; the pelvis skin in `pelvis` at sub-z 0, under the jeans' front panel; **L5 changes** (BODY_LIFE_SPEC A11): the genitals are their own soft piece (`genital`, driven by `pelvis`, with its states and secondary motion) in `pelvis` at sub-z 0.5, and while jeans are on and zipped every state and motion stays inside the front panel's alpha. The validator refuses a C piece with no band. The pelvis piece and the genital piece carry the genital and buttock mask for the explicit-zone check (WARDROBE_V2 §4.2). | yes | Recomposite gate")

# item 2: E row
rep("E7 choker; E8 cuffs ×2 | yes (E3 knee-bent leg and E5 gathers may slip to the variant wave) | Matches OUTFIT_SPEC numbers within 5 px (waistband rows, belt rows, bandeau rows, strap x); the tally shows 2–3 strokes through the left upper slit; studs every 130 px; fabric meets the crispness bar | none (clothed) |",
    "E7 choker; E8 cuffs ×2. "
    "E3 leg-end cut row per leg at about y 2080, just below the knee-bent variant's lower edge (fit to G16/F8). `jb_legs` runs from the hip to the cut row in every state. Every baggy leg end but the tucked one is cut or painted from the cut row and split into a front half (leg band sub-z 5) and a back half (sub-z −0.5, under the skin), and the back half's span hidden behind the foot or boot is painted. "
    "E3 is cut into waistband, **front panel** (the denim from under the waistband, side seam to side seam, down to the crotch row; below it only the pelvis piece's alpha and the genital piece's envelope, all states at their motion caps, each dilated by the seam margin, inside the jeans silhouette, down to their lowest row, as a CUT copy of the leg tubes' denim; in the `waist` band over the pelvis and genital pieces; every vertex carrying the pelvis piece's own weights at that point and bound to the same soft triangles; holes around the rips that reach it, by the drift margin, the rips staying in the tubes and the pelvis piece trimmed inside each hole while the jeans are on; the open-fly V its only window; seat panel in J) and leg tubes, not waistband and leg tubes only. Every garment part carries a hand-written cover list (WARDROBE_V2 §3.2). "
    "E3 over-platform leg ends (front halves CUT; back halves' hidden spans POD-FILL + PAINT, about 260×400 each; front set); inside-of-the-jeans back panel per leg tube (code fill drawn at draw time, no atlas texture, front set); E3c pooled hems with no shoes ×2, about 320×790 each (POD-FILL + PAINT, **front set**; stopgap E3c0, E3's over-boot ends moved up to the bare-foot floor line and clipped, code, if E3c is late); E3d baggy loops as code geometry owned by the jeans (2 front, 5 back; front set); E3e `jb_waist_low` offset `[0,10]` while no belt is buckled, with every `waist`-band part of the jeans (front and seat panels, fly shut and open, loops, hanging belt), and every hidden overlap under the waistband (hip overlap, leg tube tops, panel tops, fly top) stopping at least 10 px below its top row (front set); E4a studded belt on the skinny path, buckled and hanging (front set); E3b over-ankle-boot leg ends ×2, about 260×770, WARP of E3 + fill of the hem bottom, plus the back halves' hidden spans, front set; E3a tucked leg ends ×2, about 260×330 (y 2080–2410), variant wave. "
    "E4: no loops drawn in the belt layer. "
    "E6: strap ends extended 45 px under the bandeau's top edge, front and back, the last 45 px skinned to the bandeau mesh's top edge (code); straps drawn under the bandeau. "
    "E8: each cuff is drawn in its hand's band over the hand skin, carried by the forearm bone."
    " | yes (E3 knee-bent leg, E5 gathers and E3a may slip to the variant wave; E3b, E3c, the front panel and the hems' hidden back halves may not; E3c0 stands in for E3c if it is late) | Matches OUTFIT_SPEC numbers within 5 px (waistband rows, belt rows, bandeau rows, strap x); the tally shows 2–3 strokes through the left upper slit; studs every 130 px; fabric meets the crispness bar; the leg tube and every leg end meet at the cut row with a clean 3 px seam; so do the front panel's lower edge and rip-hole edges over the tube, and the thigh switch row, across the pose sweep with the cloth on; the inside panel shows in every rip window that moves past the skin outline | none (clothed) |")

# item 3: F row
rep("F7 ankle boots; F8 knee-bent leg | yes (F2, F5, F8 may slip to the variant wave) |",
    "F7 ankle boots; F8 knee-bent leg; F4 cut into waistband, front panel (as E3's: side seam to side seam to the crotch row, below it only the dilated pelvis and genital alpha down to their lowest row, a CUT copy, the pelvis piece's weights; no rips, so no holes) and leg tubes; F4a skinny unfastened (full-figure frame, never hosted, look md5; variant wave); F4b skinny loops as code geometry, counted from the clean master (front set); F4c the skinny waistband strip under F6, about 600×110, POD-FILL + PAINT (front set); F5 drawn to visible quality with a finished hem resting on the ankle (front set); F6 kept as cut for plain belt on skinny buckled, with the belt painted under each F4 loop; F6a plain belt as code geometry for the three new states only (skinny hanging, baggy buckled, baggy hanging), fill sampled from F6 (front set); F7a ankle boot inner lining ×2, PAINT (front set). | yes (F2 and F8 may slip to the variant wave) |")

# item 4: G row
rep("head down and head back, feet turned out and rolled, knee-bent jeans legs,",
    "head down and head back, feet turned out and rolled (G15: turned out about 30° and 60°, and rolled, per foot, for every footwear state: platform boot (E2), ankle boot with F7a (WARP of F7 + PAINT), sock (POD-FILL + PAINT), bare foot with toe pieces and C11 bare nails and polish overlay (POD-FILL + PAINT, never hosted); 18 new pieces, about 0.83 MP, 4–6 h, 1.5–2.5 pod-h, front set), knee-bent jeans legs,")
rep("switch angle and hysteresis recorded; cuff and nail layers ride each |",
    "switch angle and hysteresis recorded; cuff and nail layers ride each; every contact and view variant (G1, G7, G8, G10, G11, G14, arms crossed, self-hug, arm behind the torso, thigh crossed or lifted) records its z-switch per WARDROBE_V2 §3.2 (id, the pieces it moves, band, sub-z, `when`); the thigh switch moves every piece of that leg below its switch row (at or below the lowest row of the leg's overlap past the hip joint, in the thigh bone's frame), drawn twice with complementary clips, the part below at `waist` sub-z 3.5 + (home sub-z + 1)/100 (over the front panel and fly, under the belt and its hanging ends, the loops and `torsoTop`), the tube top and hip overlap staying under `waist`; in the front view hip flexion stops at the cut's carry (about 45–50°), past it the seated view, and no switched piece rises above the switch ceiling (20 px below the lowest edge of the waistband, belt band, buckle box and loops); G8 and hand to mouth move the arm band with the hand band; the hooked thumb, hooked finger and hem-hooking pieces are cut to sit under the waistband, strap and hem |")

# item 5: I row
rep("I7 side rig pieces for walking; I8 mirror gate | no |",
    "I7 side rig pieces for walking; I8 mirror gate; I5/I6 per side: E3 ends with hidden back halves, E3a–E3c, panels, front and seat panels, E4a, F6a paths, F4a's edge (full-figure frame with his head in it, never hosted, only after that view's heads pass test 9, look md5), F4c, F5, loops, strap ends. His-left leg ends by WARP mirror of his right (no rips below the knee); belts, buckle side and fly edge repainted on true sides. Far-leg band under `pelvis`; near-leg band over `pelvis` and `torso`, under `waist`. Hours: his right 5–7 h, 3–4.5 pod-h; his left 2–3 h, 1–2 pod-h. | no |")

# item 6: J row
rep("J4 temp outfit back. J5 skipped (L6). | no |",
    "J4 temp outfit back. J5 skipped (L6). J3/J4: E3 ends, E3a–E3c back halves with hidden spans, panels, seat panels (down to the pelvis piece's lowest alpha row, below the buttocks' lower fold, bound to the seat soft regions), E4a, F6a paths, 5 baggy loops and the skinny loops (code), the lower strap's hidden span at the X (straps cross at about y 640, above the band at y 780). Band order per WARDROBE_V2 §3.2 (back view): `hairBack` over the neck, choker, straps' X and tee; belt and loops over the seat panel; arms and hands on top, a hand on the front of the hip under `pelvis`. 5–7 h, 3–4.5 pod-h. | no |")

# item 7: K row
rep("K5 breath and head-motion pieces | no |",
    "K5 breath and head-motion pieces; K2/K4 each: belt paths (2 belts × 2 jeans × buckled and hanging), hem states (over platform, tucked, over ankle, pooled; each leg), fly open for both jeans (full-figure frame, never hosted, after test 9, look md5), and a sheet from hips to knees (about 0.3–0.4 MP, its own `sheet` band over `pelvis`, `waist` and both legs, under `torsoTop`, arms and hands; POD-FILL + PAINT over that view's clothed composite, never over a nude base), drawn while he is asleep and undressed below the waist (no jeans, or fly open). Each 6–8 h, 3–5 pod-h. | no |")

# item 8: M row
rep("M4 (optional) re-cut iris sprites for live sight on the old-rig path |",
    "M4 (optional) re-cut iris sprites for live sight on the old-rig path; M2 atlas pages: one 2048² page **per garment** (not per outfit), loaded only while that garment is worn; M3 checks each page's fill (75% at most, else a second 2048×1024 page for that garment's variant ends) and the worst mix against the phone budget. M1 `layers` block v2 per view (bands incl. `hairBack`, `waist`, `torsoTop` and, in K, `sheet`; `body`, per-band `order`, `group`/`z`/`zSwitch` (with `id` and `below`)/`split`/`offset`/`offsetWhen`/`window`/`holes`/`weights`/`bone`/`skinEnd`/`clipWhen` per part, a hand-written cover list (`covers`, `cover` with `onlyIn` contacts) per garment part, `.ov` ids for joint-overlap spans, `when` with all/any/none, option parts, sole heights, `under` as status and look md5 only, `waist_skin` locked) plus the merged `layers.all` block (present or passed only if so in every view the body can show). |")

# item 9: §5.1 item 4
rep("3. A fresh-eyes judge on each finished group (front set, each view, each variant wave), as T8 had.\n",
    "3. A fresh-eyes judge on each finished group (front set, each view, each variant wave), as T8 had.\n"
    "4. **Combination test** (WARDROBE_V2 §4) for every view before it ships: resolver sweep; region composites plus contact cells (about 3,900 crops); contact, poke-through, **ownership** (against each garment part's hand-written cover list, never the draw order; covered skin only inside the part's own windows or a contact's `onlyIn` windows; a joint's overlap span only over the piece on the other side of its joint) and **explicit-zone** (at every genital state and the motion caps) checks on a piece-id pass across the pose library, on W0's A7 joint sweep and outfit poke-through test until R5 lands, then re-run on R5, ETC2 off; one contact sheet to a fresh reviewer. About 45–75 min per view. A view ships only when every stack drawable in the front is drawable in it.\n")

# item 10: §5.2 locks
rep("So the front set can ship clothed even if a read is still pending.\n",
    "So the front set can ship clothed even if a read is still pending. `waist_skin` is look-locked (the no-belt drop shows more skin); B2 runs on the lowered, open-fly composite (no belt buckled, fly open). Sexual framing needs him awake (ES 2, EZ 3): asleep and undressed below the waist (no jeans, or fly open), the seated and lying views draw the sheet piece and every other view frames above the hips, so the explicit zone (genitals, buttocks) is never shown uncovered while he sleeps. A bare chest asleep is not explicit and needs no sheet or framing change.\n")

# item 11: §5.4
rep("The rig file is not handed to R5 until all six pass.\n",
    "The rig file is not handed to R5 until all six pass. Plus the WARDROBE_V2 §4.2 contact assertions.\n")

# item 12: §5.5 O2
rep("2× crops only of non-explicit areas, and any crop beside the full figure.\n",
    "2× crops only of non-explicit areas, and any crop beside the full figure. Plus one wardrobe mix sheet (the 17 covering stacks, full figures, clothed or cleared looks only).\n")

# item 13: W0
rep("outfit poke-through test, piece registry. Two cloud sessions: one tools and file format, one sweeps and tests |",
    "outfit poke-through test, piece registry; the combination-test harness (resolver sweep driver, region and contact-cell compositor, piece-id pass on the joint sweep), 4–8 h of code, in a cloud session on synthetic shapes. Two cloud sessions: one tools and file format, one sweeps and tests |")

# item 14: W5
rep("F cut after the clean master and B1 |",
    "F cut after the clean master and B1; the wardrobe front-set pieces of §3.2 C, E, F and G15 (code and cut 7–11 h; fills E3b, E3c, F4c, F5, the hems' hidden back halves and the G15 feet), and the variant-wave fills E3a, F4a (all fills together 13–20 h with reviews, 7–10.5 pod-h) |")

# item 15: W9
rep("| M1–M3 for the front set, then each view; N3 sheets |",
    "| M1–M3 for the front set, then each view; N3 sheets; the combination test per view (45–75 min each), and writing `layers.all` |")

# item 16: timeline
rep("Undressed states with the cleaned head locked until test 8 passes. |",
    "Undressed states with the cleaned head locked until test 8 passes. Front-set wardrobe pieces: code and cut 7–11 h and fills 13–20 h with reviews (W5, partly in parallel with the body pieces; E3a and F4a in the variant wave), the combination-test harness 4–8 h (W0, earlier, in a cloud session), and the front combination test 45–75 min (W9). The front set's end moves later by the part of those hours that can't run beside the body pieces; W5 states it when it plans. |")
rep("Profile, back-of-head, three-quarter and G14 heads drafted and frozen. |",
    "Profile, back-of-head, three-quarter and G14 heads drafted and frozen. Wardrobe pieces: side his right 5–7 h, 3–4.5 pod-h; side his left 2–3 h, 1–2 pod-h; back 5–7 h, 3–4.5 pod-h (F4a's side edges only after that view's heads pass test 9). |")
rep("| then | Seated and lying views; side rig pieces (I7); remaining variants (G11–G17). |",
    "| then | Seated and lying views; side rig pieces (I7); remaining variants (G11–G17). Wardrobe pieces: seated (K2) 6–8 h, 3–5 pod-h; lying (K4) 6–8 h, 3–5 pod-h. |")

# item 17: critical path
rep("The clean master's RESULT landing late slips A3, A5 and F.\n",
    "The clean master's RESULT landing late slips A3, A5 and F. E3b, E3c (or E3c0), F4c, F5, the front panels, the hems' hidden back halves and the G15 feet before the front set ships.\n")

# item 18: §7.2
rep("Total about **25–40 pod-hours, about $70–110** at $2.69/h, plus a small monthly fee for the art disk while it exists (check the price before creating; delete it once the 2× masters are copied out and the lead agrees).",
    "Total about 45–72 pod-hours, about $121–194 before idle time, including 20–32 pod-hours of wardrobe art (front 7–10.5, later views 13–21); idle gaps (allow about 10%) and the art disk's monthly fee come on top. At $2.69/h; check the art disk's price before creating it, and delete it once the 2× masters are copied out and the lead agrees.")
rep("- **Hard cap $130** of pod time for the pass unless the lead raises it. The Runpod balance is checked before any pod starts.\n",
    "- **Hard cap $185** of pod time for the whole canon pass (lead, DECISIONS EZ 1; no cuts). The Runpod balance is checked before any pod starts (ES 7). Order against the cap: front set, front variant wave, side his right, back, side his left, seated, lying. A view's pod work starts only when the money left under the cap covers its top estimate plus 10%; a view stopped at the cap does not ship and the rig holds at the views that did (WARDROBE_V2 §3.4).\n")

open(p, 'w', encoding='utf-8').write(s)
print("ok")
