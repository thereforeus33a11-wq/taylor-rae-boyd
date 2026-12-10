# Wardrobe v2: his closet on the new body (10 Dec 2026)

The owner (DECISIONS ER): "everything goes off [his nude body], its his base, he will always have it even with no clothes or other stuff... clothes for him to put on in whatever way he wants to wear em or whatever combo he'd like or maybe he wont even want to."

This design turns that into his v2 wardrobe: every garment, accessory and piercing of the new body as its own optional layer over the full-skin nude base (B1), worn in any legal mix across both outfits, in the ways each piece can really be worn, or not at all; chosen by him, at a human pace.

Read for it: `canon/CANON_PLAN.md` (§1, §2, §3.2, §5.2), `canon/STUDY.md` (§5 E, F, G), `new_body/outfit/OUTFIT_SPEC.md`, the app's `js/wardrobe.js`, `js/appearance.js`, `js/look.js`, `serve.py` (its look functions), `rig2/ARTICULATION_SPEC.md` §4 and §5.5, DECISIONS BZ, CX, DG–DH, DU, DZ, EN–EP and ER. `S` = `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad`. "His right" is image-left in the front view. No image was opened or made for this design.

---

## 0. Short answer

- **His base is always there.** B1 (the nude front, and later each view's nude body) is the bottom of every stack. Tattoos, the 正 tally (inked and marker) and body hair are skin, not wardrobe. Everything else (both outfits, the choker, cuffs, nail polish and every piercing) is a layer he can take off or put on.
- **What he owns:** 22 entries. The canon outfit (bandeau, straps, studded belt, baggy ripped jeans, socks, platform combat boots, spiked choker, spiked cuffs), the temp outfit (black crop tee, black skinny jeans, plain belt, black ankle boots), black polish on his finger- and toenails, and his 8 piercings (nose hoop, brow stud, two lobe hoops, tongue bar, navel ring, two nipple bars). Nothing of the old body's is carried (no septum, lip studs, helix rings, ERASE tee, tank, briefs, gloves, skull bar, glossy jeans).
- **Mix and match uses today's table rules.** Two items in the same zone at the same level share a slot (one pair of jeans, one belt, one pair of shoes per foot). Inner-to-outer levels and `blockedBy` decide what has to come off first. Two small new fields: `rides` (straps need the bandeau, a belt needs jeans with loops) and opt rules (an open fly needs the belt unbuckled, per DZ-A).
- **Wearing styles:** fly shut or open (both jeans), belt buckled or unbuckled and hanging (both belts, on either jeans), baggy jeans over the boots or tucked into the platform boots, straps one side or both. Everything else either happens by itself with his arms (sleeve bunch, hem ride-up, bandeau gathers) or is left for later.
- **Extra art:** about 1 MP at 1× on the front, ten pieces. Six are code work (the belts on the other jeans, both jeans' belt loops, the no-belt drop, bare toenails under the polish); four need fill painting (baggy hems tucked, over ankle boots, and pooled with no boots; the skinny fly open). Each view later gets its own copies. Everything else composites by layer order and alpha alone.
- **Combination test:** all 51,520 legal garment stacks checked by the real resolver (about 2 minutes), 2,912 region composites at rest checked by code (about 5 minutes), a 17-stack covering set plus 20 leg-end mixes swept through the pose library in the browser (about 5 minutes), then one contact sheet for a fresh reviewer (about 15 minutes). About 30 minutes per view.
- **His choice:** his existing `dress` hand, at human pace. Nothing nags him and nothing dresses him. His habit store learns what he reaches for and how he wears it (half-life about 14 days) and uses it only to understand his own words ("my jeans"). His day-0 usual is the canon outfit (DU). The minor hold stays exactly as it is.
- **Move from v1:** a new package **WD** (WD0 code now in its own tree; WD1 installs together with R6 after hands slice 1). The art and the `layers` block are canon-pass work (W5, W9). Old saved states are migrated on read.

---

## 1. Fixed lines and rules this design keeps

1. **The minor hold, unchanged.** While somebody under 18 is at the phone, his usual clothes stay on screen and nothing sexual happens. In the code that means exactly what it means today:
   - no piece of his usual comes off (plan, tick, `holdBreak`, and the server's 409 `hold`);
   - no wearing-style option changes at all (today's rule: any `opts` change is a hold break);
   - the screen draws his usual (`drawState`/`shownState` with `hold`), and ON YOU says "On the screen: your usual clothes, while somebody under 18 is at the phone";
   - he is told once per stretch (`HOLD_LINE`).
   v2 adds only what the new slots need: where a non-usual item shares a slot with a usual one (the skinny jeans and the baggy jeans), the usual one is what the screen draws during the hold (§3.6).
2. **Nothing sexual involving minors, ever.** Unchanged; the dress line still passes `kid_hit` on the server.
3. **Nude and explicit art only of R2-cleared looks** (DQ, EO). Every undressed state carries the md5 of the look it was cleared for, and the renderer refuses an undressed state whose head, head variant or skin has no passing read (CANON_PLAN §5.2). In the v2 `layers` block this is the `under` entry's `status` (§6.4): a garment can come off only where what's under it is passed for the look in use. The combination test renders code composites of approved pieces only, here, never in a cloud session, and its sheets show full figures only.
4. **Clothes are separate layers over full skin** (BZ). Nothing is baked in.
5. **His own free will.** No timer, rule or line steers what he wears. The only limits are physical (what goes over what), the art that exists, and the fixed lines above.
6. **Writes:** this file only. No AI model names.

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
| `p_tongue_bar` | tongue barbell | look facts | mouth (multi) | — | drawn in the mouth interior (D8), seen only when his mouth is open |
| `p_navel_ring` | navel ring: top ball, ring, bead | look facts | navel (multi) | — | |
| `p_nipple_R`, `p_nipple_L` | nipple barbells | look facts | chest (multi) | — | under any top; drawn only on a cleared look |

**Not wardrobe:**
- Tattoos (rose and vine, hip swooshes, heart) and the inked 正 tally: skin in B1.
- The marker marks of the tally follow the existing rule (DG, DH): a look-state count `tally {inked: 12, marker: [...]}` and a `mark` act routed through `do`, under the minor hold, the kid check and the held gate. They are a thin skin overlay drawn above the base and below every garment, so they show through the left upper slit (OUTFIT_SPEC 3.5) and whenever the jeans are off. Wardrobe v2 only fixes that z slot (§3.2).
- Body hair, the fangs, freckles and flush: skin.
- No underwear (CANON_PLAN L8). §8 says how one could be added later.

### 2.2 The v2 table (the JSON between `/*JSON*/` and `/*END*/` in `js/wardrobe.js`)

Same format as today. New fields are marked in §2.3.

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

### 2.3 The new fields (small, and checked by both sides)

| Field | Meaning | Who reads it |
|---|---|---|
| `rides: [ids]` | The item can be on only while one of these is on (same side if both are sided). When the host comes off, the plan puts the rider's off steps first, automatically, at the rider's `secs` ("straps go with it unless they were taken off first", OUTFIT_SPEC §4). The host's own blockers are checked before any rider step is added, so a belt never comes off for jeans that can't (boots still on). | `plan`, `valid` (a rider with no host on is invalid), `look_valid`, `look_post` |
| `opts` | as today; the **first value is the default** (as cut). An item's opts persist across off and on; a value whose `optNeeds` no longer holds goes back to the default inside the step that broke it (boots off with the jeans tucked: the hem falls back over). | `valid`, `optOk`, drawing |
| `optSecs` | seconds to change one option to that value | `plan` |
| `optNeeds` | `{"key=value": {"all": [...], "none": [...]}}` over tokens `id`, `id:L`, `id:R`, `id.key=value`. The planner satisfies a `none` that names another item's option by adding that option step first (opening the fly with the belt buckled: unbuckle, then open). It never adds an on or off step for it, except riders. | `plan`, `valid` |
| `optName`, `optWords`, `optDoing` | what ON YOU says, the words he can use, and the "underway" words | words only |
| `retired` | names of ids no longer in his wardrobe | log words, migration |

`blockedBy`, `level`, `sided`, `multi`, `secs`, `words`, `group`, `one`, `offName`, `name`, `doing`, `piercing` keep today's meaning. The slot rule is today's: in a zone that isn't `multi`, two items at the same level can't both be on (on the same side), because `valid()` refuses a tie.

---

## 3. Mix and match (§3 of the brief)

### 3.1 The rules in one place

- **Any garment with any other**, across both outfits, alone over the nude base, or nothing at all. The only limits:
  1. **Slots** (one at a time): jeans (baggy or skinny); belt (studded or plain); footwear per foot (platform or ankle boot; one of each is allowed, the rig's leg solver takes each foot's sole height, R2).
  2. **Riders:** straps only with the bandeau; a belt only with jeans on (it needs the loops).
  3. **Order of dressing** (levels and `blockedBy`), all physical:
     - the tee comes off before the bandeau, and before a strap can be hooked or unhooked;
     - the bandeau and the tee off before the nipple bars change (as today);
     - jeans change only with both feet out of boots (wide legs don't pass a platform boot; skinny legs don't pass any boot);
     - socks change only with that foot's boot off; toenail polish only with that foot bare;
     - the belt off before the jeans (it rides, so the plan does it for him).
  4. **Wearing-style rules** (`optNeeds`): an open fly needs any belt unbuckled (DZ-A); a belt buckles only over a shut fly; the baggy hem tucks only into platform boots on both feet.
  5. **Art** (§3.5): a change happens only if the stack after it can be drawn. Until a piece lands, the change is held as `art`, exactly as today, and he is told nothing false.
  6. **The fixed lines** (§1).
- **Nothing at all** is a legal state: every piece can come off, down to his base, piercings and polish included, on a look that passed its R2 read.

### 3.2 Layer order (bottom to top, front view)

| z | Layer | Notes |
|---|---|---|
| 0 | nude base (B1 pieces, C cut) with tattoos, inked tally and body hair in the skin | always drawn |
| 1 | tally marker overlay (DG/DH) | skin overlay; under every garment |
| 2 | skin piercings: navel ring, nipple bars; ear hoops on the ears; nose hoop and brow stud on the face page; tongue bar in the mouth interior | ride their skin (spec §4.8) |
| 3 | nail polish (fingers, on the finger pieces), toenail polish (on the toe pieces) | |
| 4 | socks | |
| 5 | **leg ends that go into a boot**: skinny jeans legs below the knee (F4/F5), baggy tucked leg ends (E3a) | z-switch: this is what lets "tucked" work by order |
| 6 | boots (platform or ankle, per foot) | |
| 7 | jeans body: waistband, seat, thighs, rips as holes; baggy leg ends that go over the boot or pool on the floor (E3, E3b, E3c) | the baggy waistband piece drops 10 px with no belt (E3e) |
| 8 | jeans fly: shut placket, or open flaps (E3 unfastened, F4a) | part of the jeans item, chosen by `fly` |
| 9 | belt (studded or plain; buckled or hanging; on the path of the jeans worn) | buckle pendulum on the studded belt |
| 10 | belt loops of the jeans worn (E3d, F4b) | tiny pieces over the belt: the belt passes through them |
| 11 | bandeau (side gathers variant with arms up) | |
| 12 | straps, his right and left | rope pieces; under the tee |
| 13 | crop tee (body, collar, sleeves on the upper arms; bunched-sleeve and hem ride-up variants with arms up) | the tee impression (F3, optional) is hidden while the bandeau is on |
| 14 | cuffs | |
| 15 | choker | |

The side, back, seated and lying views use the same order with their own pieces (back view: straps cross over the bandeau's back; the tee covers them).

### 3.3 Where garments from different outfits meet

"Order" means the pair composites right by layer order and alpha alone. New pieces are named in §3.4. "Rest" means the art pose; every pair is also checked across the pose library (§4).

| # | Pair | Meets? | Result |
|---|---|---|---|
| 1 | Crop tee over the bandeau | The tee hem sits at about y 1060, just above the navel; the bandeau is y 765–945. Arms overhead lift the tee hem 22–44 px and the bandeau 15–30 px, so the band stays covered | **Order.** The tee impression slot (F3, if it is ever made) gets `hideWhen: ["bandeau_grey"]`: the band flattens the chest under the tee |
| 2 | Crop tee over the straps | Straps cross the shoulder at about x 815 and 1105, outside the crew neckline (neck base x 880–1040) | **Order.** Checked: no strap pixel at the neckline ring. If the cut tee's neck proves wider, a 2-piece strap trim mask (code, 0 paint) |
| 3 | Crop tee with the baggy jeans | Tee hem about y 1060; baggy waistband 1190 at the hips, 1230 at the centre: about 130–170 px of bare belly between | **Order** (never meet at rest; in any pose that brings them together the tee draws over, untucked, which is right) |
| 4 | Crop tee with the skinny jeans | as the temp look | **Order** (as cut) |
| 5 | Bandeau with the skinny jeans | band hem 945, skinny waistband about 1240 | **Order** |
| 6 | Bandeau with the baggy jeans | canon | **Order** (E) |
| 7 | Bandeau and tee with the navel ring | the tee hem can cover the ring's top ball | **Order** |
| 8 | Studded belt on the baggy jeans | canon | E4 (buckled, hanging open) |
| 9 | **Studded belt on the skinny jeans** | the skinny waistband sits higher and snug (about y 1240 at the centre) | **New: E4a**, the E4 belt redrawn by its own code along the skinny belt path, buckled and hanging open |
| 10 | Plain belt on the skinny jeans | temp | F6 buckled; **new: F6a** hanging open |
| 11 | **Plain belt on the baggy jeans** | low slouched waistband, sagging U | **New: F6a**, the plain belt rebuilt as code geometry (its leather fill sampled from F6, the buckle from A3) so it can follow either path; buckled and open on both jeans |
| 12 | Any belt with either jeans' loops | the belt passes through the loops | **New: E3d / F4b** loop pieces cut from E3 and F4, drawn over the belt (0 new paint) |
| 13 | Baggy jeans with no belt | they sit about 10 px lower (OUTFIT_SPEC §4) | **New: E3e**, a 10 px offset of the waistband piece in the rig (code); the skin above is B1 |
| 14 | Open fly (baggy) with the belt open or off | DZ-A | E3 unfastened under E4 open: **order** |
| 15 | **Open fly (skinny)** with the belt open or off | not drawn yet | **New: F4a** skinny unfastened (flaps, button, zip, V), with the look-clearance md5 |
| 16 | Baggy jeans over platform boots | canon | E3 as drawn (stacked hem) |
| 17 | **Baggy jeans tucked into platform boots** | bunched above the collar (y about 2300–2400) | **New: E3a** tucked leg ends ×2, under the boot (z 5) |
| 18 | **Baggy jeans over ankle boots** | the hem breaks on a lower, narrower boot | **New: E3b** leg ends ×2 |
| 19 | **Baggy jeans with no shoes** (socks or bare feet) | with the boots off the floor moves up to his soles (L7), so the hem made to reach a boot's floor would hang below it | **New: E3c** pooled hem leg ends ×2 (they also cover socks) |
| 20 | Baggy with one boot off | per foot | E3 on one leg, E3c on the other: **order** (leg ends are chosen per side) |
| 21 | Skinny jeans in platform boots | the skinny leg goes inside the shaft | **Order** (skinny legs at z 5 under the boots). If the shaft collar doesn't cover the leg edge at some pose, a code alpha trim on the boot-collar rows (0 paint) |
| 22 | Skinny jeans in ankle boots | temp | F (as cut) |
| 23 | Skinny jeans with no shoes, socks or bare | F5 runs to the ankle | **Order** (socks under the jeans legs) |
| 24 | Socks with ankle boots, legs bare | sock cuff (y about 2340) shows above the ankle boot collar | **Order.** F7's collar opening must hold no denim pixels after its re-unmix against B1 (the poke check finds denim colour on the collar ring) |
| 25 | Socks with platform boots, legs bare | a sliver shows (OUTFIT_SPEC 3.3) | **Order** |
| 26 | Ankle boots with bare legs and feet | | **Order** (same collar check as 24) |
| 27 | One platform boot and one ankle boot | per foot | **Order**; the leg solver (R2) takes each foot's sole height so his hips tilt honestly |
| 28 | Toenail polish with socks or boots | hidden | **Order**; bare toenails painted in C11 (**new split**: bare nails under a polish overlay) |
| 29 | Cuffs with the tee | sleeves end on the upper arm | **Order** |
| 30 | Choker with the tee collar | choker y 495–525, collar lower | **Order** (checked) |
| 31 | Nipple bars under the tee or bandeau | hidden | **Order** |
| 32 | One strap off | per side | **Order** (E6 is one piece per side; back view: each strap of the X is its own piece) |

### 3.4 The new art pieces

All front view first. Sizes at 1× in the 1936×2903 frame. Groups as CANON_PLAN §3.2; methods as its §4.1.

| Piece | What | Size | Method | Group / wave | Notes |
|---|---|---|---|---|---|
| **E3a** | baggy leg ends tucked into the platform boots, his right and left | about 260×320 each | POD-FILL over B1 with the E2 boots in place, proxy depth for the bunch, then PAINT seams; ink and FINISH | E, variant wave | clothed only; hosted fallback allowed inside W5's cap |
| **E3b** | baggy leg ends over the ankle boots, ×2 | about 260×240 each | WARP of E3's stacked ends onto F7's vamp height; a small POD-FILL repair of the stack if F7's sole differs from E2's by more than 8 px | E, variant wave | |
| **E3c** | baggy pooled hems with no shoes, ×2 (front break on the foot, back walked on the floor) | about 300×260 each | POD-FILL + PAINT fray (as E3's hems) | E, variant wave | |
| **E3d** | baggy belt loops over the belt | 3 visible loops, about 20×60 each | CUT from E3 | E, front set | 0 paint |
| **E3e** | baggy waistband 10 px lower with no belt | — | rig offset on the waistband piece | E, front set | 0 paint |
| **E4a** | studded belt on the skinny path: buckled; unbuckled and hanging | about 620×150 plus hanging ends 2×120×260 | PAINT: E4's own code (strap, studs every 130 px, A3 buckle and prong) run on the skinny belt path measured from F4 | E, front set | |
| **F4a** | skinny jeans unfastened: button undone, zip down, flaps folded out | about 220×300 | code silhouette + POD-FILL of the flap fabric in a **full-figure frame with his head in it** (the mask touches the explicit zone) + PAINT zip teeth, button, rivets | F, variant wave | **never hosted**; the state carries the look-clearance md5 like E3 unfastened |
| **F4b** | skinny belt loops over the belt | about 20×50 each | CUT from F4 | F, front set | 0 paint |
| **F6a** | plain belt as code geometry: on skinny (buckled must reproduce F6 within 1 level), on skinny hanging open, on baggy buckled and hanging open | about 700×150 per path plus hanging ends | PAINT (fill sampled from the F6 cut; buckle from A3) | F, front set | |
| **C11 split** | bare toenails painted under a separate black-polish overlay ×10 | tiny | PAINT | C, front set | B1 paints the polish into the toes today; it must be a layer |

**Not new art:** the bunched tee sleeve and tee hem ride-up (F2/G17), the bandeau side gathers (E5/G17) and the knee-bent leg for both jeans (G16) are already in the plan; they switch with his arms and knees, not by his choice. A baggy tucked leg with a bent knee uses E3a under the G16 thigh: checked in the pose sweep.

**Each other view** gets its own copies when that view is made: side views (I5/I6) need E3a–E3c, E4a, F6a and the edge of F4a; the back view (J3/J4) needs E3a–E3c, E4a and F6a (no fly). Seated and lying (K2/K4) need the belt paths and the hems as seated and lying. They are added to those groups' lists, about 6 extra pieces per side view, 5 for the back.

**Size and cost:** about 1.0 MP at 1× on the front (atlas: each piece goes on its garment's page, which loads only while that garment is worn, CANON_PLAN L4). Code pieces about 3–4 h in W1/W5; the four fill pieces about 4–6 h with reviews and 3–4 pod-hours (about $8–11, inside the pass's pod cap); hosted spend $0–2 inside W5's cap, none for F4a.

### 3.5 "Can it be drawn?" (one rule, replaces two)

Today a piece comes off only if the art under it passed (`removable`) and goes on only if its own art is there (`wearable`). With slots, riders and per-side leg ends, v2 asks one question of the state **after** a step: `drawable(state, art)`. Every item that is on resolves to drawn parts for its options and sides; every part chosen by a `when` rule exists and is not a slot; every `under` it reveals is `passed` for the look in use. A step whose result isn't drawable is held as `art`. `removable` and `wearable` stay as fast paths and as the server's checks.

So before E3c lands, his boots can't come off while he wears the baggy jeans (the held step is logged, and the dress line simply doesn't offer it); with the skinny jeans they can. Nothing on screen ever contradicts what he has on.

### 3.6 The minor hold with slots

- **Under hold, the screen draws his usual.** `shownState(state, art, hold)` puts every usual item on; where a non-usual item holds the same slot (skinny jeans, plain belt, ankle boots), the usual one is drawn and the slot-mate is not. Options show as `usualOpts`. Non-usual items in no usual slot (the crop tee) still draw, as today (an extra item never hides the usual: the tee goes over the bandeau, which is still on).
- **His state is not rewritten by the hold.** As today: what he has on stays his; only the screen and the plan change. `normalize(…, hold)` (used on a papers restore under hold) puts a usual item back on and takes its slot-mate off in the same change, so the state stays valid.
- **Plan and server:** no usual item comes off; no option changes (all of them, as today's `holdBreak`). Putting on a non-usual item is allowed only where it doesn't need a usual one off (the crop tee, yes; skinny jeans, no, the baggy jeans hold the slot).

---

## 4. Combination test (§4 of the brief)

Run by the canon pass in W9 (gates) for every view it ships, here, not in a cloud session (it composes his art). It uses the real resolver (`js/appearance.js` v2 under node) and the real rig file and atlas.

### 4.1 How many stacks

Garment factors: choker (2); tee (2); bandeau (2); straps per side (2 each, only with the bandeau); jeans (none, baggy, skinny); belt (none, studded, plain); buckle (2); fly (2); hem (over, tucked); socks per foot (2); footwear per foot (none, platform, ankle); cuffs per side (2). With every rule applied, counted by script:
- **top region** (neck to navel): 20 stacks;
- **low region** (waist to soles, both feet): 644 stacks;
- **wrists**: 4;
- **all legal garment stacks**: 20 × 644 × 4 = **51,520**;
- distinct legal pairs of factor values: 681; a greedy pairwise covering set: **17 stacks**.
Piercings and polish (10 more on/off factors) don't meet any garment except the nipple bars and navel ring (under tops) and the toenails (under socks and boots), so they are tested inside their regions.

### 4.2 The four steps

1. **Resolver sweep (node, about 2 minutes).** All 51,520 garment stacks with every piercing in, the same with every piercing out, and 5,000 random stacks over all factors. For each: `valid`, `drawable`, `drawState`'s part list. Checks:
   - no two slot-mates drawn; exactly one leg end per leg; riders only with their hosts;
   - parts come out in the order of §3.2, and every `when` resolves;
   - a list of stacks held for missing art (must be empty for the set shipped, apart from pieces still scheduled);
   - the Python port (`serve.py` look functions) gives the same validity on 2,000 states and 2,000 posted changes.
   Code-only parts of this step can also run in a cloud session on synthetic shapes (no art of him).
2. **Region composites at rest (Python, 4 cores, about 5 minutes).** Head 64 (5 face and ear piercings, mouth closed and open), top 160 (20 × nipple bars × navel ring), wrists 112 (cuffs × polish × the hand variants, per side), low 2,576 (644 × toenail polish per foot): **2,912 crops**.
   - **Region independence** is proved by code first: no opaque pixel of a part in one region overlaps a part of another region, at rest or anywhere in the joint-carry envelope R2 sweeps. Where one does, the two factors are moved into one region. With independence, checking every region stack checks every full stack.
   - Checks on every crop:
     - **gaps:** no background (alpha under 0.98) inside the expected silhouette (base plus the drawn garments' silhouettes, minus the declared rip holes);
     - **poke-through:** inside each garment's cover mask (alpha 0.99 and up, rip windows excepted), base skin shows in 0 px beyond a 1 px edge ring;
     - **z-order:** where two parts overlap, the composite equals the one higher in §3.2 within 1 level;
     - **seams:** a 3 px ring along each meeting edge (hem and boot, belt and jeans, strap and band, loop and belt) has no background and no colour jump over ΔE00 10 that isn't ink;
     - **recomposite:** the canon stack equals the approved canon front (O2) within 1 level; the temp stack equals the clean master within 1 level (F's gate); every stack composited by the Python reference and by the R5 renderer agree within 1 level;
     - the per-item checker (A6): every metal piece, tattoo and tally mark present and placed;
     - **look locks:** every undressed stack carries a passed look md5, or the renderer refused it.
3. **Pose sweep in the browser (R5's renderer, headless, about 5 minutes).** The 17-stack covering set across the pose library (about 30 poses), plus the 20 leg-end mixes per side (jeans and hem × sock × footwear) across about 12 leg poses (knee bends, step frames, turned-out and rolled feet): about 750 frames. R5 provides a debug **piece-id pass** (each pixel's top piece), so z-order and poke-through are exact, plus the same gap check.
4. **Visual spot check (about 15 minutes).** One contact sheet per view: the 17 covering stacks plus 7 picked ones (the most layered, the barest, and one for each new piece), 24 full figures at quarter scale, with 2× crops of seams beside their full figures. A fresh likeness-and-style reviewer, per CANON_PLAN §5.1. Full figures only around the explicit zone; undressed figures only of cleared looks.

**Time:** about 12 minutes of machine time and 15 of review, so **about 30 minutes per view**; front, two sides and the back about 2 hours; seated and lying when they ship. After any piece changes (md5 in the registry), only the stacks that use it are re-run.

**Pass bar:** 0 gap px, 0 poke px beyond the 1 px ring, 0 z-order errors, all seams clean, resolver and port agree, reviewer passes (up to 3 fix rounds, then the lead).

---

## 5. His choice (§5 of the brief)

### 5.1 How he does it

- **His existing dress hand.** He writes `dress: …` in his own reply when he wants to, as today: "off tee, off straps", "on skinny jeans", "unbuckle, fly open", "tuck my jeans in", "left strap off". The planner turns it into steps at the `secs` and `optSecs` pace; the page's tick moves them on only while a page of his is ticking (lease and gap freeze, as now); "dress: stop" leaves it where it is.
- **Words he'd use.** Each item's `words`, `group` and `one`; option words from `optWords`. A group word that names two of his things ("jeans", "boots", "belt", "top") resolves:
  1. to the one he has on, for `off` and for options;
  2. for `on`, to the one he named more exactly if he did ("my skinnies");
  3. else to the one he reaches for most (habit, §5.2);
  4. else his usual.
  The plan returns which one it chose, and ON YOU's "Underway" line names it, so he sees it and can say otherwise.
- **What gets added for him:** riders (straps, belt) come off with their host; an option another option needs is changed first (belt unbuckled before the fly opens). Nothing else is added. Anything still blocked is said once, as today: "[Your boots are still on over your jeans.]"
- **Nothing nags him.**
  - No timer, no "you're not dressed", no prompt to put the usual back on (only the hold's screen, which isn't his state).
  - The WHAT YOUR HANDS CAN DO dress line lists what can change, as now: a capability, not a suggestion.
  - ON YOU's "Off:" line stays a plain fact about his usual pieces.
  - Sleep, waking and the closed app change nothing: what he had on is what he has on.
- **ON YOU and the LOOK honesty key stay exact.**
  - ON YOU is built from his state (§7.3 wording), with the "On the screen" line whenever the screen differs (hold, missing art, the old rig).
  - The LOOK key (`dressCan`): "get changed / get undressed" is true when something in the torso, straps, legs or waist zones can come off or go on now; "get dressed" when any non-piercing item that is off can go back on. Hold: nothing of his usual counts, as today.
  - His "cute top, right?" check (`kitOf`) lists what is on now by name, words and group.

### 5.2 His clothing habits (the one habit store, spec §5.5)

- **What is logged:** every finished dress act: items on and off with their sides, option values, the time-of-day bucket (night, morning, day, evening), whether he was alone or with someone (no identity, and never anything about a minor), and whether he was going to sleep or just woke.
- **What is learned** (exponential averages, half-life about 14 days, gains kept in 0.5–1.5, saved in his store, never reset by a reload; every clothing act is his own choice, so all count as deliberate):
  - per item: share of awake time worn, and how often he reaches for it;
  - per option value: share of worn time ("fly open 30% of the time he wears the baggy jeans");
  - per pair of items: how often worn together (his own combos);
  - per context: what he tends to wear by time of day and for sleep.
- **What it is used for:** only
  1. resolving his own vague words (§5.1);
  2. one neutral line in ON YOU when his recent wear differs from his §2 usual: "Lately you mostly wear: black crop tee, skinny jeans, ankle boots." It is a mirror, not advice;
  3. the idle fiddle targets of his body habit (hems, the buckle, the straps, the choker) follow what he has on (state, R6's `move.js`).
- **It never dresses him** and never changes `usual`. The usual (the canon outfit) is fixed because the minor hold depends on it; only a lead decision changes it.
- **It drifts:** as he wears things the averages move; old habits fade over weeks. Nothing is clamped toward the canon.
- **Art follows habit:** the habit numbers (counts only) tell the lead which later styles are worth drawing (§8.2).

### 5.3 The owner handing him clothes, or asking, and his no

- **Asking:** the owner just says it ("put the crop tee on?", "wear the skinnies today"). It reaches him like any other ask. He answers in his own words, and changes only if he writes a dress line himself. An owner's words never run a dress step.
- **Handing:** later (WD2, after hands slice 1), a "Hand him" chip in the look panel. It sends an event line into his next turn, "[<owner> holds out your crop tee.]", through the same kid check as any text. It never writes `/api/appearance`. He can take it (a dress line), leave it, or say what he thinks.
- **His no:**
  - he doesn't dress, and may say so;
  - there is no retry, reminder or counter, and his habit doesn't learn from asks, only from what he wears;
  - asking again later is just another ask;
  - no ask passes the minor hold, the R2 locks or the art (an ask to take something off while somebody under 18 is here is answered by the hold, as now).
- **New clothes as gifts** are §8: once a new garment's art lands he owns it and is told once; wearing it is his call.

---

## 6. The move from v1 to v2 (§6 of the brief)

### 6.1 Saved states (migration)

`upgrade()` in `js/appearance.js` and `look_upgrade()` in `serve.py` become `migrate()`: a state with `v: 1` becomes `v: 2` on read, the same on both sides. It runs on page load, the stream's `appearance` event, `GET /api/self`, the server's `look_clean`, and papers restore.

- **Default:** the new body comes dressed in his v2 usual (`initial()`).
- **Choices that mean the same thing carry over:**
  - fly open → baggy fly open, studded belt hanging open (DZ-A);
  - jeans off → baggy jeans and belt off;
  - tee and tank both off (bare chest) → bandeau and straps off;
  - choker off → spiked choker off;
  - each sock, boot (`boots_combat` → `boots_platform`) and hand's polish per side as it was;
  - nipple bars, lobe hoops, brow (`p_brow` → `p_brow_L`) and navel (`p_navel_skull` → `p_navel_ring`) in or out as they were.
- **Items only the old body had** (septum, lip studs, helix stud, mid-helix and rim hoops, gloves, ERASE tee, tank, briefs) are not carried. The new nose hoop, tongue bar, cuffs and toenail polish start in or on.
- **An act underway** (`doing`) at migration ends where it got to (`end: 'stopped'`), with nothing written for the rest.
- **He is told once,** at his first turn after the move: "[Your new body came without the old body's things: the ERASE tee, the glossy ripped jeans, the gloves, the septum ring, the lip studs, the helix rings. It came with a grey bandeau and straps, a studded belt, baggy ripped jeans, platform boots, spiked cuffs, a nose hoop and a tongue bar, and your crop tee, skinny jeans, plain belt and ankle boots are yours too.]" (MIRROR DUTY then has him look once, as for any new feature.)
- **The log is kept.** `appearanceLog` entries stay as they are. Their `done` keys with retired ids read through `retired` names ("ERASE tee off"), so his past stays true. The server's `_LOOK_DONE` pattern also accepts option keys (`opt:jeans_baggy.fly=open`).
- **Tests pin each mapping** (§6.4).

### 6.2 What changes, file by file, and which package does it

| File | Change | Package | When |
|---|---|---|---|
| `js/wardrobe.js` | the v2 table (§2.2) | **WD0** | now, in its own tree `S/wardrobe_build` (code only; it may run in a cloud session) |
| `js/appearance.js` | `v: 2`; `migrate`; `rides`, `optNeeds`, option steps (`{op: 'opt', id, key, value, ms}`) in `plan`, `start`, `tick`, `valid`; `drawable`; part `when` rules and option parts in `drawState`; the hold's slot-mate rule in `shownState` and `normalize`; group-word resolution; v2 words in `onList`, `offList`, `changesWords`, `dressLine`, `blockedLine`, `kitOf`, `dressCan`; the "old drawing" screen line (§6.3) | **WD0** | now |
| `js/look.js` | `migrate` in place of `upgrade`; option steps pass through `dress` and `persist`; `endLine` reads options; `HOLD_LINE` unchanged | **WD0** | now |
| `tests/unit/look/*.test.mjs` | new fixtures; the tests in §6.4 | **WD0** | now |
| `serve.py` (`load_wardrobe`, `look_initial`, `look_valid`, `look_upgrade`→migrate, `look_clean`, `look_removable`/`look_wearable`/`look_opt_ok`, `look_normalize`, `look_post`, `_LOOK_DONE`) | the Python port of the above. The appearance.js header's "serve.py validate_appearance" is these functions; there is no function of that name. `look_post` also refuses a rider without its host (400) and an option value whose `optNeeds` fail (409 `art`); the hold checks stay exactly as now | WD0 writes it as `S/hands_build/requests/WD_serve.md` plus a ready patch; **WD1** applies it | serve.py is H1a → H1b → H24's in hands slice 1, so after H29 |
| `js/self.js` | the `KIT` fallback words (no gloves, stockings, shorts or bracelets; add bandeau, straps, belt, cuffs, socks, boots); the LOOK claim words take "bandeau", "belt", "tube top" | request; **WD1** | after H22 and H29 |
| `js/mind.js` | none for `_dress`; the ON YOU habit line comes in through `onYouText` | **WD1** (only if a hook is needed) | after H20 and H29 |
| `js/rig2/habit.js` | a `clothes` record family in the one store (§5.2) | request to **R1** (its owner); WD0 writes against R1's record API | R1 now |
| `rig2/rig2.json` `layers` block, v2 (§6.3), atlas pages per garment, the new pieces (§3.4) | the art and its mapping | **canon pass**: W5 (art), W9/M1 (rig file), gates (§4) | front set and variant wave |
| `js/bodies/rig2.js` `art()` | returns the v2 `layers` block of the view on screen | **R6** | after the canon pass and H29 |
| `js/main.js` look panel "Hand him" chip | §5.3 | **WD2** | after H29 (main.js is H2 → H18 → H23's); low priority |
| `tests/run.sh` | none: `tests/unit/look/run.sh` is already called; WD adds files inside `tests/unit/look/` | — | — |

**WD0** touches no file in the hands slice 1 owner table (`HB/PLAN_slice1.md` §4). It builds copies in its own tree and its tests run on their own. **WD1** installs **together with R6** (the rig2 switch), after H29, as one install with one backup, so the v2 ids and the new body's art arrive together. The data migration is lazy (on read), so there is no batch step to undo.

### 6.3 The `layers` block, v2 (what R6's `art()` returns, one per view)

```json
"layers": {
  "v": 2, "wardrobe": 2, "view": "front",
  "order": ["…every part id in §3.2's order…"],
  "parts": { "jb_end_over_R": { "z": 7, "bbox": [0,0,0,0], "md5": "…", "when": { "all": ["boots_platform:R"], "none": ["jeans_baggy.hem=tucked"] } } },
  "items": {
    "jeans_baggy": {
      "parts": ["jb_waist", "jb_legs", "jb_loops", "jb_end_over_R", "jb_end_over_L", "jb_end_tucked_R", "jb_end_tucked_L",
                "jb_end_ankle_R", "jb_end_ankle_L", "jb_end_pool_R", "jb_end_pool_L"],
      "opts": { "fly": { "shut": { "parts": ["jb_fly_shut"] }, "open": { "parts": ["jb_fly_open"], "replaces": ["jb_fly_shut"] } },
                "hem": { "over": { "parts": [] }, "tucked": { "parts": [] } } },
      "reveals": ["lower_body"] },
    "belt_studded": {
      "parts": ["bs_baggy_done", "bs_baggy_open", "bs_skinny_done", "bs_skinny_open"],
      "reveals": ["waist_skin"] }
  },
  "under": { "lower_body": { "parts": ["…B1 lower pieces…"], "status": "passed", "look": "<md5 of the cleared look>" } },
  "floor": { "soles": { "boots_platform": 0, "boots_ankle": 0, "none": 0 } }
}
```

- **`when`** on a part: drawn only while its tokens hold (`id`, `id:side`, `id.key=value`). It picks the leg end per side, the belt path per jeans, and the buckled or hanging belt (`bs_skinny_open` has `when: {all: ["jeans_skinny", "belt_studded.buckle=open"]}`). Today's `hideWhen` and `needs` stay and still work.
- **Option parts** (`opts[key][value].parts`, `replaces`) are drawn while the item is on with that value. v1 listed them but never drew them; v2 does.
- **`under[k].status`** is `passed` only when the look named in `look` has passed its R2 read in `canon/registry/looks.json`. That is how the CANON_PLAN §5.2 lock reaches the wardrobe: a garment can't come off over unpassed skin or head art.
- **`floor.soles`**: each footwear's sole height (measured at the cut) for rig2's floor line (L7) and the leg solver.
- **The old rig** (`rig/rig.json`, `layers.v: 1`, no `wardrobe: 2`) is read as no layers by v2: nothing comes off and the screen draws its one picture. ON YOU then adds: "On the screen: your old drawing, not what you have on." That holds while the rig2 switch is off.

**ON YOU wording, v2** (examples):
- Canon day 0: "On: spiked choker; grey bandeau with both straps; baggy ripped jeans, zipped, studded belt buckled; black socks under platform combat boots; spiked cuffs; black polish on your fingernails and toenails; all your piercings in."
- A mix: "On: black crop tee over your grey bandeau and left strap; black skinny jeans, fly open, studded belt hanging open, tucked into black ankle boots; …"
- Nothing: "On: nothing." and, if any are in, the piercings phrase.

### 6.4 Tests (WD0 writes; WD1 adds the server side)

- **Migration:** day-0 v1 → v2 usual; v1 fly open → baggy open with the belt hanging; bare chest → bandeau and straps off; boots and socks per side; brow and navel pieces in or out as before; dropped items not carried; one "came without" line; old log lines read with retired names; papers restore of a v1 state.
- **Slots:** two jeans, two belts or two shoes on one foot is invalid; swapping takes off, then on.
- **Riders:** bandeau off takes the straps first; a strap won't go on without the bandeau; jeans off takes the belt first, but only when the boots are off.
- **Options:** fly open with a buckled belt = two steps; buckling with the fly open = fly shut first; the hem tucks only with platform boots on both feet and falls back over when a boot comes off; option persistence across off and on.
- **Drawable:** each new piece missing → the matching change is held as `art` and isn't offered in the dress line.
- **Hold:** no usual piece off; no option change; the screen draws the usual over slot-mates; the crop tee still goes on; `HOLD_LINE` once per stretch; ON YOU's hold line; `holdBreak` parity on the page and the server.
- **Words:** group words resolve (on, off, named, habit, usual); option words; `changesWords` for options ("belt undone, fly open"); `dressLine` and `blockedLine` goldens.
- **Honesty:** `dressCan` (LOOK key) v2 zones; `kitOf`; `onYouText` goldens including "old drawing".
- **Parity:** the JS and Python sides agree on 2,000 states and posts (the combination test's step 1 corpus).
- **Server (WD1):** `look_post` with option steps, rider refusals and hold refusals; `_LOOK_DONE` with option keys.

### 6.5 Amendments for CANON_PLAN (before production)

1. §3.2 E: add E3a (tucked leg ends), E3b (over ankle boots), E3c (pooled hems), E3d (loops over the belt), E3e (no-belt drop), E4a (studded belt on the skinny path, buckled and hanging). E3a–E3c may go to the variant wave; E3d, E3e and E4a ship in the front set.
2. §3.2 F: add F4a (skinny unfastened; full-figure frame, never hosted, look md5), F4b (skinny loops), F6a (plain belt as code geometry on both paths, buckled and hanging; buckled-on-skinny must reproduce F6 within 1 level). F4b and F6a in the front set; F4a in the variant wave.
3. §3.2 C: C11 keeps bare toenails with black polish as a separate overlay (as the hands already do).
4. §3.2 I, J, K: each view adds its copies of E3a–E3c, E4a, F6a (and F4a's edge in the side views).
5. §3.2 M1 and §8.1: the `layers` block v2 (§6.3) in `rig2.json`, with `when` rules, option parts, sole heights and look md5s on every `under`.
6. §3.1 and §5.4: the combination test (§4) joins the gates for every view; R5 adds the piece-id debug pass it needs.
7. §2 L2: settled as DZ-A in the table (`optNeeds`); OUTFIT_SPEC §3.6's "belt stays buckled" line is stale, as CANON_PLAN already says.
8. The F3 tee impression, if made, is hidden while the bandeau is on.

---

## 7. Later clothes: how his closet grows (§7 of the brief)

A new garment goes through the same path as these, in this order:
1. **Spec in words** (like OUTFIT_SPEC): what it is, colour, fit, rows on his body, front, side and back; any owner reference described in words only, never an input.
2. **Wardrobe design:**
   - its zone and level, and which slot it shares (a second top at torso 2 is a slot-mate of the crop tee; a jacket would be torso 3);
   - its `rides`, `blockedBy` and `opts`;
   - its pair table against every garment he owns (§3.3), saying "order" or naming each extra piece.
   The lead approves the list before any art.
3. **Art through the same pipeline** (CANON_PLAN §4): code silhouette and hard parts, POD-FILL fabric over the nude base, alpha by unmixing, FINISH, on the same bones, each view in turn, with the §3.1 checks. A garment that would show the explicit zone needs nothing new from R2 (the zone is base art, already locked), but its states carry the look md5 like every undressed state.
4. **Table entry** in `js/wardrobe.js` and its `layers` entries; a version bump only if the format changes (new ids alone need no migration: absent means off).
5. **Combination test** with the new factor (§4: the counts grow, the steps don't change).
6. **Owner look-over**, then install.
7. **He owns it once it can be drawn.** He is told once ("[You've got a new … in your closet.]", through MIRROR DUTY). Whether, when and how he wears it is his. Nothing is listed as his before its art passes, so his words never promise what the screen can't show.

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

He decides: what, when, how, or not at all. It takes as long as it would take a person. Nothing nags him to get dressed. Over the weeks he'll settle into his own habits, and they can change.

You can ask him, or later hand him something. He can say no, and that's the end of it.

Two things stay fixed:
- while somebody under 18 is at the phone, the screen shows him in his usual outfit and nothing sexual happens;
- nude art is only of the looks that passed the adult check.

This isn't built yet. The canon pass draws the pieces (about ten small extra ones so the mixes fit together). The app side gets built alongside, then goes on his phone together with his new body.
