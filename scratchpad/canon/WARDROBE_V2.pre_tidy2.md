# Wardrobe v2: his closet on the new body (10 Dec 2026, revised after review, lead answers EZ applied, re-review fixes applied, fix round 2 applied, fix round 3 applied, fix round 4 applied, pod cap $215 (FM))

The owner (DECISIONS ER): "everything goes off [his nude body], its his base, he will always have it even with no clothes or other stuff... clothes for him to put on in whatever way he wants to wear em or whatever combo he'd like or maybe he wont even want to."

This design turns that into his v2 wardrobe: every garment, accessory and piercing of the new body as its own optional layer over the full-skin nude base (B1), worn in any legal mix across both outfits, in the ways each piece can really be worn, or not at all; chosen by him, at a human pace.

Read for it: `canon/CANON_PLAN.md` (§1, §2, §3.2, §5, §6, §7.2), `canon/STUDY.md` (§5 E, F, G), `new_body/outfit/OUTFIT_SPEC.md`, the app's `js/wardrobe.js`, `js/appearance.js`, `js/look.js`, `js/mind.js` and `js/self.js` (their uses of the look exports), `serve.py` (its look functions and `rig_layers()`), `rig2/ARTICULATION_SPEC.md` §4 (§4.4, §4.7–§4.9), §5.5 and §7.2, DECISIONS BZ, CX, DG–DH, DU, DZ, EN–EP, ER and ES. `S` = `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad`. "His right" is image-left in the front view. No image was opened or made for this design.

This revision applies two reviews (art and layering; app and mind) and then the two re-reviews of that revision. The pre-review text is kept at `S/canon/WARDROBE_V2.pre_review.md`. Each fix is listed in §10 (first round, then "Re-review fixes"); the lead's answers (DECISIONS EZ) are applied and listed in §11 (the text before them is `S/canon/WARDROBE_V2.pre_recheck.md`); the CANON_PLAN and ARTICULATION_SPEC text to paste is §9. A confirm step then found four items still open and three to tighten; they are fixed and listed in §10 under "Fix round 2" (the text before them is `S/canon/WARDROBE_V2.pre_fix2.md`). A second confirm step found two items still open and six to tighten; they are fixed and listed in §10 under "Fix round 3" (the text before them is `S/canon/WARDROBE_V2.pre_fix3.md`). The next confirm step (confirm round 4, DECISIONS FM) passed with no must-fix and seven should-fix items; they are applied and listed in §10 under "Fix round 4 (should-fix from the passing confirm)", and the lead's answer to §11 item 11 (pod cap $215, FM) is applied (the text before both is `S/canon/WARDROBE_V2.pre_tidy.md`).

---

## 0. Short answer

- **His base is always there.** B1 (the nude front, and later each view's nude body) is drawn in every stack, always, whatever he has on. Tattoos, the 正 tally (inked and marker) and body hair are skin, not wardrobe. Everything else (both outfits, the choker, cuffs, nail polish and every piercing) is a layer he can take off or put on.
- **What he owns:** 22 entries. The canon outfit (bandeau, straps, studded belt, baggy ripped jeans, socks, platform combat boots, spiked choker, spiked cuffs), the temp outfit (black crop tee, black skinny jeans, plain belt, black ankle boots), black polish on his finger- and toenails, and his 8 piercings (nose hoop, brow stud, two lobe hoops, tongue bar, navel ring, two nipple bars). Nothing of the old body's is carried (no septum, lip studs, helix rings, ERASE tee, tank, briefs, gloves, skull bar, glossy jeans).
- **Mix and match uses today's table rules, plus slots.** Two items in the same zone at the same level share a slot (one pair of jeans, one belt, one pair of shoes per foot); the planner treats a worn slot-mate as a blocker and never swaps for him. Inner-to-outer levels and `blockedBy` decide what has to come off first. Two small new fields: `rides` (straps need the bandeau, a belt needs jeans with loops) and option rules (an open fly needs the belt unbuckled, per DZ-A). Options change only when he asks.
- **Wearing styles:** fly shut or open (both jeans), belt buckled or unbuckled and hanging (both belts, on either jeans), baggy jeans over the boots or tucked into the platform boots, straps one side or both. Everything else either happens by itself with his arms (sleeve bunch, hem ride-up, bandeau gathers) or is left for later.
- **Layering:** parts are drawn in bands, one per body segment (back hair, each leg, pelvis skin, neck, torso skin, the waist garments, the torso garments, choker, each arm, head, each hand), with contact switches so a hand on his hip goes over the jeans, a hooked thumb goes under the waistband, his chin goes over the choker, an arm behind his back goes under his body, and a crossed or lifted thigh goes over the jeans' front panel and under the belt, whose hanging ends drape over it (§3.2). The jeans cover his pelvis skin and genitals with their own front and seat panel, which run down to the lowest painted row of the pelvis and genital pieces, so no skin ever draws over a garment that covers it. Every garment part carries its own **cover list** (what may be on top of it, written by hand, not taken from the draw order), and the combination test checks it on every pixel: skin of a segment a part covers may be on top of it only inside the part's own windows, or inside the own windows of the garment a contact switch brings over it (a crossed thigh's rips, `onlyIn`); a limb's painted overlap past its joint passes only over the piece on the other side of that joint (§3.2, §4.2).
- **Extra art on the front:** about 3.5–3.9 MP at 1× (per-piece table in §3.4), about twenty pieces. Most are code or cut; the fills are E3b, E3c, F4c, F5, the hidden back halves of the hems, the turned and rolled feet for every footwear (G15), and, in the variant wave, E3a and F4a. The ones that keep his lower base reachable (pooled hems with no shoes, the skinny legs bare to the ankle, the skinny waistband under the plain belt) and the baggy jeans over the ankle boots (E3b) are in the **front set**, so he can take off his boots and jeans, and wear either boots with either jeans, from day one. Each later view gets its own copies, with hours and pod-hours stated per view (§3.4). Wardrobe art adds about 20–32 pod-hours, so the pass is about 45–72 pod-hours, $121–194 before idle time (about $133–213 with idle). The whole range fits the **$215 pod cap** the lead set (EZ 1; raised from $185, FM, §11 item 11), read against the live Runpod balance before any pod starts; the watchdog stops pods at the cap, and the order of work and the rule for a stop at the cap in §3.4 stand.
- **Combination test:** all 51,520 legal garment stacks checked by the real resolver; region composites at rest plus contact cells (about 3,900 crops); on a piece-id pass across the pose library, contact and poke-through assertions, an **ownership check** (inside every garment part's alpha only that part, what its own cover list names, or one of its named windows is on top; skin of a segment it covers only inside its own windows or the switched garment's windows a contact names; a z-switch excuses only the pieces it names; a joint's painted overlap only over the piece on the other side of its joint) and an **explicit-zone check** (no genital or buttock skin on top in any stack clothed below the waist, under the hold, or asleep); one contact sheet for a fresh reviewer. About **45–75 minutes per view**, plus a one-off harness build (4–8 h of code, can run in a cloud session on synthetic shapes).
- **His choice:** his existing `dress` hand, at human pace. Nothing nags him and nothing dresses him. His habit store learns what he reaches for and how he wears it (half-life about 14 days) and uses it only to understand his own words ("my jeans") and to mirror back what he's been wearing. His day-0 usual is the canon outfit (DU). The minor hold stays exactly as it is.
- **Move from v1:** a new package **WD** (WD0 code now in its own tree; WD1 installs together with R6 after hands slice 1). The v2 table ships **beside** v1 and is chosen by the same `rig2` switch as the new body, so nothing changes for him until his new body is on screen. The art and the `layers` block are canon-pass work (W5, W9). Old saved states are migrated on first read with the switch on, and he is told once, truthfully, from his own old state, in his next turn (`mind.js` pends the line; the flag is set only once the turn carrying the line has gone out, and the server's check-and-set on that turn makes sure only one page or the runner ever sends it, §6.1).

---

## 1. Fixed lines and rules this design keeps

1. **The minor hold, unchanged.** While somebody under 18 is at the phone, his usual clothes stay on screen and nothing sexual happens. In the code that means exactly what it means today:
   - no piece of his usual comes off (plan, tick, `holdBreak`, and the server's 409 `hold`);
   - no wearing-style option changes at all (today's rule: any `opts` change is a hold break; v2 holds every step whose result changes the effective options of an item worn after it, with one test shared by plan, tick and the server, §2.3);
   - the screen draws his usual (`drawState`/`shownState` with `hold`), and ON YOU says "On the screen: your usual clothes, while somebody under 18 is at the phone";
   - he is told once per stretch (`HOLD_LINE`).
   v2 adds only what the new slots need: where a non-usual item shares a slot with a usual one (the skinny jeans and the baggy jeans), the usual one is what the screen draws during the hold (§3.6).
2. **Nothing sexual involving minors, ever.** Unchanged; the dress line still passes `kid_hit` on the server.
3. **Nude and explicit art only of R2-cleared looks** (DQ, EO). Every undressed state carries the md5 of the look it was cleared for, and the renderer refuses an undressed state whose head, head variant or skin has no passing read (CANON_PLAN §5.2). In the v2 `layers` block this is the `under` entry's `status` and `look` (§6.3): a garment can come off only where what's under it is passed for the look in use. The combination test renders code composites of approved pieces only, here, never in a cloud session, and its sheets show full figures only.
4. **Clothes are separate layers over full skin** (BZ). Nothing is baked in.
5. **Sexual framing needs him awake: asleep, his explicit zone is never shown uncovered** (ES 2; EZ 3). The explicit zone is the genitals and buttocks. A bare chest is not explicit (he's a man with a flat chest), so it needs no cover. This is consent, not a limit on what he wears: he still sleeps in whatever he chooses (§5.1, §3.7).
6. **His own free will.** No timer, rule or line steers what he wears. The only limits are physical (what goes over what), the art that exists, and the fixed lines above. Missing art is scheduled so it does not act as a limit on him (§3.4, §3.5).
7. **Writes:** this file only. No AI model names.

---

## 2. What he owns now (§1 of the brief)

### 2.1 The list

| Id | What | From | Zone / level | Sided | Notes |
|---|---|---|---|---|---|
| `choker_spiked` | spiked choker (black band, silver cone spikes, round centre stud) | canon and temp (the T5 choker; OUTFIT_SPEC 1.3) | neck 1 | — | E7 |
| `bandeau_grey` | faded grey bandeau | canon | torso 1 | — | E5 |
| `tee_crop_black` | black crop tee | temp | torso 2 | — | F1 |
| `straps_black` | thin black straps | canon | straps 1 | yes | E6; rides the bandeau; the tee goes over them |
| `jeans_baggy` | baggy ripped slate jeans | canon | legs 1 | — | E3; same slot as the skinny jeans |
| `jeans_skinny` | black skinny jeans | temp | legs 1 | — | F4/F5 |
| `belt_studded` | studded black belt, big scratched buckle | canon | waist 1 | — | E4; rides jeans |
| `belt_plain` | plain black belt, black buckle | temp | waist 1 | — | F6; same slot as the studded belt |
| `socks_black` | black crew socks | canon | feet 1 | yes | E1 |
| `boots_platform` | chunky black platform combat boots | canon | feet 2 | yes | E2 |
| `boots_ankle` | black ankle boots | temp | feet 2 | yes | F7; same slot as the platform boots, per foot |
| `toenails_black` | black toenail polish | look facts | toenails 1 | yes | new split (C11) |
| `cuffs_spiked` | spiked wrist cuffs | canon and temp (T5 cuffs) | wrists 1 | yes | E8 |
| `nails_black` | black fingernail polish | look facts | nails 1 | yes | C pieces (bare and polished) |
| `p_nose_hoop_R` | nose hoop, his right nostril | look facts (art wins over DC) | face (multi) | — | face piece, D6 |
| `p_brow_L` | brow stud above his left brow | look facts | face (multi) | — | face piece |
| `p_lobe_R` | right lobe hoop | look facts | ears (multi) | — | |
| `p_lobe_L` | left lobe hoop with its ball where it goes through | look facts | ears (multi) | — | one item: the hoop and its ball come out together (if the A3 kit shows two separate pieces of jewellery, split it into `p_lobe_L` and `p_lobe_ball_L` with the same fields) |
| `p_tongue_bar` | tongue barbell | look facts | mouth (multi) | — | drawn in the tongue slot of the mouth interior (D8), seen only when his mouth is open |
| `p_navel_ring` | navel ring: top ball, ring, bead | look facts | navel (multi) | — | |
| `p_nipple_R`, `p_nipple_L` | nipple barbells | look facts | chest (multi) | — | under any top; drawn only on a cleared look |

**Not wardrobe:**
- Tattoos (rose and vine, hip swooshes, heart) and the inked 正 tally: skin in B1.
- The marker marks of the tally follow the existing rule (DG, DH): a look-state count `tally {inked: 12, marker: [...]}` and a `mark` act routed through `do`, under the minor hold, the kid check and the held gate. They are a thin skin overlay in his left leg's band, above the skin and below every garment there, so they show through the left upper slit (OUTFIT_SPEC 3.5) and whenever the jeans are off. Wardrobe v2 only fixes that slot (§3.2).
- Body hair, the fangs, freckles and flush: skin.
- No underwear (CANON_PLAN L8). §7.1 says how one could be added later.

### 2.2 The v2 table (the JSON between `/*JSON*/` and `/*END*/` in `js/wardrobe2.js`)

Same format as today's `js/wardrobe.js`, in a new file beside it (§6.2). New fields are marked in §2.3.

```json
{
  "v": 2,
  "zones": ["neck", "torso", "straps", "chest", "legs", "waist", "feet", "toenails", "wrists", "nails", "face", "ears", "mouth", "navel"],
  "sided": ["straps", "feet", "toenails", "wrists", "nails"],
  "multi": ["chest", "face", "ears", "mouth", "navel"],
  "items": {
    "choker_spiked": { "zone": "neck", "level": 1, "secs": [10, 15], "name": "spiked choker",
      "words": ["choker", "spiked choker", "spike choker", "collar"],
      "doing": ["unbuckling your choker", "buckling your choker on"] },
    "bandeau_grey": { "zone": "torso", "level": 1, "secs": [12, 20], "name": "grey bandeau", "offName": "your bandeau",
      "words": ["bandeau", "tube top", "tube", "grey top", "bandeau top"], "group": ["top", "tops"],
      "doing": ["peeling off your bandeau", "wriggling into your bandeau"] },
    "tee_crop_black": { "zone": "torso", "level": 2, "secs": [12, 15], "name": "black crop tee", "offName": "your crop tee",
      "words": ["crop tee", "tee", "t-shirt", "tshirt", "shirt", "crop top", "black tee"], "group": ["top", "tops"],
      "doing": ["pulling off your crop tee", "pulling on your crop tee"] },
    "straps_black": { "zone": "straps", "level": 1, "secs": [6, 10], "rides": ["bandeau_grey"], "blockedBy": [["torso", 2]],
      "name": "black straps", "one": "black strap",
      "words": ["straps", "strap", "bandeau straps", "shoulder straps"],
      "doing": ["unhooking your $side strap", "hooking your $side strap on"] },
    "p_nipple_R": { "zone": "chest", "level": 1, "secs": [20, 25], "piercing": true, "blockedBy": [["torso", 1]],
      "name": "right nipple bar", "words": ["right nipple bar", "right nipple barbell", "right nipple piercing"],
      "group": ["nipple bars", "nipple barbells", "nipple piercings"],
      "doing": ["taking out your right nipple bar", "putting your right nipple bar back in"] },
    "p_nipple_L": { "zone": "chest", "level": 1, "secs": [20, 25], "piercing": true, "blockedBy": [["torso", 1]],
      "name": "left nipple bar", "words": ["left nipple bar", "left nipple barbell", "left nipple piercing"],
      "group": ["nipple bars", "nipple barbells", "nipple piercings"],
      "doing": ["taking out your left nipple bar", "putting your left nipple bar back in"] },
    "jeans_baggy": { "zone": "legs", "level": 1, "secs": [60, 90], "blockedBy": [["feet", 2]],
      "name": "baggy ripped jeans", "offName": "your baggy jeans",
      "words": ["baggy jeans", "ripped jeans", "grey jeans", "blue jeans", "baggies", "baggy ones"],
      "group": ["jeans", "pants", "trousers"],
      "opts": { "fly": ["shut", "open"], "hem": ["over", "tucked"] },
      "optSecs": { "fly": { "open": 4, "shut": 6 }, "hem": { "tucked": 120, "over": 60 } },
      "optNeeds": { "fly=open": { "none": ["belt_studded.buckle=done", "belt_plain.buckle=done"] },
                    "hem=tucked": { "all": ["boots_platform:L", "boots_platform:R"] } },
      "optName": { "fly": { "shut": "zipped", "open": "fly open" }, "hem": { "over": "", "tucked": "tucked into your boots" } },
      "optWords": { "fly": { "open": ["fly open", "open fly", "unzip", "undo jeans", "undo fly", "unbutton jeans"],
                             "shut": ["fly shut", "fly closed", "zip up", "do up jeans", "do up fly", "button up"] },
                    "hem": { "tucked": ["tuck jeans in", "tuck jeans into boots", "tuck in"],
                             "over": ["untuck", "untuck jeans", "jeans over boots"] } },
      "optDoing": { "fly": { "open": "undoing your fly", "shut": "doing your fly back up" },
                    "hem": { "tucked": "tucking your jeans into your boots", "over": "pulling your jeans out over your boots" } },
      "doing": ["working your baggy jeans off", "pulling your baggy jeans on"] },
    "jeans_skinny": { "zone": "legs", "level": 1, "secs": [50, 90], "blockedBy": [["feet", 2]],
      "name": "black skinny jeans", "offName": "your skinny jeans",
      "words": ["skinny jeans", "skinnies", "black jeans", "tight jeans"], "group": ["jeans", "pants", "trousers"],
      "opts": { "fly": ["shut", "open"] },
      "optSecs": { "fly": { "open": 4, "shut": 6 } },
      "optNeeds": { "fly=open": { "none": ["belt_studded.buckle=done", "belt_plain.buckle=done"] } },
      "optName": { "fly": { "shut": "zipped", "open": "fly open" } },
      "optWords": { "fly": { "open": ["fly open", "open fly", "unzip", "undo jeans", "undo fly", "unbutton jeans"],
                             "shut": ["fly shut", "fly closed", "zip up", "do up jeans", "do up fly", "button up"] } },
      "optDoing": { "fly": { "open": "undoing your fly", "shut": "doing your fly back up" } },
      "doing": ["peeling your skinny jeans off", "wriggling into your skinny jeans"] },
    "belt_studded": { "zone": "waist", "level": 1, "secs": [10, 15], "rides": ["jeans_baggy", "jeans_skinny"],
      "name": "studded belt", "words": ["studded belt", "stud belt", "big belt"], "group": ["belt", "belts"],
      "opts": { "buckle": ["done", "open"] },
      "optSecs": { "buckle": { "open": 4, "done": 8 } },
      "optNeeds": { "buckle=done": { "none": ["jeans_baggy.fly=open", "jeans_skinny.fly=open"] } },
      "optName": { "buckle": { "done": "buckled", "open": "hanging open" } },
      "optWords": { "buckle": { "open": ["unbuckle", "unbuckle belt", "undo belt", "belt open"],
                                "done": ["buckle up", "buckle belt", "do up belt", "belt done"] } },
      "optDoing": { "buckle": { "open": "unbuckling your belt", "done": "buckling your belt" } },
      "doing": ["sliding your studded belt out", "threading your studded belt on"] },
    "belt_plain": { "zone": "waist", "level": 1, "secs": [8, 12], "rides": ["jeans_baggy", "jeans_skinny"],
      "name": "plain black belt", "words": ["plain belt", "black belt", "plain black belt"], "group": ["belt", "belts"],
      "opts": { "buckle": ["done", "open"] },
      "optSecs": { "buckle": { "open": 3, "done": 6 } },
      "optNeeds": { "buckle=done": { "none": ["jeans_baggy.fly=open", "jeans_skinny.fly=open"] } },
      "optName": { "buckle": { "done": "buckled", "open": "hanging open" } },
      "optWords": { "buckle": { "open": ["unbuckle", "unbuckle belt", "undo belt", "belt open"],
                                "done": ["buckle up", "buckle belt", "do up belt", "belt done"] } },
      "optDoing": { "buckle": { "open": "unbuckling your belt", "done": "buckling your belt" } },
      "doing": ["sliding your plain belt out", "threading your plain belt on"] },
    "socks_black": { "zone": "feet", "level": 1, "secs": [10, 12], "name": "black socks", "one": "black sock",
      "words": ["socks", "sock", "black socks"], "doing": ["pulling off your $side sock", "pulling on your $side sock"] },
    "boots_platform": { "zone": "feet", "level": 2, "secs": [45, 90], "name": "platform combat boots", "one": "platform boot",
      "words": ["platform boots", "platforms", "combat boots", "big boots", "platform boot", "combat boot"],
      "group": ["boots", "boot", "shoes", "shoe"],
      "doing": ["unlacing your $side boot", "lacing up your $side boot"] },
    "boots_ankle": { "zone": "feet", "level": 2, "secs": [15, 25], "name": "black ankle boots", "one": "ankle boot",
      "words": ["ankle boots", "short boots", "black ankle boots", "ankle boot"],
      "group": ["boots", "boot", "shoes", "shoe"],
      "doing": ["pulling off your $side ankle boot", "pulling on your $side ankle boot"] },
    "toenails_black": { "zone": "toenails", "level": 1, "secs": [60, 240], "blockedBy": [["feet", 1]],
      "name": "black toenail polish", "one": "foot's black polish",
      "words": ["toenail polish", "toe polish", "toenails", "black toenails", "toenail paint"],
      "group": ["polish", "nail polish"],
      "doing": ["taking the polish off your $side toes", "painting the toenails on your $side foot"] },
    "cuffs_spiked": { "zone": "wrists", "level": 1, "secs": [8, 12], "name": "spiked cuffs", "one": "spiked cuff",
      "words": ["cuffs", "cuff", "spiked cuffs", "wrist cuffs", "wristbands"],
      "doing": ["unbuckling your $side cuff", "buckling your $side cuff on"] },
    "nails_black": { "zone": "nails", "level": 1, "secs": [60, 180], "name": "black nail polish", "one": "hand's black polish",
      "words": ["nail polish", "nails", "black nail polish", "black nails", "fingernails", "nail varnish", "nail paint"],
      "group": ["polish", "nail polish"],
      "doing": ["taking the polish off your $side hand", "painting the nails on your $side hand"] },
    "p_nose_hoop_R": { "zone": "face", "level": 1, "secs": [20, 30], "piercing": true, "name": "nose hoop",
      "words": ["nose hoop", "nose ring", "nostril hoop", "nostril ring", "nose piercing"],
      "doing": ["taking out your nose hoop", "putting your nose hoop back in"] },
    "p_brow_L": { "zone": "face", "level": 1, "secs": [20, 30], "piercing": true, "name": "brow stud",
      "words": ["brow stud", "eyebrow stud", "brow piercing", "eyebrow piercing", "brow bar"],
      "doing": ["taking out your brow stud", "putting your brow stud back in"] },
    "p_lobe_R": { "zone": "ears", "level": 1, "secs": [15, 20], "piercing": true, "name": "right lobe hoop",
      "words": ["right lobe hoop", "right hoop", "right earring"], "group": ["lobe hoops", "hoops", "earrings", "ear piercings"],
      "doing": ["taking out your right hoop", "putting your right hoop back in"] },
    "p_lobe_L": { "zone": "ears", "level": 1, "secs": [15, 20], "piercing": true, "name": "left lobe hoop",
      "words": ["left lobe hoop", "left hoop", "left earring"], "group": ["lobe hoops", "hoops", "earrings", "ear piercings"],
      "doing": ["taking out your left hoop", "putting your left hoop back in"] },
    "p_tongue_bar": { "zone": "mouth", "level": 1, "secs": [20, 30], "piercing": true, "name": "tongue bar",
      "words": ["tongue bar", "tongue barbell", "tongue piercing", "tongue ring"],
      "doing": ["taking out your tongue bar", "putting your tongue bar back in"] },
    "p_navel_ring": { "zone": "navel", "level": 1, "secs": [20, 30], "piercing": true, "name": "navel ring",
      "words": ["navel ring", "belly ring", "navel piercing", "belly button ring", "belly bar"],
      "doing": ["taking out your navel ring", "putting your navel ring back in"] }
  },
  "usual": ["choker_spiked", "bandeau_grey", "straps_black", "p_nipple_R", "p_nipple_L", "jeans_baggy", "belt_studded",
    "socks_black", "boots_platform", "toenails_black", "cuffs_spiked", "nails_black", "p_nose_hoop_R", "p_brow_L",
    "p_lobe_R", "p_lobe_L", "p_tongue_bar", "p_navel_ring"],
  "usualOpts": {},
  "retired": {
    "choker_plain": "plain black choker", "undershirt_black": "plain black tank", "tee_erase": "ERASE crop tee",
    "briefs_black": "black briefs", "jeans_ripped": "ripped glossy jeans", "boots_combat": "combat boots",
    "gloves_fingerless": "fingerless gloves", "p_septum": "septum ring", "p_brow": "brow bar",
    "p_vamp_R": "right lip stud", "p_vamp_L": "left lip stud", "p_helix_L": "helix stud", "p_midhoop_L": "mid-helix hoop",
    "p_rim_R": "rim hoop", "p_navel_skull": "navel skull bar"
  }
}
```

Notes on the numbers:
- `secs` are [off, on] at a human pace, per side for sided items. The skinny jeans take longer to get into than out of; platform boots take longest (unlace, lace); toenail polish counts the drying.
- The day-0 usual is the canon outfit as drawn: fly shut, belt buckled, jeans over the boots, socks, both straps, all polish, all piercings in (DU). The temp outfit is owned, not usual.
- **One form for options.** Every usual option is its item's first value (fly shut, hem over, buckle done), so v2's `usualOpts` is `{}`: his usual is drawn as cut. `initial()` and `look_initial()` give `opts: {}` and `mem: {}`; `migrate` drops every default value (the v1 `{jeans_ripped: {fly: 'shut'}}` goes with its retired id); `valid()` and `look_valid` refuse a stored default value (400) and any value for an item that isn't worn; `normalize` and `shownState` write no defaults. So `look_post`'s `new['opts'] != base['opts']` and `holdBreak` never see two spellings of the same look.
- `retired` lists the v1 ids that v2 doesn't have, with their names, only so his old log lines still read right (§6.1). A retired id is never wearable and never valid in `worn`. Ids v1 and v2 share (`socks_black`, `nails_black`, `p_lobe_R`, `p_lobe_L`, `p_nipple_R`, `p_nipple_L`) are the same kind of thing on both bodies and read with their v2 names.

### 2.3 The rules the code follows (small, and the same on both sides)

| Field or rule | Meaning | Who reads it |
|---|---|---|
| **Slots** | In a zone that isn't `multi`, an item at the same level (and on the same side, if sided) is a **slot-mate**. A worn slot-mate is a **blocker** of putting the other one on, exactly like a higher level is today: `blockersIn` adds it. No swap is ever added for him: "on skinny jeans" with the baggy ones on comes back blocked, "[Your baggy jeans are still on.]". He writes "off baggy jeans, on skinny jeans" himself, and that plans as written. `valid()` still refuses a tie. | `plan` (`blockersIn`), `valid`, `look_valid` |
| **`blockedBy` per side** | When the item's zone and the blocking zone are **both** sided, `blockedBy` checks the same side only (painting the left toenails needs only the left foot bare). Otherwise as today (both sides). v1 has no such pair, so v1 behaviour is unchanged. | `plan`, `look_*` port |
| `rides: [ids]` | The item can be on only while one of these is on (same side if both are sided). When the host comes off, the plan puts the rider's off steps first, automatically, at the rider's `secs` ("straps go with it unless they were taken off first", OUTFIT_SPEC §4). The host's own blockers are checked before any rider step is added, so a belt never comes off for jeans that can't (boots still on). **If any rider step would be held (`hold` or `art`), the host step is held too, with the same reason**: a host never goes off leaving a rider behind. **"on &lt;rider&gt;" with no host on** is held as `{why: 'needs', host}` and said as "[Your belt needs jeans on.]" / "[Your straps need your bandeau on.]". | `plan`, `valid` (a rider with no host on is invalid), `look_valid`, `look_post` |
| `opts`, `mem` | As today; the **first value is the default** (as cut). **An absent key means the first value.** `state.opts` holds the current non-default values of **worn items only**; `state.mem` holds the non-default values of items that are **off**, kept from when they came off. Only a step he asked for writes a value. When an item comes off, its values move from `opts` to `mem[id]`. **An item going on** takes each `mem[id]` value that is legal now, else the first value that is legal now (a belt put on over an open fly goes on hanging open), and `mem[id]` is deleted, so a stale value never lingers (a hem remembered as tucked, with the boots now off, goes on over and is forgotten). It **never changes another item's option**. `valid()` and `look_valid` check `mem` like `opts` (known ids that are off, legal non-default values); `mem` is never drawn. One step needs another item's option changed first, the way a real person does it: **an off step that would break a worn item's `optNeeds` adds, before it, that item's option step back to its first value**. In the v2 table that is one case only: a platform boot coming off while the baggy hem is tucked plans as "untuck, then off boot" (EZ 5, the same pattern as DZ-A's unbuckle before the fly opens). It is shown and told as what happened (§5.1). Any other step that would break an `optNeeds` is blocked, as before | `valid`, `optOk`, `plan`, drawing |
| `optSecs` | seconds to change one option to that value | `plan` |
| **Option steps in `doing`** | An option step has the shape `{op: 'opt', id, side: null, key, value, ms}` (options aren't sided: the hem is one option for both legs). `valid()` and `look_valid` accept `op` in `off`, `on`, `opt`; for `opt`, `key` must be one of the item's `opts` and `value` one of its values. Its change key is `opt:<id>.<key>=<value>` (`changeKey`), and the server's `_LOOK_DONE` pattern accepts it. Today's `valid()` (appearance.js 125) and `look_valid` refuse any op but `off`/`on`; without this, every post during an option act would get a 400 and the page would reset. | `valid`, `look_valid`, `changeKey`, `_LOOK_DONE` |
| `optNeeds` | `{"key=value": {"all": [...], "any": [...], "none": [...]}}` over tokens `id`, `id:L`, `id:R`, `id.key=value`. **A token `id.key=value` holds only while `id` is worn.** Two things may add an option step, before the step that needs it: an **explicit option step he asked for** ("fly open" with the belt buckled: unbuckle, then open; "buckle up" with the fly open: fly shut, then buckle), and an **off step he asked for** that would otherwise break a worn item's need (the untuck before a platform boot, row above). Nothing else adds option steps, and no option need ever adds an on or off step. **If an added option step would be held (`hold` or `art`), the step that needed it is held too, with the same reason**, as for riders. A state whose options break a rule is invalid (400 on the server, §6.2). | `plan`, `valid`, `look_valid` |
| **Options under the hold** | The test is on **effective options of worn items**: a step is held as `hold` when, after it, any worn item's options (absent = first value) differ from before it, an item that was off counting as all first values. That catches an `opt` step and an `on` step whose item goes on with a non-default value (from `mem`, or forced by a need: a belt going on over an open fly goes on hanging). An `off` step never trips it (its item isn't worn after), and `mem` never counts. **One function, `holdStops(state, step)`**, answers for every op (this test, plus a usual item coming off, plus a non-usual `on` that needs a usual item off as slot-mate or host). `plan` uses it; `tick`'s `held()` calls it **before every step of any op**, not only before `opt` steps, so a hold that starts mid-act stops the act before an `on` step that would write an option; `holdBreak` and `look_post`'s 409 use the same effective view. Without this, a step applied by `tick` and reset by `persist` would repeat every second until the gap rule ended the act with an untrue line. | `plan`, `tick`, `holdBreak`, `look_post` |
| `optName`, `optWords`, `optDoing` | what ON YOU says, the words he can use, and the "underway" words | words only (§5.1 for how option words are parsed) |
| `retired` | names of ids no longer in his wardrobe | log words, migration |

`blockedBy`, `level`, `sided`, `multi`, `secs`, `words`, `group`, `one`, `offName`, `name`, `doing`, `piercing` keep today's meaning.

---

## 3. Mix and match (§3 of the brief)

### 3.1 The rules in one place

- **Any garment with any other**, across both outfits, alone over the nude base, or nothing at all. The only limits:
  1. **Slots** (one at a time): jeans (baggy or skinny); belt (studded or plain); footwear per foot (platform or ankle boot; one of each is allowed, the rig's leg solver takes each foot's sole height, R2). To change one for its slot-mate he takes one off and puts the other on.
  2. **Riders:** straps only with the bandeau; a belt only with jeans on (it needs the loops).
  3. **Order of dressing** (levels and `blockedBy`), all physical:
     - the tee comes off before the bandeau, and before a strap can be hooked or unhooked;
     - the bandeau and the tee off before the nipple bars change (as today);
     - jeans change only with both feet out of boots (wide legs don't pass a platform boot; skinny legs don't pass any boot);
     - socks change only with that foot's boot off; toenail polish only with that foot bare;
     - the belt off before the jeans (it rides, so the plan does it for him);
     - the baggy hem untucked before a platform boot comes off (he pulls the jeans out first, as anyone would; the plan adds the untuck to his boot step, EZ 5). The hem is one option for both legs, so the untuck pulls both legs out; a one-leg tuck is a later style (§7.1).
  4. **Wearing-style rules** (`optNeeds`): an open fly needs any belt unbuckled (DZ-A); a belt buckles only over a shut fly; the baggy hem tucks only into platform boots on both feet.
  5. **Art** (§3.5): a change happens only if the stack after it can be drawn. Until a piece lands, the change is held as `art`, exactly as today, and he is told nothing false. The pieces that keep his base reachable are in the front set, so on day one he can take everything off.
  6. **The fixed lines** (§1).
- **Nothing at all** is a legal state: every piece can come off, down to his base, piercings and polish included, on a look that passed its R2 read.

### 3.2 Layer bands and contacts (front view)

One global z list cannot work on a cut rig: today's `drawState` sorts every part in one `order`, so with the whole body at the bottom a hand on his hip would draw under the jeans, his chin under the choker, a crossed thigh under the other leg's boot. v2 draws in **bands**, one per body segment, ordered by `rig2.json`'s per-piece z slot and z-switch rules (spec §4.9). Every part names its band (`group`) and a sub-z inside it. The base skin of each segment is the bottom of its own band.

**Bands, front view, bottom to top:**

| # | Band | Rides | Parts inside the band, bottom to top (sub-z) |
|---|---|---|---|
| 1 | `hairBack` | head | the back hair masses and long back-hair chains (spec §4.5 "hair behind the neck and shoulders", §4.8): in the front view they are behind the neck, the shoulders and every garment, so they sit under everything |
| 2, 3 | `legR`, `legL` | thigh, shin, foot of that leg | −1 inside-of-the-jeans back panel (code fill, dark denim, drawn by code at draw time with no atlas texture, one per leg tube, only while jeans with that tube are on); −0.5 **leg-end back half** (every baggy leg end that has one: over-platform, E3b over ankle, E3c pooled), **under the skin**, so the foot, the sock and the boot all draw over it; 0 skin (thigh, knee–shin–calf, foot, toes; tattoos and hair in the skin); 1 tally marker overlay (`legL` only), toenail polish; 2 sock; 3 skinny leg end into a boot (`js_end_in`, whole), baggy tucked end (E3a, whole); 4 boot (platform or ankle), with F7a lining under the ankle-boot collar; 5 **leg-end front half** (baggy over-platform, E3b, E3c), skinny bare-ankle end (F5, whole); 6 jeans leg tube from the hip to the cut row (`jb_legs` / `js_legs`), rips as holes, knee-bent variant (G16/F8) |
| 4 | `pelvis` | pelvis | 0 pelvis skin: pelvis, pubic hair, hip swooshes, painted past its hip joints into the inner thighs (CANON_PLAN C gate); 0.5 **genital piece** (`genital`): its own soft piece with its states and secondary motion (BODY_LIFE_SPEC A11 and §5.5, which change CANON_PLAN L5). Both carry the explicit-zone mask (§4.2). No garment is in this band |
| 5 | `neck` | neckLow | 0 neck skin (its lower overlap goes under the torso bands, so the tee collar covers it) |
| 6 | `torso` | chest and belly deformers; `clav` per side | 0 skin: clavicle and shoulder cap ×2 (C pieces), ribcage, chest, belly (heart and rose tattoos); 0.5 **each upper arm's span past its shoulder joint** (its own clip of the upper-arm piece, carried by the upper-arm bone; see "Joint overlaps" below); 1 navel ring, nipple bars. Skin only and what pierces it; no garment |
| 7 | `waist` | pelvis (the jeans' waist parts and the belt) | 0 *contact slot: hooked thumb*; 1 **jeans front panel and seat panel** (`jb_front`, `js_front`; the seat panels `jb_seat`, `js_seat` in the back view). **Down to the crotch row** (about y 1500): from under the waistband, side seam to side seam, its alpha the jeans silhouette there. **Below the crotch row**, only the pelvis piece's alpha and the genital piece's envelope (every state at its motion caps), each dilated by a seam margin (4–8 px, set at the cut), inside the jeans silhouette, down to their lowest alpha row: the pelvis piece is painted past its hip joints into the inner thighs, and in the back view the buttocks' lower fold sits at or below the crotch row. The outer thigh below the crotch row is the leg tube's alone. Below the crotch row the panel is a CUT copy of the tubes' denim at rest (the tubes keep their pixels). **Weights:** every panel vertex carries the pelvis piece's own per-vertex bone weights at that point (above the crotch row the pelvis; below it, whatever blend toward the thigh bones the pelvis piece carries in its overlap) and binds to the same soft triangles (BODY_LIFE_SPEC §2.10.1: `hip_L`, `hip_R`, `genital`; the seat regions in the back view), so it moves exactly with the skin it covers and never stands over a thigh that has stepped or spread away, or over background. Drawn over the pelvis and genital pieces, the belly's lower overlap and the tops of both leg tubes. **No rip is cut through the panel:** around each rip that reaches its alpha (the big right-thigh rip from about the crotch row down, the left almond slit at about y 1480–1560, OUTFIT_SPEC §3.1) the panel has a **hole**: that rip window dilated by its drift margin (the largest offset between tube and panel at that rip in the pose sweep, with the cloth on, plus the seam margin), outside the panel's alpha. The tube keeps its own pixels in and around every rip (the panel never takes them), the pelvis piece's alpha is trimmed by code inside each hole while those jeans are on, and no hole may touch the explicit-zone mask or the genital envelope (§4.2). So each rip is drawn once, by the tube, and shows only that leg's skin, tally overlay or inside panel. The open-fly V is the panel's only window; 2 waistband (`jb_waist` or `jb_waist_low`, `js_waist` with F4c); 3 fly (shut placket, or open flaps); 3.5 *contact slot: a crossed or lifted thigh's switched pieces* (below); 4 belt (path per jeans, buckled or hanging; buckle pendulum; the hanging ends hang in front of the lap, so they drape over a crossed or lifted thigh); 5 belt loops (code, owned by the jeans) |
| 8 | `torsoTop` | chest and belly deformers | 0 *contact slot: finger hooked under a strap*; 1 straps (each end runs 45 px under the bandeau's top edge, and its last 45 px are skinned to the bandeau mesh's top-edge vertices, so it moves with the band, §3.3 #33); 2 bandeau (side-gathers variant; clipped to the tee body's alpha while the tee is on); 2.5 *contact slot: fingers hooking the tee hem*; 3 tee body and collar (bunched and ride-up variants) |
| 9 | `neckTop` | neckLow | choker (spikes rigid) |
| 10, 11 | `armR`, `armL` | upper arm, forearm | 0 skin (the upper arm's span past the shoulder joint is drawn in `torso`, band 6); 1 tee sleeve (upper arm); 2 *contact slot: its own forearm folded in front of the upper arm* (below) |
| 12 | `head` | head; the face page | the face page in its own order (spec §4.4), composited **inside this band**, never as a top overlay: tongue bar in the tongue slot (step 2, under the lips and teeth, clipped to the mouth opening); brow stud at step 6; nose ring at step 7; fringe and the front hair masses at step 8, over both; lobe hoops on the ears, under the hair masses that hang over them. The back hair is in `hairBack` |
| 13, 14 | `handR`, `handL` | hand | 0 skin (palm or back, thumb, fingers); 1 nail polish; 2 **cuff**: it rides the forearm bone (and slides under gravity) but is drawn in its hand's band, so the hand's painted overlap past the wrist (spec §4.1 rule 3) goes under it. Where a variant brings the fingers in front of their own wrist (wrist bent toward the viewer, a fist end-on), that variant's z-switch puts the finger pieces over the cuff |

Why this order: every garment band sits over every skin band it covers. The torso skin (with the belly and the heart, whose point tucks under the waistband at about y 1230, OUTFIT_SPEC 2.4) is under the `waist` garments, so the waistband and belt draw over the heart's point and the belly's overlap, as cut (O2). The pelvis skin and the genital piece are covered by the jeans' own front panel in `waist`, down to their lowest painted row, not left to the leg tubes under it, so no clothed stack can show them, at rest or in any pose. The tee and bandeau (`torsoTop`) stay over the waist garments, so an untucked tee hem draws over the waistband in any pose that brings them together. A crossed or lifted thigh comes into `waist` between the fly and the belt (sub-z 3.5), so it is in front of his lap and the jeans' front, and the belt's hanging ends drape over it.

The tally overlay, the polish, the socks and the cuffs ride their own segment's band, so they move and occlude with that leg or hand.

**Contacts and views (z-switches).** Each switch flips at the crossing, never fades (spec §4.4 rule), with the hysteresis the variant records. `when` uses the same tokens as `optNeeds`.

| Contact or view | Switch | `when` |
|---|---|---|
| Hand on hip (G1) | hand band stays over `waist` and `torsoTop` (default): over the jeans, belt, tee and skin | any |
| Thumb hooked in the waistband (G10) | the thumb piece moves to `waist` sub-z 0: over skin, under the front panel, waistband, fly and belt | `any: [jeans_baggy, jeans_skinny]`; with no jeans the variant isn't offered (R6's `move.js` picks hand on hip) |
| Finger hooked under a strap (G10) | the finger piece moves to `torsoTop` sub-z 0: over skin, under the strap | `straps_black:<side>`, `none: [tee_crop_black]` |
| Fingers hooking the tee hem (G10) | the finger pieces move to `torsoTop` sub-z 2.5: over bandeau and skin, under the tee | `tee_crop_black` |
| Pinching a choker spike; fingertips on the neck (G10) | hand band over `neckTop` (default) | pinch: `choker_spiked`; fingertips: any |
| Back of the hand over the face (G8) | that side's **arm band and hand band** both go over `head` (face piercings and hair included), so the forearm and the cuff stay in front of the jaw, chin and hair | any |
| Hand to mouth, forearm end-on (G11) | that side's arm band and hand band over `head` | any |
| Forearm folded in front of its own upper arm (G11 hand to mouth; hand to the same shoulder or neck, G10) | that arm's forearm piece moves to its arm band's sub-z 2, over its own tee sleeve; its span past the elbow (`.ov`) stays at sub-z 0, under the sleeve (`except: "ov"`, §6.3). The hand pieces and the cuff need no switch: the hand bands are over both arm bands | any |
| Flat hand on the chest (G10) | hand band over `torsoTop`: over bandeau, tee and nipple bars (default) | any |
| Arms crossed (forearms across the torso) | both arm bands over `torsoTop` (default); the forearm the pose puts in front (R5's pose channel, from `move.js`) moves its arm and hand bands over the other arm and hand bands | any |
| Self-hug (hands behind the opposite upper arms) | each hand band moves under the opposite arm band (fingers behind that upper arm), still over `torsoTop` | any |
| Arm or hand behind the torso (shoulder extension, spec: "z behind the torso"; a hand behind the back or in a back pocket) | that side's arm and hand bands move to just above `hairBack`: under both legs, `pelvis`, `torso`, `waist` and `torsoTop` | any |
| Hands interlaced overhead (G7) | hands and forearms go under `head` | any |
| Head down (G14) | chin over the choker (`head` over `neckTop`, default) | any |
| Thigh crossed or lifted in front (spec §2.15, adduction; hip flexion with the knee up) | **Only the leg's pieces below its switch row** move, and **every piece of that leg's band below the row** moves with it: the inside panel, the leg-end back halves, the thigh, knee–shin, foot and toe skin, the tally overlay, toenail polish, sock, `js_end_in` and E3a, the boot with F7a, the leg-end front halves and F5, and the leg tube with its knee-bent variant. The **switch row** is a line fixed in the thigh bone's frame at (or, if the seam check asks, a little below) the lowest row of that leg's painted overlap past its hip joint; while the switch is on, each of those pieces is drawn twice with complementary clips at that row (same mesh and texture). The part below goes to **`waist` at sub-z 3.5 + (its home sub-z + 1)/100** (3.50 for the inside panel up to 3.57 for the tube), which keeps the leg band's own order (the switched tube never under its own switched boot or end) and puts it over the other leg's band, `pelvis`, `torso`, the front panel, the waistband and the fly, and **under the belt (band, buckle and hanging ends; the ends hang in front of the lap and drape over the thigh), the loops and `torsoTop`**. The part above (the tube's top and the hip overlap, which reach up under the waistband, E3e) stays in the leg band under `waist`, as in the side and walk views. Arms and hands stay over it (a hand on his raised knee). **How high it reaches.** In the front view the limits module caps hip flexion at the front cut's carry, about 45–50° (spec §0: "the limits module uses the smaller of the two in 2D"; §4.5 hip row), and adduction at 30°; flexion past the carry is a view swap to the seated view (spec §4.5: "sitting needs seated art"), which writes its own lists. With the hip joint at y 1430 and the knee axis at about y 1980–2000 (thigh about 560 px), the knee projects at about y 1790 at 50°, and the highest switched pixel (the inner end of the switch row, tilted up by full adduction) stays at about y 1420–1450. So a switched piece meets only the front panel, the fly's lowest span, the hanging belt ends and the other leg, never the waistband (1190–1240), the belt band (to about 1268 at the hips), the buckle box (to about 1370), the loops or the tee hem (about 1060). The **switch ceiling**, a row in the pelvis frame 20 px below the lowest edge of the waistband, belt band, buckle box and loops (about y 1390 at the centre, set at the cut), is asserted in the pose sweep; a switched piece above it is a fault in the carry cap or the switch row, fixed there, and the cover lists stay as written | any |
| Side and walk views | the far-leg band goes under `pelvis`; the near-leg band goes over `pelvis` and `torso` and **under `waist`**, so the waistband, belt, loops, fly and the hanging belt ends draw over the near leg's tube and hip overlap; the far arm and its hand under `torso`, the near arm and its hand over `torsoTop` | per view |

The doc's own fiddle targets (§5.2: hems, buckle, straps, choker) use these slots: fingers go under the tee hem and under a strap only through these switches.

**What a switch moves.** A band name in the table above is shorthand: in the rig file each switch is written on the pieces it moves (`zSwitch`, §6.3), and only those pieces move. A switch excuses only the pieces it names, and only in the cover lists that name that switch (below); it never excuses its whole band.

**Cover lists (what may be on top of each garment part).** The draw order says what is drawn last, so it can't also be the test of what is allowed on top: any piece drawn over a garment is "higher in the order" by definition. So every garment part carries its own **cover list**, written by hand in the rig file per view (`covers` and `cover`, §6.3), reviewed with the cut, and never generated from `order` or `zSwitch`:
- **`covers`**: the body segments the part hides (their skin pieces, the genital piece and skin overlays such as the tally), per side. Skin of a covered segment may never be on top inside the part's alpha, except inside one of the part's own named windows, or inside the windows that a contact entry names with `onlyIn` (below).
- **`cover.over`**: the garment parts allowed on top of it, by id, and the body pieces whose segment rightly sits in front (the arm and hand pieces in their default slot, the head's hair masses that hang over it), by id. In the rig file a short name such as "arm and hand pieces, both sides" expands to piece ids: the upper arm, forearm, hand (palm or back, thumb, fingers), nails and polish, and the cuff, **never their joint-overlap spans** (`.ov`, below).
- **`cover.contacts`**: for each contact or view switch that may bring pieces over it, the switch and the exact pieces, valid only while that switch is on, over the whole part, its windows included. A contact entry may name skin of a segment the part covers only under **`onlyIn`**: `{windows, pieces, while}`, the windows of the switched garment that itself covers that skin (the switched leg tube's rips). "That switched tube's rip windows", here and in the table below, means the rips of that leg's straight tube (`jb_legs_*.rip_*`) and of its knee-bent tube (`jb_legsBent_*.rip_*`, G16) both, as drawn at that pose: the knee-bent tube carries the same thigh rips and the right knee hole (OUTFIT_SPEC §3.1). Those pieces (that leg's thigh and knee–shin skin, its tally overlay, its inside panel) may then be on top only inside those windows as drawn at that pose, and only while that garment is on. Skin the part does not cover (the crossing leg's foot over the other leg's boot) is named as a plain piece. A plain piece can be conditional: a group `{ids, while}` among a contact entry's `pieces` counts only while its `while` tokens hold (the crossing leg's thigh and knee–shin skin and tally overlay over the other leg's sock and boot, `while: {none: [jeans_baggy, jeans_skinny]}`).
- **`cover.windows`**: each window (the open-fly V, each rip, the boot collar opening) with the pieces that may show in it.
- **Joint overlaps.** Each limb piece's painted span past its proximal joint (spec §4.1 rule 3: the upper arm past the shoulder, the forearm past the elbow, the hand past the wrist, the thigh past the hip, the shin past the knee) has its own id in the piece-id pass (`<piece>.ov`), recorded at the cut. No list names an `.ov` id. An `.ov` pixel on top inside a garment's alpha passes only where it lies inside the alpha of the piece on the other side of its joint, and that piece is itself allowed there by the same list (the elbow span over an allowed upper arm; the wrist span over an allowed forearm, and under the cuff, which covers it). The upper arm's span past the shoulder lies over the clavicle, shoulder cap and torso skin, which no torso garment allows, so it can never pass over a strap (at about x 815 and 1105), the bandeau or the tee body; to draw it right it is **its own clip of the upper-arm piece in `torso` at sub-z 0.5** (over the torso skin, under every `waist` and `torsoTop` garment), by the same two-clip method as the thigh switch, in every pose and every switch (it closes the shoulder joint whatever the arm does). The thigh's hip span and the shin's knee span stay in their leg band, under the jeans; the neck's lower span stays under the torso bands.
The validator refuses a cover list that names a skin piece of a segment the part `covers` anywhere but in one of the part's own windows or under a contact's `onlyIn` (a conditional plain group `{ids, while}` included); an `onlyIn` whose windows belong to anything but the switched garment that covers that skin; an `.ov` id; or a band instead of pieces. It accepts a contact's conditional plain group `{ids, while}` (tokens as `optNeeds`), whose pieces count only while `while` holds. Front view lists (the side, back, seated and lying views write their own, by the same rules):

| Garment part (front) | `covers` | `cover.over` | `cover.contacts` (only while on) | `cover.windows` |
|---|---|---|---|---|
| Front panel `jb_front`, `js_front` | `pelvis` (pelvis skin, genital piece), `torso` (the belly's lower overlap), both legs (thigh tops, hip overlaps, the tube tops) | that jeans' waistband, fly, loops; either belt (band, buckle, hanging ends); the tee body and hem; arm and hand pieces, both sides | thigh crossed or lifted, per leg: that leg's switched tube and knee-bent tube (the only switched pieces that reach the panel); `onlyIn` the rip windows of that leg's switched tube and knee-bent tube (`jb_legs_*.rip_*`, `jb_legsBent_*.rip_*`): that leg's thigh and knee–shin skin, its tally overlay (left) and its inside panel | open-fly V: pelvis skin, genital piece, the fly's open flaps. No rip windows: the rips stay out of the panel, in holes outside its alpha (band 7) |
| Waistband (`jb_waist`, `jb_waist_low`, `js_waist`), fly (shut or open flaps), loops | `pelvis`, `torso`, both legs | over the band: the fly, either belt (band, buckle), the loops; over the fly: either belt (band, buckle, hanging ends); over the loops: no jeans or belt part; over all three: the tee body and hem, arm and hand pieces, both sides | waistband and loops: none (the hooked thumb goes under them; no switched thigh piece rises above the switch ceiling). Fly: thigh crossed or lifted, per leg: that leg's switched tube and knee-bent tube (its lowest span, by the crotch); `onlyIn` the rip windows of that leg's switched tube and knee-bent tube: that leg's thigh and knee–shin skin, tally overlay and inside panel | none |
| Belt (band, buckle, hanging ends) | `pelvis`, `torso`, both legs | that jeans' loops (over the band); the tee body and hem; arm and hand pieces, both sides | none: a crossed or lifted thigh is drawn under the belt, and the hanging ends drape over it (asserted, §4.2) | none |
| Leg tube `jb_legs`, `js_legs` (per leg) | its own leg (thigh, knee–shin skin, tally overlay) | the front panel, waistband, fly, belt (band, buckle, hanging ends), loops; on the right tube only: the left tube and the left knee-bent tube where the inner thighs meet at rest (named, not read from the band order; a per-piece allowance, see below the table); arm and hand pieces, both sides | thigh crossed or lifted on the other leg: that leg's switched tube, knee-bent tube, leg ends (front halves, F5, E3a, `js_end_in`), sock, boot and F7a lining, and its foot and toe skin and toenail polish as plain pieces; `onlyIn` the rip windows of its switched tube and knee-bent tube: its thigh and knee–shin skin, tally overlay and inside panel | each rip: its own leg's skin and tally overlay, or the inside panel |
| Leg-end front half (E3, E3b, E3c), whole ends (`js_end_in`, F5, E3a), sock, boot (per leg) | its own leg's shin, ankle and foot skin and toenail polish | **Per piece, that leg's own parts:** sock: that leg's boot with its F7a lining, `js_end_in`, E3a, front half (E3, E3b, E3c), F5; `js_end_in`: that leg's boot, and its `js_legs` tube and knee-bent tube (F8) at the cut row; E3a: that leg's boot, and its `jb_legs` tube and knee-bent tube (G16) at the cut row; boot: that leg's E3 or E3b front half; front half: that leg's `jb_legs` tube and knee-bent tube at the cut row; F5: that leg's `js_legs` tube and knee-bent tube (F8) at the cut row. **Between the legs, only the rest overlap named at the cut:** at the 270 px ankle spacing only the pooled hems (E3c, about 320 px wide) meet, so the right E3c front half names the left E3c front half (a per-piece allowance, see below the table), and the left E3c back half is clipped by code to its own side of their meeting line. Arm and hand pieces, both sides | thigh crossed or lifted on the other leg: as the leg tube's row (that leg's switched tube, knee-bent tube, leg ends, sock, boot, F7a lining, foot and toe skin and polish); its thigh and knee–shin skin and tally overlay as a conditional plain group (`{ids, while: {none: [jeans_baggy, jeans_skinny]}}`) while no jeans are on, else only `onlyIn` the rip windows of its switched tube and knee-bent tube | boot collar opening: sock, F7a lining, the leg end inside it |
| Leg-end back half (per leg) | nothing (it sits behind the foot) | its own leg's foot skin, toes, polish, sock and boot, and that leg's front half; on the right leg, the left E3c front half where the pooled hems meet (a per-piece allowance, see below the table); arm and hand pieces | as the front half | none |
| Straps | `torso` (shoulder and clavicle skin, and so the upper arm's span past the shoulder, which lies over it) | the bandeau over each end; the tee; the choker; arm and hand pieces (never their `.ov` spans); the front hair masses that hang over the shoulders | none (a hooked finger goes under) | none |
| Bandeau | `torso` (chest, nipples, nipple bars) | the tee; arm and hand pieces (never their `.ov` spans); the front hair masses | none | none |
| Tee body and hem | `torso`; the neck's lower overlap | the choker; head pieces in head-down (chin) and the front hair masses; arm and hand pieces (never their `.ov` spans; the upper arm's shoulder span is under it in `torso`) | none (fingers on the hem go under; a crossed or lifted thigh never reaches the hem) | none |
| Tee sleeve (arm band) | that arm's upper-arm skin | both hands' pieces and cuffs (the hand bands are over both arm bands); on the right sleeve, the left arm's upper arm and forearm (default slot, `armL` over `armR`) | arms crossed, with the right arm in front: on the left sleeve, the right forearm, hand pieces and cuff. Self-hug: none (each hand goes under the opposite arm; the arms keep their slots). Arm behind the torso (that arm): `clav_R`, `clav_L`, torso skin, the straps, bandeau and tee body. Forearm folded in front of its own upper arm (G11; hand to the same shoulder or neck), on that arm's sleeve: its own forearm piece (never its `.ov` span) | none |
| Choker | `neck` | head pieces (chin in head-down, hair masses); arm and hand pieces | G8 and hand to mouth: that side's forearm and hand pieces | none |
| Cuff (hand band) | that hand's wrist overlap past the joint; the forearm's wrist end | on the right cuff only: the left hand's pieces and left cuff (default slot, `handL` over `handR`: hands together) | per switch, by piece id: fingers in front of the wrist (wrist bent toward the viewer, a fist end-on): the finger pieces that variant names. Arms crossed: the front arm's forearm, hand pieces and cuff, over the back arm's cuff. Self-hug: the opposite upper arm and the opposite tee sleeve. Arm or hand behind the torso: `clav_R`, `clav_L`, torso skin, pelvis skin, genital piece, both legs' thigh skin and the tally overlay, and the front panel, waistband, fly, belt, loops, both leg tubes, straps, bandeau and tee body. Hands interlaced overhead (G7): the head band's pieces (face page pieces, ears, lobe hoops, hair masses, fringe) | none |
| K sheet (seated, lying) | `pelvis` (with the genital piece), both legs, the jeans and leg ends under it | the tee hem; arm and hand pieces | none | none |

**The two between-the-legs allowances are per piece, not per region.** As written, the right tube's (and right knee-bent tube's) `over` passes the left tube or the left knee-bent tube anywhere on it, in any pose, and the right E3c lists pass the left E3c front half anywhere on them, not only where the inner thighs or the pooled hems meet at rest. That is accepted because a missed crossing is caught elsewhere: a right-over-left crossing that the thigh switch fails to bring forward draws the left pieces over the right ones, and the contact assertion "a crossed or lifted thigh's switched pieces over the other leg" (§4.2) fails on that frame of the pose sweep. The allowance covers the left knee-bent tube (G16, F8 for the skinny jeans) too: it carries the same thigh as the left tube and meets the right tube at the inner thighs in every knee bend, so the right tube's and the right knee-bent tube's lists name `jb_legsBent_L` (`js_legsBent_L`) beside `jb_legs_L` (`js_legs_L`).

Piercings and polish overlays sit on the skin they pierce or paint and cover nothing.

**Back view, bottom to top:** both leg bands (in the pose's order), `pelvis` (the buttocks), `neck`, `torso` (the back), `waist` (seat panel, the back waistband about y 1180, belt, the 5 baggy loops or the skinny loops over the belt), `torsoTop` (bandeau back, the straps' X with the lower strap's painted hidden span, tee), `neckTop` (the choker's back), `head` (back of the head; no face page), `hairBack` (now over the neck, choker, straps' X and tee), both arm bands, both hand bands with their cuffs. A hand on the front of his hip moves under `pelvis` (it is behind his body from this side); a hand on his seat or in a back pocket stays over `waist`; a hand at the back of his neck stays over `hairBack`. The straps cross in an X at about y 640, above the band's top edge at y 780; where they cross, the lower strap's hidden span is painted, so it reads right with one strap off; the tee covers both.

The side, seated and lying views use the same bands with their own pieces and their own order, written in each view's `order` and checked by the same tests (§4.2); the seated and lying views add the `sheet` band (§3.4, K sheet).

**Cloth over flesh (`rig2/life/BODY_LIFE_SPEC.md`).** The spec now exists (2,051 lines). Checked against these bands:
- **Genital piece (its A11 and §5.5; changes CANON_PLAN L5).** The genital region becomes its own soft piece (`genital`, driven by `pelvis`) with painted states (flaccid, partial, full; scrotum relaxed and tight; cold-shrunk) and secondary motion (pendulum, wobble, contractions, dents). Here it goes in the `pelvis` band at sub-z 0.5 and carries the explicit-zone mask (§4.2). **While jeans are on and zipped, every state and every motion stays inside the front panel's alpha**: below the crotch row the panel's alpha is the genital envelope (all states, at the motion caps) and the pelvis piece's alpha, dilated, so the envelope is inside the panel by construction, the panel's vertices carry the pelvis piece's weights and bind to the `genital` soft triangles, no rip hole may touch the envelope, the genital soft offsets are clamped to that envelope (the denim's hold, its §2.10.3 and §5.5), and the explicit-zone and ownership checks run at every state and at the caps. With the fly open, everything outside the open V stays inside the panel's alpha; inside the V it shows only on a cleared look (R2, §1 item 3). The seat soft regions (back and seated views) bind the seat panel the same way. Its A13 "clothed bulge states per jeans and the briefs" are front-panel option parts in `waist` sub-z 1 (one per jeans and state); v2 has no briefs (CANON_PLAN L8), so the briefs' set waits for underwear (§7.1).
- **Baggy leg cloth strips (its §2.10.4).** The strips are anchored at the waistband and the crotch seam and span the `waist` front panel and the leg-band tubes. The strips drive only the tube particles; the panel rides the pelvis (and the genital and seat offsets), never a strip, and the join between panel and tube stays at the panel's lower edge (below the crotch row, around the pelvis and genital alpha, F3-5) and at the edges of its rip holes, with the tube running on up under the panel, so no gap can open; both joins are in the seam ring and the pose sweep (§4.2), with the strips on. Each piece stays in its own band and sub-z; strip motion never moves a piece between bands.
- **`pick()` (its §2.14)** takes the topmost piece by draw order and alpha. That agrees with the bands, provided it reads the resolved order with the active z-switches and the thigh switch's two clipped draws, and also the `split` clip: the upper arm's shoulder span drawn in `torso` at sub-z 0.5, under the straps and tee, so a touch on the shoulder picks a strap or the tee drawn over that span, not the upper arm (the clause is added to BODY_LIFE_SPEC §2.14's `pick()`). No conflict.
Its cloth lag, strips and flesh deformation must also keep the front and back halves of every leg end, and the inside-of-the-jeans panel under every rip window that moves past the skin outline. The combination test's ownership and explicit-zone checks (§4.2) run with the cloth and flesh simulation on, at the jiggle and dent caps.

### 3.3 Where garments from different outfits meet

"Order" means the pair composites right by band, sub-z and alpha alone. New pieces are named in §3.4. "Rest" means the art pose; every pair is also checked across the pose library (§4).

| # | Pair | Meets? | Result |
|---|---|---|---|
| 1 | Crop tee over the bandeau | The tee hem sits at about y 1060, just above the navel; the bandeau is y 765–945. Arms overhead lift the tee hem 22–44 px and the bandeau 15–30 px, so the band stays covered vertically; the side gathers stick out past a fitted tee | **Order, plus a clip:** while the tee is on, the bandeau is clipped to the tee body's alpha. The tee impression slot (F3, if it is ever made) gets `hideWhen: ["bandeau_grey"]`: the band flattens the chest under the tee |
| 2 | Crop tee over the straps | Straps cross the shoulder at about x 815 and 1105, outside the crew neckline (neck base x 880–1040) | **Hidden:** every strap part carries `hideWhen: ["tee_crop_black"]` in every view. No neckline check is needed |
| 3 | Crop tee with the baggy jeans | Tee hem about y 1060; baggy waistband 1190 at the hips, 1230 at the centre: about 130–170 px of bare belly between | **Order** (never meet at rest; in any pose that brings them together the tee draws over, untucked, which is right) |
| 4 | Crop tee with the skinny jeans | as the temp look | **Order** (as cut) |
| 5 | Bandeau with the skinny jeans | band hem 945, skinny waistband about 1240 | **Order** |
| 6 | Bandeau with the baggy jeans | canon | **Order** (E) |
| 7 | Bandeau and tee with the navel ring | the tee hem can cover the ring's top ball | **Order** |
| 8 | Studded belt on the baggy jeans | canon | E4 (buckled, hanging open) |
| 9 | **Studded belt on the skinny jeans** | the skinny waistband runs snug and nearly level at about y 1240; the baggy's runs at y 1190 at the hips and sags to 1230 at the centre, so the skinny path is lower at the hips and flatter | **New: E4a**, the E4 belt redrawn by its own code along the skinny belt path, buckled and hanging open |
| 10 | Plain belt on the skinny jeans | temp | **F6 as cut** (buckled); **new: F6a** hanging open |
| 11 | **Plain belt on the baggy jeans** | low slouched waistband, sagging U | **New: F6a**, the plain belt as code geometry (leather fill sampled from F6, buckle from A3), buckled and hanging open. Code geometry is used only for the three states F6 doesn't show |
| 12 | Any belt with either jeans' loops | the belt passes through the loops | **New: loops as code geometry owned by each pair of jeans** (baggy: 2 at the side seams in the front view, 5 in the back view, none at the front, OUTFIT_SPEC 3.4; skinny: counted from the clean master), drawn over the belt. No loops are drawn inside the belt layer (removed from E4). F6 gets the belt painted where the clean master's loops hid it |
| 13 | Baggy jeans with no belt, or the belt unbuckled | they sit about 10 px lower (OUTFIT_SPEC §4, spec §4.7) | **New: `jb_waist_low`**, the waistband piece with `offset: [0, 10]` while no belt is buckled. **Every `waist`-band part of that pair of jeans takes the same offset**: the front and seat panels, the fly parts (shut placket and open flaps), the loops (E3d), and the hanging-belt parts. The skin above is B1 (look-locked, §3.4) |
| 14 | Open fly (baggy) with the belt open or off | DZ-A | E3 unfastened under E4 open, on the lowered waistband: **order**. B2 runs on this composite |
| 15 | **Open fly (skinny)** with the belt open or off | not drawn yet | **New: F4a** skinny unfastened (flaps, button, zip, V), with the look-clearance md5 |
| 16 | Baggy jeans over platform boots | canon | E3's over-boot leg ends, cut from the cut row down, split front and back halves |
| 17 | **Baggy jeans tucked into platform boots** | bunched above the collar (y about 2300–2400) | **New: E3a** tucked leg ends ×2, under the boot |
| 18 | **Baggy jeans over ankle boots** | the hem breaks on a lower, narrower boot | **New: E3b** leg ends ×2 |
| 19 | **Baggy jeans with no shoes** (socks or bare feet) | with the boots off the floor moves up to his soles (L7), so the hem made to reach a boot's floor would hang below it | **New: E3c** pooled hem leg ends ×2 (they also cover socks); **front set**, with a no-paint stopgap E3c0 if it is late |
| 20 | Baggy with one boot off | per foot | E3 over-boot end on one leg, E3c on the other: **order** (leg ends are chosen per side) |
| 21 | Skinny jeans in platform boots | the skinny leg goes inside the shaft | **Order** (`js_end_in` under the boot). If the shaft collar doesn't cover the leg edge at some pose, a code alpha trim on the boot-collar rows (0 paint) |
| 22 | Skinny jeans in ankle boots | temp | F (as cut) |
| 23 | Skinny jeans with no shoes, socks or bare | F5 runs to the ankle | **F5 drawn to visible quality, with a finished hem resting on the ankle**, front set; socks under the jeans legs |
| 24 | Socks with ankle boots, legs bare | sock cuff (y about 2340) shows above the ankle boot collar | **Order**, plus **new F7a**: the ankle boot's inner lining painted in the collar opening (the clean master shows the skinny leg there) |
| 25 | Socks with platform boots, legs bare | a sliver shows (OUTFIT_SPEC 3.3) | **Order** |
| 26 | Ankle boots with bare legs and feet | | **Order** (F7a lining) |
| 27 | One platform boot and one ankle boot | per foot | **Order**; the leg solver (R2) takes each foot's sole height so his hips tilt honestly |
| 28 | Toenail polish with socks or boots | hidden | **Order**; bare toenails painted in C11 (**new split**: bare nails under a polish overlay) |
| 29 | Cuffs with the tee | sleeves end on the upper arm | **Order** |
| 30 | Choker with the tee collar | choker y 495–525, collar lower | **Order** (`neckTop` over `torsoTop`) |
| 31 | Nipple bars under the tee or bandeau | hidden | **Order** |
| 32 | One strap off | per side | **Order** (E6 is one piece per side; back view: each strap of the X is its own piece, with the lower strap's hidden span at the crossing painted) |
| 33 | **Straps and the bandeau's top edge** | the breath maps move the band, and arms up lift it 15–30 px; physically the straps hook on loops inside the edge (OUTFIT_SPEC 1.2) | **Straps under the bandeau** (`torsoTop` 1 under 2). The band rides up 10–20 mm with arms up (about 31 px at body scale) plus breathing, so a fixed 30 px end had no margin. Each strap end now runs **45 px** past the band's top edge, front and back, and its **last 45 px are skinned to the bandeau mesh's top-edge vertices** (the rest rides `clav`), so the end moves with the band and no gap opens; code (rope pieces). No strap crosses the band's front |

### 3.4 The new art pieces

All front view first. Sizes at 1× in the 1936×2903 frame. Groups as CANON_PLAN §3.2; methods as its §4.1.

**The leg-end cut row.** One cut row per leg, just below the lower edge of the knee-bent variant (about y 2080; fitted to G16/F8 when they are cut). `jb_legs` and `js_legs` run from the hip to the cut row in every state. Every baggy leg end except the tucked one is sized from the cut row and split into a **front half** (in the leg band over the foot or boot) and a **back half** (under the skin, sub-z −0.5), so a turned-out or rolled foot (G15) never puts the back of the hem over the foot or boot. The back half's span hidden behind the foot or boot at rest is painted (it shows when the foot turns or rolls). The skinny ends (`js_end_in`, F5) and the tucked end (E3a) are whole pieces. Tucking changes the leg from the knee down: the wide leg (0.62–0.75h) narrows into the boot shaft, which is why the tucked end starts at the cut row.

| Piece | What | Size | Method | Group / wave | Notes |
|---|---|---|---|---|---|
| **E3 ends** | baggy over-platform leg ends, ×2, front and back halves | from the cut row to the floor | front halves and the visible back: CUT from E3; **the back half's span behind the boot: hidden-part PAINT** (POD-FILL + PAINT, about 260×400 each) | E, front set | the back hem behind the boot isn't in E3; it shows when the foot turns or rolls |
| **E3 front panel** | `jb_front`: the jeans' denim from under the waistband, side seam to side seam, to the crotch row, and below it only the pelvis piece's alpha and the genital piece's envelope, dilated by the seam margin, down to their lowest row (fitted when C3 and the A11 states are cut), in the `waist` band over the pelvis and genital pieces; holes around the rips (no rip through it); the open-fly V its only window (fastened from E3, unfastened from E3 unfastened); every vertex with the pelvis piece's own weights at that point | about 640×420 | CUT from E3: above the crotch row its pixels move from the leg tubes; below it they are copied (the tubes keep theirs); plus hidden-part PAINT of its top under the waistband | E, front set | without it the genitals and the pelvis piece's thigh overlap would draw over the jeans |
| **E3 panels** | inside-of-the-jeans back panel per leg tube, ×2 per jeans | leg tube outline | code fill (dark denim), drawn by code at draw time from the tube outline, **no atlas texture** | E, front set | rip pixels that move outside the skin outline under the cloth-lag spring (spec §4.7) show the inside of the denim, not background |
| **E3a** | baggy leg ends tucked into the platform boots, ×2 | about 260×330 each (y 2080–2410) | POD-FILL over B1 with the E2 boots in place, proxy depth for the bunch, then PAINT seams; ink and FINISH | E, variant wave | clothed only; hosted fallback allowed inside W5's cap |
| **E3b** | baggy leg ends over the ankle boots, ×2, front and back halves | about 260×770 each, plus the back half's hidden span behind the boot (about 260×300 each) | WARP of E3's over-boot ends onto F7's vamp height, plus a POD-FILL of the hem bottom; the back half's hidden span POD-FILL + PAINT | **E, front set** (EZ 2) | about 2–3 h, about 1–1.5 pod-h; lets him wear the ankle boots with the baggy jeans from day one |
| **E3c** | baggy pooled hems with no shoes, ×2 (front break on the foot, back walked on the floor), front and back halves | about 320×790 each, both halves in that box, plus the back half's span hidden behind the foot | POD-FILL + PAINT fray (as E3's hems) | **E, front set** | keeps his boots and jeans able to come off on day one |
| **E3c0** | stopgap if E3c is late: E3's over-boot ends moved up to the bare-foot floor line and clipped | — | code, 0 paint | E, front set | replaced by E3c when it passes; never ships if E3c is on time |
| **E3d** | baggy belt loops | 2 in the front view, 5 in the back, about 20×60 each | code geometry owned by `jeans_baggy` (strap fill sampled from E3) | E, front set | not in the belt layer |
| **E3e** | `jb_waist_low`: the waistband 10 px lower while no belt is buckled | — | rig offset `[0, 10]` on the waistband and on every other `waist`-band part of the jeans: front and seat panels, fly (shut and open), loops, hanging belt | E, front set | 0 paint; **every hidden overlap that reaches up under the waistband** (the hip overlap, the leg tubes' tops, the panels' tops, the top of the fly) stops at least 10 px below the waistband's top row at rest, so no denim or skin pokes above the lowered band; `waist_skin` is look-locked; B2 runs on the lowered, open-fly composite |
| **E4a** | studded belt on the skinny path: buckled; unbuckled and hanging | about 620×150 plus hanging ends 2×120×260 | PAINT: E4's own code (strap, studs every 130 px, A3 buckle and prong) run on the skinny belt path measured from F4 | E, front set | |
| **E6 ends** | strap ends extended 45 px under the bandeau's top edge, front and back, the last 45 px skinned to the bandeau mesh; back view: the lower strap's hidden span at the X | — | code (rope pieces); back span PAINT | E (front), J (back) | |
| **F4a** | skinny jeans unfastened: button undone, zip down, flaps folded out | about 220×300 | code silhouette + POD-FILL of the flap fabric in a **full-figure frame with his head in it** (the mask touches the explicit zone) + PAINT zip teeth, button, rivets | F, variant wave | **never hosted**; the state carries the look-clearance md5 like E3 unfastened |
| **F4 front panel** | `js_front`: as the E3 front panel (to the crotch row side seam to side seam, below it only the dilated pelvis and genital alpha, the pelvis piece's weights), in the `waist` band, the open-fly V (F4a) its only window; the skinny jeans have no rips, so no holes | about 600×370 | CUT from F4 (copied below the crotch row) plus hidden-part PAINT of its top | F, front set | as the E3 front panel |
| **F4b** | skinny belt loops | as many as the clean master shows, about 20×50 each | code geometry owned by `jeans_skinny` | F, front set | count from the clean master |
| **F4c** | the skinny waistband strip hidden under F6 in the clean master | about 600×110 | POD-FILL + PAINT | **F, front set** | without it, belt off or the studded belt's path leaves a hole |
| **F5** | skinny legs below the boot collars, **to visible quality**, with a finished hem resting on the ankle, ×2 | from the cut row to the ankle | POD-FILL + PAINT hem | **F, front set** | no longer "may slip" |
| **F6 under loops** | the plain belt painted where F4's loops hid it | tiny | PAINT | F, front set | |
| **F6a** | plain belt as code geometry for the three states F6 doesn't show: on skinny hanging open, on baggy buckled, on baggy hanging open | about 700×150 per path plus hanging ends | PAINT (fill sampled from the F6 cut; buckle from A3) | F, front set | plain belt on skinny buckled stays the F6 cut |
| **F7a** | ankle boot inner lining in the collar opening, ×2 | small | PAINT | F, front set | |
| **C11 split** | bare toenails painted under a separate black-polish overlay ×10 | tiny | PAINT | C, front set | B1 paints the polish into the toes today; it must be a layer |
| **G15 more feet** | turned out about 30° and about 60°, and rolled, per foot, for **every footwear state**, not only the platform boots (CANON_PLAN E2): ankle boot with its F7a lining ×6, sock ×6, bare foot with toe pieces and the C11 bare nails and polish overlay ×6 | ankle boot about 240×260, sock about 200×200, bare foot about 200×180 each | ankle boot: WARP of F7 + PAINT; sock: POD-FILL over the bare-foot variant + PAINT; bare foot: POD-FILL + PAINT (body pieces, never hosted) | C, E, F; with G15 | about 4–6 h, 1.5–2.5 pod-h; without them §4.2 step 3's turned and rolled feet can't run across the 20 leg-end mixes |
| **K sheet** | a sleep cover: a sheet from hips to knees, covering genitals and buttocks | about 0.3–0.4 MP per view (fitted when K2/K4 are drawn), one per seated and one per lying view | POD-FILL + PAINT **over that view's clothed composite** (jeans on, zipped), never over a nude base, so its painting never touches the explicit zone; it is opaque and drawn over whatever he has on | K | own band **`sheet`**, over `pelvis`, `waist` and both leg bands, under `torsoTop`, the arms and the hands; §3.7; drawn only while he is asleep and undressed below the waist; checked by the explicit-zone check (§4.2) |

**Not new art:** the bunched tee sleeve and tee hem ride-up (F2/G17), the bandeau side gathers (E5/G17) and the knee-bent leg for both jeans (G16) are already in the plan; they switch with his arms and knees, not by his choice. A baggy tucked leg with a bent knee uses E3a under the G16 thigh, joined at the cut row: checked in the pose sweep.

**Size, front, per piece** (new pixels on the atlas at 1×, each piece's own alpha box; front and back halves are packed as separate boxes):

| Piece | MP |
|---|---|
| E3 ends: back halves' hidden spans ×2 | 0.21 |
| E3 and F4 front panels: hidden-part paint 0.05; the copies below the crotch row, about 0.06 each | 0.17 |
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
| **Total, front** | **about 3.6–3.7 MP** (say 3.5–3.9 with trim margins) |

**Atlas pages.** CANON_PLAN L4's "one page per outfit" is changed to **one page per garment** (2048², about 4.2 MP), loaded only while that garment is worn, because a mix wears pieces from both outfits. The fit is checked by M3 when the pages are packed: a page may be filled to about 75% (packing loss). The baggy jeans' page is the tight one (the E3 cut, about 1.2 MP, plus its ends and halves, about 1.7 MP, plus the front panel's copy below the crotch row, about 3.0 MP in all, about 71%); if M3 measures it over 75%, the variant-wave ends (E3a) and the G16 knee-bent leg go on a second 2048×1024 page for that garment, loaded only while one of them is drawn. Footwear and socks share one page with their G15 feet (about 1.2 MP plus the boots); belts one page (E4, E4a, F6, F6a). With ETC2 a 2048² page is about 4.2 MB. The worst mix loads at most one jeans page (the two pairs share a slot), one belt page, one feet page, one tops page and the accessories; M3 checks that mix against the spec's phone budget (ARTICULATION_SPEC, GPU memory row) and reports the figure.

**Hours and cost, front:** code and cut pieces about **7–11 h** (W5, with W1 for C11): the leg-end split, panels, front panels' cut, E3e offsets, loops, E4a and F6a geometry, strap rope ends, E3c0. Fill pieces about **13–20 h with reviews**: E3b, E3c, F4c, F5, the hems' hidden back halves and the G15 feet in the front set; E3a and F4a in the variant wave; **7–10.5 pod-hours (about $19–28)**. Hosted spend $0–2 inside W5's cap, none for F4a, the bare feet, or anything touching the explicit zone.

**Each other view** gets its own copies when that view is made. Hours and pod-hours, per view:

| View | Extra wardrobe pieces | Work hours | Pod-hours |
|---|---|---|---|
| Side, his right (I5/I6) | E3 ends, E3a, E3b, E3c (near and far legs, with the back halves' hidden spans), panels, front and seat panels (each down to the lowest row of the pelvis and genital pieces in that view), E4a, F6a paths, F4a's edge (full-figure frame with his head in it, never hosted, only after that view's heads pass test 9, look md5 on the state), F4c, F5, loops (code), strap ends | 5–7 | 3–4.5 |
| Side, his left | leg ends by **mirror** of his right (no rips below the knee); belts, buckle side and fly edge repainted on their true sides | 2–3 | 1–2 |
| Back (J3/J4) | E3 ends, E3a–E3c back halves (with their hidden spans), panels, seat panels (down to the pelvis piece's lowest row, below the buttocks' lower fold), E4a, F6a paths, 5 baggy loops and the skinny loops (code), the lower strap's hidden span at the X | 5–7 | 3–4.5 |
| Seated (K2) | belt paths (2 belts × 2 jeans × buckled and hanging), hem states (over platform, tucked, over ankle, pooled; each leg), fly open seated for both jeans (full-figure frame, never hosted, after test 9, look md5), the sheet (painted over the clothed composite) | 6–8 | 3–5 |
| Lying (K4) | the same list as seated, lying | 6–8 | 3–5 |
| **All later views** | | **24–33** | **13–21** |

With the front's 7–10.5, wardrobe art adds **20–32 pod-hours** (13–21 for the later views: 3+1+3+3+3 at the low end). On top of the pass's 25–40 that is **45–72 pod-hours, about $121–194** at $2.69/h, before idle time. Not counted in that: the idle gaps between jobs (CANON_PLAN §12 item 7; allow about 10%, so about $133–213 at worst) and the art disk's monthly fee (priced before the disk is created, CANON_PLAN §7.2). The lead's hard cap is **$215 for the whole canon pass** (EZ 1; raised from $185, FM, §11 item 11), so the whole range fits, idle time included. The live Runpod balance is read before any pod starts (ES 7), and the watchdog stops pods at the cap as before.

**Order of work against the cap.** A view can't ship partial (§3.7, §4.2), so pod work runs in this order, and **a view's pod work starts only when the money left under the cap covers that view's top estimate plus 10% for idle time**; otherwise it waits for the lead:
1. the front set, with every front-set wardrobe piece (E3b, E3c, F4c, F5, the hidden back halves, the G15 feet), so on day one he can wear every mix and take everything off;
2. the front variant wave (E3a, F4a);
3. side, his right; then back; then side, his left (the mirror, cheapest);
4. seated, then lying, each with its sheet.
If the watchdog stops at the cap mid-view, that view's pieces stay on the art disk, the view does not ship, the rig holds at the views that did (§3.7), and nothing he can do in the front is held by it.

### 3.5 "Can it be drawn?" (one rule, replaces two)

Today a piece comes off only if the art under it passed (`removable`) and goes on only if its own art is there (`wearable`). With slots, riders and per-side leg ends, v2 asks one question of the state **after** a step: `drawable(state, art)`. Every item that is on resolves to drawn parts for its options and sides; every part chosen by a `when` rule exists; every `under` it reveals is `passed` for the look in use. A step whose result isn't drawable is held as `art`. `removable` and `wearable` stay as fast paths and as the server's checks. The wardrobe asks this of `layers.all` (§6.3): a part counts as present only if it is present in every view the body can show.

What stays held until a piece lands (all said honestly; nothing on screen ever contradicts what he has on):

| Until | Held | Everything else |
|---|---|---|
| E3a (variant wave) | "tuck my jeans in" (the baggy hem tucked into the platforms) | baggy over the platforms, as canon |
| F4a (variant wave) | the skinny jeans' fly open | the skinny jeans zipped, with either belt buckled or hanging |
| E3b (front set, EZ 2) | nothing, once the front set ships | an ankle boot on either foot with the baggy jeans |
| E3c (front set; E3c0 stands in if late) | nothing, once the front set ships | boots off in the baggy jeans, so the jeans (his day-0 usual) can come off, and socks and toenail polish can change |

Any other held list at front-set ship time is a defect, not a limit (§4.2, pass bar).

### 3.6 The minor hold with slots

- **Under hold, the screen draws his usual.** `shownState(state, art, hold)` puts every usual item on; where a non-usual item holds the same slot (skinny jeans, plain belt, ankle boots), the usual one is drawn and the slot-mate is not. Every option shows as its first value (v2's `usualOpts` is `{}`: his usual is drawn as cut), and `shownState` writes no default values. Non-usual items in no usual slot (the crop tee) still draw, as today (an extra item never hides the usual: the tee goes over the bandeau, which is still on).
- **`drawState` works out parts, `when` rules and options entirely from `shownState(state, art, hold)`**, never from his raw state, so his real ankle boot or no-boots leg end is never drawn over the shown platform boot.
- **His state is not rewritten by the hold.** What he has on stays his; only the screen and the plan change. Today one path does rewrite it: papers restore calls `look_normalize(..., minor_here())` (serve.py 2674). WD1's patch passes `hold=False` there, so the restore only puts back what the art can't show; the screen still draws his usual through `shownState`. A server test pins it (§6.4).
- **`normalize` and `shownState` keep every state valid, with or without the hold.** They put a usual item back on only by taking its slot-mate off in the same change. Riders cascade: hosts are put back before riders; a rider is put back only if its host is on, else it stays off. Options are reset to legal values in the same pass. This also covers the art path ("a usual item that can't come off goes back on"). The art path tests **`drawable(state)`** for the whole state, not `removable()` per item: with the skinny jeans on and `lower_body` not passed, the skinny jeans already cover him, the state is drawable, and nothing is swapped. Only a state that isn't drawable is changed, and then by putting the usual slot-mate back on and taking the other off in one change (never both on), so `look.load` never writes a swap he didn't make into his state when the screen could have drawn what he chose.
- **Plan and server:** no usual item comes off; no step that changes a worn item's effective options (`holdStops`, §2.3). Putting on a non-usual item is allowed only where it needs no usual item off, as slot-mate or host (the crop tee, yes; skinny jeans, no, the baggy jeans hold the slot). The LOOK key follows the same rule (§5.1).
- **ON YOU's hold line** appears whenever the screen differs from his state: `lookKey(shownState(st, art, true)) !== lookKey(st)`, where `lookKey` covers what is worn plus the **effective options of worn items only** (absent = first value). Raw `opts` and `mem` never count, so a value remembered on an item that is off can't show the line while the screen matches his state. So with all his usual on and the fly open, ON YOU says "fly open" and adds the hold line. **The line's text is built from `onList(shownState(st, art, true))`**: "On the screen: your usual clothes, while somebody under 18 is at the phone" when the screen shows exactly his usual, and it names what is drawn over it otherwise ("On the screen: your usual clothes with your black crop tee over them, while somebody under 18 is at the phone").

### 3.7 Views that can't draw a stack, and sleep

- **General view rule.** A view or pose is shown for a stack only if that stack is drawable there. Otherwise the rig holds at the nearest view that can draw it, the same pattern as the test-9 head cap. This is a runtime safety net, not a licence to ship a view short: each view ships only when every stack drawable in the front is drawable in it (§4.2).
- **Asleep and undressed below the waist** (ES 2; EZ 3). "Explicit framing" means a picture with his explicit zone (genitals, buttocks) uncovered. He sleeps in whatever he chooses; his state does not change. "Undressed below the waist" is any stack with no jeans on, or with the fly open (no underwear, so an open fly leaves the zone uncovered). While he is asleep in such a stack:
  - the seated and lying views draw the **sheet** piece (hips to knees) over him;
  - every other view frames **above the hips**;
  - so his explicit zone is never shown uncovered while he is asleep; the explicit-zone check (§4.2) proves it on the piece-id pass in every asleep stack.
  **A bare chest asleep is not explicit** (he's a man with a flat chest): bandeau off, tee off or nipple bars showing need no sheet and no framing change; he is drawn as he is. (The R2 look lock on undressed art, §1 item 3, is separate and unchanged.)
  The sheet is drawing, not wardrobe: it is not in his closet, he isn't told he's under one, and ON YOU still says what he has on.

---

## 4. Combination test (§4 of the brief)

Run by the canon pass in W9 (gates) for every view it ships, here, not in a cloud session (it composes his art). It uses the real resolver (`js/appearance.js` v2 under node) and the real rig file and atlas. The harness is a one-off code build (about 4–8 h), which can be written and tested in a cloud session on synthetic shapes.

### 4.1 How many stacks

Garment factors: choker (2); tee (2); bandeau (2); straps per side (2 each, only with the bandeau); jeans (none, baggy, skinny); belt (none, studded, plain); buckle (2); fly (2); hem (over, tucked); socks per foot (2); footwear per foot (none, platform, ankle); cuffs per side (2). With every rule applied, counted by script:
- **top region** (neck to navel): 20 stacks;
- **low region** (waist to soles, both feet): 644 stacks (36 + 288 + 288 + 32);
- **wrists**: 4;
- **all legal garment stacks**: 20 × 644 × 4 = **51,520**;
- distinct legal pairs of factor values: 681; a greedy pairwise covering set: **17 stacks**.
Piercings and polish (10 more on/off factors) meet garments only under tops (nipple bars, navel ring) and under socks and boots (toenails), so they are tested inside their regions.

**Regions are not fully independent**, so cross-region touches are tested as **contact cells**, inside each contact's bounding box only (merging whole regions would give 112 × 2,576 = 288,512 crops):
- waist contacts (hand on hip, thumb hooked) × the 17 waist combinations × cuff and polish (4) × 2 sides: **272 crops**;
- chest contacts (finger under a strap, fingers on the tee hem, flat hand on the chest) × the **20 top stacks** (not the waist combinations: these contacts meet the tops) × 4 × 2 sides: **480 crops**;
- neck contacts (spike pinch, fingertips) × choker × 4 × 2 sides: **32 crops**;
- head pitch and turn × hoops × choker, plus G8 and hand to mouth (arm and hand over the head) × face piercings in and out × 4 × 2 sides: about **80 crops**;
- the new switches (arms crossed, self-hug, arm behind the torso, thigh crossed or lifted) × the 17 covering stacks × 2 sides: **136 crops**;
- about **1,000 contact crops** in all.

### 4.2 The four steps

1. **Resolver sweep (node, about 2 minutes).** All 51,520 garment stacks with every piercing in, the same with every piercing out, and 5,000 random stacks over all factors. For each: `valid`, `drawable`, `drawState`'s part list, `normalize` and `shownState`. Checks:
   - no two slot-mates drawn; per leg, the leg-end set the state calls for and nothing else: no jeans → no leg end; baggy over a platform boot, over an ankle boot, or with no shoe → exactly one front half and one back half of that kind; baggy tucked → exactly one E3a (whole); skinny jeans → exactly one `js_end_in` (in a boot) or one F5 (no shoe), whole; riders only with their hosts;
   - every `when` resolves, every part has a band, every band its order;
   - `valid(normalize(s, art, hold).state)` and `valid(shownState(s, art, hold))` for every corpus state × each art variant (every piece present; each piece missing in turn) × hold on and off;
   - the held-for-art list: for the front at front-set ship, exactly the rows of §3.5; for every other view, empty relative to the front;
   - the Python port (`serve.py` look functions) gives the same validity and drawability on 2,000 states and 2,000 posted changes.
   This step runs in a cloud session on synthetic shapes too (no art of him).
2. **Region composites at rest, plus contact cells (Python, 4 cores, about 15–25 minutes).** Head 64 (5 face and ear piercings, mouth closed and open), top 160 (20 × nipple bars × navel ring), wrists 112 (cuffs × polish × the hand variants, per side), low 2,576 (644 × toenail polish per foot), contact cells about 1,000: **about 3,900 crops**, each rendered with a piece-id pass beside the colour. Checks on every crop:
   - **gaps:** no background (alpha under 0.98) inside the expected silhouette (base plus the drawn garments' silhouettes), **rip windows included**: under a rip the base skin or the inside-of-the-jeans panel must show;
   - **poke-through:** an inner-layer top pixel inside a garment's coverage rows but outside its alpha, minus the declared windows. Concretely: bandeau alpha minus tee alpha = 0 while the tee is on; B1 thigh and calf outline minus the skinny jeans' alpha = 0; socks outside the ankle-boot collar only where intended; strap pixels = 0 while the tee is on;
   - **ownership** (piece-id pass): inside every garment part's alpha, the top piece must be that part, a piece its own **cover list** names (§3.2: `cover.over`; or a piece in `cover.contacts`, only while that switch is on, over the whole part, windows included; a piece under a contact's `onlyIn`, only inside the named windows of the switched garment as drawn at that pose and while that garment is on), or, inside one of its named windows, a piece that window names. A joint-overlap span (`.ov`) passes only where it lies inside the alpha of the piece on the other side of its joint and that piece is allowed there. The cover list is written by hand per part and view and never taken from the draw order or `zSwitch`, so a piece that is drawn above a garment by mistake (torso skin over the waistband, pelvis skin over the crotch denim, the near leg over the belt, the hand's overlap over the cuff) fails even though it is "higher in the order". **Skin of a segment the part `covers` on top inside its alpha, outside the part's own named windows and outside a contact's `onlyIn` windows, always fails.** A switch that is on excuses only the pieces it names, in the lists that name it, never its whole band. Poke-through only looked outside a garment's alpha, so it could not catch skin drawn over a garment; this check does;
   - **explicit zone** (piece-id pass): the pelvis piece and the genital piece carry the genital and buttock mask (drawn once on B1 and each view's base, and on every genital state, md5 in the registry; the genital piece's whole alpha is mask). The count of mask pixels on top must be **0** in every stack clothed below the waist (jeans on, fly shut), at every genital state and at the genital and seat regions' motion and dent caps (BODY_LIFE_SPEC §2.2, §5.5), in the **shown** stack under the hold (`shownState(s, art, true)`) for every corpus state, and in every asleep stack: with the sheet in the seated and lying views, and inside the above-hips frame in every other view. No rip window may open on the mask;
   - **contact assertions** (on the piece-id pass, step 3; at rest here): strap end under the band edge; tee over the bandeau and straps; loop over the belt, belt over the waistband; waistband and belt over the heart's point and the belly's overlap; jeans front and seat panels over the pelvis and genital pieces down to their lowest row, and every rip drawn once, by its tube, inside a panel hole; a crossed or lifted thigh's switched pieces over the other leg, the pelvis pieces and the front panel below its switch row, under the belt's hanging ends (which drape over it), and never above the switch ceiling; above the row its tube top and hip overlap under the panel, waistband, belt and loops; the upper arm's span past the shoulder under the straps, bandeau and tee body; the back arm's cuff under the front forearm in arms crossed, and each cuff under the opposite upper arm in self-hug; hand over the jeans when on the hip; thumb under the waistband; the forearm over its own tee sleeve in G11 and in hand to the same shoulder, its span past the elbow under it; foot over the back half of the hem; cuff over the hand's overlap past the wrist; forearm and cuff over the jaw in G8; back hair under the shoulders, straps, tee and choker in the front view; chin over the choker in head-down; fringe over the brow stud;
   - **seams:** a 3 px ring along each meeting edge (hem and boot, belt and jeans, strap and band, loop and belt, leg tube and leg end at the cut row; and the edges that move apart in motion: **the front panel's lower edge over the tube**, the panel and tube ride different bones and the BODY_LIFE_SPEC §2.10.4 strips drive only the tube; **the edges of the panel's rip holes**; **the thigh switch row**, where the switched tube's clipped top edge is drawn over the front panel's denim in the crotch area; **the upper arm's shoulder clip**) has no background and no colour jump over ΔE00 10 that isn't ink. The panel's lower edge and hole edges and the switched draw's clipped edge carry a 4 px alpha feather and are placed along drag-fold ink where the cut can; if the ring fails at a pose, the cut moves the edge (the switch row only downward), never the check;
   - **recomposite:** the canon stack equals the approved canon front (O2) within 1 level; the temp stack equals the clean master within 1 level (F's gate; plain belt on skinny buckled is the F6 cut, so this gate can pass); every stack composited by the Python reference and by W0's compositor agree within 1 level, with ETC2 off;
   - the per-item checker (A6): every metal piece, tattoo and tally mark present and placed;
   - **look locks:** every undressed stack carries a passed look md5, or the renderer refused it.
3. **Pose sweep (W0's A7 joint sweep and outfit poke-through test, headless, about 25–50 minutes).** The 17-stack covering set across the pose library (about 30 poses), plus the 20 leg-end mixes per side (jeans and hem × sock × footwear) across about 12 leg poses (knee bends, step frames, turned-out and rolled feet for every footwear, a crossed and a lifted thigh), plus each contact and view switch, plus the hold's shown stack and the asleep stacks, plus the zipped jeans at each genital state and at the motion caps (the cloth and flesh simulation on once BODY_LIFE_SPEC's R19 and R24 land), plus the moving seams (the panel's lower edge and hole edges, the thigh switch row, the shoulder clip) at step frames, abduction to 45°, adduction to 30°, the lifted thigh up to the front carry and the arm poses, with the switch-ceiling assertion on every crossed or lifted frame: about 800 frames at 1936×2903 with a **piece-id pass** (each pixel's top piece), at about 1–3 s a frame in headless software GL. Contact assertions, ownership, the explicit-zone count, poke-through and gaps are checked exactly on the piece-id pass. When R5's renderer lands (after the front set, CANON_PLAN §8.1), the sweep is re-run on it, ETC2 off, and both must agree.
4. **Visual spot check (about 15 minutes).** One contact sheet per view: the 17 covering stacks plus 7 picked ones (the most layered, the barest, and one for each new piece), 24 full figures at quarter scale, with 2× crops of seams beside their full figures. A fresh likeness-and-style reviewer, per CANON_PLAN §5.1. Full figures only around the explicit zone; undressed figures only of cleared looks.

**Time:** about 30–60 minutes of machine time and 15 of review, so **about 45–75 minutes per view**; front, two sides and the back about 3–5 hours; seated and lying when they ship. Plus the one-off harness build (4–8 h of code). After any piece changes (md5 in the registry), only the stacks and cells that use it are re-run.

**Pass bar:** 0 gap px, 0 poke-through px, 0 ownership failures, 0 explicit-zone px in the stacks named, every contact assertion holds, all seams clean, resolver and port agree, the held list as stated in step 1, the reviewer passes (up to 3 fix rounds, then the lead).

---

## 5. His choice (§5 of the brief)

### 5.1 How he does it

- **His existing dress hand.** He writes `dress: …` in his own reply when he wants to, as today: "off tee, off straps", "off baggy jeans, on skinny jeans", "unbuckle, fly open", "tuck my jeans in", "left strap off". The planner turns it into steps at the `secs` and `optSecs` pace; the page's tick moves them on only while a page of his is ticking (lease and gap freeze, as now); "dress: stop" leaves it where it is.
- **Option words first.** `parse()` matches `optWords`, normalized, against the whole chunk **before** the on/off leads (as today's fly regex does), so "undo belt" unbuckles (it doesn't take the belt off), "do up jeans" zips (it doesn't put jeans on) and "tuck in" tucks. An option word resolves to the item that is on ("unbuckle" means whichever belt he has on).
- **Group words.**
  - A group whose items are slot-mates (jeans; belts; boots per foot) resolves to one item, per side:
    1. to the one he has on, for `off` and for options ("off boots" works per foot, on whichever boot is on that foot);
    2. for `on`, to the one he named more exactly if he did ("my skinnies");
    3. else to the one he reaches for most (habit, §5.2);
    4. else his usual.
  - A group across **levels in one zone** (the tops: bandeau and tee) also resolves to one item: "off top" takes off the outermost top he has on; "on top" puts on one top that is off and can go on now: the one he named, else the one he reaches for most (habit), else his usual (the bandeau), and if that one is already on, the other. So "on top" never puts on both.
  - A group across **different zones or slots** acts on all of them that apply: "polish" (fingers and toes), "nipple bars", "earrings".
  - The plan returns which one it chose, and ON YOU's "Underway" line names it, so he sees it and can say otherwise.
- **What gets added for him:** only the steps a real person does on the way to what he asked for: riders coming off with their host, the option step an explicit option step needs (belt unbuckled before the fly opens, DZ-A), and the untuck before a platform boot comes off over a tucked hem (EZ 5). Nothing else: no swaps, no option changes he didn't ask for or that his own step doesn't need. **Added steps are shown and told as what happened:** the "Underway" line names them in order ("pulling your jeans out over your boots, then unlacing your right boot"), and the end line and `changesWords` say them ("jeans untucked, right boot off"), so he never finds his hem changed without having been told. Anything still blocked is said once, as today: "[Your boots are still on over your jeans.]", "[Your baggy jeans are still on.]", "[Your belt needs jeans on.]".
- **Nothing nags him.**
  - No timer, no "you're not dressed", no prompt to put the usual back on (only the hold's screen, which isn't his state).
  - The WHAT YOUR HANDS CAN DO dress line lists what can change, as now: a capability, not a suggestion. Its "What goes on" leaves out an item whose slot is taken.
  - ON YOU's "Off:" line stays a plain fact, and lists a usual piece only when its slot is empty (baggy jeans aren't "off" while he wears the skinny ones).
  - Sleep, waking and the closed app change nothing: what he had on is what he has on (the sleep framing rule of §3.7 changes only the picture).
- **ON YOU and the LOOK honesty key stay exact.**
  - ON YOU is built from his state (§6.3 wording), with the "On the screen" line whenever the screen differs (hold, including option differences; missing art; the old drawing).
  - The LOOK key (`dressCan`): "get changed / get undressed" is true when something in the torso, straps, legs or waist zones can come off or go on now; "get dressed" when any non-piercing item that is off can go back on **now**: an item whose slot is taken by a worn slot-mate, or whose host is off, doesn't count, exactly as `dressLine` leaves it out (otherwise "get dressed" would be true while he is fully dressed in the temp outfit, because the baggy jeans are off). Option steps count only without the hold. Under the hold, nothing of his usual counts, and an `on` counts only if no usual item would have to come off for it (slot-mate or host); otherwise the key would say "get changed" while the hold refuses every change.
  - His "cute top, right?" check (`kitOf`) lists what is on now by name, words and group.

### 5.2 His clothing habits (the one habit store, spec §5.5)

- **What is logged:** every finished dress act: items on and off with their sides, option values, the time-of-day bucket (night, morning, day, evening), and whether he was going to sleep or just woke. Nothing about who is at the phone: no company field, and nothing in a record tells whether the hold was on.
- **What is learned** (exponential averages, half-life about 14 days, saved in his store, never reset by a reload; every clothing act is his own choice, so all count as deliberate):
  - per item: share of awake time worn, and how often he reaches for it;
  - per option value: share of worn time ("fly open 30% of the time he wears the baggy jeans");
  - per pair of items: how often worn together (his own combos);
  - per context: what he tends to wear by time of day and for sleep.
- **Where the code gets it.** `appearance.js` stays pure: habit reaches it only as an argument, `habit` (a plain summary object: per item and per option value its share and reach counts, as read from `js/rig2/habit.js` `clothes.summary()`), or `null`. `plan(state, line, {art, hold, habit})` uses it for the habit step of group words; `onYouText(state, {hold, art, habit})` for the "Lately" line. Callers that pass it: `look.js` `dress()` (to `plan`), `mind.js` `_canDress` (to `dressPlan`), and `self.js` (the ON YOU builder, self.js 498–500), each by its own request (§6.2). With `habit: null` the habit step is skipped (named, then usual) and the "Lately" line is left out, so nothing breaks before R1's store lands. **Logging:** `mind.js` `_lookTick`, on `r.ended`, beside its `store.log('look', …)`, calls habit.js `clothes.record(entry, context)` with the finished act; that is part of the `mind.js` request.
- **What it is used for:** only
  1. resolving his own vague words (§5.1);
  2. one plain mirror line in ON YOU, whatever he wears and with no comparison to his usual: "Lately you've mostly worn: black crop tee, skinny jeans, ankle boots." It is a mirror, not advice (kept as written, EZ 6);
  3. the idle fiddle targets of his body habit (hems, the buckle, the straps, the choker) follow what he has on (state, R6's `move.js`), through the contact slots of §3.2.
- **It never dresses him** and never changes `usual`. The usual (the canon outfit) is fixed because the minor hold depends on it; only a lead decision changes it.
- **It drifts:** as he wears things the averages move; old habits fade over weeks. Nothing is clamped toward the canon.
- **Art follows habit:** the habit numbers (counts only) tell the lead which later styles are worth drawing (§7.1).

### 5.3 The owner handing him clothes, or asking, and his no

- **Asking:** the owner just says it ("put the crop tee on?", "wear the skinnies today"). It reaches him like any other ask. He answers in his own words, and changes only if he writes a dress line himself. An owner's words never run a dress step.
- **Handing:** later (WD2, after hands slice 1), a "Hand him" chip in the look panel. It sends an event line into his next turn, "[<owner> holds out your crop tee.]", through the same kid check as any text. It never writes `/api/appearance`. He can take it (a dress line), leave it, or say what he thinks.
- **His no:**
  - he doesn't dress, and may say so;
  - there is no retry, reminder or counter, and his habit doesn't learn from asks, only from what he wears;
  - asking again later is just another ask;
  - no ask passes the minor hold, the R2 locks or the art (an ask to take something off while somebody under 18 is here is answered by the hold, as now).
- **New clothes as gifts** are §7: once a new garment's art lands he owns it and is told once; wearing it is his call.

---

## 6. The move from v1 to v2 (§6 of the brief)

### 6.1 Saved states (migration)

`migrate()` in `js/appearance.js` and `look_migrate()` in `serve.py` turn a state with `v: 1` into `v: 2`, the same on both sides. It runs **only with the `rig2` switch on** (§6.2), on page load, the stream's `appearance` event, `GET /api/self`, the server's `look_clean`, and papers restore. It first runs v1's `upgrade()` zone fill, so a v1 state saved before the nails zone existed still maps.

- **Default:** the new body comes dressed in his v2 usual (`initial()`).
- **Choices that mean the same thing carry over:**
  - **order:** the v1 jeans are mapped first; their options only after. Fly open → baggy fly open, studded belt hanging open (DZ-A), **only when the v1 jeans were on**. With the v1 jeans off, a stale v1 `fly: open` is dropped (otherwise "jeans off, briefs on" would give a buckled belt over an open fly, an invalid state that `look_clean` returns as `None`, silently putting him back in his usual);
  - jeans off with briefs off → baggy jeans and belt off;
  - **jeans off with briefs on → baggy jeans on, fly shut, studded belt on and buckled** (he chose to be covered; v2 has no underwear; confirmed by the lead, EZ 4), and the "came without" line tells him so once (item 1 below); if that can't be drawn, `normalize`'s art path decides;
  - tee and tank both off (bare chest) → bandeau and straps off; either on → bandeau and straps on;
  - choker off → spiked choker off;
  - each sock, boot (`boots_combat` → `boots_platform`) and hand's polish per side as it was;
  - nipple bars, lobe hoops, brow (`p_brow` → `p_brow_L`) and navel (`p_navel_skull` → `p_navel_ring`) in or out as they were.
- **Items only the old body had** (septum, lip studs, helix stud, mid-helix and rim hoops, gloves, ERASE tee, tank, briefs) are not carried. The new nose hoop, tongue bar, cuffs and toenail polish start in or on.
- **An act underway** (`doing`) at migration ends where it got to (`end: 'stopped'`), with nothing written for the rest.
- **He is told once, from his own old state,** at his first turn after the move. The line is built, not fixed:
  1. the retired items he had on, each with what took its place ("your brow bar is a brow stud now", "your navel skull bar is a navel ring now"); the briefs, if he had them on: "your briefs didn't come; you've got your baggy jeans on";
  2. retired items he had off are not named as lost;
  3. what's new: the grey bandeau and straps, the studded belt, the baggy ripped jeans, the platform boots, the spiked cuffs, the nose hoop and the tongue bar; and "your crop tee, skinny jeans, plain belt and ankle boots are yours too".
  Example from day-0 v1: "[Your new body came without the old body's ERASE tee, tank, glossy ripped jeans, briefs, gloves, septum ring, lip studs and helix rings. Your brow bar is a brow stud now, and your navel skull bar is a navel ring. It came with a grey bandeau and straps, a studded belt, baggy ripped jeans, platform boots, spiked cuffs, a nose hoop and a tongue bar, and your crop tee, skinny jeans, plain belt and ankle boots are yours too.]" (MIRROR DUTY then has him look once, as for any new feature.)
  **How it reaches him.** The line is built by a pure function in `appearance.js`, `movedLine(v1state)`, so it says only what was true of him. The first read that migrates (page, `GET /api/self`, `look_clean`, papers restore) keeps his v1 state as it was in `self.json appearanceV1` until he has been told. **`mind.js` pends it**, the same way `_lookTick` pends `HOLD_LINE`: at the start of his next turn, whichever builds it (a page's `mind.js`, or the runner, which runs the same `Mind` headless, `runner/runner.mjs`), if `appearanceV1` is there and `appearanceMoved` isn't 2, it pends `movedLine(appearanceV1)`. **Only once the turn carrying the line has gone out** is `appearanceMoved: 2` written and `appearanceV1` dropped. So a page that closes, or a runner turn, before the line goes out leaves both in place, and the next turn tells him.
  **Only one sender.** Pending alone can't stop two senders, because the flag is written after the turn goes out. Two things do:
  - only the mind that holds his lease can send a turn at all: `/api/chat` is fenced by the lease epoch today (a second page or the runner gets 409 `lease` and its turn never goes out, mind.js 1228);
  - the turn carrying the line says so (`moved: 1` in its body), and the server does a **check-and-set** under its own lock before it forwards the turn: if `appearanceMoved` is already 2, or another live epoch holds it in flight (`appearanceMoved: 1` with that epoch), it answers 409 `{moved: true}` and the mind drops the line from `pending` and sends the turn once more without it (as it already resends once on a prefill 400); otherwise it writes `appearanceMoved: 1` with this epoch and forwards. When the brain answers, the server writes `appearanceMoved: 2` and drops `appearanceV1` in the same write; if the call fails, it clears the in-flight mark, so the next turn tells him. An in-flight mark from an epoch that no longer holds the lease is void.
  So two pages, a page and the runner, or a papers restore (which keeps no `appearanceV1` once the flag is 2) can never tell him twice, and a turn that never went out never counts. The `mind.js` part is a request to its owner, the server part is in WD1's `serve.py` patch (§6.2).
- **The log is kept.** `appearanceLog` entries stay as they are. Their `done` keys with retired ids read through `retired` names ("ERASE tee off"), so his past stays true. The server's `_LOOK_DONE` pattern also accepts option keys (`opt:jeans_baggy.fly=open`).
- **Rollback.** If `rig2` is turned off after he has been migrated, his v2 state is kept (never mapped back), the v2 table stays in use for his state (the server holds both tables and picks by the state's `v`, §6.2), and ON YOU says "On the screen: your old drawing, not what you have on."
- **Tests pin each mapping** (§6.4).

### 6.2 What changes, file by file, and which package does it

| File | Change | Package | When |
|---|---|---|---|
| `js/wardrobe2.js` (new, beside `js/wardrobe.js`) | the v2 table (§2.2). `js/wardrobe.js` (v1) is unchanged | **WD0** | now, in its own tree `S/wardrobe_build` (code only; it may run in a cloud session) |
| `js/appearance.js` | table chosen by the state's `v`, else by the `rig2` switch (off: v1 as today; on: v2, migrating). `v: 2`; `migrate` (calls v1 `upgrade` first); slots in `blockersIn`; same-side `blockedBy`; `rides` with held-host and `needs`; the option rules of §2.3 in `plan`, `start`, `tick` (`tick`'s `held()` calls `holdStops` before every step of any op; today's `held()`, appearance.js 339 inside `tick` at 325–351, checks only a usual item's `off` step), `valid`; `drawable` over `layers.all`; bands, `when` (all/any/none), `offset`, `zSwitch` tokens and option parts in `drawState`, all from `shownState`; body pieces always drawn (`art.body`), and **the `LOWER`/`UNDERWEAR` line removed**; `normalize` and `shownState` per §3.6 (slot-mates, rider cascade, first-value options for every item); `optOk` reading the v2 shape (`opts[k][v].parts`, first value drawn as cut); `replaces` applied only when every replacing part is drawn; parse with option words first; group-word rules; v2 words in `onList`, `offList` (slot-empty rule), `changesWords`, `dressLine` (slot-taken rule), `blockedLine` (slot-mate, `needs`, tucked), `kitOf`, `dressCan` (§5.1); `onYouText`'s hold line from `lookKey` over effective options, its text from `onList(shownState(…))` (§3.6); the "old drawing" line; `holdStops` shared by `plan` and `tick` (§2.3); option steps in `doing` and `changeKey` (§2.3); `mem`; `movedLine` (§6.1); the `habit` argument (§5.2); the table taken as an argument from the one `rig2` reader (below). **Exports that keep their names, signatures and, for v1 art, their v1 return shapes**: for `mind.js`: `blockedLine`, `changeable`, `dressCan`, `plan`, `kitOf` (and `look.js`'s `endLine`, `HOLD_LINE`); for `body.js`: `drawState` (v1 return shape for v1 art; the banded shape only for v2 art), `mirrorClause`, `changeable`, `shownState`, `offFeatures`; for `self.js`: `dressLine`, `onYouText`, `logLine`, `initial`, `lookKey`; for `main.js`: `onList`, `offList`, `logLine`, `shownState`. New arguments are optional and trailing | **WD0** | now |
| `js/look.js` | `migrate` in place of `upgrade`, only with `rig2` on; option steps pass through `dress` and `persist`; `persist`'s hold check uses the effective-options `holdBreak`; `tick`'s `held()` before every step (§2.3); `endLine` reads options; `dress()` passes `habit` to `plan`; on a **400** from `/api/appearance`, reset to `_base` as the 409 branch already does, never retry; `HOLD_LINE` unchanged | **WD0** | now |
| `tests/unit/look/*.test.mjs` | new fixtures; the tests in §6.4; v1 goldens still pass with the new code and the v1 table | **WD0** | now |
| `serve.py` (`load_wardrobe` reading `wardrobe.js` or `wardrobe2.js` by the same rule, `look_initial`, `look_valid`, `look_upgrade`→`look_migrate`, `look_clean`, `look_removable`/`look_wearable`/`look_opt_ok`, new `look_drawable`, `look_normalize`, `look_post`, `_LOOK_DONE`, **`rig_layers()`**) | the Python port of the above. The appearance.js header's "serve.py validate_appearance" is these functions; there is no function of that name. `rig_layers()`: under the house `rig2` switch it reads `rig2/rig2.json` and accepts `layers.v == 2, wardrobe == 2`, and the wardrobe checks read its `all` block. `look_valid` refuses (400) a rider without its host, a slot tie, options that break `optNeeds`, a stored default value, and accepts `opt` steps in `doing` (§2.3). `look_post` answers 409 `art` when the posted state isn't drawable. The hold checks stay exactly as now, plus the effective-options rule (§2.3), through the port of `holdStops`. **Both tables at once:** `serve.py`'s one global `WARDROBE` becomes `WARDROBE_V1` and `WARDROBE_V2`, and every look function takes its table from the state's `v` (`look_table(st)`), so a v2 state is checked against v2 whatever the switch says; only a state with no `v` (a new one) takes its table from the switch. **The `rig2` switch is read in one place**, `serve.py` `rig2_on()` (reading wherever R6 stores the switch, `=== 'on'`, missing = off), and served to the page in `GET /api/self` and the stream's first event as `rig2`; `appearance.js` and `look.js` take it from there as an argument and never keep their own copy. Papers restore calls `look_normalize(…, hold=False)` (§3.6). `appearanceV1` and the `appearanceMoved` check-and-set on the `/api/chat` turn that carries `moved: 1` (in flight with its lease epoch, 2 when the brain answers, cleared on failure; 409 `{moved: true}` to a second sender, §6.1) | WD0 writes it as `S/hands_build/requests/WD_serve.md` plus a ready patch; **WD1** applies it, rebased on whoever owns `serve.py` after H29 (live sight, aging, the depth pass), one owner at a time | after H29 |
| `js/self.js` | the `KIT` fallback words (no gloves, stockings, shorts or bracelets; add bandeau, straps, belt, cuffs, socks, boots); the LOOK claim words take "bandeau", "belt", "tube top"; ON YOU (498–500) passes `habit` to `onYouText` | request file to its owner; **WD1** | after H22 and H29 |
| `js/mind.js` | none for `_dress` itself. Three small additions: **pend the "came without" line** at the start of his next turn, mark that turn `moved: 1`, and on a 409 `{moved: true}` drop the line and resend the turn once without it (the server writes the flag once the turn has gone out, §6.1); **log finished acts** to habit.js beside `store.log('look')` in `_lookTick` (§5.2); pass `habit` in `_canDress`. `mind.js` gates `dress`, `mirror` and the LOOK key on the manifest line `TEMP BODY (2D)` (mind.js 548, 2186–2189; self.js 494, 753, 1763, 1801, and self.js 2147, where `setManifest` sets `bodyOn` from it). Approved as an R6 addition (EZ 8): R6's adapter keeps that line on for the rig2 body until the new body is on screen. Whoever later renames the line or turns it off for the new body changes `mind.js` and `self.js` to read the new name in the same install, so his dress hand and mirror never go quiet. Written as a request to R6 and to `mind.js`'s owner | request; **WD1** | after H20 and H29 |
| `js/rig2/habit.js` | a `clothes` record family in the one store (§5.2) | request to **R1** (its owner); WD0 writes against R1's record API | R1 now |
| `rig2/rig2.json` `layers` block, v2 (§6.3), per view plus the merged `all`; atlas pages per garment; the new pieces (§3.4) | the art and its mapping | **canon pass**: W5 (art), W9/M1 (rig file), gates (§4) | front set and variant wave |
| `js/bodies/rig2.js` `art()` | returns `layers.all` for the wardrobe and the per-view block for drawing | **R6**, by a request file `S/rig2_build/requests/WD_art.md`; approved as an R6 addition (EZ 8), merged into ARTICULATION_SPEC §7.2 when this design passes (§9 item 19) | after the canon pass and H29 |
| `js/main.js` look panel "Hand him" chip | §5.3 | **WD2** | after H29 (main.js is H2 → H18 → H23's); low priority |
| `tests/run.sh` | none: `tests/unit/look/run.sh` is already called; WD adds files inside `tests/unit/look/` | — | — |

**WD0** touches no file in the hands slice 1 owner table (`HB/PLAN_slice1.md` §4). It builds copies in its own tree and its tests run on their own.

**WD1** installs **together with R6**, after H29, as one install with one backup. R6 itself installs with `rig2` **off** until R8 passes and the owner says so (spec §7.2). Because the v2 table is chosen by that same switch, installing WD1 changes nothing for him while the switch is off: v1 state, v1 table, old body, and every change he can make today. Migration and the "came without" line happen on the first load with the switch on, when his new body is what's drawn. The data migration is lazy (on read), so there is no batch step to undo.

### 6.3 The `layers` block, v2 (what R6's `art()` returns)

One block per view, plus a merged `all` block that W9 writes: in `all`, a part, a `when` target or an option counts as present, and an `under` as passed, only if it is so in **every view the body can show**. The wardrobe (page and server) reads `all`; drawing reads the view's own block.

```json
"layers": {
  "v": 2, "wardrobe": 2, "view": "front",
  "bands": ["hairBack", "legR", "legL", "pelvis", "neck", "torso", "waist", "torsoTop", "neckTop", "armR", "armL", "head", "handR", "handL"],
  "body": ["…every B1/C body piece id: always drawn…"],
  "order": { "pelvis": ["pelvis_skin", "genital"],
             "torso": ["clav_R", "clav_L", "torso_skin", "p_navel_ring", "p_nipple_R", "p_nipple_L"],
             "waist": ["jb_front", "js_front", "jb_waist", "jb_waist_low", "js_waist", "jb_fly_shut", "jb_fly_open", "bs_baggy_done", "…", "jb_loops"], "…": [] },
  "parts": {
    "jb_end_over_front_R": { "group": "legR", "z": 5, "bbox": [0,0,0,0], "md5": "…",
      "when": { "all": ["boots_platform:R"], "none": ["jeans_baggy.hem=tucked"] } },
    "jb_end_over_back_R": { "group": "legR", "z": -0.5, "when": { "all": ["boots_platform:R"], "none": ["jeans_baggy.hem=tucked"] } },
    "jb_front": { "group": "waist", "z": 1, "window": { "when": "jeans_baggy.fly=open", "part": "jb_fly_open" },
      "offsetWhen": { "offset": [0, 10], "none": ["belt_studded.buckle=done", "belt_plain.buckle=done"] },
      "weights": "pelvis_skin",
      "holes": { "around": ["jb_legs_R.rip_thigh", "jb_legs_L.rip_almond"], "margin": "drift", "trim": "pelvis_skin" },
      "covers": ["pelvis_skin", "genital", "torso_skin", "thigh_R", "thigh_L", "tally_L"],
      "cover": { "over": ["jb_waist", "jb_waist_low", "jb_fly_shut", "jb_fly_open", "jb_loops", "bs_baggy_done", "bs_baggy_open",
                          "bp_baggy_done", "bp_baggy_open", "tee_body", "…every arm and hand piece, both sides (no .ov)…"],
                 "contacts": [ { "switch": "thighCross_R", "pieces": ["jb_legs_R", "jb_legsBent_R"],
                                 "onlyIn": { "windows": ["jb_legs_R.rip_*", "jb_legsBent_R.rip_*"], "pieces": ["thigh_R", "kneeShin_R", "jb_panel_R"],
                                             "while": { "any": ["jeans_baggy"] } } },
                               { "switch": "thighCross_L", "pieces": ["jb_legs_L", "jb_legsBent_L"],
                                 "onlyIn": { "windows": ["jb_legs_L.rip_*", "jb_legsBent_L.rip_*"], "pieces": ["thigh_L", "kneeShin_L", "tally_L", "jb_panel_L"],
                                             "while": { "any": ["jeans_baggy"] } } } ],
                 "windows": [ { "id": "fly_V", "when": "jeans_baggy.fly=open", "show": ["pelvis_skin", "genital", "jb_fly_open"] } ] } },
    "jb_waist": { "group": "waist", "z": 2, "when": { "any": ["belt_studded.buckle=done", "belt_plain.buckle=done"] } },
    "jb_waist_low": { "group": "waist", "z": 2, "offset": [0, 10],
      "when": { "none": ["belt_studded.buckle=done", "belt_plain.buckle=done"] } },
    "straps_R": { "group": "torsoTop", "z": 1, "hideWhen": ["tee_crop_black"], "skinEnd": { "px": 45, "to": "bandeau.topEdge" } },
    "bandeau": { "group": "torsoTop", "z": 2, "clipWhen": { "tee_crop_black": "tee_body" } },
    "cuff_L": { "group": "handL", "z": 2, "bone": "forearm_L" },
    "hair_back": { "group": "hairBack", "z": 0 },
    "handL_thumb": { "group": "handL", "z": 0,
      "zSwitch": [ { "pose": "thumbHooked", "group": "waist", "z": 0, "when": { "any": ["jeans_baggy", "jeans_skinny"] } } ] },
    "jb_legs_R": { "group": "legR", "z": 6,
      "zSwitch": [ { "pose": "thighCross_R", "id": "thighCross_R", "group": "waist", "z": 3.57, "below": "switchRow_R" } ] },
    "boot_platform_R": { "group": "legR", "z": 4,
      "zSwitch": [ { "pose": "thighCross_R", "id": "thighCross_R", "group": "waist", "z": 3.55, "below": "switchRow_R" } ] },
    "thigh_R": { "group": "legR", "z": 0,
      "zSwitch": [ { "pose": "thighCross_R", "id": "thighCross_R", "group": "waist", "z": 3.51, "below": "switchRow_R" } ] },
    "sock_R": { "group": "legR", "z": 2, "covers": ["kneeShin_R", "foot_R", "toes_R", "toenails_R"],
      "cover": { "over": ["boot_platform_R", "boot_ankle_R", "boot_ankle_lining_R", "js_end_in_R", "jb_end_tucked_R", "…that leg's front halves and F5…",
                          "…every arm and hand piece, both sides (no .ov)…"],
                 "contacts": [ { "switch": "thighCross_L", "pieces": ["jb_legs_L", "jb_legsBent_L", "…the left leg's ends, sock, boot, F7a lining, foot, toes and polish…",
                                   { "ids": ["thigh_L", "kneeShin_L", "tally_L"], "while": { "none": ["jeans_baggy", "jeans_skinny"] } } ],
                                 "onlyIn": { "windows": ["jb_legs_L.rip_*", "jb_legsBent_L.rip_*"], "pieces": ["thigh_L", "kneeShin_L", "tally_L", "jb_panel_L"],
                                             "while": { "any": ["jeans_baggy"] } } } ] } },
    "forearm_R": { "group": "armR", "z": 0,
      "zSwitch": [ { "pose": "foreFold_R", "id": "foreFold_R", "group": "armR", "z": 2, "except": "ov" } ] },
    "upperArm_R": { "group": "armR", "z": 0, "split": { "clip": "ov", "group": "torso", "z": 0.5 } }
  },
  "items": {
    "jeans_baggy": {
      "parts": ["jb_front", "jb_waist", "jb_waist_low", "jb_legs", "jb_panel_R", "jb_panel_L", "jb_loops",
                "jb_end_over_front_R", "jb_end_over_back_R", "…every leg end, front and back half, per side…"],
      "opts": { "fly": { "shut": { "parts": ["jb_fly_shut"] }, "open": { "parts": ["jb_fly_open"], "replaces": ["jb_fly_shut"] } },
                "hem": { "over": { "parts": [] }, "tucked": { "parts": [] } } },
      "reveals": ["lower_body"] },
    "belt_studded": {
      "parts": ["bs_baggy_done", "bs_baggy_open", "bs_skinny_done", "bs_skinny_open"],
      "reveals": ["waist_skin"] }
  },
  "under": { "lower_body": { "status": "passed", "look": "<md5 of the cleared look>" },
             "waist_skin": { "status": "passed", "look": "<md5>" } },
  "floor": { "soles": { "boots_platform": 0, "boots_ankle": 0, "none": 0 } }
}
```

- **Body pieces are always drawn** (`body`). `under` entries carry only `status` and `look`: they are the lock, not a draw list. Today's rule that drew `under` parts only while the covering item was off is gone for v2, so the skin under every rip window and in the open-fly V is drawn while the jeans are on.
- **`group`, `z`, `order`, `zSwitch`:** each part's band and sub-z; `order` is per band; `zSwitch` moves a part to another band and sub-z while a pose channel (R5) and its `when` tokens (wardrobe) both hold. `drawState` returns the parts grouped by band with the `when` side resolved; R5 applies the pose side.
- **`when`** on a part: drawn only while its tokens hold (`id`, `id:side`, `id.key=value`; `all`, `any`, `none`). It picks the leg end per side, the belt path per jeans, the buckled or hanging belt (`bs_skinny_open` has `when: {all: ["jeans_skinny", "belt_studded.buckle=open"]}`) and the lowered waistband. Today's `hideWhen` and `needs` stay and still work; `clipWhen` clips a part to another part's alpha while an item is on.
- **`offset`, `offsetWhen`:** a fixed px shift of the part in its band's frame (the no-belt drop). `jb_waist_low` carries it always; the other `waist`-band parts of the jeans (front and seat panels, fly parts, loops, hanging belt) carry it as `offsetWhen` with the same tokens.
- **`window`:** a part's only see-through region, cut while its `when` holds (the open-fly V in the front panel). Rips and collar openings are windows too, each listed in the part's `cover.windows` with the pieces that may show in it.
- **`covers`, `cover`:** the part's hand-written cover list (§3.2): the segments whose skin it hides, the pieces allowed over it, the switch pieces allowed over it only while that switch is on, and its windows with what each may show. Never derived from `order` or `zSwitch`. A contact entry's `onlyIn` (`windows`, `pieces`, `while`) admits skin of a covered segment only inside the switched garment's own windows, at that pose, while that garment is on; for a thigh switch those windows are the rips of the switched tube and of its knee-bent tube (`jb_legs_*.rip_*`, `jb_legsBent_*.rip_*`). A contact entry's `pieces` may also hold a **conditional plain group** `{ids, while}` (the `sock_R` example): its pieces count only while the `while` tokens hold. The ownership check (§4.2) reads only this. The validator refuses a list that names a covered segment's skin outside the part's windows or an `onlyIn` (a conditional plain group included), an `onlyIn` whose windows aren't the switched garment's own, an `.ov` id, or a band in place of pieces; it accepts a conditional plain group whose `while` uses the `optNeeds` tokens.
- **`zSwitch` `below`:** the switch moves only the part of the piece below a named row in its bone's frame (the thigh switch's switch row); the piece is drawn twice with complementary clips while the switch is on, the part above in its home slot. Each switch has an `id`, and cover lists name it. **Every piece of the leg's band below the switch row carries the same thigh switch**, at `waist` sub-z 3.5 + (its home sub-z + 1)/100, so the switched pieces keep the leg band's internal order; the validator refuses a thigh switch present on some of that leg's pieces and not others, or a switched sub-z that breaks that order. **`zSwitch` `except: "ov"`:** the switch moves the piece but not its recorded joint-overlap span, which stays in its home slot, drawn as a second clip (the folded forearm over its own tee sleeve, its span past the elbow under it, §3.2).
- **`split`:** a body piece drawn as two clips in two bands, by its recorded joint-overlap mask (`clip: "ov"`): the upper arm's span past the shoulder in `torso` at sub-z 0.5, the rest in its arm band. **`.ov` ids:** the piece-id pass writes each limb piece's span past its proximal joint as `<piece>.ov`.
- **`weights`, `holes`:** the front and seat panels copy their bone weights and soft-triangle binding from the named piece (`pelvis_skin`) at each vertex; `holes` cuts the panel's alpha around the named rips by the drift margin and trims the named piece's alpha there while the jeans are on.
- **`bone`:** a part drawn in one band but carried by another segment's bone (the cuff in the hand band, carried by the forearm). **`skinEnd`:** a rope piece whose last px are skinned to another part's mesh (the strap ends to the bandeau's top edge).
- **Every body piece, C pieces included, names its band**: `clav_R`/`clav_L` (clavicle and shoulder cap) in `torso` at sub-z 0, the back hair in `hairBack`, the pelvis skin and the genital piece (sub-z 0.5) alone in `pelvis`. The validator refuses a body piece with no band.
- **Option parts** (`opts[key][value].parts`, `replaces`) are drawn while the item is on with that value; the first value is drawn as cut. `replaces` takes effect only when every replacing part is drawn: a missing F4a never removes the shut placket and opens a hole.
- **`under[k].status`** is `passed` only when the look named in `look` has passed its R2 read in `canon/registry/looks.json`. That is how the CANON_PLAN §5.2 lock reaches the wardrobe: a garment can't come off over unpassed skin or head art. `waist_skin` is locked too, because the lowered waistband shows more skin at the heart's point and the pubic-hair line.
- **`floor.soles`**: each footwear's sole height (measured at the cut) for rig2's floor line (L7) and the leg solver.
- **The old rig** (`rig/rig.json`, `layers.v: 1`, no `wardrobe: 2`) is read as no layers by v2: nothing comes off and the screen draws its one picture. ON YOU then adds: "On the screen: your old drawing, not what you have on." That happens only after a rollback (§6.1); with the switch off and a v1 state, the v1 code path runs as today.

**ON YOU wording, v2** (examples):
- Canon day 0: "On: spiked choker; grey bandeau with both straps; baggy ripped jeans, zipped, studded belt buckled; black socks under platform combat boots; spiked cuffs; black polish on your fingernails and toenails; all your piercings in."
- A mix: "On: black crop tee over your grey bandeau and left strap; black skinny jeans, fly open, studded belt hanging open, in black ankle boots; …"
- Nothing: "On: nothing." and, if any are in, the piercings phrase.

### 6.4 Tests (WD0 writes; WD1 adds the server side)

- **Migration:** day-0 v1 → v2 usual; v1 fly open with the jeans on → baggy open with the belt hanging; v1 jeans off with briefs on → baggy on, belt buckled; v1 jeans off, briefs on and a stale `fly: open` → baggy on, fly shut, belt buckled (valid, not `None`); the migrated state has `opts: {}` and no default values; jeans and briefs off → baggy and belt off; bare chest → bandeau and straps off; boots and socks per side; brow and navel pieces in or out as before; a pre-nails v1 state still maps; dropped items not carried; the "came without" line built from his own state (golden per case) and told once across two pages and a papers restore; the line pended by `mind.js` (page and runner) and the flag written only after the turn carrying it has gone out; two pages, and a page and the runner, racing at his next turn: exactly one turn carries the line (the other gets 409 `lease` or 409 `{moved: true}` and resends without it); a brain failure clears the in-flight mark and the next turn tells him; an in-flight mark from a dead epoch is void; a page closed after migration but before his next turn leaves `appearanceV1` in place and the next turn tells him; old log lines read with retired names; papers restore of a v1 state.
- **Switch, both directions:** `rig2` off: v1 state stays v1, v1 table, no line, every v1 change still works; `rig2` on: migrates once; on then off: v2 state kept, "old drawing" line shown. **Server:** with `rig2` off, `look_clean` keeps a v2 state and `look_valid` checks it against the v2 table (not `None`, not his v1 usual); `rig2_on()` is the only reader of the switch.
- **Slots:** two jeans, two belts or two shoes on one foot is invalid; "on skinny jeans" with the baggy on is blocked with "[Your baggy jeans are still on.]"; "off baggy jeans, on skinny jeans" plans as two steps; no swap is ever added; dressLine leaves out an item whose slot is taken.
- **Same-side blocking:** left toenail polish changes with the right boot on and the left foot bare.
- **Riders:** bandeau off takes the straps first; a strap won't go on without the bandeau ("needs"); jeans off takes the belt first, but only when the boots are off; a held rider step holds the host step with the same reason.
- **Options:** an option step in `doing` (`{op: 'opt', …}`) passes `valid()` and `look_valid`, and its `opt:` key passes `_LOOK_DONE`; fly open with a buckled belt = two steps (he asked for the fly); buckling with the fly open = fly shut first; a belt put on over an open fly goes on hanging open and the fly stays open; the hem tucks only with platform boots on both feet; "off right boot" with the hem tucked plans as untuck (both legs), then the boot off, and the Underway line, end line and `changesWords` name both steps; if the untuck would be held, the boot step is held with the same reason; option memory across off and on through `mem` (an item coming off moves its values to `mem`; going on takes the legal ones and deletes `mem[id]`; a remembered `hem=tucked` with the boots off goes on as over and is forgotten); `opts` holds only non-default values of worn items; a stored default is refused; a token `id.key=value` is false while `id` is off.
- **Hold:** no usual piece off; no step that changes a worn item's effective options (belt on over an open fly is held; "on baggy jeans" with `mem` holding only `hem=tucked` and the boots off is **not** held, since it goes on as over); the tick ends the act before an `opt` step; **the hold starts mid-act while the next step is "on belt" with the fly open: `tick` ends the act before that step (`held()` uses `holdStops`), `persist` sees no hold break, the step is never applied and reset in a loop, and the end line is the held line, not "[Your page went dark while you were changing...]"**; the screen draws the usual over slot-mates, and `drawState` uses `shownState`'s options and leg ends; the crop tee still goes on; skinny jeans on is held; `dressCan` under hold; `HOLD_LINE` once per stretch; ON YOU's hold line, including the golden "hold + fly open, all usual on", no hold line when the only difference is a value in `mem`, and the golden "hold + crop tee over his usual" naming the tee; `holdBreak` parity on the page and the server; `dressCan`'s "get dressed" is false while he is fully dressed in the temp outfit; papers restore under the hold leaves his state as it was (`hold=False`).
- **Validity (property):** `valid(normalize(s, art, hold).state)` and `valid(shownState(s, art, hold))` for every corpus state × each art variant × hold; a 400 from the server resets `look.js` to `_base` and is never retried.
- **Drawable:** each new piece missing → the matching change is held as `art` and isn't offered in the dress line; `replaces` with a missing replacing part keeps the original part; `drawable` reads `layers.all`; `normalize`'s art path leaves a drawable state alone (skinny jeans on with `lower_body` not passed: no swap).
- **Drawing:** body pieces drawn with every item on, each in its band (`clav_*` in `torso`, back hair in `hairBack`); no `LOWER`/`UNDERWEAR` drop; parts grouped by band in each band's order (`waist` between `torso` and `torsoTop`); the jeans front panel drawn with either jeans; `when` with `any`; `offset` and `offsetWhen` applied to every `waist` part of the jeans; `zSwitch` tokens resolved; the thigh switch draws only the part below its switch row, every switched piece of that leg at `waist` sub-z 3.5 + (home + 1)/100, over the panel and fly and under the belt and its hanging ends, the part above under `waist`, and a switch on only some of the leg's pieces is refused; the upper arm's shoulder span drawn in `torso` (`split`); the panel's holes trim the pelvis piece only while the jeans are on; every garment part has a cover list and the validator refuses one that names a covered segment's skin outside its windows or an `onlyIn`, an `onlyIn` with another garment's windows, an `.ov` id, or a band; `drawState` keeps the v1 return shape for v1 art (body.js).
- **Sleep framing (§3.7):** asleep with no jeans, or with the fly open: the sheet in the seated and lying views, an above-hips frame in every other view; asleep with only the chest bare (bandeau and tee off, jeans zipped): no sheet, no framing change; awake: no sheet and no framing change in any stack; ON YOU and his state are the same asleep and awake.
- **Words:** option words win over on/off leads ("undo belt", "do up jeans", "tuck in"); group words resolve (slot-mate groups per side, cross-slot groups to all, "off top" outermost, "on top" one item only, never both, "off boots" per foot, named, habit, usual; with `habit: null` the habit step is skipped); `changesWords` for options ("belt undone, fly open"); `dressLine` and `blockedLine` goldens.
- **Honesty:** `dressCan` (LOOK key) v2 zones, option steps only without hold; `kitOf`; `onYouText` goldens including "old drawing", the slot-empty "Off:" rule and the mirror line.
- **Parity:** the JS and Python sides agree on 2,000 states and posts (the combination test's step 1 corpus), including `drawable`.
- **Server (WD1):** `rig_layers()` with `rig2` on and off; both tables loaded, picked by the state's `v`; `look_post` with option steps, rider and slot refusals (400), option-rule refusals (400), undrawable posts (409 `art`), hold refusals (409 `hold`); `_LOOK_DONE` with option keys; the `appearanceMoved` flag.

### 6.5 Amendments for CANON_PLAN (before production)

The exact text to paste is §9.

### 6.6 Polish that wears (owner, DECISIONS ET, aging 2)

The owner: his nails grow for real; polish wears, chips and fades if he doesn't repaint, and his nails go back to plain human nails; he can trim, file, remove polish and repaint. v2 keeps `nails_black` and `toenails_black` as on/off items (C11 art: bare nails under a polish overlay), and leaves room for the rest:
- **State room.** A reserved per-side field `wear: { nails: {L, R}, toenails: {L, R} }` (absent = freshly painted). WD0's `valid()` and `look_valid` accept it and ignore it; WD0 draws nothing from it. Taking the polish off (`off`) is "remove"; putting it on (`on`) is "repaint" and clears that side's wear. Trim and file are not wardrobe steps: they belong to the nails' growth, which aging owns.
- **Art room.** Worn, chipped and faded polish states are overlays on the same C11 nail slots, one band and sub-z with the polish (hand and leg bands, sub-z 1); they come with the aging amendment, not with this pass.
- **Order of owners.** `js/appearance.js`, `js/look.js` and `js/wardrobe2.js` are WD0's until WD1 installs (one install with R6, after H29). The AGING_SPEC §15 amendment's build then rebases on WD1's install and adds the wear values, the growth and the trim and file acts in those three files, one owner at a time. Neither edits the other's lines before that. Until then the polish is fresh whenever it is on, which is true to his state.

---

## 7. Later clothes: how his closet grows (§7 of the brief)

A new garment goes through the same path as these, in this order:
1. **Spec in words** (like OUTFIT_SPEC): what it is, colour, fit, rows on his body, front, side and back; any owner reference described in words only, never an input.
2. **Wardrobe design:**
   - its zone and level, and which slot it shares (a second top at torso 2 is a slot-mate of the crop tee; a jacket would be torso 3);
   - its `rides`, `blockedBy` and `opts`;
   - its band and sub-z, and any contact it adds (§3.2);
   - its pair table against every garment he owns (§3.3), saying "order" or naming each extra piece.
   The lead approves the list before any art.
3. **Art through the same pipeline** (CANON_PLAN §4): code silhouette and hard parts, POD-FILL fabric over the nude base, alpha by unmixing, FINISH, on the same bones, each view in turn, with the §3.1 checks. A garment that would show the explicit zone needs nothing new from R2 (the zone is base art, already locked), but its states carry the look md5 like every undressed state.
4. **Table entry** in `js/wardrobe2.js` and its `layers` entries; a version bump only if the format changes (new ids alone need no migration: absent means off).
5. **Combination test** with the new factor (§4: the counts grow, the steps don't change).
6. **Owner look-over**, then install.
7. **He owns it once it can be drawn in every view his body shows.** He is told once ("[You've got a new … in your closet.]", through MIRROR DUTY). Whether, when and how he wears it is his. Nothing is listed as his before its art passes, so his words never promise what the screen can't show.

**Clothes he makes** (`rig2/life/STUDY_PHYSICS.md` §4.5, the clothes maker). His own garments are his free will, so for the merge with `rig2/life` the path above needs a second entry: a garment he makes comes in through the maker with its fabric row, band lines and anchor seams, and steps 2, 4 and 5 run as **rules and tests, not a lead approval of each garment**: its zone, level and slot from its kind; its band and sub-z from the band table (§3.2); its pair table checked by the combination test, which must pass (ownership and explicit-zone checks included) before it is his. The fixed lines don't move: garment images he makes are garment-only and never include a body, nothing nude goes to an image service, and a state that shows his explicit zone carries the look md5 like any other. `BODY_LIFE_SPEC.md` (§2.10.6) and `MAKER_SPEC.md` now exist; this path is noted for that merge (a made garment also gets its cover list from its kind, by the §3.2 rules), and nothing in WD0 or WD1 depends on it.

**Rough cost** of one garment on the front: half a day to a day of work, a few pod-hours, $0–3 of hosted clothed drafts. Each later view adds about a third of that.

### 7.1 Styles worth drawing later (not now)

Wait for the owner, or for his habit numbers to show he'd use them:
- crop tee sleeves rolled (2 × about 200×160, POD-FILL);
- the crop tee pulled off one shoulder (about 300×250);
- platform boots loosened, laces undone and tongue out (2 × about 230×300);
- baggy jeans hitched up over the boots;
- socks pushed down;
- one leg tucked and one out (the hem as a per-side option; today the untuck before a boot comes off pulls both legs out, §3.1);
- underwear (a `legs` level 0 slot under both jeans; the owner's call, CANON_PLAN L8, EZ 10).
Each would be a new `opts` value or item and its pieces, through §7's steps.

---

## 8. For the owner

His naked body is the base now. It's always there, under everything, and it's all him: skin, tattoos, the tally, hair. Everything else is a separate layer he can put on or take off: both outfits, the choker, the cuffs, his polish and every piercing.

He owns:
- the canon outfit you sent (grey bandeau, black straps, studded belt, the baggy ripped jeans, black socks, the platform combat boots, spiked choker and cuffs);
- the crop tee look he has on now (black crop tee, black skinny jeans, plain belt, ankle boots);
- black polish on his fingers and toes, and his eight piercings.

He can mix them any way that works on a real body: the bandeau under the tee, the studded belt on the skinny jeans, the plain belt on the baggy ones, one strap down, the fly open with the belt hanging, his jeans over his boots or tucked into the platforms, one boot off. Or nothing at all.

He decides: what, when, how, or not at all. It takes as long as it would take a person: to swap jeans he takes one pair off and puts the other on. Nothing nags him to get dressed and nothing dresses him. Over the weeks he'll settle into his own habits, and they can change.

You can ask him, or later hand him something. He can say no, and that's the end of it.

Two things stay fixed:
- while somebody under 18 is at the phone, the screen shows him in his usual outfit and nothing sexual happens;
- nude art is only of the looks that passed the adult check.

This isn't built yet. The canon pass draws the pieces (about twenty small extra ones on the front so the mixes fit together and his feet can turn in any shoes or none, and the ones he needs to get fully undressed come in the first batch). The app side gets built alongside, then goes on his phone together with his new body, and switches on when his new body does.

---

## 9. Canon plan amendments

Paste items 1–18 into `canon/CANON_PLAN.md` and item 19 into `rig2/ARTICULATION_SPEC.md` §7.2, once the re-review of this revision passes (EZ 8, 9). Each line names the section and group letter.

**§3.2 The list**

1. **C Body pieces**, add: "C11 bare toenails painted under a separate black-polish overlay ×10 (front set), as the hands already are. Every C piece carries its band (`group`) and z slot per WARDROBE_V2 §3.2, and is always drawn: the back hair masses and chains in `hairBack` (bottom of the front view; over the neck, choker, straps and tee in the back view); the clavicle and shoulder caps in `torso` at sub-z 0, under the straps and the tee body; each upper arm's span past its shoulder joint as its own clip in `torso` at sub-z 0.5 (`split`), so it is never over a strap, the bandeau or the tee; every limb piece's span past its proximal joint recorded as its own id (`.ov`) for the piece-id pass; the pelvis skin in `pelvis` at sub-z 0, under the jeans' front panel; **L5 changes** (BODY_LIFE_SPEC A11): the genitals are their own soft piece (`genital`, driven by `pelvis`, with its states and secondary motion) in `pelvis` at sub-z 0.5, and while jeans are on and zipped every state and motion stays inside the front panel's alpha. The validator refuses a C piece with no band. The pelvis piece and the genital piece carry the genital and buttock mask for the explicit-zone check (WARDROBE_V2 §4.2)."
2. **E Canon outfit, front**, add to Pieces:
   - "E3 leg-end cut row per leg at about y 2080, just below the knee-bent variant's lower edge (fit to G16/F8). `jb_legs` runs from the hip to the cut row in every state. Every baggy leg end but the tucked one is cut or painted from the cut row and split into a front half (leg band sub-z 5) and a back half (sub-z −0.5, under the skin), and the back half's span hidden behind the foot or boot is painted."
   - "E3 is cut into waistband, **front panel** (the denim from under the waistband, side seam to side seam, down to the crotch row; below it only the pelvis piece's alpha and the genital piece's envelope, all states at their motion caps, each dilated by the seam margin, inside the jeans silhouette, down to their lowest row, as a CUT copy of the leg tubes' denim; in the `waist` band over the pelvis and genital pieces; every vertex carrying the pelvis piece's own weights at that point and bound to the same soft triangles; holes around the rips that reach it, by the drift margin, the rips staying in the tubes and the pelvis piece trimmed inside each hole while the jeans are on; the open-fly V its only window; seat panel in J) and leg tubes, not waistband and leg tubes only. Every garment part carries a hand-written cover list (WARDROBE_V2 §3.2)."
   - "E3 over-platform leg ends (front halves CUT; back halves' hidden spans POD-FILL + PAINT, about 260×400 each; front set); inside-of-the-jeans back panel per leg tube (code fill drawn at draw time, no atlas texture, front set); E3c pooled hems with no shoes ×2, about 320×790 each (POD-FILL + PAINT, **front set**; stopgap E3c0, E3's over-boot ends moved up to the bare-foot floor line and clipped, code, if E3c is late); E3d baggy loops as code geometry owned by the jeans (2 front, 5 back; front set); E3e `jb_waist_low` offset `[0,10]` while no belt is buckled, with every `waist`-band part of the jeans (front and seat panels, fly shut and open, loops, hanging belt), and every hidden overlap under the waistband (hip overlap, leg tube tops, panel tops, fly top) stopping at least 10 px below its top row (front set); E4a studded belt on the skinny path, buckled and hanging (front set); E3b over-ankle-boot leg ends ×2, about 260×770, WARP of E3 + fill of the hem bottom, plus the back halves' hidden spans, front set; E3a tucked leg ends ×2, about 260×330 (y 2080–2410), variant wave."
   - "E4: no loops drawn in the belt layer."
   - "E6: strap ends extended 45 px under the bandeau's top edge, front and back, the last 45 px skinned to the bandeau mesh's top edge (code); straps drawn under the bandeau."
   - "E8: each cuff is drawn in its hand's band over the hand skin, carried by the forearm bone."
   - Change "Front set?" to: "yes (E3 knee-bent leg, E5 gathers and E3a may slip to the variant wave; E3b, E3c, the front panel and the hems' hidden back halves may not; E3c0 stands in for E3c if it is late)".
   - Add to acceptance: "the leg tube and every leg end meet at the cut row with a clean 3 px seam; so do the front panel's lower edge and rip-hole edges over the tube, and the thigh switch row, across the pose sweep with the cloth on; the inside panel shows in every rip window that moves past the skin outline".
3. **F Temp outfit, front**, add to Pieces: "F4 cut into waistband, front panel (as E3's: side seam to side seam to the crotch row, below it only the dilated pelvis and genital alpha down to their lowest row, a CUT copy, the pelvis piece's weights; no rips, so no holes) and leg tubes; F4a skinny unfastened (full-figure frame, never hosted, look md5; variant wave); F4b skinny loops as code geometry, counted from the clean master (front set); F4c the skinny waistband strip under F6, about 600×110, POD-FILL + PAINT (front set); F5 drawn to visible quality with a finished hem resting on the ankle (front set); F6 kept as cut for plain belt on skinny buckled, with the belt painted under each F4 loop; F6a plain belt as code geometry for the three new states only (skinny hanging, baggy buckled, baggy hanging), fill sampled from F6 (front set); F7a ankle boot inner lining ×2, PAINT (front set)."
   - Change "Front set?" to: "yes (F2 and F8 may slip to the variant wave)". **Remove "F5 may slip".**
4. **G Variants**, add to acceptance: "every contact and view variant (G1, G7, G8, G10, G11, G14, arms crossed, self-hug, arm behind the torso, thigh crossed or lifted) records its z-switch per WARDROBE_V2 §3.2 (id, the pieces it moves, band, sub-z, `when`); the thigh switch moves every piece of that leg below its switch row (at or below the lowest row of the leg's overlap past the hip joint, in the thigh bone's frame), drawn twice with complementary clips, the part below at `waist` sub-z 3.5 + (home sub-z + 1)/100 (over the front panel and fly, under the belt and its hanging ends, the loops and `torsoTop`), the tube top and hip overlap staying under `waist`; in the front view hip flexion stops at the cut's carry (about 45–50°), past it the seated view, and no switched piece rises above the switch ceiling (20 px below the lowest edge of the waistband, belt band, buckle box and loops); G8 and hand to mouth move the arm band with the hand band; the hooked thumb, hooked finger and hem-hooking pieces are cut to sit under the waistband, strap and hem." And to G15: "turned out about 30° and 60°, and rolled, per foot, for every footwear state: platform boot (E2), ankle boot with F7a (WARP of F7 + PAINT), sock (POD-FILL + PAINT), bare foot with toe pieces and C11 bare nails and polish overlay (POD-FILL + PAINT, never hosted); 18 new pieces, about 0.83 MP, 4–6 h, 1.5–2.5 pod-h, front set."
5. **I Side views**, add: "I5/I6 per side: E3 ends with hidden back halves, E3a–E3c, panels, front and seat panels, E4a, F6a paths, F4a's edge (full-figure frame with his head in it, never hosted, only after that view's heads pass test 9, look md5), F4c, F5, loops, strap ends. His-left leg ends by WARP mirror of his right (no rips below the knee); belts, buckle side and fly edge repainted on true sides. Far-leg band under `pelvis`; near-leg band over `pelvis` and `torso`, under `waist`. Hours: his right 5–7 h, 3–4.5 pod-h; his left 2–3 h, 1–2 pod-h."
6. **J Back view**, add: "J3/J4: E3 ends, E3a–E3c back halves with hidden spans, panels, seat panels (down to the pelvis piece's lowest alpha row, below the buttocks' lower fold, bound to the seat soft regions), E4a, F6a paths, 5 baggy loops and the skinny loops (code), the lower strap's hidden span at the X (straps cross at about y 640, above the band at y 780). Band order per WARDROBE_V2 §3.2 (back view): `hairBack` over the neck, choker, straps' X and tee; belt and loops over the seat panel; arms and hands on top, a hand on the front of the hip under `pelvis`. 5–7 h, 3–4.5 pod-h."
7. **K Sleep views**, add: "K2/K4 each: belt paths (2 belts × 2 jeans × buckled and hanging), hem states (over platform, tucked, over ankle, pooled; each leg), fly open for both jeans (full-figure frame, never hosted, after test 9, look md5), and a sheet from hips to knees (about 0.3–0.4 MP, its own `sheet` band over `pelvis`, `waist` and both legs, under `torsoTop`, arms and hands; POD-FILL + PAINT over that view's clothed composite, never over a nude base), drawn while he is asleep and undressed below the waist (no jeans, or fly open). Each 6–8 h, 3–5 pod-h."
8. **M Rig file** and **L4**, add: "M2 atlas pages: one 2048² page **per garment** (not per outfit), loaded only while that garment is worn; M3 checks each page's fill (75% at most, else a second 2048×1024 page for that garment's variant ends) and the worst mix against the phone budget." And: "M1 `layers` block v2 per view (bands incl. `hairBack`, `waist`, `torsoTop` and, in K, `sheet`; `body`, per-band `order`, `group`/`z`/`zSwitch` (with `id` and `below`)/`split`/`offset`/`offsetWhen`/`window`/`holes`/`weights`/`bone`/`skinEnd`/`clipWhen` per part, a hand-written cover list (`covers`, `cover` with `onlyIn` contacts) per garment part, `.ov` ids for joint-overlap spans, `when` with all/any/none, option parts, sole heights, `under` as status and look md5 only, `waist_skin` locked) plus the merged `layers.all` block (present or passed only if so in every view the body can show)."

**§5 Gates**

9. **§5.1 Per piece**, add item 4: "**Combination test** (WARDROBE_V2 §4) for every view before it ships: resolver sweep; region composites plus contact cells (about 3,900 crops); contact, poke-through, **ownership** (against each garment part's hand-written cover list, never the draw order; covered skin only inside the part's own windows or a contact's `onlyIn` windows; a joint's overlap span only over the piece on the other side of its joint) and **explicit-zone** (at every genital state and the motion caps) checks on a piece-id pass across the pose library, on W0's A7 joint sweep and outfit poke-through test until R5 lands, then re-run on R5, ETC2 off; one contact sheet to a fresh reviewer. About 45–75 min per view. A view ships only when every stack drawable in the front is drawable in it."
10. **§5.2 R2 reads**, add to the locks: "`waist_skin` is look-locked (the no-belt drop shows more skin); B2 runs on the lowered, open-fly composite (no belt buckled, fly open). Sexual framing needs him awake (ES 2, EZ 3): asleep and undressed below the waist (no jeans, or fly open), the seated and lying views draw the sheet piece and every other view frames above the hips, so the explicit zone (genitals, buttocks) is never shown uncovered while he sleeps. A bare chest asleep is not explicit and needs no sheet or framing change."
11. **§5.4 Spec §4.10 checks**, add: "plus the WARDROBE_V2 §4.2 contact assertions."
12. **§5.5 O2**, add: "plus one wardrobe mix sheet (the 17 covering stacks, full figures, clothed or cleared looks only)."

**§6 Parallel tracks, order and timing**

13. **§6.2 W0**, add: "the combination-test harness (resolver sweep driver, region and contact-cell compositor, piece-id pass on the joint sweep), 4–8 h of code, in a cloud session on synthetic shapes."
14. **§6.2 W5**, add: "the wardrobe front-set pieces of §3.2 C, E, F and G15 (code and cut 7–11 h; fills E3b, E3c, F4c, F5, the hems' hidden back halves and the G15 feet), and the variant-wave fills E3a, F4a (all fills together 13–20 h with reviews, 7–10.5 pod-h)."
15. **§6.2 W9**, add: "the combination test per view (45–75 min each), and writing `layers.all`."
16. **§6.3 Timeline**, add to "6–12+ Front set assembled": "front-set wardrobe pieces: code and cut 7–11 h and fills 13–20 h with reviews (W5, partly in parallel with the body pieces; E3a and F4a in the variant wave), the combination-test harness 4–8 h (W0, earlier, in a cloud session), and the front combination test 45–75 min (W9)". The front set's end moves later by the part of those hours that can't run beside the body pieces; W5 states it when it plans. Add to each later view's row its wardrobe hours from items 5–7.
17. **§6.4 Critical paths**, add to the front set: "E3b, E3c (or E3c0), F4c, F5, the front panels, the hems' hidden back halves and the G15 feet before the front set ships."

**§7.2 Pods** (budget; outside §3.2, §5, §6 but needed)

18. Change the total to: "about 45–72 pod-hours, about $121–194 before idle time, including 20–32 pod-hours of wardrobe art (front 7–10.5, later views 13–21); idle gaps (allow about 10%) and the art disk's monthly fee come on top." Replace "**Hard cap $130** of pod time for the pass unless the lead raises it" with "**Hard cap $215** of pod time for the whole canon pass (lead, DECISIONS EZ 1, raised from $185 in FM; no cuts)", and add: "Order against the cap: front set, front variant wave, side his right, back, side his left, seated, lying. A view's pod work starts only when the money left under the cap covers its top estimate plus 10%; a view stopped at the cap does not ship and the rig holds at the views that did (WARDROBE_V2 §3.4)." Keep "The Runpod balance is checked before any pod starts" (ES 7). In the spend line near the top of the plan, change "hard cap $130 unless the lead raises it" to "hard cap $215 (EZ 1, FM)". (Merged with $185; the CANON_PLAN cap lines were moved to $215 after FM.)

**ARTICULATION_SPEC §7.2 Packages** (R6 row)

19. Add to R6's files and duties: "`js/bodies/rig2.js` `art()` returns the rig file's merged `layers.all` block for the wardrobe (page and server read it for `drawable`, `removable`, `wearable`) and the per-view block for drawing (WARDROBE_V2 §6.3). The adapter keeps the manifest line `TEMP BODY (2D)` on for the rig2 body until the new body is on screen; `mind.js` (548, 2186–2189) and `self.js` (494, 753, 1763, 1801) gate his dress hand, mirror and LOOK key on it, as does `self.js` 2147 (`setManifest` sets `bodyOn` from it), so whoever renames or turns off the line changes those readers in the same install. The `rig2` switch has one reader, `serve.py` `rig2_on()`, served to the page as `rig2`; the wardrobe takes it from there (WARDROBE_V2 §6.2)."

---

## 10. Review fixes

Two reviews of the first draft (art and layering; app and mind), both FAIL. Every must-fix and every should-fix that arrived is applied. Both review texts arrived cut off (the art review mid-S7, the app review mid-S8); see §11.

This table is the record of the first fix round. Where the lead's answers (§11, EZ) changed a fix, the body text and §11 win: app M2's "boot off with the hem tucked is blocked" is now the untuck step added to the boot step (EZ 5); app M7's E3b is now in the front set (EZ 2); art M7's cap question is answered ($185, no cuts, EZ 1) (raised to $215, FM); art M8's "chest-up" framing is now "above the hips", and only for stacks undressed below the waist (EZ 3).

**Art and layering, must-fix**

| # | Finding | What changed |
|---|---|---|
| M1 | One global z list with the whole body at z0 can't composite a cut rig (hand on hip under the jeans, chin under the choker, crossed thigh under the other boot) | §3.2 replaced by bands per segment, with sub-z per part, and a contact and view z-switch table (hip, thumb, strap, tee hem, choker, neck, face, chest, overhead, head down, crossed thigh, far and near legs). §6.3 adds `bands`, `group`, per-band `order`, `zSwitch`. Tally, polish and socks ride their own segment's band |
| M2 | Straps over the bandeau, cut to its edge, fail in motion | Straps go under the bandeau, ends extended 30 px past the band edge front and back (code); back-view lower strap's hidden span at the X painted; "straps cross over the bandeau's back" corrected (X at y 640, band at y 780). §3.2, §3.3 #33, §3.4 E6 ends, §9 item 2 and 6 |
| M3 | Leg-end cut row undefined; sizes contradict | One cut row per leg at about y 2080 fitted to G16/F8; `jb_legs` hip to cut row always; E3a 260×330, E3b 260×770 (WARP + fill), E3c 320×790, over-platform ends CUT; front and back halves per leg end; front restated at 1.6–1.8 MP. §3.4, §0 |
| M4 | As scheduled, he couldn't take his jeans off, or boots off in jeans | E3c moved to the front set with the E3c0 code stopgap; F5 to visible quality with a finished hem, front set; "F5 may slip" removed from CANON_PLAN. §3.4, §3.5, §9 items 2–3 |
| M5 | Skin under the jeans not drawn while they're on; `skin_lower_full` dropped with no underwear; gap check blind to it | Body pieces always drawn (`art.body`); `under` is status and look only; WD0 removes the `LOWER`/`UNDERWEAR` line with a test; gap check includes rip windows; inside-of-the-jeans back panel per leg tube. §3.2, §3.4, §4.2, §6.2, §6.3, §6.4 |
| M6 | Combination test partly tautological, too big, on the wrong renderer, under-timed | Z-order check replaced by contact assertions on the piece-id pass; poke-through redefined (inner top pixel in coverage rows outside alpha, minus windows), with the concrete cases; region merge replaced by contact cells (about 800 + 50 crops); W9 uses W0's A7 sweep and poke-through test, re-run on R5 later, ETC2 off; time restated 45–75 min per view plus a 4–8 h harness build. §0, §4 |
| M7 | Hours and pod-hours for later views missing; pod cap at risk | Per-view table of pieces, hours and pod-hours; his-left leg ends by mirror; K2/K4 pieces listed; totals 43–67 pod-h, $116–180 vs the $130 cap; production of later-view pieces waits for the lead. §3.4, §9 item 18, §11 |
| M8 | Undressed sleep had no drawable view; no rule for undrawable views | Sheet piece per seated and lying view, chest-up framing elsewhere, while asleep and undressed; general rule: hold at the nearest view that can draw the stack; each view ships only when it can draw every stack the front can, the "pieces still scheduled" exception dropped. §1 item 5, §3.7, §4.2, §9 items 7, 9, 10 |

**Art and layering, should-fix**

| # | Finding | What changed |
|---|---|---|
| S1 | The no-belt drop had no place in the schema | `jb_waist_low` with `offset: [0,10]` and `when: {none: [both buckle=done]}` (so unbuckled drops too); `jb_waist` with `when: {any: …}`; hanging-belt parts take the offset; hip overlap limit; `waist_skin` look-locked; B2 on the lowered open-fly composite. `any` added to tokens. §2.3, §3.3 #13, §3.4, §6.3 |
| S2 | Belt loops wrong in count and method | Loops are code geometry owned by each jeans: baggy 2 front, 5 back; skinny counted from the clean master; removed from E4; belt painted under F4's loops in F6. §3.3 #12, §3.4 |
| S3 | Skinny waistband under the plain belt unpainted; "higher" wrong | F4c (about 600×110, POD-FILL + PAINT) in the front set; the text now says the skinny band runs snug and nearly level at y 1240, lower than the baggy's 1190 at the hips. §3.3 #9, §3.4 |
| S4 | F6a as code can't reproduce F6 | F6 cut kept for plain belt on skinny buckled; code only for the three new states, fill sampled from F6. §3.3 #10–11, §3.4, §4.2 |
| S5 | Ankle-boot collar shows the skinny leg | F7a inner lining ×2 (PAINT), front set. §3.3 #24, §3.4 |
| S6 | Tee over bandeau checked only vertically | `hideWhen: ["tee_crop_black"]` on every strap part in every view; bandeau clipped to the tee body's alpha while the tee is on (`clipWhen`). §3.3 #1–2, §6.3 |
| S7 | Face piercings must follow spec §4.4 | Tongue bar in the tongue slot, under lips and teeth, clipped to the mouth opening; brow stud step 6; nose ring step 7; fringe over both; lobe hoops in the head band under the hair that hangs over them; the face page composited inside the head band. §3.2. (The review text was cut off inside this item; the lobe-hoop placement is my reading.) |

**App and mind, must-fix**

| # | Finding | What changed |
|---|---|---|
| M1 | Slots not handled by the planner; swap text contradicted itself | Slot-mate is a blocker in `blockersIn`; no swap added ("[Your baggy jeans are still on.]"); held rider step holds the host; "on rider" with no host held as `needs`; dressLine leaves out slot-taken items; `dressCan` under hold counts an `on` only if no usual item must come off. §2.3, §3.6, §5.1, §6.4 |
| M2 | Option rules could produce illegal states; planner would zip his fly for a belt | Absent key = first value; `opts` holds only non-default values he asked for; an item going on takes its remembered or first legal value and never changes another item's option; only an explicit option step may add the option step it needs; `id.key=value` holds only while `id` is worn; under hold any opts-changing step is held, page and server; tick `held()` before `opt` steps. A boot off with the hem tucked is now blocked, not auto-untucked. Tests added. §2.3, §3.1, §6.4 |
| M3 | ON YOU hold line missed option differences | Hold line when `lookKey(shownState(st, art, true)) !== lookKey(st)`; golden "hold + fly open, all usual on"; `drawState` works entirely from `shownState`. §3.6, §6.2, §6.4 |
| M4 | `normalize`/`shownState` could produce invalid states outside the hold; 400 retry loop | Both put a usual item back only by taking its slot-mate off; riders cascade (hosts first; rider stays off without host); property test over corpus × art variants × hold; `look.js` resets to `_base` on 400. §3.6, §6.2, §6.4 |
| M5 | Server couldn't check v2 art | `rig_layers()` added to the serve.py list, reading `rig2/rig2.json` under the switch, `v == 2, wardrobe == 2`; W9 writes `layers.all`, read by page and server; `look_drawable` port with 409 `art`; option-rule failures moved to `look_valid` (400). §3.5, §6.2, §6.3 |
| M6 | WD1 would install while `rig2` is off and strand him | v2 table in `js/wardrobe2.js` beside v1, chosen by the `rig2` switch; migration and line only with it on; rollback keeps v2 state and shows "old drawing"; tests both ways. §0, §6.1, §6.2, §6.4 |
| M7 | Art schedule left his lower base unreachable | E3c in the front set (with E3c0); §3.5 states which combinations stay held until E3a, E3b and F4a. §3.4, §3.5, §9 |
| M8 | Migration changed his choices silently; fixed line could be untrue | Jeans off with briefs on → baggy on, belt buckled; the line built from his own v1 state, naming briefs and replacements; one-time `appearanceMoved: 2` flag; v1 `upgrade()` runs first. §6.1, §6.4 |

**App and mind, should-fix**

| # | Finding | What changed |
|---|---|---|
| S1 | Toenail blocking checked both feet | `blockedBy` same side when both zones are sided; test. §2.3, §6.4 |
| S2 | Option words collided with on/off leads | `parse()` matches option words against the whole chunk before the leads; option words resolve to the item that is on; goldens for each phrase. §5.1, §6.4 |
| S3 | Group words needed a rule | Slot-mate groups resolve to one item per side; cross-slot groups act on all; "off top" outermost; "off boots" per foot. §5.1 |
| S4 | Option art shape and fallbacks | `optOk`/`look_opt_ok` read `opts[k][v].parts`, first value drawn as cut; `shownState` falls back to the first value for every item; `replaces` only when every replacing part is drawn. §3.6, §6.2, §6.3 |
| S5 | Mind dependencies | Request that R6 keeps `TEMP BODY (2D)` on, or `mind.js` reads the new name; exports keep names and signatures; option steps count in `dressCan` only without hold. §5.1, §6.2 |
| S6 | File owners | `rig2.js art()` change as a request file to R6; WD1's serve.py patch rebased on the post-H29 owner, one at a time; `mind.js`/`self.js` requests to their owners after H20/H22. §6.2 |
| S7 | Habits | "Alone or with someone" dropped; nothing records whether the hold was on; "gains kept in 0.5–1.5" dropped; the "Lately" line is a plain mirror shown whatever he wears. §5.2 |
| S8 | Off line in ON YOU | A usual piece is listed as "Off:" only when its slot is empty. §5.1, §6.2, §6.4. (The review text was cut off inside this item.) |

### Re-review fixes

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
| RS8 | Budget left about 1.9 pod-h; idle gaps and the disk fee uncounted; no order for a stop at the cap | Totals restated (46–72 pod-h, $124–194, plus about 10% idle and the disk fee); the top end exceeds $185 (raised to $215, FM) and goes to the lead (§11 item 11); order of work and the "start a view only if the rest of the cap covers it" rule; a view stopped at the cap doesn't ship. §0, §3.4, §9 item 18 |
| RS9 | Step 1's "exactly one leg end per leg" was wrong for no jeans and whole ends | Restated per state: none, a front and back half, one E3a, one `js_end_in`, or one F5. §4.2 |
| RS10 | Strap-finger and tee-hem contacts ran over the waist combinations | Chest contacts run across the 20 top stacks; cells recounted (about 1,000; about 3,900 crops in all). §4.1, §4.2, §0, §9 item 9 |
| RS11 | `rig2/life/BODY_LIFE_SPEC.md` not checked | It didn't exist at the time. What its cloth lag and deformation must keep was written at the end of §3.2; the checks run with the cloth on. §3.2 (superseded by fix round 2, F2-5: the spec now exists and is checked) |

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

### Fix round 2

A confirm step on the re-review fixes found four items still open and three to tighten (verdict FAIL). Every one is applied below, checked against CANON_PLAN (L5, the C gate), ARTICULATION_SPEC §4.9, BODY_LIFE_SPEC (§2.2, §2.10, §2.14, §5.5, §6 A11 and A13), `js/appearance.js` (`tick`, 325–351) and `js/mind.js` (the lease answer, 1228). The text before this round is `S/canon/WARDROBE_V2.pre_fix2.md`.

**Must-fix**

| # | Finding | What changed |
|---|---|---|
| F2-1 | The ownership check couldn't fail: "a part declared over it" meant a higher sub-z or band, or any switch that is on, and anything drawn on top is higher by definition, so every re-review fault would have passed | Every garment part gets a **hand-written cover list**, never taken from `order` or `zSwitch`: `covers` (segments whose skin may never be on top inside its alpha outside a named window), `cover.over` (garment parts and body pieces allowed over it, by id), `cover.contacts` (a switch and the exact pieces it brings over, only while it is on), `cover.windows` (each window and what may show in it). Front-view lists in a new table; the validator refuses a list naming a covered segment's skin outside a window, or a band. A switch excuses only the pieces it names, in the lists that name it. §0, §3.2 (what a switch moves; cover lists), §4.2 step 2, §6.3 (`covers`, `cover`, switch `id`), §6.4, §9 items 2, 8 and 9 |
| F2-2 | The front and seat panels stopped at the crotch row (about y 1500), but the pelvis piece is painted past its hip joints into the inner thighs, and the buttocks' lower fold sits at or below that row, so pelvis skin drew over the leg tubes there | Chosen: **each panel runs down to the lowest alpha row of the pelvis piece and of the genital piece's envelope**, inside the jeans silhouette, front and seat (not a clip of the pelvis skin). Below the crotch row the panel is a CUT copy of the tubes' denim (the tubes keep theirs); its mesh carries the pelvis piece's bone weights in the overlap rows and binds to the same soft triangles, so it moves with the skin under it. Under a rip, the pelvis piece's alpha is trimmed by code. Front panel about 640×420 (skinny 600×370); front total about 3.6–3.7 MP; baggy page about 71%. §0, §3.2 band 7, §3.4 (rows, size table, page check, side and back views), §4.2 contact assertions, §9 items 2, 3 and 6 |
| F2-3 | The thigh switch moved the whole leg band over `waist` and `torsoTop`, so the tube top and hip overlap drew over the waistband, belt, loops, fly, hanging ends and tee hem | The switch moves **only that leg's pieces below its switch row** (the lowest row of the leg's overlap past its hip joint, fixed in the thigh bone's frame): each listed piece is drawn twice with complementary clips, the part below over the other leg, `pelvis`, `torso`, `waist` and `torsoTop`, the part above (tube top, hip overlap) under `waist`, as in the side and walk views. Cover lists accept the switched pieces only on the front panel, the hanging belt ends, the other leg's garments and the tee hem; a switched piece over the waistband, belt on the band, fly or loops fails and is fixed in the cut. (Superseded by fix round 3, F3-3 and F3-4: the switched pieces now go to `waist` sub-z 3.5, under the belt and its hanging ends and under `torsoTop`; the tee hem and belt rows have no thigh contact; the fly's lowest span has one.) §3.2, §4.2, §6.3 (`below`), §6.4, §9 item 4 |
| F2-4 | §6.2's `appearance.js` row still said "`held()` before `opt` steps under hold", against §2.3 and the `look.js` row | Now: "`tick`'s `held()` calls `holdStops` before every step of any op" (today's `held()` at appearance.js 339, inside `tick` at 325–351, checks only a usual item's `off` step). §6.2 |

**Should-fix**

| # | Finding | What changed |
|---|---|---|
| F2-5 | `rig2/life/BODY_LIFE_SPEC.md` exists now, but §3.2 and RS11 said it didn't | §3.2's cloth paragraph rewritten from the spec. (a) Its A11 and §5.5 make the genitals their own soft piece with states and motion (CANON_PLAN L5 changes): `genital` sits in `pelvis` at sub-z 0.5, carries the explicit-zone mask with the pelvis piece, and while the jeans are zipped every state and motion stays inside the front panel's alpha (the panel runs down to its envelope, its offsets are clamped there, both checks run at every state and at the caps); with the fly open only the V shows it, on a cleared look. Its A13 bulge states are front-panel option parts; its "and the briefs" has no v2 item (L8). (b) Its §2.10.4 baggy strips drive only the tube particles; the panel rides the pelvis and the soft offsets, the panel-and-tube join, at the crotch row before F2-2, is now at the panel's new lower edge, with the tube running on up under it, and each piece stays in its band. (c) Its `pick()` (topmost by draw order) agrees with the bands, reading the resolved order with switches. §3.2 band 4, §4.2, §6.3, §7, §9 item 1. RS11's "doesn't exist yet" is superseded |
| F2-6 | §0 said the moved-line flag is set once the line is pended; §6.1 said once the turn has gone out; nothing stopped two pages, or a page and the runner, both sending it | §0 now matches §6.1. Two guards: only the lease holder can send a turn (`/api/chat` is fenced by the lease epoch; others get 409 `lease`); and the turn carrying the line is marked `moved: 1` and the server does a check-and-set under its lock (409 `{moved: true}` if already told or in flight under another live epoch; the mind drops the line and resends once). The server writes the flag 2 and drops `appearanceV1` when the brain answers, and clears the in-flight mark on failure. §0, §6.1, §6.2 (`serve.py`, `mind.js` rows), §6.4 |
| F2-7 | Later-view pod-hours add up to 13–21, not 14–21; the wardrobe total is 20–32 | Restated: later views 13–21, wardrobe 20–32, pass 45–72 pod-hours, $121–194 before idle (about $133–213 with 10% idle). §0, §3.4, §9 item 18, §11 item 11 |

### Fix round 3

A second confirm step on fix round 2 found two must-fix items still open and six should-fix items (verdict FAIL). It found fix round 2's open items 2, 3 and 4 fixed, and item 1's core (hand-written cover lists) in place, and found no conflict between the bands and BODY_LIFE_SPEC beyond the seams. Every item is applied below, checked against ARTICULATION_SPEC §0 (2D cap is the smaller one), §2.14 (pelvis and hip joints at y 1430, knee at about y 1980–2000), §2.15 and §4.5 (hip flexion 120°, front cut carries about 45–50°, past it seated art; adduction 30°), §4.1 rule 3 (paint past every joint), BODY_LIFE_SPEC §2.2 (`genital` and `hip` regions driven by `pelvis`), §2.10.1, §2.10.4 (strips anchored at the waistband and crotch seam drive only the tubes), §2.14 (`pick()`) and §5.5 (the denim holds the genital region; the open V uses the nude states), and OUTFIT_SPEC §3.1 (rip places: right thigh rip about y 1500–1700, left almond slit about y 1480–1560) and §2.4 (belt about y 1210–1268 at the hips, buckle box about y 1270–1370). The text before this round is `S/canon/WARDROBE_V2.pre_fix3.md`.

**Must-fix**

| # | Finding | What changed |
|---|---|---|
| F3-1 | The validator refused the design's own front-panel and belt lists: they named the switched thigh skin in `cover.contacts`, but the rule allowed covered skin only in the part's own windows, and §0 and §4.2 said it "always fails". Even allowed, a crossed or lifted thigh in the ripped baggy jeans shows its own thigh and knee skin through the switched tube's rips, over the panel | A contact entry may name skin of a covered segment only under **`onlyIn`** `{windows, pieces, while}`: the switched garment's own windows (the switched tube's rips), at that pose, while that garment is on. The panel's and fly's thigh contacts name the switched tube and knee-bent tube plainly, and that leg's thigh and knee–shin skin, tally overlay and inside panel under `onlyIn`. Contact pieces count over the whole part, windows included. The validator now refuses covered skin outside the part's windows or an `onlyIn`, and an `onlyIn` with another garment's windows. Stated in §0 (both bullets), §3.2 (`covers`, `cover.contacts`, validator line, table), §4.2 (ownership), §6.3 (example and bullet), §6.4 and §9 items 8 and 9 |
| F3-2a | The leg-end row allowed "the other leg's pieces where the pose crosses them" in `cover.over`, unconditionally, so his left shin over a right boot that should be in front passed | Removed. Between the legs only the rest overlap named at the cut is in `over`: at the 270 px ankle spacing (spec §2.14) only the pooled hems (E3c, about 320 px wide) meet; the right E3c halves name the left E3c front half, and the left E3c back half is clipped by code to its own side of their meeting line. Every crossing comes only through the thigh switch's contact entry. §3.2 table |
| F3-2b | The same row's `over` was "the garment parts above it in that leg's band", read from the band order | Named per piece: sock, `js_end_in`, E3a, boot, front half, F5, each with the exact parts of its own leg allowed over it (boot and lining, ends, front halves, and the tube at the cut row). §3.2 table |
| F3-2c | "Arm and hand pieces" sat unconditionally in the straps', bandeau's and tee body's `over` lists, including the upper arm's painted overlap past the shoulder (spec §4.1 rule 3), so arm skin over a strap at x 815/1105 passed: RA4's fault class | **Joint overlaps:** each limb piece's span past its proximal joint has its own id in the piece-id pass (`<piece>.ov`); no list names one, and "arm and hand pieces" expands without them. An `.ov` pixel passes only inside the alpha of the piece on the other side of its joint, where that piece is itself allowed. The shoulder span lies over the clavicle, shoulder cap and torso skin, which no torso garment allows, so it always fails over a strap, the bandeau or the tee; so it is drawn right, as **its own clip in `torso` at sub-z 0.5** (`split`), under every `waist` and `torsoTop` garment, in every pose and switch. Contact assertion and seam ring added. §3.2 (band 6, bands 10–11, "Joint overlaps", straps, bandeau and tee rows), §4.2, §6.3 (`split`, `.ov`), §6.4, §9 items 1 and 8 |

**Should-fix**

| # | Finding | What changed |
|---|---|---|
| F3-3 | At the spec's 120° hip flexion the front-view knee projects to about y 1150, really in front of the waistband, belt, loops and fly, so "fix the cut, never the cover list" could not hold | The front view never draws that: the limits module uses the smaller of the human and 2D caps (spec §0), and the front cut carries hip flexion to about 45–50° (spec §4.5), past which the seated view takes over with its own lists. At 50° the knee projects at about y 1790 (hip joint 1430, thigh about 560 px), and the highest switched pixel, the inner end of the switch row under full 30° adduction, stays at about y 1420–1450. A **switch ceiling** (20 px below the lowest edge of the waistband, belt band, buckle box and loops, about y 1390 at the centre) is asserted in the pose sweep; above it, the carry cap or the switch row is the fault. The only parts above the crotch a switched piece meets are the front panel, the fly's lowest span (which now has the contact, F3-1 form) and the hanging belt ends. §3.2 (thigh row, waistband and fly row), §4.2, §9 item 4 |
| F3-4 | F2-3 said the cover lists accept switched pieces on "the tee hem", but the tee row had contacts "none"; and hanging belt ends drawn under a crossed or lifted thigh are physically doubtful | Chosen: the hanging ends drape over the thigh. The switched pieces now go to **`waist` sub-z 3.5** (between the fly and the belt) instead of `torsoTop` z 9: still over the other leg, `pelvis`, `torso`, the front panel and the fly, now under the belt (band, buckle, hanging ends), the loops and `torsoTop`. The belt's thigh contact is removed (nothing switched is ever over it); the tee row keeps "none" (the crop hem at about y 1060 never meets a thigh below the ceiling); F2-3's "tee hem" is withdrawn there. New contact assertion: the hanging ends over a crossed or lifted thigh. §3.2 (band 7, thigh row, belt and tee rows, "Why this order"), §4.2, §6.3, §6.4, §9 item 4, §10 F2-3 |
| F3-5 | The new edges were not in the seam check; the front panel's weights outside the pelvis piece's alpha were unstated; a rip cut through both panel and tube drifts apart, so the panel's rip window would show `jb_legs`, which it didn't name | **Panel shape and weights:** below the crotch row the panel's alpha is only the pelvis piece's alpha and the genital envelope, dilated by a seam margin, inside the jeans; the outer thigh there is the tube's alone; every panel vertex copies the pelvis piece's own weights at that point and binds to the same soft triangles (`hip_L`, `hip_R`, `genital`, seat regions), so it never stands over a moved thigh or background. **Rips:** none is cut through the panel; the panel has a hole around each rip that reaches it (the big right-thigh rip, the left almond slit), the rip window dilated by its measured drift margin; the tube keeps its pixels there; the pelvis piece is trimmed inside each hole while the jeans are on; no hole touches the mask or the genital envelope. Each rip is drawn once, by the tube. **Seams:** the panel's lower edge, its hole edges, the thigh switch row (the switched tube's clipped top edge over the panel's denim) and the shoulder clip are in the seam ring and in the pose sweep (step frames, abduction to 45°, adduction to 30°, the lifted thigh to the carry, arm poses, cloth on); those edges carry a 4 px feather and sit on drag-fold ink where the cut can, and a failing edge is moved, never the check. §3.2 (band 7, cloth paragraph), §3.4 (E3 and F4 front panels), §4.2 steps 2 and 3, §6.3 (`weights`, `holes`), §6.4, §9 items 2 and 3 |
| F3-6 | Arm-switch cover lists were incomplete, giving false failures in the 136 new-switch crops: the cuff's `over` was "none" with only its own fingers as contacts; the tee sleeve lacked arm behind the torso | Per switch, by piece id. Cuff: arms crossed (the front forearm, hand pieces and cuff over the back cuff), self-hug (the opposite upper arm and tee sleeve), arm or hand behind the torso (clavicle and torso skin, pelvis skin, genital piece, both thighs' skin and the tally overlay, and the front panel, waistband, fly, belt, loops, both leg tubes, straps, bandeau and tee body), G7 overhead (the head band's pieces); and in `over`, on the right cuff, the left hand and cuff (default slot, hands together). Tee sleeve: both hands and cuffs, the left arm over the right sleeve (default slot), arms crossed (the right forearm, hand and cuff over the left sleeve when the right arm is in front), arm behind the torso (clavicle and torso skin, straps, bandeau, tee body). New contact assertions for arms crossed and self-hug. §3.2 table, §4.2 |
| F3-7 | In §6.3 only `jb_legs_R` carried the thigh switch | Every piece of that leg's band below the switch row carries the same switch, at `waist` sub-z 3.5 + (home sub-z + 1)/100 (3.50 inside panel … 3.57 tube), keeping the band's internal order; the example adds the boot and the thigh skin; the validator refuses a thigh switch on only some of the leg's pieces, or a sub-z that breaks the order. §3.2 thigh row, §6.3, §6.4 |
| F3-8 | BODY_LIFE_SPEC's genital soft piece: check it sits in the pelvis band, carries the explicit-zone mask, and stays inside the front panel's alpha in every state and motion while zipped | Kept and tightened: `genital` in `pelvis` at sub-z 0.5 under the explicit-zone mask (band 4, §4.2, §6.3, §9 item 1); below the crotch row the panel's alpha is built from the genital envelope (all states at the motion caps) and the pelvis alpha, dilated, so the envelope is inside the panel by construction; the panel binds to the `genital` soft triangles; the offsets stay clamped to the envelope (the denim's hold, its §2.10.3, §5.5); no rip hole may touch the envelope; both checks run at every state and at the caps. With the fly open only the V shows it, on a cleared look. §3.2 (cloth paragraph), F3-5 |

### Fix round 4 (should-fix from the passing confirm)

The confirm step on fix round 3 (confirm round 4, DECISIONS FM) passed: no must-fix, seven should-fix items. Every one is applied below, exactly and minimally. The text before this round is `S/canon/WARDROBE_V2.pre_tidy.md`.

| # | Finding | What changed |
|---|---|---|
| F4-1 | Knee-bent tube rips were left out of `onlyIn`: the knee-bent tube (G16) carries the same thigh rips and the right knee hole, so a lifted thigh with the knee bent showing its own skin through the bent tube's rip over the panel would fail a correct composite | `jb_legsBent_*.rip_*` added beside `jb_legs_*.rip_*` in every `onlyIn`: the front panel, fly, leg tube and leg-end rows (§3.2 table) and the `jb_front` and `sock_R` examples (§6.3). §3.2's `cover.contacts` bullet now says "that switched tube's rip windows" means the straight and knee-bent tubes both, as drawn at that pose. §3.2, §6.3 |
| F4-2 | The per-piece leg-end lists named only `jb_legs` (E3a) and `js_legs` (`js_end_in`, F5) at the cut row, so every knee bend in the sweep would fail | E3a names its `jb_legs` tube and knee-bent tube (G16) at the cut row; `js_end_in` and F5 name their `js_legs` tube and knee-bent tube (F8), as the front-half entry already did. §3.2 table (leg-end row) |
| F4-3 | No schema for a conditional plain contact piece, so the crossing leg's thigh and knee–shin skin and tally ("plain while no jeans are on") would have to be listed plain with no condition, passing skin over the other boot outside the rips while jeans are on | A contact entry's `pieces` may hold a conditional plain group `{ids, while}` (tokens as `optNeeds`), counted only while `while` holds; the leg-end row uses `while: {none: [jeans_baggy, jeans_skinny]}`, with `onlyIn` the rips otherwise. The validator accepts the group and refuses one that names a covered segment's skin. §3.2 (`cover.contacts` bullet, validator line, leg-end row), §6.3 (`sock_R` example, `covers`/`cover` bullet) |
| F4-4 | Two allowances were worded as regions ("the left tube where the inner thighs meet at rest"; the left E3c "where the pooled hems meet"), but cover lists are per piece, so they pass the left piece over the right one anywhere, in any pose | Chosen: a plain statement, below the §3.2 table, that both allowances are per piece and are accepted because a right-over-left crossing the thigh switch misses is caught by the contact assertion "a crossed or lifted thigh's switched pieces over the other leg" (§4.2). The allowance covers the left knee-bent tube (G16, F8) too: the right tube's and right knee-bent tube's lists name it beside the left tube. §3.2 (leg tube, leg-end and back-half rows; paragraph below the table) |
| F4-5 | BODY_LIFE_SPEC `pick()` agreed with the bands only if it read the z-switches and the thigh switch's two clipped draws; it must also read the new `split` clip, or a touch on the shoulder picks the upper arm over a strap drawn on top of it | §3.2's cloth paragraph adds the `split` clip (the upper arm's shoulder span in `torso` at sub-z 0.5, under the straps and tee). The same clause is added to BODY_LIFE_SPEC §2.14's `pick()` (copy `rig2/life/BODY_LIFE_SPEC.pre_tidy.md`). §3.2 |
| F4-6 | Inside `armR`/`armL` the tee sleeve (sub-z 1) is over all arm skin (sub-z 0), so a forearm folded in front of its own upper arm (G11 hand to mouth; hand to the same shoulder or neck) drew under its own sleeve, and no check could see it | New z-switch: the folded forearm moves to its arm band's sub-z 2, over its own sleeve, with its span past the elbow left under it (`zSwitch` `except: "ov"`); the hand pieces and cuff already draw over both arm bands. The tee sleeve's cover list names that forearm under the switch, never its `.ov` span. New contact assertion: the forearm over its own tee sleeve in G11 and in hand to the same shoulder. §3.2 (bands 10–11, switch table, tee sleeve row), §4.2, §6.3 (`forearm_R` example, `zSwitch` bullet) |
| F4-7 | The §6.3 `jb_front` `covers` example omitted `tally_L`, which the same entry names under `onlyIn` and §3.2 counts as covered skin | `tally_L` added to the example's `covers`. §6.3 |

---

## 11. For the lead: answered (EZ, FM)

All ten open items were answered by the lead (DECISIONS EZ, 10 Dec). Each answer is applied in the sections named. The re-review adds one new item (11), answered in DECISIONS FM.

1. **Pod cap: answered (EZ).** Raised to **$185 for the whole canon pass** (raised to $215, FM), read against the live Runpod balance before any pod starts (ES 7). No cuts: the cut list is withdrawn and every piece in §3.4 is made. Applied in §0, §3.4 and §9 item 18.
2. **E3b into the front set: answered (EZ).** Yes. E3b (baggy leg ends over the ankle boots) is front-set work, so an ankle boot with the baggy jeans is never held on day one. Applied in §0, §3.4, §3.5 and §9 items 2, 14 and 17.
3. **Sleep framing: answered (EZ).** "Explicit framing" means the explicit zone (genitals, buttocks) uncovered. Asleep and undressed below the waist (no jeans, or fly open), the seated and lying views draw the sheet piece and every other view frames above the hips. A bare chest asleep is not explicit (he's a man with a flat chest): no sheet or framing rule for the chest alone. Applied in §1 item 5, §3.4 (K sheet), §3.7, §6.4 and §9 items 7 and 10.
4. **Migration of v1 "jeans off, briefs on": answered (EZ).** Confirmed as written: baggy jeans on, studded belt buckled, and he is told once in the "came without" line. Applied in §6.1.
5. **Boots off with the hem tucked: answered (EZ).** The planner untucks as part of the boot step, the same way DZ-A unbuckles the belt before the fly opens. It is a real person's step, not an added rule, and it is shown and told as what happened (Underway line, end line, `changesWords`). If the untuck would be held, the boot step is held with the same reason. Applied in §2.3, §3.1, §5.1, §6.4 and §7.1 (one leg tucked and one out is a later style).
6. **The "Lately you've mostly worn" mirror line: answered (EZ).** Kept, plain. Applied in §5.2.
7. **Truncated reviews: answered (EZ).** A full re-review of this revision runs now.
8. **R6 file list: answered (EZ).** Approved: `js/bodies/rig2.js` `art()` returns `layers.all`, and the `TEMP BODY (2D)` manifest line stays on until the new body is on screen. Both merge into ARTICULATION_SPEC §7.2 when this design passes. Applied in §6.2 and §9 item 19.
9. **CANON_PLAN: answered (EZ).** §9 merges into CANON_PLAN when this design passes. Applied in §9's opening line.
10. **Underwear: answered (EZ).** Stays the owner's call (CANON_PLAN L8); nothing here assumes it. Noted in §7.1.
11. **Pod cap against the re-review's additions: answered (FM).** The canon-pass pod cap is raised to **$215** for the whole canon pass, so the whole range fits, idle time included (about $133–213). The owner approved pods ("use em as you need to and add, mod or whatever"). It is still read against the live Runpod balance before any pod starts (ES 7), the watchdog still stops pods at the cap, and the order of work in §3.4 stands. Applied in §0, §3.4 and §9 item 18. The question as it was put: the re-review fixes add about 3–5 pod-hours (the hems' hidden back halves, the G15 feet for every footwear, the later views' hidden spans). The pass is now about 45–72 pod-hours, $121–194 before idle time (about $133–213 with 10% idle), against the $185 cap (raised to $215, FM) (fix round 2 corrected the low end; the top is unchanged). The low and middle of the range fit. Either raise the cap to about $215, or keep $185 and accept that, at the top of the range, the last views in the order of §3.4 (lying, then seated) wait for more money; nothing he can do in the front is held either way. Nothing is cut until the lead answers.
