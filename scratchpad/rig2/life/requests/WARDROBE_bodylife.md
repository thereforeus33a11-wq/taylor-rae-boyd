# Request to the wardrobe lane (WARDROBE_V2 "WV2", its fix → confirm loop, WD0 and WD1): physics blocks, dressing phases, the fit report, the genital piece's band, and garment-only commissions

From: the lead, for the body-life lane (BL = `rig2/life/BODY_LIFE_SPEC.md` §2.10, §8.3 "Wardrobe v2 and the maker",
§8.4) and the maker lane (MK = `rig2/life/MAKER_SPEC.md` §3.3, §3.7, §7 WD row). BUILD_ORDER rows 15 and 30; DECISIONS FG.
Owner of the work: the wardrobe lane (`S/canon/WARDROBE_V2.md`, WD0 in `S/wardrobe_build`, WD1 with R6). This file is
a request; nothing in BL or MK edits WV2.

## 1. A `phys` block and a fabric id on every item (BL §2.10.5, §2.10.6)

- Each v2 item gains `fabric` (a row id of `js/rig2/phys/fabrics.json`, R9) and a `phys` block in BL §2.10.6's shape:
  `{kind: "tight" | "loose" | "mixed", fabric, bands: [{id, along, restCircMm, widthMm}], anchors: [{seam, bone}],
  strips: [{part, from, to, cols, rows}], hemFreeMm, closures, layerZone, level}`. Physics reads only that block.
- `along` names a band line from the canon pass (BL §6 A5) or a body row; `restCircMm` is never 0 (MK §3.3: filled in
  before saving).
- Starting fabric ids for the canon pieces (E, for WD to confirm against OUTFIT_SPEC; values are BL §2.10.5's rows):
  baggy jeans `denim_rigid`; skinny jeans `denim_stretch`; crop tee `jersey`; bandeau `rib_knit` with an `elastic`
  edge; straps `elastic`; choker, cuffs and belts `leather`; socks `rib_knit`; boots rigid (`sim: "rigid"`). Pieces that
  aren't cloth (piercings, polish) get no `phys` block.
- Loose parts as BL §2.10.4's strip table (baggy legs 2 × 6 × 14, belt rope 14, tee hem 1 × 10 × 3, tee sleeves 2 × 6 × 4).
- Made items arrive with their block already written by the maker (MK §3.3); WD stores and passes it unchanged.
- `drawState` and the layers block are unchanged by this; the block is data riding with the item.

## 2. Dressing steps carry their body part and phase (BL §2.10.4 "Dressing", §4.6)

So the `dress` activity (R18) can time his real motion to the moment the layer changes:
- every `off`, `on` and `opt` step gains `part` (the body part the motion works on: `legs`, `leg_L`, `leg_R`, `torso`,
  `head`, `arm_L`, `arm_R`, `hand_L`, `hand_R`, `neck`, `waist`, `foot_L`, `foot_R`) and `phase`: the fraction of the
  step's `ms` at which the drawn layer switches (0..1; E defaults: pulling on 0.6, pulling off 0.4, buckles and hooks 0.8);
- where a step's motion grips the garment, `grip` names the grip points (e.g. waistband front, hem left), which
  `cloth.js` attaches to his hand capsules while the step runs (BL §2.10.4);
- the planner, `tick` and the server read `ms` exactly as today; `part`, `phase` and `grip` are extra fields that only
  the body reads. Under the hold, the `dress` activity runs only the steps `held()` lets through (BL §1.5).

## 3. The fit report (BL §2.10.6, MK §3.7; DECISIONS FG on R19)

- `fit.js validate()` (R19) returns the fit report data for an item on his current body: per band the press in mm,
  hem clearances, ride-up with arms up, poke-through poses, and the on/off result.
- The on/off result is MK §3.6's real check (lead ruling): an opening must stretch, at its fabric's maximum stretch,
  past the widest part of his body it passes, with closures opened first; "falls off" only when the band is looser than
  every row below it with nothing holding it up.
- WD stores the last report per item and body condition, and the planner uses its result honestly: an `on` step for an
  item whose result is "can't go on" is answered with the reason in his words ("[Your skinny jeans won't go over your
  hips.]"), the same way a blocked slot is answered today. When his condition moves past 0.1 the report is re-run
  (BL §2.15).
- The maker shows the same report in plain words at the sewing table; ON YOU can say "the waistband presses in".
- Under MINOR, cloth and fit simulate exactly what `shownState` shows (WV2 §3.6: the usual plus plain `adult: false`
  extras; DECISIONS FG).

## 4. The genital piece's band and z-order, settled before R10 (DECISIONS FG; BL §6 A11, §5.5; CP L5 change)

WV2 §3.2 row 4 already puts the `genital` piece in the `pelvis` band at sub-z 0.5 with the explicit-zone mask, and §3.3
keeps every state and its motion caps inside the jeans' front panel. Asked:
- keep that through the confirm loop and mark it settled (no further moves without the lead);
- state it for the other views the same way: side (pelvis band, near-leg rules of §3.2 "Side and walk views"), back
  (no genital piece; the seat regions bind the seat panel), seated and lying (under the K sheet's rules);
- the front panels' lower edge is the lowest row of the genital piece's envelope at every state and motion cap, so the
  ownership and explicit-zone checks run at every state and cap;
- R10 builds its soft regions from this (the genital region is a soft region of its own, BL §2.2), so it must be fixed
  before R10 meets real meshes.

## 5. Garment-only rule for commissioned garments (WV2 §7; DECISIONS FG; MK §3.4 D)

WV2 §7's "Clothes he makes" already says garment images he makes are garment-only. Add the same in §7's main path for a
**commission of a garment he designed**: every hosted picture call for it is garment-only (the garment alone on a plain
background, never his body, a mannequin or any body); the fill over his body runs on the pods (CP POD-FILL) or in code;
its "$0–3 of hosted clothed drafts" are garment-only drafts in that case. The same rule has gone to the canon pass
(`rig2/life/requests/CANON_bodylife_front_set.md` §4).

## Tests that show it's done (WV2 §6.4's suite; WD0 then WD1)

- Every cloth item in the v2 table has a `fabric` id that exists in `fabrics.json` and a `phys` block that passes
  `fit.js validate()` (R19, or its schema from R9 until R19 exists); no `restCircMm` is 0.
- Every dressing step has `part` and `phase`; plan goldens are unchanged in order and `ms`.
- A stub fit report saying "can't go on" makes the planner refuse that `on` with the reason; a report under 0.1
  condition change is not re-run, one over it is.
- Under the hold, the steps the body receives are exactly those `held()` lets through.
- Genital piece: the combination test's explicit-zone and ownership checks pass at every genital state and motion cap
  in every clothed stack, front view now and each new view as it lands.
- WV2 §7 text carries the commission rule; a dry run of a made-garment commission sends no body term or body image.

## When it can land

- §4 and §5: in the current fix → confirm loop (now), so WD0 starts from them and R10 has the band before real meshes.
- §1 and §2: WD0 (BUILD_ORDER row 15, about d2–8).
- §3: WD1 with R6 and R19 (rows 30 and 37); the stored-report field can go in WD0.
