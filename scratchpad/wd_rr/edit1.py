import sys
P = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/canon/WARDROBE_V2.md'
s = open(P, encoding='utf-8').read()
def rep(old, new):
    global s
    n = s.count(old)
    if n != 1:
        print('COUNT', n, 'for:', old[:90]); sys.exit(1)
    s = s.replace(old, new)

# header
rep("# Wardrobe v2: his closet on the new body (10 Dec 2026, revised after review, lead answers EZ applied)",
    "# Wardrobe v2: his closet on the new body (10 Dec 2026, revised after review, lead answers EZ applied, re-review fixes applied)")
rep("This revision applies two reviews (art and layering; app and mind). The pre-review text is kept at `S/canon/WARDROBE_V2.pre_review.md`. Each fix is listed in §10;",
    "This revision applies two reviews (art and layering; app and mind) and then the two re-reviews of that revision. The pre-review text is kept at `S/canon/WARDROBE_V2.pre_review.md`. Each fix is listed in §10 (first round, then \"Re-review fixes\");")

# §0
rep("- **Layering:** parts are drawn in bands, one per body segment (each leg, pelvis, neck, torso, choker, each arm, head, each hand), with contact switches so a hand on his hip goes over the jeans, a hooked thumb goes under the waistband, and his chin goes over the choker (§3.2).",
    "- **Layering:** parts are drawn in bands, one per body segment (back hair, each leg, pelvis skin, neck, torso skin, the waist garments, the torso garments, choker, each arm, head, each hand), with contact switches so a hand on his hip goes over the jeans, a hooked thumb goes under the waistband, his chin goes over the choker, and an arm behind his back goes under his body (§3.2). The jeans cover his pelvis skin with their own front and seat panel, so no skin ever draws over a garment that covers it; the combination test checks that on every pixel (§4.2).")
rep("- **Extra art on the front:** about 1.6–1.8 MP at 1×, about fifteen small pieces. Most are code; six need fill painting.",
    "- **Extra art on the front:** about 3.4–3.8 MP at 1× (per-piece table in §3.4), about twenty pieces. Most are code or cut; the fills are E3b, E3c, F4c, F5, the hidden back halves of the hems, the turned and rolled feet for every footwear (G15), and, in the variant wave, E3a and F4a.")
rep("Wardrobe art adds about 18–27 pod-hours, so the pass is about 43–67 pod-hours, $116–180, inside the **$185 pod cap** the lead set (EZ 1), with no cuts.",
    "Wardrobe art adds about 21–32 pod-hours, so the pass is about 46–72 pod-hours, $124–194 before idle time. The low and middle of that range fit the **$185 pod cap** the lead set (EZ 1); the top end does not, so the order of work and the rule for a stop at the cap are set in §3.4, and the gap is put to the lead (§11, item 11).")
rep("- **Combination test:** all 51,520 legal garment stacks checked by the real resolver; region composites at rest plus contact cells (about 3,800 crops); contact and poke-through assertions on a piece-id pass across the pose library; one contact sheet for a fresh reviewer.",
    "- **Combination test:** all 51,520 legal garment stacks checked by the real resolver; region composites at rest plus contact cells (about 3,950 crops); on a piece-id pass across the pose library, contact and poke-through assertions, an **ownership check** (inside every garment's alpha only that garment, what is declared over it, or a declared window is on top) and an **explicit-zone check** (no genital or buttock skin on top in any stack clothed below the waist, under the hold, or asleep); one contact sheet for a fresh reviewer.")
rep("Old saved states are migrated on first read with the switch on, and he is told once, truthfully, from his own old state.",
    "Old saved states are migrated on first read with the switch on, and he is told once, truthfully, from his own old state, in his next turn (`mind.js` pends the line; the flag is set only once it is pended).")

# §1 item 1
rep("   - no wearing-style option changes at all (today's rule: any `opts` change is a hold break; v2 holds every step whose result changes the opts object, §2.3);",
    "   - no wearing-style option changes at all (today's rule: any `opts` change is a hold break; v2 holds every step whose result changes the effective options of an item worn after it, with one test shared by plan, tick and the server, §2.3);")
open(P, 'w', encoding='utf-8').write(s)
print('ok')
