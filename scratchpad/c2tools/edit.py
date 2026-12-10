import sys
R='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/rig2/'
def ed(path, pairs):
    p=R+path; s=open(p,encoding='utf-8').read()
    for o,n in pairs:
        c=s.count(o)
        if c!=1: sys.exit(f'{path}: count {c} for {o[:70]!r}')
        s=s.replace(o,n)
    open(p,'w',encoding='utf-8').write(s)

# FOR_THE_OWNER
ed('amend/FOR_THE_OWNER.md',[
("- **No cap on his weight:** it can go wherever his real health takes it, within what a real man his height can weigh.\n",
 "- **His weight range:** no +12 kg cap any more. It goes wherever his real health takes it, anywhere from about 60 to 120 kg at his height.\n"),
("- **When he's 6'1\":** about an hour after he gets up. He wakes a little under a centimetre taller, and from mid-morning to bedtime he's a little under 6'1\", by 7 or 8 mm. A night lying down gives it back.\n",
 ""),
])

# MIND1 item 2
ed('amend/requests/AGING15_MIND1.md',[
("No line for late growth (2 mm is never seen).",
 "No notice threshold for late growth (2 mm is below what he could see)."),
])

# DELTAS
ed('amend/DELTAS.md',[
("no notice line (2 mm is not seen)", "no notice threshold (2 mm is below what he could see)"),
("new **T47** (midday canon)", "new **T47** (canon at `spineLoad` 0.5, H3 open)"),
])

ptr = "(H3 is open for the lead, AGING §15.7.4 and §15.14: `spineLoad` 0.5 is about 1 h after waking, not midday. Build to 0.5, but don't pre-register the R2 daily-height frames or fix the pivot marks to ±8.5 mm until the lead rules; under reading B canon moves to `spineLoad` about 0.90–0.95 and the frames to about +16 / −2 mm.)"
ed('amend/requests/AGING15_CANON.md',[
("      `spineLoad` 0.5; N11);\n",
 "      `spineLoad` 0.5; N11; H3 open, see N11);\n"),
("      and so `lateGrowth` (+2 mm by 25) and `heightLoss` ride the same segments.\n",
 "      and so `lateGrowth` (+2 mm by 25) and `heightLoss` ride the same segments.\n      "+ptr+"\n"),
])
ed('amend/requests/AGING15_BODYLIFE.md',[
("    the canon pose as `spineLoad` 0 (fit, seated height, eye height for SELF_SIGHT's mirror) uses 0.5 instead.\n",
 "    the canon pose as `spineLoad` 0 (fit, seated height, eye height for SELF_SIGHT's mirror) uses 0.5 instead.\n    "+ptr.replace("pivot marks","fit or eye-height marks")+"\n"),
("      daily cycle (B4); body-life's balance and reach use the drawn stature.\n",
 "      daily cycle (B4, H3 open); body-life's balance and reach use the drawn stature.\n"),
])
print('ok')
