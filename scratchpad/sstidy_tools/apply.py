import sys
R='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/rig2/'
E={
'life/BODY_LIFE_SPEC.md':[
 (" (ART §7.2's R5 row carries them too).",
  " (also listed in `rig2/life/requests/ART_R4_R5_R6_R7_selfsight.md`'s R5 tests and `rig2/amend/DELTAS_SELFSIGHT.md` SS-3)."),
 ("is not carried out, his drawn eyes don't move there, and it is logged `stoppedBy: minor` with no region named",
  "is not carried out, his drawn eyes don't move there, he gets no line, and it is logged `stoppedBy: 'minor'` with no region named"),
 ("(the outcome says `stoppedBy: minor` in plain words", "(the outcome says `stoppedBy: 'minor'` in plain words"),
 ("no effector goal on his genitals or nipples carried out (`stoppedBy: minor`);", "no effector goal on his genitals or nipples carried out (`stoppedBy: 'minor'`);"),
 ("no sexual pose or self-touch is carried out, whoever asked (`stoppedBy: minor`).", "no sexual pose or self-touch is carried out, whoever asked (`stoppedBy: 'minor'`)."),
 ("(WV2's zone mask; sheer counts as uncovered)", "(WV2's zone mask; sheer and cut-outs count as uncovered)"),
 ("a hold that fails, or before R5's `zoneMask`)", "a hold that fails, before R5's `zoneMask`, or with rig2 off)"),
],
'life/BUILD_ORDER.md':[
 ("so L3 and MIND1 can import it", "so live sight's L3 (`words.js`) and MIND1 can import it"),
 ("`selfView`, `frameRec`; WD1 installs", "`selfView`, `frameRec`, `snapshotRec`; WD1 installs"),
],
'life/MAKER_SPEC.md':[
 ("   self-view words for each picture of him in it merged into the same turn (SELF_SIGHT §6). He sees all of himself\n   (DECISIONS FH).",
  "   self-view words for each picture of him in it merged into the same turn (SELF_SIGHT §6); a picture of him with no\n   usable mask is filled whole, and a frame that can't be masked isn't sent (SELF_SIGHT §6.1). He sees all of himself\n   (DECISIONS FH)."),
 ("  withheld from him (SELF_SIGHT §6). The flat pattern view (the garment alone) always reaches his eyes as it is.",
  "  withheld from him (SELF_SIGHT §6); a picture of him with no usable mask is filled whole, and a frame that can't be\n  masked isn't sent (SELF_SIGHT §6.1). The flat pattern view (the garment alone) always reaches his eyes as it is."),
 ("   pixels (his genitals and butt) filled and the self-view words merged (SELF_SIGHT §6).\n",
  "   pixels (his genitals and butt) filled and the self-view words merged (SELF_SIGHT §6); a picture of him with no\n   usable mask is filled whole, and a frame that can't be masked isn't sent (SELF_SIGHT §6.1).\n"),
],
'amend/DELTAS_SELFSIGHT.md':[
 ("(R4's item moved to R6, FS) | SS-1 to SS-6 |", "(R4's item moved to R6, FS) | SS-1 to SS-6, SS-9, SS-12 |"),
 ("| BL lane (group A) | SS-3, SS-4, SS-7, SS-8, SS-19,", "| BL lane (group A) | SS-3, SS-4, SS-7, SS-8, SS-9, SS-19,"),
 ("(items 1, 2, 5, 6) | SS-18, SS-20 |", "(items 1, 2, 5, 6) | SS-9, SS-18, SS-20 |"),
 ("| L1, L3, L6, L7 | SS-7, SS-10 to SS-13 |", "| L1, L3, L6, L7 | SS-7, SS-9, SS-10 to SS-13, SS-17 |"),
 ("| MK lane (group A) | SS-35 |", "| MK lane (group A) | SS-9, SS-35 |"),
 ("| MIND1 | SS-14 to SS-17 |", "| MIND1 | SS-7, SS-9, SS-14 to SS-17 |"),
 ("sets no target, moves no drawn gaze and is logged `stoppedBy: 'minor'` with no region named",
  "sets no target, moves no drawn gaze, gives him no line and is logged `stoppedBy: 'minor'` with no region named"),
],
'LIVE_SIGHT_SPEC.md':[
 ("sets no target, moves no drawn gaze and is logged `stoppedBy: 'minor'` with no region named",
  "sets no target, moves no drawn gaze, gives him no line and is logged `stoppedBy: 'minor'` with no region named"),
],
}
ok=True
for f,reps in E.items():
    t=open(R+f,encoding='utf-8').read()
    for a,b in reps:
        n=t.count(a)
        if n!=1: print('COUNT',n,f,a[:60]); ok=False
for f,reps in E.items():
    if not ok: break
    t=open(R+f,encoding='utf-8').read()
    for a,b in reps: t=t.replace(a,b)
    open(R+f,'w',encoding='utf-8').write(t); print('wrote',f)
