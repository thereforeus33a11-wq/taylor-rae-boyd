import sys
P = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/canon/WARDROBE_V2.md'
s = open(P, encoding='utf-8').read()
def rep(old, new):
    global s
    n = s.count(old)
    if n != 1:
        print('COUNT', n, 'for:', old[:90]); sys.exit(1)
    s = s.replace(old, new)
rep("- **Migration:** day-0 v1 → v2 usual; v1 fly open → baggy open with the belt hanging; v1 jeans off with briefs on → baggy on, belt buckled;",
    "- **Migration:** day-0 v1 → v2 usual; v1 fly open with the jeans on → baggy open with the belt hanging; v1 jeans off with briefs on → baggy on, belt buckled; v1 jeans off, briefs on and a stale `fly: open` → baggy on, fly shut, belt buckled (valid, not `None`); the migrated state has `opts: {}` and no default values;")
rep("the \"came without\" line built from his own state (golden per case) and told once across two pages and a papers restore;",
    "the \"came without\" line built from his own state (golden per case) and told once across two pages and a papers restore; the line pended by `mind.js` (page and runner) and the flag written only after the turn carrying it has gone out; a page closed after migration but before his next turn leaves `appearanceV1` in place and the next turn tells him;")
rep("- **Switch, both directions:** `rig2` off: v1 state stays v1, v1 table, no line, every v1 change still works; `rig2` on: migrates once; on then off: v2 state kept, \"old drawing\" line shown.",
    "- **Switch, both directions:** `rig2` off: v1 state stays v1, v1 table, no line, every v1 change still works; `rig2` on: migrates once; on then off: v2 state kept, \"old drawing\" line shown. **Server:** with `rig2` off, `look_clean` keeps a v2 state and `look_valid` checks it against the v2 table (not `None`, not his v1 usual); `rig2_on()` is the only reader of the switch.")
rep("- **Options:** fly open with a buckled belt = two steps (he asked for the fly);",
    "- **Options:** an option step in `doing` (`{op: 'opt', …}`) passes `valid()` and `look_valid`, and its `opt:` key passes `_LOOK_DONE`; fly open with a buckled belt = two steps (he asked for the fly);")
rep("option memory across off and on; `opts` holds only non-default values; a token `id.key=value` is false while `id` is off.",
    "option memory across off and on through `mem` (an item coming off moves its values to `mem`; going on takes the legal ones and deletes `mem[id]`; a remembered `hem=tucked` with the boots off goes on as over and is forgotten); `opts` holds only non-default values of worn items; a stored default is refused; a token `id.key=value` is false while `id` is off.")
rep("- **Hold:** no usual piece off; no step that changes the opts object (belt on over an open fly is held); the tick ends the act before an `opt` step;",
    "- **Hold:** no usual piece off; no step that changes a worn item's effective options (belt on over an open fly is held; \"on baggy jeans\" with `mem` holding only `hem=tucked` and the boots off is **not** held, since it goes on as over); the tick ends the act before an `opt` step; **the hold starts mid-act while the next step is \"on belt\" with the fly open: `tick` ends the act before that step (`held()` uses `holdStops`), `persist` sees no hold break, the step is never applied and reset in a loop, and the end line is the held line, not \"[Your page went dark while you were changing...]\"**;")
rep("ON YOU's hold line, including the golden \"hold + fly open, all usual on\"; `holdBreak` parity on the page and the server.",
    "ON YOU's hold line, including the golden \"hold + fly open, all usual on\", no hold line when the only difference is a value in `mem`, and the golden \"hold + crop tee over his usual\" naming the tee; `holdBreak` parity on the page and the server; `dressCan`'s \"get dressed\" is false while he is fully dressed in the temp outfit; papers restore under the hold leaves his state as it was (`hold=False`).")
rep("- **Words:** option words win over on/off leads (\"undo belt\", \"do up jeans\", \"tuck in\"); group words resolve (slot-mate groups per side, cross-slot groups to all, \"off top\" outermost, \"off boots\" per foot, named, habit, usual);",
    "- **Words:** option words win over on/off leads (\"undo belt\", \"do up jeans\", \"tuck in\"); group words resolve (slot-mate groups per side, cross-slot groups to all, \"off top\" outermost, \"on top\" one item only, never both, \"off boots\" per foot, named, habit, usual; with `habit: null` the habit step is skipped);")
rep("- **Drawable:** each new piece missing → the matching change is held as `art` and isn't offered in the dress line; `replaces` with a missing replacing part keeps the original part; `drawable` reads `layers.all`.",
    "- **Drawable:** each new piece missing → the matching change is held as `art` and isn't offered in the dress line; `replaces` with a missing replacing part keeps the original part; `drawable` reads `layers.all`; `normalize`'s art path leaves a drawable state alone (skinny jeans on with `lower_body` not passed: no swap).")
rep("- **Drawing:** body pieces drawn with every item on; no `LOWER`/`UNDERWEAR` drop; parts grouped by band in each band's order; `when` with `any`; `offset` applied; `zSwitch` tokens resolved.",
    "- **Drawing:** body pieces drawn with every item on, each in its band (`clav_*` in `torso`, back hair in `hairBack`); no `LOWER`/`UNDERWEAR` drop; parts grouped by band in each band's order (`waist` between `torso` and `torsoTop`); the jeans front panel drawn with either jeans; `when` with `any`; `offset` and `offsetWhen` applied to every `waist` part of the jeans; `zSwitch` tokens resolved; `drawState` keeps the v1 return shape for v1 art (body.js).")
rep("- **Server (WD1):** `rig_layers()` with `rig2` on and off;",
    "- **Server (WD1):** `rig_layers()` with `rig2` on and off; both tables loaded, picked by the state's `v`;")
open(P, 'w', encoding='utf-8').write(s)
print('ok')
