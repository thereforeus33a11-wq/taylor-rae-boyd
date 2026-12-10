import sys
R='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/rig2/'
def rep(path, pairs):
    p=R+path; s=open(p,encoding='utf-8').read()
    for a,b in pairs:
        n=s.count(a)
        if n!=1: sys.exit(f'{path}: {n} matches for {a[:70]!r}')
        s=s.replace(a,b)
    open(p,'w',encoding='utf-8').write(s)
PTR='(a function of the years under a yes since 29, §15.7.6; equals `ramp(29, 43)` for a yes from day 0)'
rep('AGING_SPEC.md',[
 # O14
 ("Grooming acts stay out, except shaving, waxing and trimming chest and belly hair if the owner answers yes (§15.7.6).",
  "Grooming acts stay out, except shaving, waxing and trimming chest and belly hair once the owner answers yes, and for as long as any has grown, including after a later no (§15.7.6)."),
 # §15.7.2 row
 ("| `ramp(29, 43) → 1.0` × `ownerShare` (0 or 1); map 0.0003 a day",
  "| `ramp(29, 43) → 1.0` × `ownerShare` (0 or 1) "+PTR+"; map 0.0003 a day"),
 # §15.8.3 aged
 ("new `aged` (accumulated amounts for rows with a life factor, §15.6.3); `told`",
  "new `aged` (accumulated amounts for rows with a life factor, §15.6.3, and `chestBellyHair`'s amount reached, §15.7.6, whose curve here is its `ownerShare` 1 run); `told`"),
 # T48 paragraph in Lead rulings FV
 ("  (60 > 48.3); both hold for any `W0` between 60.3 and 96.3 kg, so the measured `W0` can replace it if it falls there.\n",
  "  (60 > 48.3). Case 1 holds for any `W0` under 96.3 kg; case 2 reaches the bound within 3 years for `W0` from about 63\n"
  "  to 96.3 kg, and the day it gets there depends on `W0` (about 700 at 72.0; re-simulated with §15.5.5's steps: day 1081\n"
  "  at 63.0, 937 at 65, 565 at 80, and not within 3 years at 62 or below). With the measured `W0`, case 2's day is\n"
  "  re-read from the same simulation.\n"),
 # change list
 ("55. **§15.12:** the `rows_calc.py` note says it now prints the daily-height table and the notice ages.\n",
  "55. **§15.12:** the `rows_calc.py` note says it now prints the daily-height table and the notice ages.\n"
  "56. **Fix round 1, T48 range:** \"both hold for any `W0` between 60.3 and 96.3 kg\" → case 1 under 96.3 kg; case 2\n"
  "    within 3 years from about 63 to 96.3 kg, its day depending on `W0` (about 700 at 72.0).\n"
  "57. **Fix round 1, O14:** grooming acts \"if the owner answers yes\" → \"once the owner answers yes, and for as long as\n"
  "    any has grown, including after a later no\" (§15.7.6).\n"
  "58. **Fix round 1, §15.7.2 `chestBellyHair` row:** formula gains the pointer \"a function of the years under a yes\n"
  "    since 29, §15.7.6; equals `ramp(29, 43)` for a yes from day 0\".\n"
  "59. **Fix round 1, §15.8.3:** `aged` names `chestBellyHair`'s amount reached, so its bounds (curve at `ownerShare` 1)\n"
  "    and max-merge cover it.\n"
  "60. **Fix round 1, outside this file:** DELTAS AG-39 (pointer; notice once any has come in); `AGING15_R0.md` item 9\n"
  "    (pointer; grooming state wording); `AGING15_MIND1.md` item 2 (one sentence, not two parentheticals).\n"),
])
rep('amend/DELTAS.md',[
 ("| New, F: `ramp(29, 43) → 1.0` × `ownerShare`, `ownerShare` 0 by default (stays smooth).",
  "| New, F: `ramp(29, 43) → 1.0` × `ownerShare` "+PTR+", `ownerShare` 0 by default (stays smooth)."),
 ("Hair already grown stays, and he can shave it. Notice (if yes) at 0.1.",
  "Hair already grown stays, and he can shave it. Notice at 0.1, once any has come in (§15.7.6)."),
])
rep('amend/requests/AGING15_R0.md',[
 ("`chestBellyHair` (map, `ramp(29, 43) → 1.0` × `ownerShare`; `ownerShare` 0 by",
  "`chestBellyHair` (map, `ramp(29, 43) → 1.0` × `ownerShare` "+PTR+"; `ownerShare` 0 by"),
 ("   - the chest-and-belly hair grooming state (if yes) is look state, not a rig channel: it thresholds the same layer.",
  "   - the chest-and-belly hair grooming state (once the owner answers yes, and for as long as any has grown; AGING\n"
  "     §15.7.6) is look state, not a rig channel: it thresholds the same layer."),
])
rep('amend/requests/AGING15_MIND1.md',[
 ("   come in under the owner's yes (the owner can change the answer at any time; hair already grown stays) (at 0.1, about 32, \"a few hairs coming in on your chest and below your navel\"; after he shaves, \"it's\n"
  "   growing back in\"). No notice threshold",
  "   come in under the owner's yes, at 0.1 (about 32, \"a few hairs coming in on your chest and below your navel\"; after he\n"
  "   shaves, \"it's growing back in\"). The owner can change the answer at any time, and hair already grown stays. No notice threshold"),
])
print('ok')
