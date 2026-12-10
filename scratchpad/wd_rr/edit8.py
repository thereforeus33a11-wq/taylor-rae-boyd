import sys
P = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/canon/WARDROBE_V2.md'
s = open(P, encoding='utf-8').read()
def rep(old, new):
    global s
    n = s.count(old)
    if n != 1:
        print('COUNT', n, 'for:', old[:90]); sys.exit(1)
    s = s.replace(old, new)
rep('''  - A group across different slots or levels acts on all of them that apply: "polish" (fingers and toes), "nipple bars", "earrings".
  - "off top" takes off the outermost top he has on.''',
'''  - A group across **levels in one zone** (the tops: bandeau and tee) also resolves to one item: "off top" takes off the outermost top he has on; "on top" puts on one top that is off and can go on now: the one he named, else the one he reaches for most (habit), else his usual (the bandeau), and if that one is already on, the other. So "on top" never puts on both.
  - A group across **different zones or slots** acts on all of them that apply: "polish" (fingers and toes), "nipple bars", "earrings".''')
rep('''  - The LOOK key (`dressCan`): "get changed / get undressed" is true when something in the torso, straps, legs or waist zones can come off or go on now; "get dressed" when any non-piercing item that is off can go back on.''',
'''  - The LOOK key (`dressCan`): "get changed / get undressed" is true when something in the torso, straps, legs or waist zones can come off or go on now; "get dressed" when any non-piercing item that is off can go back on **now**: an item whose slot is taken by a worn slot-mate, or whose host is off, doesn't count, exactly as `dressLine` leaves it out (otherwise "get dressed" would be true while he is fully dressed in the temp outfit, because the baggy jeans are off).''')
rep('''- **What it is used for:** only''',
'''- **Where the code gets it.** `appearance.js` stays pure: habit reaches it only as an argument, `habit` (a plain summary object: per item and per option value its share and reach counts, as read from `js/rig2/habit.js` `clothes.summary()`), or `null`. `plan(state, line, {art, hold, habit})` uses it for the habit step of group words; `onYouText(state, {hold, art, habit})` for the "Lately" line. Callers that pass it: `look.js` `dress()` (to `plan`), `mind.js` `_canDress` (to `dressPlan`), and `self.js` (the ON YOU builder, self.js 498–500), each by its own request (§6.2). With `habit: null` the habit step is skipped (named, then usual) and the "Lately" line is left out, so nothing breaks before R1's store lands. **Logging:** `mind.js` `_lookTick`, on `r.ended`, beside its `store.log('look', …)`, calls habit.js `clothes.record(entry, context)` with the finished act; that is part of the `mind.js` request.
- **What it is used for:** only''')

# §6.1 migration
rep("  - fly open → baggy fly open, studded belt hanging open (DZ-A);",
    "  - **order:** the v1 jeans are mapped first; their options only after. Fly open → baggy fly open, studded belt hanging open (DZ-A), **only when the v1 jeans were on**. With the v1 jeans off, a stale v1 `fly: open` is dropped (otherwise \"jeans off, briefs on\" would give a buckled belt over an open fly, an invalid state that `look_clean` returns as `None`, silently putting him back in his usual);")
rep("  - **jeans off with briefs on → baggy jeans on, studded belt on and buckled** (he chose to be covered; v2 has no underwear; confirmed by the lead, EZ 4), and the \"came without\" line tells him so once (item 1 below); if that can't be drawn, `normalize`'s art path decides;",
    "  - **jeans off with briefs on → baggy jeans on, fly shut, studded belt on and buckled** (he chose to be covered; v2 has no underwear; confirmed by the lead, EZ 4), and the \"came without\" line tells him so once (item 1 below); if that can't be drawn, `normalize`'s art path decides;")
rep("  A one-time flag (`self.json appearanceMoved: 2`, set by `look_post` or by the first `GET` that migrates) makes sure several pages, or a papers restore, don't tell him twice.",
    '''  **How it reaches him.** The line is built by a pure function in `appearance.js`, `movedLine(v1state)`, so it says only what was true of him. The first read that migrates (page, `GET /api/self`, `look_clean`, papers restore) keeps his v1 state as it was in `self.json appearanceV1` until he has been told. **`mind.js` pends it**, the same way `_lookTick` pends `HOLD_LINE`: at the start of his next turn, whichever builds it (a page's `mind.js` or the runner), if `appearanceV1` is there and `appearanceMoved` isn't 2, it pends `movedLine(appearanceV1)`. **Only once the turn carrying the line has gone out** does it write `appearanceMoved: 2` and drop `appearanceV1` (one `POST /api/self` patch; the server refuses a second write of the flag). So a page that closes, or a runner turn, before the line goes out leaves both in place, and the next turn tells him. The flag still makes sure several pages, or a papers restore, don't tell him twice. This is a request to `mind.js`'s owner (§6.2).''')
open(P, 'w', encoding='utf-8').write(s)
print('ok')
