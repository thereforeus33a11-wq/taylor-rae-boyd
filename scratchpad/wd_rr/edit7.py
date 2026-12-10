import sys
P = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/canon/WARDROBE_V2.md'
s = open(P, encoding='utf-8').read()
def rep(old, new):
    global s
    n = s.count(old)
    if n != 1:
        print('COUNT', n, 'for:', old[:90]); sys.exit(1)
    s = s.replace(old, new)
rep("contact cells (about 3,950 crops)", "contact cells (about 3,900 crops)")
rep("  - so his explicit zone is never shown uncovered while he is asleep.",
    "  - so his explicit zone is never shown uncovered while he is asleep; the explicit-zone check (§4.2) proves it on the piece-id pass in every asleep stack.")
rep('''- hand-contact variants × the 17 waist combinations × cuff and polish (4) × 2 sides: about **800 crops**;
- head pitch and turn × hoops × choker: about **50 crops**.''',
'''- waist contacts (hand on hip, thumb hooked) × the 17 waist combinations × cuff and polish (4) × 2 sides: **272 crops**;
- chest contacts (finger under a strap, fingers on the tee hem, flat hand on the chest) × the **20 top stacks** (not the waist combinations: these contacts meet the tops) × 4 × 2 sides: **480 crops**;
- neck contacts (spike pinch, fingertips) × choker × 4 × 2 sides: **32 crops**;
- head pitch and turn × hoops × choker, plus G8 and hand to mouth (arm and hand over the head) × face piercings in and out × 4 × 2 sides: about **80 crops**;
- the new switches (arms crossed, self-hug, arm behind the torso, thigh crossed or lifted) × the 17 covering stacks × 2 sides: **136 crops**;
- about **1,000 contact crops** in all.''')
rep("   - no two slot-mates drawn; exactly one leg end (front and back half) per leg; riders only with their hosts;",
    "   - no two slot-mates drawn; per leg, the leg-end set the state calls for and nothing else: no jeans → no leg end; baggy over a platform boot, over an ankle boot, or with no shoe → exactly one front half and one back half of that kind; baggy tucked → exactly one E3a (whole); skinny jeans → exactly one `js_end_in` (in a boot) or one F5 (no shoe), whole; riders only with their hosts;")
rep("2. **Region composites at rest, plus contact cells (Python, 4 cores, about 15–20 minutes).** Head 64 (5 face and ear piercings, mouth closed and open), top 160 (20 × nipple bars × navel ring), wrists 112 (cuffs × polish × the hand variants, per side), low 2,576 (644 × toenail polish per foot), contact cells about 850: **about 3,760 crops**. Checks on every crop:",
    "2. **Region composites at rest, plus contact cells (Python, 4 cores, about 15–25 minutes).** Head 64 (5 face and ear piercings, mouth closed and open), top 160 (20 × nipple bars × navel ring), wrists 112 (cuffs × polish × the hand variants, per side), low 2,576 (644 × toenail polish per foot), contact cells about 1,000: **about 3,900 crops**, each rendered with a piece-id pass beside the colour. Checks on every crop:")
rep("   - **contact assertions** (on the piece-id pass, step 3; at rest here): strap end under the band edge; tee over the bandeau and straps; loop over the belt, belt over the waistband; hand over the jeans when on the hip; thumb under the waistband; foot over the back half of the hem; chin over the choker in head-down; fringe over the brow stud;",
    '''   - **ownership** (piece-id pass): inside every garment part's alpha, the top piece must be that part, a part declared over it (a higher sub-z or band in that view's order, or a contact or view switch that is on), or a declared window (rip window, the open-fly V, the boot collar opening). A skin piece, or a piece of a neighbouring band, on top inside a garment's alpha fails. Poke-through only looked outside a garment's alpha, so it could not catch skin drawn over a garment; this check does;
   - **explicit zone** (piece-id pass): the pelvis piece carries a genital and buttock mask (drawn once on B1 and each view's base, md5 in the registry). The count of mask pixels on top must be **0** in every stack clothed below the waist (jeans on, fly shut), in the **shown** stack under the hold (`shownState(s, art, true)`) for every corpus state, and in every asleep stack: with the sheet in the seated and lying views, and inside the above-hips frame in every other view. No rip window may open on the mask;
   - **contact assertions** (on the piece-id pass, step 3; at rest here): strap end under the band edge; tee over the bandeau and straps; loop over the belt, belt over the waistband; waistband and belt over the heart's point and the belly's overlap; jeans front panel over the pelvis skin; hand over the jeans when on the hip; thumb under the waistband; foot over the back half of the hem; cuff over the hand's overlap past the wrist; forearm and cuff over the jaw in G8; back hair under the shoulders, straps, tee and choker in the front view; chin over the choker in head-down; fringe over the brow stud;''')
rep("3. **Pose sweep (W0's A7 joint sweep and outfit poke-through test, headless, about 25–50 minutes).** The 17-stack covering set across the pose library (about 30 poses), plus the 20 leg-end mixes per side (jeans and hem × sock × footwear) across about 12 leg poses (knee bends, step frames, turned-out and rolled feet, a crossed thigh), plus each contact variant: about 750 frames at 1936×2903 with a **piece-id pass** (each pixel's top piece), at about 1–3 s a frame in headless software GL. Contact assertions, poke-through and gaps are checked exactly on the piece-id pass.",
    "3. **Pose sweep (W0's A7 joint sweep and outfit poke-through test, headless, about 25–50 minutes).** The 17-stack covering set across the pose library (about 30 poses), plus the 20 leg-end mixes per side (jeans and hem × sock × footwear) across about 12 leg poses (knee bends, step frames, turned-out and rolled feet for every footwear, a crossed and a lifted thigh), plus each contact and view switch, plus the hold's shown stack and the asleep stacks: about 800 frames at 1936×2903 with a **piece-id pass** (each pixel's top piece), at about 1–3 s a frame in headless software GL. Contact assertions, ownership, the explicit-zone count, poke-through and gaps are checked exactly on the piece-id pass.")
rep("**Pass bar:** 0 gap px, 0 poke-through px, every contact assertion holds,",
    "**Pass bar:** 0 gap px, 0 poke-through px, 0 ownership failures, 0 explicit-zone px in the stacks named, every contact assertion holds,")
open(P, 'w', encoding='utf-8').write(s)
print('ok')
