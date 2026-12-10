import sys
P = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/canon/WARDROBE_V2.md'
s = open(P, encoding='utf-8').read()
def rep(old, new):
    global s
    n = s.count(old)
    if n != 1:
        print('COUNT', n, 'for:', old[:90]); sys.exit(1)
    s = s.replace(old, new)
rep("With ETC2 a 2048² page is about 4.2 MB, so the worst mix (both jeans can't be worn at once, so at most one jeans page, one belt page, one feet page, one tops page and the accessories) stays within the spec's phone budget plus about 13 MB.",
    "With ETC2 a 2048² page is about 4.2 MB. The worst mix loads at most one jeans page (the two pairs share a slot), one belt page, one feet page, one tops page and the accessories; M3 checks that mix against the spec's phone budget (ARTICULATION_SPEC, GPU memory row) and reports the figure.")

# §3.6
rep("- **Under hold, the screen draws his usual.** `shownState(state, art, hold)` puts every usual item on; where a non-usual item holds the same slot (skinny jeans, plain belt, ankle boots), the usual one is drawn and the slot-mate is not. Options show as `usualOpts`, and every other item's options as their first value.",
    "- **Under hold, the screen draws his usual.** `shownState(state, art, hold)` puts every usual item on; where a non-usual item holds the same slot (skinny jeans, plain belt, ankle boots), the usual one is drawn and the slot-mate is not. Every option shows as its first value (v2's `usualOpts` is `{}`: his usual is drawn as cut), and `shownState` writes no default values.")
rep("- **His state is not rewritten by the hold.** As today: what he has on stays his; only the screen and the plan change.",
    "- **His state is not rewritten by the hold.** What he has on stays his; only the screen and the plan change. Today one path does rewrite it: papers restore calls `look_normalize(..., minor_here())` (serve.py 2674). WD1's patch passes `hold=False` there, so the restore only puts back what the art can't show; the screen still draws his usual through `shownState`. A server test pins it (§6.4).")
rep("This also covers the art path (\"a usual item that can't come off goes back on\"): skinny jeans on and the baggy art's `under` not passed gives the baggy jeans on and the skinny ones off, never both.",
    "This also covers the art path (\"a usual item that can't come off goes back on\"). The art path tests **`drawable(state)`** for the whole state, not `removable()` per item: with the skinny jeans on and `lower_body` not passed, the skinny jeans already cover him, the state is drawable, and nothing is swapped. Only a state that isn't drawable is changed, and then by putting the usual slot-mate back on and taking the other off in one change (never both on), so `look.load` never writes a swap he didn't make into his state when the screen could have drawn what he chose.")
rep("- **ON YOU's hold line** appears whenever the screen differs from his state: `lookKey(shownState(st, art, true)) !== lookKey(st)` (worn and opts), not only when a usual piece is off. So with all his usual on and the fly open, ON YOU says \"fly open\" and adds \"On the screen: your usual clothes, while somebody under 18 is at the phone\".",
    "- **ON YOU's hold line** appears whenever the screen differs from his state: `lookKey(shownState(st, art, true)) !== lookKey(st)`, where `lookKey` covers what is worn plus the **effective options of worn items only** (absent = first value). Raw `opts` and `mem` never count, so a value remembered on an item that is off can't show the line while the screen matches his state. So with all his usual on and the fly open, ON YOU says \"fly open\" and adds the hold line. **The line's text is built from `onList(shownState(st, art, true))`**: \"On the screen: your usual clothes, while somebody under 18 is at the phone\" when the screen shows exactly his usual, and it names what is drawn over it otherwise (\"On the screen: your usual clothes with your black crop tee over them, while somebody under 18 is at the phone\").")
open(P, 'w', encoding='utf-8').write(s)
print('ok')
