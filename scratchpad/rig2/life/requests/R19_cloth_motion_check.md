# Request to the wardrobe lane and the canon pass (WARDROBE_V2 §4 combination test; CANON_PLAN W0 harness and W9 gates): a cloth-motion check on the piece-id pass when R19 lands

From: the lead, for the body-life lane (BL = `rig2/life/BODY_LIFE_SPEC.md` §2.10.4, §6 A24, §8.3) and the wardrobe lane
(WV2 = `S/canon/WARDROBE_V2.md` §3.2, §4.2). BUILD_ORDER row 37 (R19). DECISIONS FM (wardrobe v2 merge: BL checked, no
blocking conflict; this gap noted for R19).
Owner of the work: the combination test (WV2 §4; its harness is W0's, CANON_PLAN §6.2; it runs per view in W9). This file
is a request; nothing in BL edits WV2 or CANON_PLAN.

## Why

The combination test checks still frames. Step 2's crops are at rest, and step 3's pose sweep poses the rig frame by
frame with the cloth on but settled. Once R19 lands, cloth moves on its own between and during poses:
- the **baggy jeans legs** become particle strips (2 × 6 × 14, anchored at the waistband, crotch seam and knee drape;
  3–4 Hz tube lag), and the **studded belt** a rope of 14 particles with the buckle as an extra mass at its lowest point
  (2.0–2.5 Hz swing); both answer the phone field, his motion and a tug (BL §2.10.4);
- the **dressing in-between drawings** (BL §6 A24: tee half over the head, one arm in a sleeve, jeans at the knees,
  boot half on) appear mid-step, with the strips attached to his hand capsules at the step's grip points.

Nothing today checks that moving cloth against the parts of WV2 §3.2 that are fixed in a bone's frame: the thigh switch
rows (the two clipped draws of every switched leg piece), the cover windows (rip windows and the front panel's rip
holes, the open-fly V, the boot collar openings) and the seam lines (the panel's lower edge over the tube, the hole
edges, the cut row, leg tube and leg end, belt and loops, the upper arm's shoulder clip).

## What is asked

When R19 lands, WV2 §4.2 gains a **cloth-motion step** on the piece-id pass, run per view in W9 beside step 3:

1. **Runs.** `phys` on, seeded, fixed-step headless (`body.stepHeadless(t)`), so a run is repeatable. For the 17-stack
   covering set plus the 20 leg-end mixes per side, through:
   - step and walk frames, abduction to 45°, adduction to 30°, the crossed and the lifted thigh entering and leaving
     the switch (the hysteresis both ways), knee bends with the hem stacking;
   - a phone shake and a short drop (g_eff), and a tug on each loose part (a hem, the belt's hanging end) to the
     strip's long-range limit and its release;
   - every dressing step that has in-between drawings, at phase 0, at the step's layer-switch `phase` and at 1.
   Frames are sampled at every rendered frame of each run (not only at rest).
2. **Checks on every sampled frame**, exactly as step 3 defines them, with the cloth where the strips put it:
   - **ownership** against each garment part's hand-written cover list, its contacts and `onlyIn` windows as drawn at
     that frame (the straight and knee-bent tubes' rips both);
   - **explicit zone**: 0 mask pixels on top in every stack clothed below the waist, at every genital state the run
     passes through;
   - **gaps**: no background inside the silhouette; under every rip that moves past the skin outline, the inside panel;
   - **rip holes**: each rip stays inside its panel hole (the hole's drift margin, measured with the cloth settled,
     holds under motion; if not, the margin is re-measured from these runs, never the check loosened);
   - **thigh switch rows**: the switched and unswitched clips of every leg piece meet with no gap and no doubled pixels
     at the row, the strips never move a tube particle across the row so the clips tear, and no switched piece rises
     above the switch ceiling;
   - **belt**: the hanging ends stay over a crossed or lifted thigh (WV2 §3.2), the loops over the belt;
   - **seams**: the 3 px ring rule on every seam line above, including the panel's lower edge and hole edges with the
     tube moving under them;
   - **bands**: no piece ever changes band or sub-z by strip motion (WV2 §3.2 cloth paragraph).
3. **In-between drawings** are garment parts like any other: each carries its own cover list (`covers`, `cover`) in the
   rig file and is refused by the validator without one.
4. **Pass bar** as WV2 §4.2: 0 gap px, 0 ownership failures, 0 explicit-zone px, every contact assertion holds, all
   seams clean. Runs that compose his art go here, never in a cloud session; full figures only around the explicit zone.

Until R19 lands, step 3 stays as it is (cloth settled), and nothing here blocks the front set.

## Tests that show it's done (W0's harness suite, on synthetic shapes, in a cloud session)

- **Repeatable:** two runs with the same seed give identical piece-id frames (hash equal); a different seed changes them.
- **Rip hole:** a synthetic strip pushed so a rip crosses its panel hole's edge fails the hole check on that frame and
  names the rip and the frame.
- **Switch row:** a synthetic tube whose particle is carried across the switch row so the two clips part by 2 px fails
  the seam ring; doubled pixels at the row fail ownership.
- **Belt:** a hanging end drawn under a switched thigh fails the belt assertion.
- **In-between:** a dressing in-between part with no cover list is refused by the validator; one whose skin shows
  outside its windows fails ownership.
- **Explicit zone:** a synthetic mask pixel on top in a clothed, moving frame fails with a count of 1.
- **Band:** a strip step that would move a piece to another band or sub-z is refused.
- **Real art (here, W9):** the front set passes the cloth-motion step at the pass bar before R19's cloth is switched on
  for him; each later view passes it before it ships.

## When it can land

- The harness extension: with R19 (BUILD_ORDER row 37, about d15–28); its pure parts can be written earlier on synthetic
  strips.
- The per-view run: in W9 for the front once R19's cloth is in, and for each later view when that view is gated.
