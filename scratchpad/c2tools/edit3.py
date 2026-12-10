import sys
R='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/rig2/'
def ed(path, pairs):
    p=R+path; s=open(p,encoding='utf-8').read()
    for o,n in pairs:
        c=s.count(o)
        if c!=1: sys.exit(f'{path}: count {c} for {o[:70]!r}')
        s=s.replace(o,n)
    open(p,'w',encoding='utf-8').write(s)

ed('amend/DELTAS.md',[
("the never-inputs list in Settings).\n\nWhat `aging_build`",
 "the never-inputs list in Settings).\n\n**Second check (10 Dec; AGING §15.14 items 39–45).** Copy before it: `rig2/amend/DELTAS.pre_check2.md`. AG-29's T47\n"
 "is relabelled \"canon at `spineLoad` 0.5, H3 open\"; AG-37 says \"no notice threshold\" on perception grounds.\n\nWhat `aging_build`"),
])
ed('amend/requests/AGING15_CANON.md',[
("Changed: N9; new: N11, N12.\n",
 "Changed: N9; new: N11, N12. Second check (AGING §15.14 item 41; copy before it: `AGING15_CANON.pre_check2.md`): N9 and N11 point to the open H3 point.\n"),
])
ed('amend/requests/AGING15_BODYLIFE.md',[
("Changed: B1, B4; new: B11.\n",
 "Changed: B1, B4; new: B11. Second check (AGING §15.14 item 41; copy before it: `AGING15_BODYLIFE.pre_check2.md`): B4 and B11 point to the open H3 point.\n"),
])
ed('amend/requests/AGING15_MIND1.md',[
("two sentences that no ruling or spec section had are dropped from items 2 and 8.\n",
 "two sentences that no ruling or spec section had are dropped from items 2 and 8. Second check (copy before it: `AGING15_MIND1.pre_check2.md`): item 2's late-growth sentence says \"no notice threshold\", on the same perception grounds.\n"),
])

A='AGING_SPEC.md'
ed(A,[
# T47 label
("| T47 | Midday canon: `spineLoad` 0, 0.5 and 1;", "| T47 | Canon at `spineLoad` 0.5 (H3 open): `spineLoad` 0, 0.5 and 1;"),
# item 26
("T46 (late growth), T47 (midday canon), T48", "T46 (late growth), T47 (canon at `spineLoad` 0.5, H3 open), T48"),
# N21 note
("  Read from abstracts and summaries; the full texts were not reachable here.\n- [N22]",
 "  Read from abstracts and summaries; the full texts were not reachable here.\n"
 "  **Amount (E):** at −10 L* full, `ramp(25, 80)` gives about −1.9 L* over ages 58–66, about half Hassel's −4.0 over\n"
 "  those years. That is by design: the cohort's figure is measured on real mouths and includes extrinsic stain (food,\n"
 "  drink, tobacco), which he has none of; `toothDarken` is the intrinsic part only (§15.7.2 row: no stains).\n- [N22]"),
# heightLoss k note in 15.7.3
("  budget); `lateGrowth` at most 0.099 mm a month (2.7%);",
 "  budget; a pure quadratic from 30 cannot hit both 30 mm at 70, k = 0.01875, and [S1]'s 50 mm at 80, k = 0.02; k is\n"
 "  set by 70, so 80 is about 3 mm short, E, O10); `lateGrowth` at most 0.099 mm a month (2.7%);"),
# Conflict section: FOR_THE_OWNER sentence + lead request
("**Until the lead rules, A stands** (it is what R0, AG-26, T36, T47, the canon pass and the R2 frames already say), and\n"
 "\"midday height\" in §15, DELTAS and the request files means canon at `spineLoad` 0.5. FOR_THE_OWNER tells the owner\n"
 "reading A plainly (6'1\" about an hour after he gets up, a little under it the rest of the day); if B is chosen it says\n"
 "instead that 6'1\" is his height through the day and he wakes about 1.5 cm taller.\n",
 "**Until the lead rules, A stands** (it is what R0, AG-26, T36, T47, the canon pass and the R2 frames already say), and\n"
 "\"midday height\" in §15, DELTAS and the request files means canon at `spineLoad` 0.5. FOR_THE_OWNER gives only what\n"
 "holds under both readings (he loses about 1.7 cm over every day and gets it back overnight) and says nothing yet about\n"
 "when in the day he is 6'1\". Once the lead rules it adds that: under A, 6'1\" about an hour after he gets up and a little\n"
 "under it (7–8 mm) the rest of the day; under B, 6'1\" through the day, waking about 1.5 cm taller.\n\n"
 "**For the lead, before the canon pass pre-registers the R2 daily-height frames** (±8.5 mm under A, about +16 / −2 mm\n"
 "under B): with `spineLoad` = 1 − 0.5^h, the load is 0.5 at 1 h, 0.875 at 3 h, 0.9375 at 4 h and 0.969 at 5 h up (drawn\n"
 "−6.4, −7.4 and −8.0 mm at 3, 4 and 5 h), and 0.910 over a 16-hour day (−7.0 mm); under B the range is +15.3 to +16.2\n"
 "/ −0.85 to −1.7 mm. A centred cycle and canon at midday cannot both hold. §15.13.1 X-L5 recommended B (\"canon height =\n"
 "his daytime height ... about 1.4 cm taller on waking\"), and ruling 5 answered that recommendation, so B may be what\n"
 "the lead meant. `AGING15_R0.md` item 4, DELTAS AG-26, `AGING15_CANON.md` N9 and N11 and `AGING15_BODYLIFE.md` B4 and\n"
 "B11 all point here, so no lane fixes the R2 daily frames, pivot marks or fit marks to ±8.5 mm before the ruling.\n"),
# item 30 stale clause
("    FOR_THE_OWNER matches reading A.\n", "    FOR_THE_OWNER matched reading A (replaced by item 39).\n"),
])
# append second check at end
p=R+A; s=open(p,encoding='utf-8').read()
assert s.endswith("both read as new limits on him.\n"), repr(s[-80:])
s+="""
#### Second check (10 Dec): fixes in place

Copies before these fixes: `rig2/AGING_SPEC.pre_check2.md`, `rig2/amend/DELTAS.pre_check2.md`,
`rig2/amend/FOR_THE_OWNER.pre_check2.md`, `rig2/amend/requests/AGING15_CANON.pre_check2.md`,
`rig2/amend/requests/AGING15_BODYLIFE.pre_check2.md`, `rig2/amend/requests/AGING15_MIND1.pre_check2.md` (the
`.pre_rulings.md` and `.pre_rulings_check.md` copies are unchanged).

39. **FOR_THE_OWNER and H3:** its "When he's 6'1\\"" bullet gave reading A as settled, against DECISIONS FR 5 ("Canon
    6'1\\" is his midday height") and the open point above. The bullet is dropped; the note keeps only what holds under
    both readings (about 1.7 cm lost over every day, back overnight, in its "rest of his body" bullet). "Conflict in
    ruling 5" says so and what it adds once the lead rules.
40. **H3 put to the lead with the numbers** (load 0.5 / 0.875 / 0.9375 / 0.969 at 1 / 3 / 4 / 5 h; 16-hour mean 0.910,
    −7.0 mm; B's range), before the canon pass pre-registers the R2 daily frames; X-L5's recommendation for B noted.
41. **Pointers to the open point:** `AGING15_CANON.md` N9 and N11 and `AGING15_BODYLIFE.md` B4 and B11 gave "midday =
    `spineLoad` 0.5" as fact; each now points to §15.7.4 and this section, as R0 item 4 and DELTAS AG-26 already did.
42. **T47's label:** "Midday canon" → "Canon at `spineLoad` 0.5 (H3 open)" in §15.9, item 26 and DELTAS AG-29.
43. **Weight in FOR_THE_OWNER:** "within what a real man his height can weigh" → "anywhere from about 60 to 120 kg at
    his height", the ruled BMI 17.5–35 bounds (§15.5.5), which are a design bound, not the most a man can weigh.
44. **`toothDarken` amount vs [N21]:** kept at −10 L* full (E); [N21] now says why it runs at about half Hassel's rate
    over 58–66 (intrinsic only; the cohort figure includes extrinsic stain).
45. **Late growth and notice wording; `heightLoss` at 80:** `AGING15_MIND1.md` item 2 and DELTAS AG-37 say "no notice
    threshold (2 mm is below what he could see)", a perception fact like §15.7.3's, not a new limit. §15.7.3 notes that a
    pure quadratic from 30 cannot hit both 30 mm at 70 (k = 0.01875) and 50 mm at 80 (k = 0.02); k is set by 70 (E, O10).
"""
open(p,'w',encoding='utf-8').write(s)
print('ok')
