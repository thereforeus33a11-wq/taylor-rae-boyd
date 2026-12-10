# Request to the canon pass (CANON_PLAN, its production run and the clean master): body-life data and art for the front set, the L5 change, and garment-only commissions

From: the lead, for the body-life lane (BL = `rig2/life/BODY_LIFE_SPEC.md` §6, §8.4) and the maker lane (MK =
`rig2/life/MAKER_SPEC.md` §3.4 D, §7). BUILD_ORDER tier 0 rows 16–18 and lead item L1; DECISIONS FG (lead rulings:
the L5 change accepted; WV2 §7 carries the garment-only rule for commissioned garments too).
Owner of the work: the canon pass (`S/canon/CANON_PLAN.md`, "CP"). Nothing here edits CP; the lead adds these rows.

## 1. Into the front set now (BL §6; no adult read needed: data and clothed art)

| # | Data or art | Read by | CP group |
|---|---|---|---|
| A1 | **Tissue-depth map** per view (mm over bone; 0 over iliac crest, ribs, kneecap, shin, cheekbone) | flesh h₀ and Δshade (R10); the maker's cel shade (MK §3.4 A) | C13 |
| A2 | **Give map** (where flesh is free vs pinned) | attachment compliance (R10) | C13 |
| A3 | **Key light direction**, one vector per view and per face page | Δshade, sheen (R5, R20); the maker's bake | M1 |
| A4 | **Soft region polygons** with their driving bones; **touch region polygons** (`touchmap.json`); **body landmarks** (`bodymap.json`), all cut from the same pieces | physics, touch, IK (R10, R12, R14, R16); the maker's measurements (MK §3.5) | M1 |
| A5 | **Band lines**: each jeans waistband, bandeau top and bottom, straps, socks, choker, cuffs, belt loops (polylines with widths) | fit (R19); made garments' bands | E/F, M1 |
| A6 | **Capsules**: hands (each variant), forearms, upper arms, thighs, shins (segment, radius, depth interval) | self-contact (R10, R16) | M1 |
| A13 | **Clothed bulge states** per jeans and the briefs × flaccid, partial, full (WV2 places them as front-panel option parts in `waist` sub-z 1; the briefs' set waits for underwear, CP L8) | the clothed path (R24) | E3, F4 |
| A15 | **Phone-holding hand**, his left and right: grip from the front, thumb free, 3 thumb states (rest, over the screen, pressed); **two-thumb typing** hands | `phone` activity (R18) | G |
| A16 | **Phone prop**: front, back (his Closet `phone.case`, recoloured live), edge; screen glow overlay | `phone` | — |
| A17 | **Palm on the glass** (foreshortened arm toward the viewer), **fingertips toward the glass** | effector to screen | G |
| A18 | **Grab for balance** (fingers spread, arm out), **hand flat on a surface**, **swat** (edge-on hand in motion), **shaded-eyes hand** | reflexes, plans, light (R15, R17) | G |
| A25 | **Room set**: floor, back wall, bed, chair, mirror frame and mirror mask, doorframe, desk, each with depth, occlusion mask and place anchors, in the room camera's perspective | room (R21) | new |

Gate for all of these: none (data, clothed art or scenery). Data inherits the view's look md5.

## 2. Right after the front cut (BL §6)

| # | Data or art | Read by | Gate |
|---|---|---|---|
| A7 | **Wrinkle overlays**, 2–4 states per loose area: jeans knee straight, knee bent, seated crotch drag, stacked hem; tee hem rest and compressed; sleeves | cloth (R19) | none |
| A8 | **Sheen masks** (chest, belly, back, neck, armpits, upper lip, forehead); **body flush spread masks**; **goosebump masks** and a bump detail tile; **tension maps** (abs, obliques, quads, glutes, upper arms) | skin channels (R20) | masks over nude areas go with those pieces' R2 art reads |
| A9 | Blanch, redness and sock-line tint references (code) | skin (R20) | none |

## 3. The L5 change (lead ruling, DECISIONS FG; BL §6 A11, §5.5)

CP L5 today: "Genitals: part of the pelvis piece, no secondary motion." **Changed to:** the genital region is **its own
soft piece** (`genital`, driven by `pelvis`), with painted states (flaccid, partial, full; scrotum relaxed and tight;
cold-shrunk) and secondary motion (pendulum, wobble, contractions, dents), placed **in the pelvis band** (WV2 §3.2 row 4,
sub-z 0.5, over the pelvis skin) and **under the explicit-zone mask** (WV2 §4.2), like the pelvis skin.
- C3 (the pelvis piece) is cut so the genital piece is separate, with the pelvis skin painted under it where it lifts.
- The states (A11) each pass their own two-panel R2 art read before use; the rendered-frame reads follow (BL §9, G3).
- The jeans front panels (E3/F4, WV2 §3.4) run down to the lowest row of the genital piece's envelope (all states at
  their motion caps), so no clothed stack can show it.
- The same change has gone to the wardrobe lane (`rig2/life/requests/WARDROBE_bodylife.md`), which settles the band and
  z-order in WV2 before R10.

## 4. Garment-only rule for commissioned garments (MK §3.4 D, MK fixed line 6; WV2 §7)

When he commissions a garment he designed (MK §3.4 D, through WV2 §7's path), every hosted picture call for it is
**garment-only**: the garment alone on a plain background, never with his body, a mannequin or any body in it
(the same framing as the maker's printed route, MK §3.4 C). The fill over his
body runs on the pods (CP POD-FILL) or in code, as for canon garments. WV2 §7 today allows "$0–3 of hosted clothed
drafts"; for commissions of his garments those drafts are garment-only. Nothing nude ever goes to Venice: the explicit
zone (genitals, buttocks) uncovered, as WV2 and EZ define it (DECISIONS FG; a bare chest is not masked).

## Tests that show it's done

- A1–A6 and A25: the files exist per view in the front set, validate against R9's schemas (`bodymap.json`,
  `touchmap.json`), and carry the view's look md5; every A4 polygon and A5 band line lies on the pieces it was cut from
  (a pixel-overlap check per polygon); each A6 capsule sits inside its limb's alpha.
- A13, A15–A18: each passes CP's own §4.10 checks (crispness, ink, recomposite gate) like any front-set art.
- A7–A9: present for the loose areas and zones named; A8 nude-area masks are held until their pieces' R2 art reads pass.
- L5: the front set has a separate `genital` piece in the `pelvis` band at sub-z 0.5 with the explicit-zone mask; the
  combination test's explicit-zone and ownership checks pass with it at every state and motion cap.
- Commissions: a dry run of WV2 §7 for a made garment sends only garment-only prompts and images (a scan of the job's
  hosted calls finds no body or person term and no body image).

## When it can land

- §1: now, in the front set (BUILD_ORDER row 16, about d2–6). R5, R10, R12, R14 and R16 have no real numbers without it.
- §2: right after the front cut (row 17, about d4–7).
- §3: the separate `genital` piece in the front set's C3 cut (row 24, about d2–6), so the pelvis isn't cut twice; its
  states (A11) and their reads with row 52 (about d8–20).
- §4: now, as a rule in WV2 §7 and the commission path; the first commission is after M4 (after H29).
