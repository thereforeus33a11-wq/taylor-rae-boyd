import sys
P = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/canon/WARDROBE_V2.md'
s = open(P, encoding='utf-8').read()
def rep(old, new):
    global s
    n = s.count(old)
    if n != 1:
        print('COUNT', n, 'for:', old[:90]); sys.exit(1)
    s = s.replace(old, new)
rep('''   - Change "Front set?" to: "yes (E3 knee-bent leg, E5 gathers and E3a may slip to the variant wave; E3b and E3c may not; E3c0 stands in for E3c if it is late)".''',
    '''   - Change "Front set?" to: "yes (E3 knee-bent leg, E5 gathers and E3a may slip to the variant wave; E3b, E3c, the front panel and the hems' hidden back halves may not; E3c0 stands in for E3c if it is late)".''')
rep("The canon pass draws the pieces (about fifteen small extra ones on the front so the mixes fit together,",
    "The canon pass draws the pieces (about twenty small extra ones on the front so the mixes fit together and his feet can turn in any shoes or none,")

# §10 re-review fixes: insert before "## 11."
i = s.index("---\n\n## 11. For the lead")
new = '''### Re-review fixes

Two re-reviews of the revised text (art and layering; app and mind), both FAIL. The art re-review found first-round M2, M3, M4, M5, M7 and M8 fixed, M1 and M6 only partly. The app re-review found first-round M1–M8 and S1–S8 in the text, M8 only half done. Every must-fix and every should-fix below is applied.

**Art and layering, must-fix**

| # | Finding | What changed |
|---|---|---|
| RA1 | Torso band over the pelvis band, with the heart and belly in the torso skin, drew them over the waistband and belt (fails O2) | Bands split: `torso` holds skin and piercings only; a new `waist` band (jeans front panel, waistband, fly, belt, loops) sits over `torso` skin; a new `torsoTop` band (straps, bandeau, tee) sits over `waist`. The heart's point and the belly's overlap now go under the waistband and belt. §3.2, §6.3, §9 item 1 |
| RA2 | Pelvis skin (genitals, pubic hair) over both leg bands, while the crotch denim lived in the leg tubes: genitals over the jeans, even in the usual shown under the hold | E3 and F4 are cut into waistband, **front panel** and leg tubes; the front panel (`jb_front`, `js_front`; seat panels in the back view) covers the jeans silhouette from under the waistband to the crotch row in the `waist` band, over the pelvis skin, with the open-fly V as its only window; rips crossing it are cut through panel and tube alike and may not open on the explicit-zone mask. §3.2, §3.4, §6.3, §9 items 2–3 |
| RA3 | Side and walk views put the near leg over the pelvis garments | Near-leg band over `pelvis` and `torso`, under `waist`: waistband, belt, loops, fly and hanging ends draw over the near leg. §3.2, §9 item 5 |
| RA4 | Cuffs in the arm band went under the hand's overlap past the wrist | Cuff drawn in its hand's band at sub-z 2, over the hand skin, carried by the forearm bone (`bone`); a variant that brings fingers in front of the wrist switches them over it. §3.2, §6.3, §9 item 2 (E8) |
| RA5 | G8 moved only the hand over the head; forearm and cuff vanished behind the jaw | G8 and hand to mouth (G11) move that side's arm band and hand band over `head`. §3.2, §9 item 4 |
| RA6 | Back hair in the head band drew over the shoulders, straps, tee and choker; clavicle and shoulder caps had no band | New bottom band `hairBack` (front view; over the neck and garments in the back view); `clav_R`/`clav_L` in `torso` sub-z 0; every C piece names a band and the validator refuses one without. §3.2, §6.3, §9 item 1 |
| RA7 | Leg-end back half at sub-z 3, over the foot and sock: with no shoes the back hem drew over the foot | Back halves at sub-z −0.5, above the inside panel and under the skin; the foot, sock and boot all draw over them. §3.2, §3.4 |
| RA8 | Art list incomplete: E3 and E3b back halves behind the boot need paint; G15 turned and rolled feet existed only for the platform boots | Hidden-span paint for the E3 back halves (about 260×400 each) and E3b (about 260×300 each); 18 new G15 feet (ankle boot with F7a, sock, bare foot with C11) per foot and state, sized and priced (0.83 MP, 4–6 h, 1.5–2.5 pod-h). §3.4, §9 items 2 and 4 |
| RA9 | The combination test couldn't catch skin or a neighbouring band drawn inside a garment's alpha | Two new checks on the piece-id pass, in steps 2 and 3: **ownership** (inside every garment part's alpha only that part, a part declared over it, or a declared window is on top) and **explicit zone** (0 genital or buttock mask pixels on top in any stack clothed below the waist, in the shown stack under the hold, and asleep with the sheet or the above-hips frame); new contact assertions for each band fix; pass bar updated. §4.2, §3.7, §9 item 9 |

**Art and layering, should-fix**

| # | Finding | What changed |
|---|---|---|
| RS1 | 30 px strap ends had no margin against a 31 px ride-up plus breathing | Ends run 45 px, and their last 45 px are skinned to the bandeau mesh's top edge (`skinEnd`). §3.2, §3.3 #33, §3.4, §6.3, §9 item 2 |
| RS2 | Only the waistband and hanging belt took the 10 px drop | Every `waist`-band part of the jeans takes it (front and seat panels, fly shut and open, loops, hanging belt; `offsetWhen`); every hidden overlap under the waistband (hip, tube tops, panel tops, fly top) stops 10 px below its top row. §3.3 #13, §3.4 E3e, §6.3, §9 item 2 |
| RS3 | Missing z-switches | Added: arms crossed, self-hug, arm or hand behind the torso, thigh crossed or lifted in front of the pelvis. §3.2, §9 item 4 |
| RS4 | No back-view band order | Given in §3.2 (hair over the tee and the straps' X; belt and loops over the seat; arms and hands on top, a hand on the front of the hip under `pelvis`). §9 item 6 |
| RS5 | K sheet had no band or size, and its fill over a nude base touched the explicit zone; side-view F4a's edge had no rule | `sheet` band (over `pelvis`, `waist`, both legs; under `torsoTop`, arms, hands), about 0.3–0.4 MP per view, painted over the clothed composite, never over nude; checked by the explicit-zone check. F4a's edge in the side views: full-figure frame, never hosted, after test 9, look md5. §3.4, §9 items 5 and 7 |
| RS6 | Front total 1.6–1.8 MP was low; no per-piece table or page check | Per-piece table: about 3.4–3.8 MP with the G15 feet and hidden halves; inside panels drawn by code with no texture; pages per garment, each at most 75% full, baggy jeans' page checked (about 69%) with a fallback page. §3.4, §0, §9 item 8 |
| RS7 | Timeline said about 1 h for the front-set wardrobe | Real hours in §9 item 16: code and cut 7–11 h, fills 13–20 h, harness 4–8 h, test 45–75 min. §3.4 |
| RS8 | Budget left about 1.9 pod-h; idle gaps and the disk fee uncounted; no order for a stop at the cap | Totals restated (46–72 pod-h, $124–194, plus about 10% idle and the disk fee); the top end exceeds $185 and goes to the lead (§11 item 11); order of work and the "start a view only if the rest of the cap covers it" rule; a view stopped at the cap doesn't ship. §0, §3.4, §9 item 18 |
| RS9 | Step 1's "exactly one leg end per leg" was wrong for no jeans and whole ends | Restated per state: none, a front and back half, one E3a, one `js_end_in`, or one F5. §4.2 |
| RS10 | Strap-finger and tee-hem contacts ran over the waist combinations | Chest contacts run across the 20 top stacks; cells recounted (about 1,000; about 3,900 crops in all). §4.1, §4.2, §0, §9 item 9 |
| RS11 | `rig2/life/BODY_LIFE_SPEC.md` not checked | It doesn't exist yet. What its cloth lag and deformation must keep is written at the end of §3.2; the checks run with the cloth on. §3.2 |

**App and mind, must-fix**

| # | Finding | What changed |
|---|---|---|
| RM1 | Mid-act hold loop: `tick` stopped the act only before `opt` steps, so an `on` step that writes an option was applied, reset by `persist`, and re-applied every second until the gap rule ended the act with an untrue line | One test, `holdStops(state, step)`, on the effective options of worn items (plus usual off and slot-mate or host needs), used by `plan`, by `tick`'s `held()` before **every** step, by `holdBreak` and by the server. Test: the hold starts during "on belt" with the fly open. §1, §2.3, §6.2, §6.4 |
| RM2 | The "came without" line had no way to reach him, and its flag could say he was told when he wasn't | `movedLine(v1)` in `appearance.js`; the v1 state kept in `self.json appearanceV1` until he is told; `mind.js` (page or runner, the same `Mind`) pends the line at his next turn, as it does `HOLD_LINE`; the flag is written, and `appearanceV1` dropped, only after the turn carrying it has gone out. §6.1, §6.2, §6.4 |

**App and mind, should-fix**

| # | Finding | What changed |
|---|---|---|
| RAS1 | M8 half done | Closed by RM2 |
| RAS2 | Two forms for opts | v2 `usualOpts` is `{}`; `initial()` gives `opts: {}`; `migrate` drops defaults; `valid`/`look_valid` refuse a stored default; `shownState` and `normalize` write none. §2.2, §3.6, §6.4 |
| RAS3 | ON YOU's hold line compared raw opts and named only "your usual clothes" | `lookKey` over worn items' effective options; text from `onList(shownState(st, art, true))`, naming a tee drawn over his usual. §3.6, §6.4 |
| RAS4 | Remembered and current options mixed | `opts` holds worn items' current values; `mem` holds values of items that are off; going on takes the legal ones and deletes `mem[id]`; the hold test ignores `mem`. §2.3, §6.4 |
| RAS5 | No step shape for options in `doing` | `{op: 'opt', id, side: null, key, value, ms}` for `valid`, `look_valid`, `changeKey` and `_LOOK_DONE`. §2.3, §6.4 |
| RAS6 | `dressCan`'s "get dressed" counted items whose slot was taken | Skips slot-taken and host-off items, as `dressLine` does. §5.1, §6.4 |
| RAS7 | "on top" would put on both tops | Groups across levels in one zone resolve to one item (named, habit, usual, else the other). §5.1, §6.4 |
| RAS8 | `normalize`'s art path swapped per item | Tests `drawable(state)`; a drawable state is left alone. §3.6, §6.4 |
| RAS9 | Papers restore does rewrite his state under the hold today | WD1 passes `hold=False` there; "as today" dropped; test. §3.6, §6.2, §6.4 |
| RAS10 | Migration of a stale fly gave an invalid state | v1 options mapped only when the v1 jeans were on; test. §6.1, §6.4 |
| RAS11 | Exports and readers incomplete | `body.js`, `self.js` and `main.js` imports added to the kept exports (`drawState` keeps its v1 shape for v1 art); self.js 2147 added to the `TEMP BODY (2D)` readers. §6.2, §9 item 19 |
| RAS12 | Habit inside a pure `appearance.js` | `habit` passed as an argument to `plan` and `onYouText` by `look.js`, `mind.js` `_canDress` and `self.js`; `mind.js` `_lookTick` logs finished acts to habit.js; `null` skips the habit step. §5.2, §6.2 |
| RAS13 | One global `WARDROBE` on the server; switch read in more than one place | `WARDROBE_V1` and `WARDROBE_V2`, picked by the state's `v`; one switch reader, `serve.py` `rig2_on()`, served to the page; test that `look_clean` keeps a v2 state with `rig2` off. §6.1, §6.2, §6.4, §9 item 19 |
| RAS14 | The owner's aging answer on nails and polish was missing | §6.6: a reserved per-side `wear` field, remove and repaint as off and on, trim and file left to aging, wear art as C11 overlays later; order of owners with the AGING_SPEC §15 amendment |
| RAS15 | Clothes he makes need a path without a lead approval per garment | §7: rules and tests in place of the approval for his own garments, the fixed lines unchanged; noted for the merge with `rig2/life` |

'''
s = s[:i] + new + s[i:]

rep("All ten open items were answered by the lead (DECISIONS EZ, 10 Dec). Each answer is applied in the sections named.",
    "All ten open items were answered by the lead (DECISIONS EZ, 10 Dec). Each answer is applied in the sections named. The re-review adds one new item (11).")
s = s.rstrip('\n') + '''
11. **Pod cap against the re-review's additions: open.** The re-review fixes add about 3–5 pod-hours (the hems' hidden back halves, the G15 feet for every footwear, the later views' hidden spans). The pass is now about 46–72 pod-hours, $124–194 before idle time (about $136–213 with 10% idle), against the $185 cap. The low and middle of the range fit. Either raise the cap to about $215, or keep $185 and accept that, at the top of the range, the last views in the order of §3.4 (lying, then seated) wait for more money; nothing he can do in the front is held either way. Nothing is cut until the lead answers.
'''
open(P, 'w', encoding='utf-8').write(s)
print('ok')
