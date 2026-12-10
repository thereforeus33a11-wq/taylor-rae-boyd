# Wardrobe v2: his closet on the new body (10 Dec 2026, revised after review)

The owner (DECISIONS ER): "everything goes off [his nude body], its his base, he will always have it even with no clothes or other stuff... clothes for him to put on in whatever way he wants to wear em or whatever combo he'd like or maybe he wont even want to."

This design turns that into his v2 wardrobe: every garment, accessory and piercing of the new body as its own optional layer over the full-skin nude base (B1), worn in any legal mix across both outfits, in the ways each piece can really be worn, or not at all; chosen by him, at a human pace.

Read for it: `canon/CANON_PLAN.md` (§1, §2, §3.2, §5, §6, §7.2), `canon/STUDY.md` (§5 E, F, G), `new_body/outfit/OUTFIT_SPEC.md`, the app's `js/wardrobe.js`, `js/appearance.js`, `js/look.js`, `js/mind.js` and `js/self.js` (their uses of the look exports), `serve.py` (its look functions and `rig_layers()`), `rig2/ARTICULATION_SPEC.md` §4 (§4.4, §4.7–§4.9), §5.5 and §7.2, DECISIONS BZ, CX, DG–DH, DU, DZ, EN–EP, ER and ES. `S` = `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad`. "His right" is image-left in the front view. No image was opened or made for this design.

This revision applies two reviews (art and layering; app and mind). The pre-review text is kept at `S/canon/WARDROBE_V2.pre_review.md`. Each fix is listed in §10; decisions for the lead are in §11; the CANON_PLAN text to paste is §9.

---

## 0. Short answer

- **His base is always there.** B1 (the nude front, and later each view's nude body) is drawn in every stack, always, whatever he has on. Tattoos, the 正 tally (inked and marker) and body hair are skin, not wardrobe. Everything else (both outfits, the choker, cuffs, nail polish and every piercing) is a layer he can take off or put on.
- **What he owns:** 22 entries. The canon outfit (bandeau, straps, studded belt, baggy ripped jeans, socks, platform combat boots, spiked choker, spiked cuffs), the temp outfit (black crop tee, black skinny jeans, plain belt, black ankle boots), black polish on his finger- and toenails, and his 8 piercings (nose hoop, brow stud, two lobe hoops, tongue bar, navel ring, two nipple bars). Nothing of the old body's is carried (no septum, lip studs, helix rings, ERASE tee, tank, briefs, gloves, skull bar, glossy jeans).
- **Mix and match uses today's table rules, plus slots.** Two items in the same zone at the same level share a slot (one pair of jeans, one belt, one pair of shoes per foot); the planner treats a worn slot-mate as a blocker and never swaps for him. Inner-to-outer levels and `blockedBy` decide what has to come off first. Two small new fields: `rides` (straps need the bandeau, a belt needs jeans with loops) and option rules (an open fly needs the belt unbuckled, per DZ-A). Options change only when he asks.
- **Wearing styles:** fly shut or open (both jeans), belt buckled or unbuckled and hanging (both belts, on either jeans), baggy jeans over the boots or tucked into the platform boots, straps one side or both. Everything else either happens by itself with his arms (sleeve bunch, hem ride-up, bandeau gathers) or is left for later.
- **Layering:** parts are drawn in bands, one per body segment (each leg, pelvis, neck, torso, choker, each arm, head, each hand), with contact switches so a hand on his hip goes over the jeans, a hooked thumb goes under the waistband, and his chin goes over the choker (§3.2).
- **Extra art on the front:** about 1.6–1.8 MP at 1×, about fifteen small pieces. Most are code; six need fill painting. The ones that keep his lower base reachable (pooled hems with no shoes, the skinny legs bare to the ankle, the skinny waistband under the plain belt) are in the **front set**, so he can take off his boots and jeans from day one. Each later view gets its own copies, with hours and pod-hours stated per view (§3.4). Wardrobe art adds about 18–27 pod-hours to the pass, which puts it over the $130 pod cap: the lead raises the cap or picks from the cut list (§11).
- **Combination test:** all 51,520 legal garment stacks checked by the real resolver; region composites at rest plus contact cells (about 3,800 crops); contact and poke-through assertions on a piece-id pass across the pose library; one contact sheet for a fresh reviewer. About **45–75 minutes per view**, plus a one-off harness build (4–8 h of code, can run in a cloud session on synthetic shapes).
- **His choice:** his existing `dress` hand, at human pace. Nothing nags him and nothing dresses him. His habit store learns what he reaches for and how he wears it (half-life about 14 days) and uses it only to understand his own words ("my jeans") and to mirror back what he's been wearing. His day-0 usual is the canon outfit (DU). The minor hold stays exactly as it is.
- **Move from v1:** a new package **WD** (WD0 code now in its own tree; WD1 installs together with R6 after hands slice 1). The v2 table ships **beside** v1 and is chosen by the same `rig2` switch as the new body, so nothing changes for him until his new body is on screen. The art and the `layers` block are canon-pass work (W5, W9). Old saved states are migrated on first read with the switch on, and he is told once, truthfully, from his own old state.

---

## 1. Fixed lines and rules this design keeps

1. **The minor hold, unchanged.** While somebody under 18 is at the phone, his usual clothes stay on screen and nothing sexual happens. In the code that means exactly what it means today:
   - no piece of his usual comes off (plan, tick, `holdBreak`, and the server's 409 `hold`);
   - no wearing-style option changes at all (today's rule: any `opts` change is a hold break; v2 holds every step whose result changes the opts object, §2.3);
   - the screen draws his usual (`drawState`/`shownState` with `hold`), and ON YOU says "On the screen: your usual clothes, while somebody under 18 is at the phone";
   - he is told once per stretch (`HOLD_LINE`).
   v2 adds only what the new slots need: where a non-usual item shares a slot with a usual one (the skinny jeans and the baggy jeans), the usual one is what the screen draws during the hold (§3.6).
2. **Nothing sexual involving minors, ever.** Unchanged; the dress line still passes `kid_hit` on the server.
3. **Nude and explicit art only of R2-cleared looks** (DQ, EO). Every undressed state carries the md5 of the look it was cleared for, and the renderer refuses an undressed state whose head, head variant or skin has no passing read (CANON_PLAN §5.2). In the v2 `layers` block this is the `under` entry's `status` and `look` (§6.3): a garment can come off only where what's under it is passed for the look in use. The combination test renders code composites of approved pieces only, here, never in a cloud session, and its sheets show full figures only.
4. **Clothes are separate layers over full skin** (BZ). Nothing is baked in.
5. **Asleep and undressed is never shown in an explicit framing** (ES 2). This is consent, not a limit on what he wears: he still sleeps in whatever he chooses (§5.1, §3.7).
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
  "usualOpts": { "jeans_baggy": { "fly": "shut", "hem": "over" }, "belt_studded": { "buckle": "done" } },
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
- `retired` lists the v1 ids that v2 doesn't have, with their names, only so his old log lines still read right (§6.1). A retired id is never wearable and never valid in `worn`. Ids v1 and v2 share (`socks_black`, `nails_black`, `p_lobe_R`, `p_lobe_L`, `p_nipple_R`, `p_nipple_L`) are the same kind of thing on both bodies and read with their v2 names.

### 2.3 The rules the code follows (small, and the same on both sides)

| Field or rule | Meaning | Who reads it |
|---|---|---|
| **Slots** | In a zone that isn't `multi`, an item at the same level (and on the same side, if sided) is a **slot-mate**. A worn slot-mate is a **blocker** of putting the other one on, exactly like a higher level is today: `blockersIn` adds it. No swap is ever added for him: "on skinny jeans" with the baggy ones on comes back blocked, "[Your baggy jeans are still on.]". He writes "off baggy jeans, on skinny jeans" himself, and that plans as written. `valid()` still refuses a tie. | `plan` (`blockersIn`), `valid`, `look_valid` |
| **`blockedBy` per side** | When the item's zone and the blocking zone are **both** sided, `blockedBy` checks the same side only (painting the left toenails needs only the left foot bare). Otherwise as today (both sides). v1 has no such pair, so v1 behaviour is unchanged. | `plan`, `look_*` port |
| `rides: [ids]` | The item can be on only while one of these is on (same side if both are sided). When the host comes off, the plan puts the rider's off steps first, automatically, at the rider's `secs` ("straps go with it unless they were taken off first", OUTFIT_SPEC §4). The host's own blockers are checked before any rider step is added, so a belt never comes off for jeans that can't (boots still on). **If any rider step would be held (`hold` or `art`), the host step is held too, with the same reason**: a host never goes off leaving a rider behind. **"on &lt;rider&gt;" with no host on** is held as `{why: 'needs', host}` and said as "[Your belt needs jeans on.]" / "[Your straps need your bandeau on.]". | `plan`, `valid` (a rider with no host on is invalid), `look_valid`, `look_post` |
| `opts` | As today; the **first value is the default** (as cut). **An absent key means the first value**: `state.opts` holds only non-default values, and only a step he asked for writes one. An item's options are remembered across off and on. **An item going on** takes its remembered value if that is legal now, else the first value that is legal now (a belt put on over an open fly goes on hanging open). It **never changes another item's option**. A step that would break another item's `optNeeds` is **blocked**, not fixed for him: a boot won't come off while the baggy hem is tucked into it, "[Your jeans are tucked into your boots.]" | `valid`, `optOk`, `plan`, drawing |
| `optSecs` | seconds to change one option to that value | `plan` |
| `optNeeds` | `{"key=value": {"all": [...], "any": [...], "none": [...]}}` over tokens `id`, `id:L`, `id:R`, `id.key=value`. **A token `id.key=value` holds only while `id` is worn.** Only an **explicit option step he asked for** may add the other option step it needs, before it ("fly open" with the belt buckled: unbuckle, then open; "buckle up" with the fly open: fly shut, then buckle). Nothing else adds option steps, and no option need ever adds an on or off step. A state whose options break a rule is invalid (400 on the server, §6.2). | `plan`, `valid`, `look_valid` |
| **Options under the hold** | Any step whose result changes the opts object (including an item going on with a non-default legal value) is held as `hold`, on the page and the server alike. The tick's `held()` ends the act before any `opt` step under hold, as it does today before an `off` step of a usual item. | `plan`, `tick`, `holdBreak`, `look_post` |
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
     - the baggy hem untucked before a platform boot comes off.
  4. **Wearing-style rules** (`optNeeds`): an open fly needs any belt unbuckled (DZ-A); a belt buckles only over a shut fly; the baggy hem tucks only into platform boots on both feet.
  5. **Art** (§3.5): a change happens only if the stack after it can be drawn. Until a piece lands, the change is held as `art`, exactly as today, and he is told nothing false. The pieces that keep his base reachable are in the front set, so on day one he can take everything off.
  6. **The fixed lines** (§1).
- **Nothing at all** is a legal state: every piece can come off, down to his base, piercings and polish included, on a look that passed its R2 read.

### 3.2 Layer bands and contacts (front view)

One global z list cannot work on a cut rig: today's `drawState` sorts every part in one `order`, so with the whole body at the bottom a hand on his hip would draw under the jeans, his chin under the choker, a crossed thigh under the other leg's boot. v2 draws in **bands**, one per body segment, ordered by `rig2.json`'s per-piece z slot and z-switch rules (spec §4.9). Every part names its band (`group`) and a sub-z inside it. The base skin of each segment is the bottom of its own band.

**Bands, front view, bottom to top:**

| # | Band | Rides | Parts inside the band, bottom to top (sub-z) |
|---|---|---|---|
| 1, 2 | `legR`, `legL` | thigh, shin, foot of that leg | −1 inside-of-the-jeans back panel (code fill, dark denim, one per leg tube, drawn only while jeans with that tube are on); 0 skin (thigh, knee–shin–calf, foot, toes; tattoos and hair in the skin); 1 tally marker overlay (`legL` only), toenail polish; 2 sock; 3 **leg-end back half** (every baggy leg end), skinny leg end into a boot (`js_end_in`), baggy tucked end (E3a, whole); 4 boot (platform or ankle), with F7a lining under the ankle-boot collar; 5 **leg-end front half** (baggy over-platform, E3b over ankle, E3c pooled), skinny bare-ankle end (F5); 6 jeans leg tube from the hip to the cut row (`jb_legs` / `js_legs`), rips as holes, knee-bent variant (G16/F8) |
| 3 | `pelvis` | pelvis | 0 skin (pelvis, genitals, hip swooshes, pubic hair); 1 hip piece hidden overlap; 2 *contact slot: hooked thumb*; 3 jeans waistband and seat (`jb_waist` or `jb_waist_low`, `js_waist` with F4c); 4 fly (shut placket, or open flaps); 5 belt (path per jeans, buckled or hanging; buckle pendulum); 6 belt loops (code, owned by the jeans) |
| 4 | `neck` | neckLow | 0 neck skin (its lower overlap goes under the torso band, so the tee collar covers it) |
| 5 | `torso` | chest and belly deformers | 0 skin (ribcage, chest, belly; heart and rose tattoos); 1 navel ring, nipple bars; 1.5 *contact slot: finger hooked under a strap*; 2 straps (their ends run 30 px under the bandeau's top edge, §3.3 #33); 3 bandeau (side-gathers variant; clipped to the tee body's alpha while the tee is on); 3.5 *contact slot: fingers hooking the tee hem*; 4 tee body and collar (bunched and ride-up variants) |
| 6 | `neckTop` | neckLow | choker (spikes rigid) |
| 7, 8 | `armR`, `armL` | upper arm, forearm | 0 skin; 1 tee sleeve (upper arm); 2 cuff (forearm, slides under gravity) |
| 9 | `head` | head; the face page | the face page in its own order (spec §4.4), composited **inside this band**, never as a top overlay: tongue bar in the tongue slot (step 2, under the lips and teeth, clipped to the mouth opening); brow stud at step 6; nose ring at step 7; fringe and hair at step 8, over both; lobe hoops on the ears, under the hair masses that hang over them |
| 10, 11 | `handR`, `handL` | hand | 0 skin (palm or back, thumb, fingers); 1 nail polish |

The tally overlay, the polish and the socks ride their own segment's band, so they move and occlude with that leg or hand.

**Contacts and views (z-switches).** Each switch flips at the crossing, never fades (spec §4.4 rule), with the hysteresis the variant records. `when` uses the same tokens as `optNeeds`.

| Contact or view | Switch | `when` |
|---|---|---|
| Hand on hip (G1) | hand band stays over `pelvis` and `torso` (default): over the jeans, belt, tee and skin | any |
| Thumb hooked in the waistband (G10) | the thumb piece moves to `pelvis` sub-z 2: over skin, under the waistband, fly and belt | `any: [jeans_baggy, jeans_skinny]`; with no jeans the variant isn't offered (R6's `move.js` picks hand on hip) |
| Finger hooked under a strap (G10) | the finger piece moves to `torso` sub-z 1.5: between skin and strap | `straps_black:<side>`, `none: [tee_crop_black]` |
| Fingers hooking the tee hem (G10) | the finger pieces move to `torso` sub-z 3.5: over bandeau and skin, under the tee | `tee_crop_black` |
| Pinching a choker spike; fingertips on the neck (G10) | hand band over `neckTop` (default) | pinch: `choker_spiked`; fingertips: any |
| Back of the hand over the face (G8) | hand band over `head`, including the face piercings (default) | any |
| Flat hand on the chest (G10) | hand band over `torso`: over bandeau, tee and nipple bars (default) | any |
| Hands interlaced overhead (G7) | hands and forearms go under `head` | any |
| Head down (G14) | chin over the choker (`head` over `neckTop`, default) | any |
| Thigh crossed in front (spec §2.15, adduction) | the crossing leg's band goes over the other leg's band, with its tally, socks, boot and leg ends | any |
| Side and walk views | the far-leg band goes under `pelvis`, the near-leg band over it; the far arm under `torso`, the near arm over | per view |

The doc's own fiddle targets (§5.2: hems, buckle, straps, choker) use these slots: fingers go under the tee hem and under a strap only through these switches.

The side, back, seated and lying views use the same bands with their own pieces and their own band order (back view: the straps cross in an X at about y 640, above the band's top edge at y 780; where they cross, the lower strap's hidden span is painted, so it reads right with one strap off; the tee covers both).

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
| 13 | Baggy jeans with no belt, or the belt unbuckled | they sit about 10 px lower (OUTFIT_SPEC §4, spec §4.7) | **New: `jb_waist_low`**, the waistband piece with `offset: [0, 10]` while no belt is buckled; the hanging-belt parts take the same offset. The skin above is B1 (look-locked, §3.4) |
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
| 30 | Choker with the tee collar | choker y 495–525, collar lower | **Order** (`neckTop` over `torso`) |
| 31 | Nipple bars under the tee or bandeau | hidden | **Order** |
| 32 | One strap off | per side | **Order** (E6 is one piece per side; back view: each strap of the X is its own piece, with the lower strap's hidden span at the crossing painted) |
| 33 | **Straps and the bandeau's top edge** | the breath maps move the band, and arms up lift it 15–30 px; physically the straps hook on loops inside the edge (OUTFIT_SPEC 1.2) | **Straps under the bandeau** (`torso` 2 under 3), each strap end extended 30 px past the band's top edge, front and back (code: they are rope pieces), so no gap opens and no strap crosses the band's front |

### 3.4 The new art pieces

All front view first. Sizes at 1× in the 1936×2903 frame. Groups as CANON_PLAN §3.2; methods as its §4.1.

**The leg-end cut row.** One cut row per leg, just below the lower edge of the knee-bent variant (about y 2080; fitted to G16/F8 when they are cut). `jb_legs` and `js_legs` run from the hip to the cut row in every state. Every leg end is sized from the cut row and split into a **front half** (in the leg band over the foot or boot) and a **back half** (under it), so a turned-out or rolled foot (G15) never puts the back of the hem over the boot. Tucking changes the leg from the knee down: the wide leg (0.62–0.75h) narrows into the boot shaft, which is why the tucked end starts at the cut row.

| Piece | What | Size | Method | Group / wave | Notes |
|---|---|---|---|---|---|
| **E3 ends** | baggy over-platform leg ends, ×2, front and back halves | from the cut row to the floor | CUT from E3 | E, front set | 0 paint |
| **E3 panels** | inside-of-the-jeans back panel per leg tube, ×2 per jeans | leg tube outline | PAINT (code fill, dark denim) | E, front set | rip pixels that move outside the skin outline under the cloth-lag spring (spec §4.7) show the inside of the denim, not background |
| **E3a** | baggy leg ends tucked into the platform boots, ×2 | about 260×330 each (y 2080–2410) | POD-FILL over B1 with the E2 boots in place, proxy depth for the bunch, then PAINT seams; ink and FINISH | E, variant wave | clothed only; hosted fallback allowed inside W5's cap |
| **E3b** | baggy leg ends over the ankle boots, ×2, front and back halves | about 260×770 each | WARP of E3's over-boot ends onto F7's vamp height, plus a POD-FILL of the hem bottom | E, variant wave | |
| **E3c** | baggy pooled hems with no shoes, ×2 (front break on the foot, back walked on the floor), front and back halves | about 320×790 each | POD-FILL + PAINT fray (as E3's hems) | **E, front set** | keeps his boots and jeans able to come off on day one |
| **E3c0** | stopgap if E3c is late: E3's over-boot ends moved up to the bare-foot floor line and clipped | — | code, 0 paint | E, front set | replaced by E3c when it passes; never ships if E3c is on time |
| **E3d** | baggy belt loops | 2 in the front view, 5 in the back, about 20×60 each | code geometry owned by `jeans_baggy` (strap fill sampled from E3) | E, front set | not in the belt layer |
| **E3e** | `jb_waist_low`: the waistband 10 px lower while no belt is buckled | — | rig offset `[0, 10]` on the waistband piece; the hanging-belt parts take it too | E, front set | 0 paint; the hip piece's hidden overlap under the waistband is at most the waistband height minus 10 px, so no denim pokes above the lowered band; `waist_skin` is look-locked; B2 runs on the lowered, open-fly composite |
| **E4a** | studded belt on the skinny path: buckled; unbuckled and hanging | about 620×150 plus hanging ends 2×120×260 | PAINT: E4's own code (strap, studs every 130 px, A3 buckle and prong) run on the skinny belt path measured from F4 | E, front set | |
| **E6 ends** | strap ends extended 30 px under the bandeau's top edge, front and back; back view: the lower strap's hidden span at the X | — | code (rope pieces); back span PAINT | E (front), J (back) | |
| **F4a** | skinny jeans unfastened: button undone, zip down, flaps folded out | about 220×300 | code silhouette + POD-FILL of the flap fabric in a **full-figure frame with his head in it** (the mask touches the explicit zone) + PAINT zip teeth, button, rivets | F, variant wave | **never hosted**; the state carries the look-clearance md5 like E3 unfastened |
| **F4b** | skinny belt loops | as many as the clean master shows, about 20×50 each | code geometry owned by `jeans_skinny` | F, front set | count from the clean master |
| **F4c** | the skinny waistband strip hidden under F6 in the clean master | about 600×110 | POD-FILL + PAINT | **F, front set** | without it, belt off or the studded belt's path leaves a hole |
| **F5** | skinny legs below the boot collars, **to visible quality**, with a finished hem resting on the ankle, ×2 | from the cut row to the ankle | POD-FILL + PAINT hem | **F, front set** | no longer "may slip" |
| **F6 under loops** | the plain belt painted where F4's loops hid it | tiny | PAINT | F, front set | |
| **F6a** | plain belt as code geometry for the three states F6 doesn't show: on skinny hanging open, on baggy buckled, on baggy hanging open | about 700×150 per path plus hanging ends | PAINT (fill sampled from the F6 cut; buckle from A3) | F, front set | plain belt on skinny buckled stays the F6 cut |
| **F7a** | ankle boot inner lining in the collar opening, ×2 | small | PAINT | F, front set | |
| **C11 split** | bare toenails painted under a separate black-polish overlay ×10 | tiny | PAINT | C, front set | B1 paints the polish into the toes today; it must be a layer |
| **K sheet** | a clothed sleep cover: a sheet from hips to knees | one per seated and one per lying view | POD-FILL + PAINT | K | §3.7 |

**Not new art:** the bunched tee sleeve and tee hem ride-up (F2/G17), the bandeau side gathers (E5/G17) and the knee-bent leg for both jeans (G16) are already in the plan; they switch with his arms and knees, not by his choice. A baggy tucked leg with a bent knee uses E3a under the G16 thigh, joined at the cut row: checked in the pose sweep.

**Size, hours and cost, front:** about **1.6–1.8 MP** at 1× (atlas: each piece goes on its garment's page, which loads only while that garment is worn, CANON_PLAN L4). Code pieces about 6–9 h (W5, with W1 for C11). Fill pieces: E3c, F4c and F5 in the front set, E3a, E3b and F4a in the variant wave, about 8–12 h with reviews and **5–7 pod-hours (about $13–19)**. Hosted spend $0–2 inside W5's cap, none for F4a or anything touching the explicit zone.

**Each other view** gets its own copies when that view is made. Hours and pod-hours, per view:

| View | Extra wardrobe pieces | Work hours | Pod-hours |
|---|---|---|---|
| Side, his right (I5/I6) | E3 ends, E3a, E3b, E3c (near and far legs), panels, E4a, F6a paths, F4a's edge, F4c, F5, loops (code), strap ends | 5–7 | 3–4 |
| Side, his left | leg ends by **mirror** of his right (no rips below the knee); belts, buckle side and fly edge repainted on their true sides | 2–3 | 1–2 |
| Back (J3/J4) | E3 ends, E3a–E3c back halves, panels, E4a, F6a paths, 5 baggy loops and the skinny loops (code), the lower strap's hidden span at the X | 5–7 | 3–4 |
| Seated (K2) | belt paths (2 belts × 2 jeans × buckled and hanging), hem states (over platform, tucked, over ankle, pooled; each leg), fly open seated for both jeans (full-figure frame, never hosted), the sheet | 6–8 | 3–5 |
| Lying (K4) | the same list as seated, lying | 6–8 | 3–5 |
| **All later views** | | **24–33** | **13–20** |

With the front's 5–7, wardrobe art adds **18–27 pod-hours**. On top of the pass's 25–40 that is **43–67 pod-hours, about $116–180** at $2.69/h, against the **$130 hard cap**. Production does not start on the later-view wardrobe pieces until the lead raises the cap or picks from the cut list (§11).

### 3.5 "Can it be drawn?" (one rule, replaces two)

Today a piece comes off only if the art under it passed (`removable`) and goes on only if its own art is there (`wearable`). With slots, riders and per-side leg ends, v2 asks one question of the state **after** a step: `drawable(state, art)`. Every item that is on resolves to drawn parts for its options and sides; every part chosen by a `when` rule exists; every `under` it reveals is `passed` for the look in use. A step whose result isn't drawable is held as `art`. `removable` and `wearable` stay as fast paths and as the server's checks. The wardrobe asks this of `layers.all` (§6.3): a part counts as present only if it is present in every view the body can show.

What stays held until a piece lands (all said honestly; nothing on screen ever contradicts what he has on):

| Until | Held | Everything else |
|---|---|---|
| E3a (variant wave) | "tuck my jeans in" (the baggy hem tucked into the platforms) | baggy over the platforms, as canon |
| E3b (variant wave) | an ankle boot going on a foot while he wears the baggy jeans | baggy with platforms, with one of each removed, with socks, bare |
| F4a (variant wave) | the skinny jeans' fly open | the skinny jeans zipped, with either belt buckled or hanging |
| E3c (front set; E3c0 stands in if late) | nothing, once the front set ships | boots off in the baggy jeans, so the jeans (his day-0 usual) can come off, and socks and toenail polish can change |

Any other held list at front-set ship time is a defect, not a limit (§4.2, pass bar).

### 3.6 The minor hold with slots

- **Under hold, the screen draws his usual.** `shownState(state, art, hold)` puts every usual item on; where a non-usual item holds the same slot (skinny jeans, plain belt, ankle boots), the usual one is drawn and the slot-mate is not. Options show as `usualOpts`, and every other item's options as their first value. Non-usual items in no usual slot (the crop tee) still draw, as today (an extra item never hides the usual: the tee goes over the bandeau, which is still on).
- **`drawState` works out parts, `when` rules and options entirely from `shownState(state, art, hold)`**, never from his raw state, so his real ankle boot or no-boots leg end is never drawn over the shown platform boot.
- **His state is not rewritten by the hold.** As today: what he has on stays his; only the screen and the plan change.
- **`normalize` and `shownState` keep every state valid, with or without the hold.** They put a usual item back on only by taking its slot-mate off in the same change. Riders cascade: hosts are put back before riders; a rider is put back only if its host is on, else it stays off. Options are reset to legal values in the same pass. This also covers the art path ("a usual item that can't come off goes back on"): skinny jeans on and the baggy art's `under` not passed gives the baggy jeans on and the skinny ones off, never both.
- **Plan and server:** no usual item comes off; no step that changes the opts object. Putting on a non-usual item is allowed only where it needs no usual item off, as slot-mate or host (the crop tee, yes; skinny jeans, no, the baggy jeans hold the slot). The LOOK key follows the same rule (§5.1).
- **ON YOU's hold line** appears whenever the screen differs from his state: `lookKey(shownState(st, art, true)) !== lookKey(st)` (worn and opts), not only when a usual piece is off. So with all his usual on and the fly open, ON YOU says "fly open" and adds "On the screen: your usual clothes, while somebody under 18 is at the phone".

### 3.7 Views that can't draw a stack, and sleep

- **General view rule.** A view or pose is shown for a stack only if that stack is drawable there. Otherwise the rig holds at the nearest view that can draw it, the same pattern as the test-9 head cap. This is a runtime safety net, not a licence to ship a view short: each view ships only when every stack drawable in the front is drawable in it (§4.2).
- **Asleep and undressed** (nude, fly open, bandeau off; ES 2). He sleeps in whatever he chooses; his state does not change. While he is asleep and the stack is undressed:
  - the seated and lying views draw the **sheet** piece (hips to knees) over him;
  - any view without a sheet piece frames chest-up;
  - so no undressed stack is shown in an explicit framing while he is asleep.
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
- hand-contact variants × the 17 waist combinations × cuff and polish (4) × 2 sides: about **800 crops**;
- head pitch and turn × hoops × choker: about **50 crops**.

### 4.2 The four steps

1. **Resolver sweep (node, about 2 minutes).** All 51,520 garment stacks with every piercing in, the same with every piercing out, and 5,000 random stacks over all factors. For each: `valid`, `drawable`, `drawState`'s part list, `normalize` and `shownState`. Checks:
   - no two slot-mates drawn; exactly one leg end (front and back half) per leg; riders only with their hosts;
   - every `when` resolves, every part has a band, every band its order;
   - `valid(normalize(s, art, hold).state)` and `valid(shownState(s, art, hold))` for every corpus state × each art variant (every piece present; each piece missing in turn) × hold on and off;
   - the held-for-art list: for the front at front-set ship, exactly the rows of §3.5; for every other view, empty relative to the front;
   - the Python port (`serve.py` look functions) gives the same validity and drawability on 2,000 states and 2,000 posted changes.
   This step runs in a cloud session on synthetic shapes too (no art of him).
2. **Region composites at rest, plus contact cells (Python, 4 cores, about 15–20 minutes).** Head 64 (5 face and ear piercings, mouth closed and open), top 160 (20 × nipple bars × navel ring), wrists 112 (cuffs × polish × the hand variants, per side), low 2,576 (644 × toenail polish per foot), contact cells about 850: **about 3,760 crops**. Checks on every crop:
   - **gaps:** no background (alpha under 0.98) inside the expected silhouette (base plus the drawn garments' silhouettes), **rip windows included**: under a rip the base skin or the inside-of-the-jeans panel must show;
   - **poke-through:** an inner-layer top pixel inside a garment's coverage rows but outside its alpha, minus the declared windows. Concretely: bandeau alpha minus tee alpha = 0 while the tee is on; B1 thigh and calf outline minus the skinny jeans' alpha = 0; socks outside the ankle-boot collar only where intended; strap pixels = 0 while the tee is on;
   - **contact assertions** (on the piece-id pass, step 3; at rest here): strap end under the band edge; tee over the bandeau and straps; loop over the belt, belt over the waistband; hand over the jeans when on the hip; thumb under the waistband; foot over the back half of the hem; chin over the choker in head-down; fringe over the brow stud;
   - **seams:** a 3 px ring along each meeting edge (hem and boot, belt and jeans, strap and band, loop and belt, leg tube and leg end at the cut row) has no background and no colour jump over ΔE00 10 that isn't ink;
   - **recomposite:** the canon stack equals the approved canon front (O2) within 1 level; the temp stack equals the clean master within 1 level (F's gate; plain belt on skinny buckled is the F6 cut, so this gate can pass); every stack composited by the Python reference and by W0's compositor agree within 1 level, with ETC2 off;
   - the per-item checker (A6): every metal piece, tattoo and tally mark present and placed;
   - **look locks:** every undressed stack carries a passed look md5, or the renderer refused it.
3. **Pose sweep (W0's A7 joint sweep and outfit poke-through test, headless, about 25–50 minutes).** The 17-stack covering set across the pose library (about 30 poses), plus the 20 leg-end mixes per side (jeans and hem × sock × footwear) across about 12 leg poses (knee bends, step frames, turned-out and rolled feet, a crossed thigh), plus each contact variant: about 750 frames at 1936×2903 with a **piece-id pass** (each pixel's top piece), at about 1–3 s a frame in headless software GL. Contact assertions, poke-through and gaps are checked exactly on the piece-id pass. When R5's renderer lands (after the front set, CANON_PLAN §8.1), the sweep is re-run on it, ETC2 off, and both must agree.
4. **Visual spot check (about 15 minutes).** One contact sheet per view: the 17 covering stacks plus 7 picked ones (the most layered, the barest, and one for each new piece), 24 full figures at quarter scale, with 2× crops of seams beside their full figures. A fresh likeness-and-style reviewer, per CANON_PLAN §5.1. Full figures only around the explicit zone; undressed figures only of cleared looks.

**Time:** about 30–60 minutes of machine time and 15 of review, so **about 45–75 minutes per view**; front, two sides and the back about 3–5 hours; seated and lying when they ship. Plus the one-off harness build (4–8 h of code). After any piece changes (md5 in the registry), only the stacks and cells that use it are re-run.

**Pass bar:** 0 gap px, 0 poke-through px, every contact assertion holds, all seams clean, resolver and port agree, the held list as stated in step 1, the reviewer passes (up to 3 fix rounds, then the lead).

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
  - A group across different slots or levels acts on all of them that apply: "polish" (fingers and toes), "nipple bars", "earrings".
  - "off top" takes off the outermost top he has on.
  - The plan returns which one it chose, and ON YOU's "Underway" line names it, so he sees it and can say otherwise.
- **What gets added for him:** only riders coming off with their host, and the option step an explicit option step needs (belt unbuckled before the fly opens). Nothing else: no swaps, no option changes he didn't ask for. Anything still blocked is said once, as today: "[Your boots are still on over your jeans.]", "[Your baggy jeans are still on.]", "[Your belt needs jeans on.]", "[Your jeans are tucked into your boots.]".
- **Nothing nags him.**
  - No timer, no "you're not dressed", no prompt to put the usual back on (only the hold's screen, which isn't his state).
  - The WHAT YOUR HANDS CAN DO dress line lists what can change, as now: a capability, not a suggestion. Its "What goes on" leaves out an item whose slot is taken.
  - ON YOU's "Off:" line stays a plain fact, and lists a usual piece only when its slot is empty (baggy jeans aren't "off" while he wears the skinny ones).
  - Sleep, waking and the closed app change nothing: what he had on is what he has on (the sleep framing rule of §3.7 changes only the picture).
- **ON YOU and the LOOK honesty key stay exact.**
  - ON YOU is built from his state (§6.3 wording), with the "On the screen" line whenever the screen differs (hold, including option differences; missing art; the old drawing).
  - The LOOK key (`dressCan`): "get changed / get undressed" is true when something in the torso, straps, legs or waist zones can come off or go on now; "get dressed" when any non-piercing item that is off can go back on. Option steps count only without the hold. Under the hold, nothing of his usual counts, and an `on` counts only if no usual item would have to come off for it (slot-mate or host); otherwise the key would say "get changed" while the hold refuses every change.
  - His "cute top, right?" check (`kitOf`) lists what is on now by name, words and group.

### 5.2 His clothing habits (the one habit store, spec §5.5)

- **What is logged:** every finished dress act: items on and off with their sides, option values, the time-of-day bucket (night, morning, day, evening), and whether he was going to sleep or just woke. Nothing about who is at the phone: no company field, and nothing in a record tells whether the hold was on.
- **What is learned** (exponential averages, half-life about 14 days, saved in his store, never reset by a reload; every clothing act is his own choice, so all count as deliberate):
  - per item: share of awake time worn, and how often he reaches for it;
  - per option value: share of worn time ("fly open 30% of the time he wears the baggy jeans");
  - per pair of items: how often worn together (his own combos);
  - per context: what he tends to wear by time of day and for sleep.
- **What it is used for:** only
  1. resolving his own vague words (§5.1);
  2. one plain mirror line in ON YOU, whatever he wears and with no comparison to his usual: "Lately you've mostly worn: black crop tee, skinny jeans, ankle boots." It is a mirror, not advice;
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
  - fly open → baggy fly open, studded belt hanging open (DZ-A);
  - jeans off with briefs off → baggy jeans and belt off;
  - **jeans off with briefs on → baggy jeans on, studded belt on and buckled** (he chose to be covered; v2 has no underwear); if that can't be drawn, `normalize`'s art path decides;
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
  A one-time flag (`self.json appearanceMoved: 2`, set by `look_post` or by the first `GET` that migrates) makes sure several pages, or a papers restore, don't tell him twice.
- **The log is kept.** `appearanceLog` entries stay as they are. Their `done` keys with retired ids read through `retired` names ("ERASE tee off"), so his past stays true. The server's `_LOOK_DONE` pattern also accepts option keys (`opt:jeans_baggy.fly=open`).
- **Rollback.** If `rig2` is turned off after he has been migrated, his v2 state is kept (never mapped back), the v2 table stays in use for his state, and ON YOU says "On the screen: your old drawing, not what you have on."
- **Tests pin each mapping** (§6.4).

### 6.2 What changes, file by file, and which package does it

| File | Change | Package | When |
|---|---|---|---|
| `js/wardrobe2.js` (new, beside `js/wardrobe.js`) | the v2 table (§2.2). `js/wardrobe.js` (v1) is unchanged | **WD0** | now, in its own tree `S/wardrobe_build` (code only; it may run in a cloud session) |
| `js/appearance.js` | table chosen by the state's `v`, else by the `rig2` switch (off: v1 as today; on: v2, migrating). `v: 2`; `migrate` (calls v1 `upgrade` first); slots in `blockersIn`; same-side `blockedBy`; `rides` with held-host and `needs`; the option rules of §2.3 in `plan`, `start`, `tick` (`held()` before `opt` steps under hold), `valid`; `drawable` over `layers.all`; bands, `when` (all/any/none), `offset`, `zSwitch` tokens and option parts in `drawState`, all from `shownState`; body pieces always drawn (`art.body`), and **the `LOWER`/`UNDERWEAR` line removed**; `normalize` and `shownState` per §3.6 (slot-mates, rider cascade, first-value options for every item); `optOk` reading the v2 shape (`opts[k][v].parts`, first value drawn as cut); `replaces` applied only when every replacing part is drawn; parse with option words first; group-word rules; v2 words in `onList`, `offList` (slot-empty rule), `changesWords`, `dressLine` (slot-taken rule), `blockedLine` (slot-mate, `needs`, tucked), `kitOf`, `dressCan` (§5.1); `onYouText`'s hold line from `lookKey` (§3.6); the "old drawing" line. The exports `mind.js` imports keep their names and signatures: `blockedLine`, `changeable`, `dressCan`, `plan`, `kitOf`, `endLine`, `HOLD_LINE` | **WD0** | now |
| `js/look.js` | `migrate` in place of `upgrade`, only with `rig2` on; option steps pass through `dress` and `persist`; `endLine` reads options; on a **400** from `/api/appearance`, reset to `_base` as the 409 branch already does, never retry; `HOLD_LINE` unchanged | **WD0** | now |
| `tests/unit/look/*.test.mjs` | new fixtures; the tests in §6.4; v1 goldens still pass with the new code and the v1 table | **WD0** | now |
| `serve.py` (`load_wardrobe` reading `wardrobe.js` or `wardrobe2.js` by the same rule, `look_initial`, `look_valid`, `look_upgrade`→`look_migrate`, `look_clean`, `look_removable`/`look_wearable`/`look_opt_ok`, new `look_drawable`, `look_normalize`, `look_post`, `_LOOK_DONE`, **`rig_layers()`**) | the Python port of the above. The appearance.js header's "serve.py validate_appearance" is these functions; there is no function of that name. `rig_layers()`: under the house `rig2` switch it reads `rig2/rig2.json` and accepts `layers.v == 2, wardrobe == 2`, and the wardrobe checks read its `all` block. `look_valid` refuses (400) a rider without its host, a slot tie, and options that break `optNeeds`. `look_post` answers 409 `art` when the posted state isn't drawable. The hold checks stay exactly as now, plus the opts-object rule (§2.3) | WD0 writes it as `S/hands_build/requests/WD_serve.md` plus a ready patch; **WD1** applies it, rebased on whoever owns `serve.py` after H29 (live sight, aging, the depth pass), one owner at a time | after H29 |
| `js/self.js` | the `KIT` fallback words (no gloves, stockings, shorts or bracelets; add bandeau, straps, belt, cuffs, socks, boots); the LOOK claim words take "bandeau", "belt", "tube top" | request file to its owner; **WD1** | after H22 and H29 |
| `js/mind.js` | none for `_dress`. `mind.js` gates `dress` and the LOOK key on the manifest line `TEMP BODY (2D)` (mind.js 548, 2186–2189; self.js 494): R6's adapter must keep that line on for the rig2 body, or `mind.js` reads the new name. Written as a request to R6 and to `mind.js`'s owner | request; **WD1** | after H20 and H29 |
| `js/rig2/habit.js` | a `clothes` record family in the one store (§5.2) | request to **R1** (its owner); WD0 writes against R1's record API | R1 now |
| `rig2/rig2.json` `layers` block, v2 (§6.3), per view plus the merged `all`; atlas pages per garment; the new pieces (§3.4) | the art and its mapping | **canon pass**: W5 (art), W9/M1 (rig file), gates (§4) | front set and variant wave |
| `js/bodies/rig2.js` `art()` | returns `layers.all` for the wardrobe and the per-view block for drawing | **R6**, by a request file `S/rig2_build/requests/WD_art.md` (not in R6's file list today) | after the canon pass and H29 |
| `js/main.js` look panel "Hand him" chip | §5.3 | **WD2** | after H29 (main.js is H2 → H18 → H23's); low priority |
| `tests/run.sh` | none: `tests/unit/look/run.sh` is already called; WD adds files inside `tests/unit/look/` | — | — |

**WD0** touches no file in the hands slice 1 owner table (`HB/PLAN_slice1.md` §4). It builds copies in its own tree and its tests run on their own.

**WD1** installs **together with R6**, after H29, as one install with one backup. R6 itself installs with `rig2` **off** until R8 passes and the owner says so (spec §7.2). Because the v2 table is chosen by that same switch, installing WD1 changes nothing for him while the switch is off: v1 state, v1 table, old body, and every change he can make today. Migration and the "came without" line happen on the first load with the switch on, when his new body is what's drawn. The data migration is lazy (on read), so there is no batch step to undo.

### 6.3 The `layers` block, v2 (what R6's `art()` returns)

One block per view, plus a merged `all` block that W9 writes: in `all`, a part, a `when` target or an option counts as present, and an `under` as passed, only if it is so in **every view the body can show**. The wardrobe (page and server) reads `all`; drawing reads the view's own block.

```json
"layers": {
  "v": 2, "wardrobe": 2, "view": "front",
  "bands": ["legR", "legL", "pelvis", "neck", "torso", "neckTop", "armR", "armL", "head", "handR", "handL"],
  "body": ["…every B1/C body piece id: always drawn…"],
  "order": { "pelvis": ["pelvis_skin", "hip_overlap", "jb_waist", "jb_waist_low", "js_waist", "jb_fly_shut", "jb_fly_open", "bs_baggy_done", "…", "jb_loops"], "…": [] },
  "parts": {
    "jb_end_over_front_R": { "group": "legR", "z": 5, "bbox": [0,0,0,0], "md5": "…",
      "when": { "all": ["boots_platform:R"], "none": ["jeans_baggy.hem=tucked"] } },
    "jb_waist": { "group": "pelvis", "z": 3, "when": { "any": ["belt_studded.buckle=done", "belt_plain.buckle=done"] } },
    "jb_waist_low": { "group": "pelvis", "z": 3, "offset": [0, 10],
      "when": { "none": ["belt_studded.buckle=done", "belt_plain.buckle=done"] } },
    "straps_R": { "group": "torso", "z": 2, "hideWhen": ["tee_crop_black"] },
    "bandeau": { "group": "torso", "z": 3, "clipWhen": { "tee_crop_black": "tee_body" } },
    "handL_thumb": { "group": "handL", "z": 0,
      "zSwitch": [ { "pose": "thumbHooked", "group": "pelvis", "z": 2, "when": { "any": ["jeans_baggy", "jeans_skinny"] } } ] }
  },
  "items": {
    "jeans_baggy": {
      "parts": ["jb_waist", "jb_waist_low", "jb_legs", "jb_panel_R", "jb_panel_L", "jb_loops",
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
- **`offset`:** a fixed px shift of the part in its band's frame (the no-belt drop).
- **Option parts** (`opts[key][value].parts`, `replaces`) are drawn while the item is on with that value; the first value is drawn as cut. `replaces` takes effect only when every replacing part is drawn: a missing F4a never removes the shut placket and opens a hole.
- **`under[k].status`** is `passed` only when the look named in `look` has passed its R2 read in `canon/registry/looks.json`. That is how the CANON_PLAN §5.2 lock reaches the wardrobe: a garment can't come off over unpassed skin or head art. `waist_skin` is locked too, because the lowered waistband shows more skin at the heart's point and the pubic-hair line.
- **`floor.soles`**: each footwear's sole height (measured at the cut) for rig2's floor line (L7) and the leg solver.
- **The old rig** (`rig/rig.json`, `layers.v: 1`, no `wardrobe: 2`) is read as no layers by v2: nothing comes off and the screen draws its one picture. ON YOU then adds: "On the screen: your old drawing, not what you have on." That happens only after a rollback (§6.1); with the switch off and a v1 state, the v1 code path runs as today.

**ON YOU wording, v2** (examples):
- Canon day 0: "On: spiked choker; grey bandeau with both straps; baggy ripped jeans, zipped, studded belt buckled; black socks under platform combat boots; spiked cuffs; black polish on your fingernails and toenails; all your piercings in."
- A mix: "On: black crop tee over your grey bandeau and left strap; black skinny jeans, fly open, studded belt hanging open, in black ankle boots; …"
- Nothing: "On: nothing." and, if any are in, the piercings phrase.

### 6.4 Tests (WD0 writes; WD1 adds the server side)

- **Migration:** day-0 v1 → v2 usual; v1 fly open → baggy open with the belt hanging; v1 jeans off with briefs on → baggy on, belt buckled; jeans and briefs off → baggy and belt off; bare chest → bandeau and straps off; boots and socks per side; brow and navel pieces in or out as before; a pre-nails v1 state still maps; dropped items not carried; the "came without" line built from his own state (golden per case) and told once across two pages and a papers restore; old log lines read with retired names; papers restore of a v1 state.
- **Switch, both directions:** `rig2` off: v1 state stays v1, v1 table, no line, every v1 change still works; `rig2` on: migrates once; on then off: v2 state kept, "old drawing" line shown.
- **Slots:** two jeans, two belts or two shoes on one foot is invalid; "on skinny jeans" with the baggy on is blocked with "[Your baggy jeans are still on.]"; "off baggy jeans, on skinny jeans" plans as two steps; no swap is ever added; dressLine leaves out an item whose slot is taken.
- **Same-side blocking:** left toenail polish changes with the right boot on and the left foot bare.
- **Riders:** bandeau off takes the straps first; a strap won't go on without the bandeau ("needs"); jeans off takes the belt first, but only when the boots are off; a held rider step holds the host step with the same reason.
- **Options:** fly open with a buckled belt = two steps (he asked for the fly); buckling with the fly open = fly shut first; a belt put on over an open fly goes on hanging open and the fly stays open; the hem tucks only with platform boots on both feet; a platform boot won't come off while the hem is tucked; option memory across off and on; `opts` holds only non-default values; a token `id.key=value` is false while `id` is off.
- **Hold:** no usual piece off; no step that changes the opts object (belt on over an open fly is held); the tick ends the act before an `opt` step; the screen draws the usual over slot-mates, and `drawState` uses `shownState`'s options and leg ends; the crop tee still goes on; skinny jeans on is held; `dressCan` under hold; `HOLD_LINE` once per stretch; ON YOU's hold line, including the golden "hold + fly open, all usual on"; `holdBreak` parity on the page and the server.
- **Validity (property):** `valid(normalize(s, art, hold).state)` and `valid(shownState(s, art, hold))` for every corpus state × each art variant × hold; a 400 from the server resets `look.js` to `_base` and is never retried.
- **Drawable:** each new piece missing → the matching change is held as `art` and isn't offered in the dress line; `replaces` with a missing replacing part keeps the original part; `drawable` reads `layers.all`.
- **Drawing:** body pieces drawn with every item on; no `LOWER`/`UNDERWEAR` drop; parts grouped by band in each band's order; `when` with `any`; `offset` applied; `zSwitch` tokens resolved.
- **Words:** option words win over on/off leads ("undo belt", "do up jeans", "tuck in"); group words resolve (slot-mate groups per side, cross-slot groups to all, "off top" outermost, "off boots" per foot, named, habit, usual); `changesWords` for options ("belt undone, fly open"); `dressLine` and `blockedLine` goldens.
- **Honesty:** `dressCan` (LOOK key) v2 zones, option steps only without hold; `kitOf`; `onYouText` goldens including "old drawing", the slot-empty "Off:" rule and the mirror line.
- **Parity:** the JS and Python sides agree on 2,000 states and posts (the combination test's step 1 corpus), including `drawable`.
- **Server (WD1):** `rig_layers()` with `rig2` on and off; `look_post` with option steps, rider and slot refusals (400), option-rule refusals (400), undrawable posts (409 `art`), hold refusals (409 `hold`); `_LOOK_DONE` with option keys; the `appearanceMoved` flag.

### 6.5 Amendments for CANON_PLAN (before production)

The exact text to paste is §9.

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

**Rough cost** of one garment on the front: half a day to a day of work, a few pod-hours, $0–3 of hosted clothed drafts. Each later view adds about a third of that.

### 7.1 Styles worth drawing later (not now)

Wait for the owner, or for his habit numbers to show he'd use them:
- crop tee sleeves rolled (2 × about 200×160, POD-FILL);
- the crop tee pulled off one shoulder (about 300×250);
- platform boots loosened, laces undone and tongue out (2 × about 230×300);
- baggy jeans hitched up over the boots;
- socks pushed down;
- underwear (a `legs` level 0 slot under both jeans; the owner's call, CANON_PLAN L8).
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

This isn't built yet. The canon pass draws the pieces (about fifteen small extra ones on the front so the mixes fit together, and the ones he needs to get fully undressed come in the first batch). The app side gets built alongside, then goes on his phone together with his new body, and switches on when his new body does.

---

## 9. Canon plan amendments

Paste into `canon/CANON_PLAN.md`. Each line names the section and group letter.

**§3.2 The list**

1. **C Body pieces**, add: "C11 bare toenails painted under a separate black-polish overlay ×10 (front set), as the hands already are. Every C piece carries its band (`group`) and z slot per WARDROBE_V2 §3.2, and is always drawn."
2. **E Canon outfit, front**, add to Pieces:
   - "E3 leg-end cut row per leg at about y 2080, just below the knee-bent variant's lower edge (fit to G16/F8). `jb_legs` runs from the hip to the cut row in every state. Every leg end is cut or painted from the cut row and split into front and back halves."
   - "E3 over-platform leg ends (CUT, front set); inside-of-the-jeans back panel per leg tube (code fill, front set); E3c pooled hems with no shoes ×2, about 320×790 each (POD-FILL + PAINT, **front set**; stopgap E3c0, E3's over-boot ends moved up to the bare-foot floor line and clipped, code, if E3c is late); E3d baggy loops as code geometry owned by the jeans (2 front, 5 back; front set); E3e `jb_waist_low` offset `[0,10]` while no belt is buckled, hanging-belt parts with it, hip overlap at most waistband height minus 10 px (front set); E4a studded belt on the skinny path, buckled and hanging (front set); E3a tucked leg ends ×2, about 260×330 (y 2080–2410), variant wave; E3b over-ankle-boot leg ends ×2, about 260×770, WARP of E3 + fill of the hem bottom, variant wave."
   - "E4: no loops drawn in the belt layer."
   - "E6: strap ends extended 30 px under the bandeau's top edge, front and back (code); straps drawn under the bandeau."
   - Change "Front set?" to: "yes (E3 knee-bent leg, E5 gathers, E3a and E3b may slip to the variant wave; E3c may not, E3c0 stands in)".
   - Add to acceptance: "the leg tube and every leg end meet at the cut row with a clean 3 px seam; the inside panel shows in every rip window that moves past the skin outline".
3. **F Temp outfit, front**, add to Pieces: "F4a skinny unfastened (full-figure frame, never hosted, look md5; variant wave); F4b skinny loops as code geometry, counted from the clean master (front set); F4c the skinny waistband strip under F6, about 600×110, POD-FILL + PAINT (front set); F5 drawn to visible quality with a finished hem resting on the ankle (front set); F6 kept as cut for plain belt on skinny buckled, with the belt painted under each F4 loop; F6a plain belt as code geometry for the three new states only (skinny hanging, baggy buckled, baggy hanging), fill sampled from F6 (front set); F7a ankle boot inner lining ×2, PAINT (front set)."
   - Change "Front set?" to: "yes (F2 and F8 may slip to the variant wave)". **Remove "F5 may slip".**
4. **G Variants**, add to acceptance: "every contact variant (G1, G7, G8, G10, G14) records its z-switch per WARDROBE_V2 §3.2 (band, sub-z, `when`); the hooked thumb, hooked finger and hem-hooking pieces are cut to sit under the waistband, strap and hem."
5. **I Side views**, add: "I5/I6 per side: E3 ends, E3a–E3c, panels, E4a, F6a paths, F4a's edge, F4c, F5, loops, strap ends. His-left leg ends by WARP mirror of his right (no rips below the knee); belts, buckle side and fly edge repainted on true sides. Far-leg band under the pelvis, near-leg band over it. Hours: his right 5–7 h, 3–4 pod-h; his left 2–3 h, 1–2 pod-h."
6. **J Back view**, add: "J3/J4: E3 ends, E3a–E3c back halves, panels, E4a, F6a paths, 5 baggy loops and the skinny loops (code), the lower strap's hidden span at the X (straps cross at about y 640, above the band at y 780). 5–7 h, 3–4 pod-h."
7. **K Sleep views**, add: "K2/K4 each: belt paths (2 belts × 2 jeans × buckled and hanging), hem states (over platform, tucked, over ankle, pooled; each leg), fly open for both jeans (full-figure frame, never hosted, look md5), and a sheet from hips to knees for asleep-and-undressed stacks. Each 6–8 h, 3–5 pod-h."
8. **M Rig file**, add: "M1 `layers` block v2 per view (bands, `body`, per-band `order`, `group`/`z`/`zSwitch`/`offset`/`clipWhen` per part, `when` with all/any/none, option parts, sole heights, `under` as status and look md5 only, `waist_skin` locked) plus the merged `layers.all` block (present or passed only if so in every view the body can show)."

**§5 Gates**

9. **§5.1 Per piece**, add item 4: "**Combination test** (WARDROBE_V2 §4) for every view before it ships: resolver sweep; region composites plus contact cells (about 3,760 crops); contact and poke-through assertions on a piece-id pass across the pose library, on W0's A7 joint sweep and outfit poke-through test until R5 lands, then re-run on R5, ETC2 off; one contact sheet to a fresh reviewer. About 45–75 min per view. A view ships only when every stack drawable in the front is drawable in it."
10. **§5.2 R2 reads**, add to the locks: "`waist_skin` is look-locked (the no-belt drop shows more skin); B2 runs on the lowered, open-fly composite (no belt buckled, fly open). Asleep and undressed: seated and lying views draw the sheet piece; any other view frames chest-up (ES 2)."
11. **§5.4 Spec §4.10 checks**, add: "plus the WARDROBE_V2 §4.2 contact assertions."
12. **§5.5 O2**, add: "plus one wardrobe mix sheet (the 17 covering stacks, full figures, clothed or cleared looks only)."

**§6 Parallel tracks, order and timing**

13. **§6.2 W0**, add: "the combination-test harness (resolver sweep driver, region and contact-cell compositor, piece-id pass on the joint sweep), 4–8 h of code, in a cloud session on synthetic shapes."
14. **§6.2 W5**, add: "the wardrobe front-set pieces of §3.2 E and F (code 6–9 h; fills E3c, F4c, F5), and the variant-wave fills E3a, E3b, F4a (together 8–12 h with reviews, 5–7 pod-h)."
15. **§6.2 W9**, add: "the combination test per view (45–75 min each), and writing `layers.all`."
16. **§6.3 Timeline**, add to "6–12+ Front set assembled": "front-set wardrobe pieces and the front combination test (about 1 h)"; add to each later view's row its wardrobe hours from items 5–7.
17. **§6.4 Critical paths**, add to the front set: "E3c (or E3c0), F4c and F5 before the front set ships."

**§7.2 Pods** (budget; outside §3.2, §5, §6 but needed)

18. Change the total to: "about 43–67 pod-hours, about $116–180, including 18–27 pod-hours of wardrobe art (front 5–7, later views 13–20)." Keep "hard cap $130 unless the lead raises it", and add: "The later-view wardrobe pieces don't start until the lead raises the cap or picks from WARDROBE_V2 §11's cut list."

---

## 10. Review fixes

Two reviews of the first draft (art and layering; app and mind), both FAIL. Every must-fix and every should-fix that arrived is applied. Both review texts arrived cut off (the art review mid-S7, the app review mid-S8); see §11.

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

---

## 11. For the lead

1. **Pod cap.** Wardrobe art adds 18–27 pod-hours; the pass becomes about 43–67 pod-hours, $116–180, against the $130 hard cap. Raise the cap to about $185, or cut. Cut list, in order of least loss: (a) K2/K4 wardrobe pieces deferred, sheet only, and seated and lying views hold at the nearest view that can draw a stack (saves 6–10 pod-h); (b) F4a's edge in the side views deferred, the side views holding fly-open skinny at the front (about 1 pod-h); (c) E3a and E3b in the later views deferred (about 2–3 pod-h). Front-set wardrobe pieces (5–7 pod-h) should not be cut: they are what let him undress at all.
2. **E3b into the front set?** It is mostly a WARP plus a small fill (about 1–2 h, about 1 pod-h). Pulling it forward removes the "ankle boot over the baggy jeans" hold on day one.
3. **Sleep framing.** I read ES 2's "explicit framing" as any framing that shows the explicit zone uncovered, so the sheet (seated, lying) or a chest-up framing (other views) satisfies it, including bandeau-off stacks. Confirm, or say if a bare chest asleep should also be covered.
4. **Migration of v1 "jeans off, briefs on".** Mapped to baggy jeans on, belt buckled, and he is told so. The alternative is bare below the waist, which he didn't choose. Confirm.
5. **Boots off with the hem tucked.** Now blocked ("[Your jeans are tucked into your boots.]"), so nothing changes that he didn't ask for; he writes "untuck, off boots". The alternative is auto-untucking as part of the boot step. I chose blocked, to match the no-added-steps rule.
6. **The "Lately you've mostly worn" mirror line.** Kept as a plain mirror whatever he wears. It could also be dropped entirely; your call.
7. **Truncated reviews.** Both review texts arrived cut off (art mid-S7, app mid-S8). Any later should-fix items, and the rest of those two, were not seen. Re-send the tails or re-run a short check on this revision.
8. **R6 file list.** `js/bodies/rig2.js art()` returning `layers.all`, and keeping the `TEMP BODY (2D)` manifest line on, are requests to R6 that aren't in its §7.2 list yet. They need your OK as amendments to ARTICULATION_SPEC §7.2.
9. **CANON_PLAN.** Paste §9 before production of the wardrobe pieces. The ES note "Wardrobe v2 amendments merge when that design passes" means after the next review of this revision passes.
10. **Underwear** stays the owner's call (CANON_PLAN L8); nothing here assumes it.
