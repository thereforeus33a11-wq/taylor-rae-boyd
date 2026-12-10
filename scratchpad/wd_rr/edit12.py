import sys
P = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/canon/WARDROBE_V2.md'
s = open(P, encoding='utf-8').read()
def rep(old, new):
    global s
    n = s.count(old)
    if n != 1:
        print('COUNT', n, 'for:', old[:90]); sys.exit(1)
    s = s.replace(old, new)
rep('''### 6.5 Amendments for CANON_PLAN (before production)

The exact text to paste is §9.
''', '''### 6.5 Amendments for CANON_PLAN (before production)

The exact text to paste is §9.

### 6.6 Polish that wears (owner, DECISIONS ET, aging 2)

The owner: his nails grow for real; polish wears, chips and fades if he doesn't repaint, and his nails go back to plain human nails; he can trim, file, remove polish and repaint. v2 keeps `nails_black` and `toenails_black` as on/off items (C11 art: bare nails under a polish overlay), and leaves room for the rest:
- **State room.** A reserved per-side field `wear: { nails: {L, R}, toenails: {L, R} }` (absent = freshly painted). WD0's `valid()` and `look_valid` accept it and ignore it; WD0 draws nothing from it. Taking the polish off (`off`) is "remove"; putting it on (`on`) is "repaint" and clears that side's wear. Trim and file are not wardrobe steps: they belong to the nails' growth, which aging owns.
- **Art room.** Worn, chipped and faded polish states are overlays on the same C11 nail slots, one band and sub-z with the polish (hand and leg bands, sub-z 1); they come with the aging amendment, not with this pass.
- **Order of owners.** `js/appearance.js`, `js/look.js` and `js/wardrobe2.js` are WD0's until WD1 installs (one install with R6, after H29). The AGING_SPEC §15 amendment's build then rebases on WD1's install and adds the wear values, the growth and the trim and file acts in those three files, one owner at a time. Neither edits the other's lines before that. Until then the polish is fresh whenever it is on, which is true to his state.
''')

rep('''**Rough cost** of one garment on the front:''',
'''**Clothes he makes** (`rig2/life/STUDY_PHYSICS.md` §4.5, the clothes maker). His own garments are his free will, so for the merge with `rig2/life` the path above needs a second entry: a garment he makes comes in through the maker with its fabric row, band lines and anchor seams, and steps 2, 4 and 5 run as **rules and tests, not a lead approval of each garment**: its zone, level and slot from its kind; its band and sub-z from the band table (§3.2); its pair table checked by the combination test, which must pass (ownership and explicit-zone checks included) before it is his. The fixed lines don't move: garment images he makes are garment-only and never include a body, nothing nude goes to an image service, and a state that shows his explicit zone carries the look md5 like any other. Noted for the merge when `BODY_LIFE_SPEC.md` lands; nothing in WD0 or WD1 depends on it.

**Rough cost** of one garment on the front:''')
open(P, 'w', encoding='utf-8').write(s)
print('ok')
