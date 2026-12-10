# Request to the canon pass (cut work order), from W0b's sweep on R0's real ranges (DECISIONS FI, 10 Dec)

Building a figure on R0's real joint ranges showed 2D needs the real front cut will have too. Add to the cut work order:
1. z-switches for an arching back, shoulder retraction, and wrist flexion with the hand behind the hip;
2. a clavicle cap that stays on through a 40° shrug;
3. landmark names exactly as in canon_tools/checks/landmarks_required.json (taken verbatim from ARTICULATION_SPEC §2.2's R and E rows): that file is the single source the cut writer uses;
4. hidden paint fully covered at rest; the mouth interior is drawn under the lips and clipped by the mouth stencil, so it shows 0 px with the mouth closed.
Tolerances in the readiness checks (15 mm depth, 99.5% joint cover, 1 px garment edge) get tuned on the first real test cut.

Added 10 Dec (DECISIONS GA, from the W0a and W0b checks):
5. Each z-switch fires at or before the angle where its overlap first shows: never a band that only fires past it (the synthetic thigh switch at −3/h2 failed at −5). Hysteresis at least 2° (min_hysteresis_deg).
6. halo_dist is set per figure from the measured width of its widest soft edge, not left at 16 px. Wide blurred edges fail the alpha gate at 16, and that failure is correct.
7. Library poses are legal under the governor: a pose that needs a partner channel to relieve a combined limit carries it (armsUp carries shoulderOut). Any clamp of a library pose is a failure.
8. Readiness tolerances are in mm × bodyPxPerMm (1.5 on the front master): joint gap radius 100 mm, minimum hole 5 mm, poke edge 2.5 mm, minimum overlap 15 mm, to be tuned on the first real cut.
9. Atlas: steady view 96 MB RGBA / 24 MB ETC2; a view change may peak at 128 / 32 while both views' pages are resident. The outgoing view's pages are freed once the incoming view's first frame is drawn.
