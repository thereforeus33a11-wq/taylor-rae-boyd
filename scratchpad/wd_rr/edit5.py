import sys
P = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/canon/WARDROBE_V2.md'
s = open(P, encoding='utf-8').read()
def rep(old, new):
    global s
    n = s.count(old)
    if n != 1:
        print('COUNT', n, 'for:', old[:90]); sys.exit(1)
    s = s.replace(old, new)

rep("Every leg end is sized from the cut row and split into a **front half** (in the leg band over the foot or boot) and a **back half** (under it), so a turned-out or rolled foot (G15) never puts the back of the hem over the boot.",
    "Every baggy leg end except the tucked one is sized from the cut row and split into a **front half** (in the leg band over the foot or boot) and a **back half** (under the skin, sub-z −0.5), so a turned-out or rolled foot (G15) never puts the back of the hem over the foot or boot. The back half's span hidden behind the foot or boot at rest is painted (it shows when the foot turns or rolls). The skinny ends (`js_end_in`, F5) and the tucked end (E3a) are whole pieces.")
rep("| **E3 ends** | baggy over-platform leg ends, ×2, front and back halves | from the cut row to the floor | CUT from E3 | E, front set | 0 paint |",
    "| **E3 ends** | baggy over-platform leg ends, ×2, front and back halves | from the cut row to the floor | front halves and the visible back: CUT from E3; **the back half's span behind the boot: hidden-part PAINT** (POD-FILL + PAINT, about 260×400 each) | E, front set | the back hem behind the boot isn't in E3; it shows when the foot turns or rolls |\n| **E3 front panel** | `jb_front`: the jeans' denim from under the waistband to the crotch row, side seam to side seam, in the `waist` band over the pelvis skin, with the open-fly V as its only window (fastened from E3, unfastened from E3 unfastened) | about 640×320 | CUT from E3 (its pixels are already in the cut; they move from the leg tubes to this piece) plus hidden-part PAINT of its top under the waistband | E, front set | without it the genitals (pelvis skin) would draw over the jeans |")
rep("| **E3 panels** | inside-of-the-jeans back panel per leg tube, ×2 per jeans | leg tube outline | PAINT (code fill, dark denim) | E, front set |",
    "| **E3 panels** | inside-of-the-jeans back panel per leg tube, ×2 per jeans | leg tube outline | code fill (dark denim), drawn by code at draw time from the tube outline, **no atlas texture** | E, front set |")
rep("| **E3b** | baggy leg ends over the ankle boots, ×2, front and back halves | about 260×770 each | WARP of E3's over-boot ends onto F7's vamp height, plus a POD-FILL of the hem bottom | **E, front set** (EZ 2) | about 1–2 h, about 1 pod-h; lets him wear the ankle boots with the baggy jeans from day one |",
    "| **E3b** | baggy leg ends over the ankle boots, ×2, front and back halves | about 260×770 each, plus the back half's hidden span behind the boot (about 260×300 each) | WARP of E3's over-boot ends onto F7's vamp height, plus a POD-FILL of the hem bottom; the back half's hidden span POD-FILL + PAINT | **E, front set** (EZ 2) | about 2–3 h, about 1–1.5 pod-h; lets him wear the ankle boots with the baggy jeans from day one |")
rep("| **E3c** | baggy pooled hems with no shoes, ×2 (front break on the foot, back walked on the floor), front and back halves | about 320×790 each | POD-FILL + PAINT fray (as E3's hems) | **E, front set** | keeps his boots and jeans able to come off on day one |",
    "| **E3c** | baggy pooled hems with no shoes, ×2 (front break on the foot, back walked on the floor), front and back halves | about 320×790 each, both halves in that box, plus the back half's span hidden behind the foot | POD-FILL + PAINT fray (as E3's hems) | **E, front set** | keeps his boots and jeans able to come off on day one |")
rep("| **E3e** | `jb_waist_low`: the waistband 10 px lower while no belt is buckled | — | rig offset `[0, 10]` on the waistband piece; the hanging-belt parts take it too | E, front set | 0 paint; the hip piece's hidden overlap under the waistband is at most the waistband height minus 10 px, so no denim pokes above the lowered band; `waist_skin` is look-locked; B2 runs on the lowered, open-fly composite |",
    "| **E3e** | `jb_waist_low`: the waistband 10 px lower while no belt is buckled | — | rig offset `[0, 10]` on the waistband and on every other `waist`-band part of the jeans: front and seat panels, fly (shut and open), loops, hanging belt | E, front set | 0 paint; **every hidden overlap that reaches up under the waistband** (the hip overlap, the leg tubes' tops, the panels' tops, the top of the fly) stops at least 10 px below the waistband's top row at rest, so no denim or skin pokes above the lowered band; `waist_skin` is look-locked; B2 runs on the lowered, open-fly composite |")
rep("| **E6 ends** | strap ends extended 30 px under the bandeau's top edge, front and back; back view: the lower strap's hidden span at the X | — | code (rope pieces); back span PAINT | E (front), J (back) | |",
    "| **E6 ends** | strap ends extended 45 px under the bandeau's top edge, front and back, the last 45 px skinned to the bandeau mesh; back view: the lower strap's hidden span at the X | — | code (rope pieces); back span PAINT | E (front), J (back) | |")
rep("| **F4b** | skinny belt loops |",
    "| **F4 front panel** | `js_front`: the skinny jeans' denim from under the waistband to the crotch row, in the `waist` band, the open-fly V (F4a) its only window | about 600×270 | CUT from F4 plus hidden-part PAINT of its top | F, front set | as the E3 front panel |\n| **F4b** | skinny belt loops |")
rep("| **K sheet** | a clothed sleep cover: a sheet from hips to knees, covering genitals and buttocks | one per seated and one per lying view | POD-FILL + PAINT | K | §3.7; drawn only while he is asleep and undressed below the waist |",
    "| **G15 more feet** | turned out about 30° and about 60°, and rolled, per foot, for **every footwear state**, not only the platform boots (CANON_PLAN E2): ankle boot with its F7a lining ×6, sock ×6, bare foot with toe pieces and the C11 bare nails and polish overlay ×6 | ankle boot about 240×260, sock about 200×200, bare foot about 200×180 each | ankle boot: WARP of F7 + PAINT; sock: POD-FILL over the bare-foot variant + PAINT; bare foot: POD-FILL + PAINT (body pieces, never hosted) | C, E, F; with G15 | about 4–6 h, 1.5–2.5 pod-h; without them §4.2 step 3's turned and rolled feet can't run across the 20 leg-end mixes |\n| **K sheet** | a sleep cover: a sheet from hips to knees, covering genitals and buttocks | about 0.3–0.4 MP per view (fitted when K2/K4 are drawn), one per seated and one per lying view | POD-FILL + PAINT **over that view's clothed composite** (jeans on, zipped), never over a nude base, so its painting never touches the explicit zone; it is opaque and drawn over whatever he has on | K | own band **`sheet`**, over `pelvis`, `waist` and both leg bands, under `torsoTop`, the arms and the hands; §3.7; drawn only while he is asleep and undressed below the waist; checked by the explicit-zone check (§4.2) |")

# size/hours/cost paragraph -> per-piece table
old_a = s.index("**Size, hours and cost, front:**")
old_b = s.index("**Each other view** gets its own copies")
new = '''**Size, front, per piece** (new pixels on the atlas at 1×, each piece's own alpha box; front and back halves are packed as separate boxes):

| Piece | MP |
|---|---|
| E3 ends: back halves' hidden spans ×2 | 0.21 |
| E3 and F4 front panels: hidden-part paint only (the rest moves from the leg tubes) | 0.05 |
| E3a ×2 | 0.17 |
| E3b ×2: front halves 0.40, back halves' hidden spans 0.16 | 0.56 |
| E3c ×2: both halves 0.51, hidden spans behind the foot about 0.15 | 0.66 |
| E4a: two paths' states and the hanging ends | 0.25 |
| F4a and F4c | 0.13 |
| F5 ×2 | 0.25 |
| F6a: three states plus hanging ends | 0.37–0.44 |
| G15 more feet ×18 | 0.83 |
| loops, F6 under loops, F7a, C11, strap back span | 0.05 |
| inside-of-the-jeans panels | 0 (code fill, no texture) |
| **Total, front** | **about 3.5–3.6 MP** (say 3.4–3.8 with trim margins) |

**Atlas pages.** CANON_PLAN L4's "one page per outfit" is changed to **one page per garment** (2048², about 4.2 MP), loaded only while that garment is worn, because a mix wears pieces from both outfits. The fit is checked by M3 when the pages are packed: a page may be filled to about 75% (packing loss). The baggy jeans' page is the tight one (the E3 cut, about 1.2 MP, plus its ends and halves, about 1.7 MP, about 2.9 MP in all, about 69%); if M3 measures it over 75%, the variant-wave ends (E3a) and the G16 knee-bent leg go on a second 2048×1024 page for that garment, loaded only while one of them is drawn. Footwear and socks share one page with their G15 feet (about 1.2 MP plus the boots); belts one page (E4, E4a, F6, F6a). With ETC2 a 2048² page is about 4.2 MB, so the worst mix (both jeans can't be worn at once, so at most one jeans page, one belt page, one feet page, one tops page and the accessories) stays within the spec's phone budget plus about 13 MB.

**Hours and cost, front:** code and cut pieces about **7–11 h** (W5, with W1 for C11): the leg-end split, panels, front panels' cut, E3e offsets, loops, E4a and F6a geometry, strap rope ends, E3c0. Fill pieces about **13–20 h with reviews**: E3b, E3c, F4c, F5, the hems' hidden back halves and the G15 feet in the front set; E3a and F4a in the variant wave; **7–10.5 pod-hours (about $19–28)**. Hosted spend $0–2 inside W5's cap, none for F4a, the bare feet, or anything touching the explicit zone.

'''
s = s[:old_a] + new + s[old_b:]

rep("| Side, his right (I5/I6) | E3 ends, E3a, E3b, E3c (near and far legs), panels, E4a, F6a paths, F4a's edge, F4c, F5, loops (code), strap ends | 5–7 | 3–4 |",
    "| Side, his right (I5/I6) | E3 ends, E3a, E3b, E3c (near and far legs, with the back halves' hidden spans), panels, front and seat panels, E4a, F6a paths, F4a's edge (full-figure frame with his head in it, never hosted, only after that view's heads pass test 9, look md5 on the state), F4c, F5, loops (code), strap ends | 5–7 | 3–4.5 |")
rep("| Back (J3/J4) | E3 ends, E3a–E3c back halves, panels, E4a, F6a paths, 5 baggy loops and the skinny loops (code), the lower strap's hidden span at the X | 5–7 | 3–4 |",
    "| Back (J3/J4) | E3 ends, E3a–E3c back halves (with their hidden spans), panels, seat panels, E4a, F6a paths, 5 baggy loops and the skinny loops (code), the lower strap's hidden span at the X | 5–7 | 3–4.5 |")
rep("| Seated (K2) | belt paths (2 belts × 2 jeans × buckled and hanging), hem states (over platform, tucked, over ankle, pooled; each leg), fly open seated for both jeans (full-figure frame, never hosted), the sheet | 6–8 | 3–5 |",
    "| Seated (K2) | belt paths (2 belts × 2 jeans × buckled and hanging), hem states (over platform, tucked, over ankle, pooled; each leg), fly open seated for both jeans (full-figure frame, never hosted, after test 9, look md5), the sheet (painted over the clothed composite) | 6–8 | 3–5 |")
rep("| **All later views** | | **24–33** | **13–20** |",
    "| **All later views** | | **24–33** | **14–21** |")
rep("With the front's 5–7, wardrobe art adds **18–27 pod-hours**. On top of the pass's 25–40 that is **43–67 pod-hours, about $116–180** at $2.69/h. The lead raised the hard cap to **$185 for the whole canon pass** (EZ 1), with no cuts: every piece here is made. The live Runpod balance is read before any pod starts (ES 7), and the watchdog stops pods at the cap as before.",
    '''With the front's 7–10.5, wardrobe art adds **21–32 pod-hours**. On top of the pass's 25–40 that is **46–72 pod-hours, about $124–194** at $2.69/h, before idle time. Not counted in that: the idle gaps between jobs (CANON_PLAN §12 item 7; allow about 10%, so about $136–213 at worst) and the art disk's monthly fee (priced before the disk is created, CANON_PLAN §7.2). The lead's hard cap is **$185 for the whole canon pass** (EZ 1). The low and middle of the range fit; the top end does not, and that is put to the lead (§11 item 11). The live Runpod balance is read before any pod starts (ES 7), and the watchdog stops pods at the cap as before.

**Order of work against the cap.** A view can't ship partial (§3.7, §4.2), so pod work runs in this order, and **a view's pod work starts only when the money left under the cap covers that view's top estimate plus 10% for idle time**; otherwise it waits for the lead:
1. the front set, with every front-set wardrobe piece (E3b, E3c, F4c, F5, the hidden back halves, the G15 feet), so on day one he can wear every mix and take everything off;
2. the front variant wave (E3a, F4a);
3. side, his right; then back; then side, his left (the mirror, cheapest);
4. seated, then lying, each with its sheet.
If the watchdog stops at the cap mid-view, that view's pieces stay on the art disk, the view does not ship, the rig holds at the views that did (§3.7), and nothing he can do in the front is held by it.''')
open(P, 'w', encoding='utf-8').write(s)
print('ok')
