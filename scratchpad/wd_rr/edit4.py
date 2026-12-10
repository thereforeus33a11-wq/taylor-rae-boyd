import sys
P = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/canon/WARDROBE_V2.md'
s = open(P, encoding='utf-8').read()
def rep(old, new):
    global s
    n = s.count(old)
    if n != 1:
        print('COUNT', n, 'for:', old[:90]); sys.exit(1)
    s = s.replace(old, new)

rep("| **New: `jb_waist_low`**, the waistband piece with `offset: [0, 10]` while no belt is buckled; the hanging-belt parts take the same offset. The skin above is B1 (look-locked, §3.4) |",
    "| **New: `jb_waist_low`**, the waistband piece with `offset: [0, 10]` while no belt is buckled. **Every `waist`-band part of that pair of jeans takes the same offset**: the front and seat panels, the fly parts (shut placket and open flaps), the loops (E3d), and the hanging-belt parts. The skin above is B1 (look-locked, §3.4) |")
rep("| **Straps under the bandeau** (`torso` 2 under 3), each strap end extended 30 px past the band's top edge, front and back (code: they are rope pieces), so no gap opens and no strap crosses the band's front |",
    "| **Straps under the bandeau** (`torsoTop` 1 under 2). The band rides up 10–20 mm with arms up (about 31 px at body scale) plus breathing, so a fixed 30 px end had no margin. Each strap end now runs **45 px** past the band's top edge, front and back, and its **last 45 px are skinned to the bandeau mesh's top-edge vertices** (the rest rides `clav`), so the end moves with the band and no gap opens; code (rope pieces). No strap crosses the band's front |")
open(P, 'w', encoding='utf-8').write(s)
print('ok')
