// What he owns and wears, in words and ids that belong to him, not to any one body (js/appearance.js reads it on the
// page; serve.py reads the same file and parses the JSON between the two markers, so both sides check with the same
// table). Each body maps these ids to its own art: the 2D body through rig.json "layers.items".
//   zone     where it sits; "sided" zones keep his right (R) and his left (L) apart (image-left is his right)
//   level    inner (1) to outer; in a zone, an item changes only when nothing at a higher level is on over it
//   multi    the zone holds several items at the same level (piercings)
//   blockedBy  [zone, level]: also needs every item at that level or higher in that zone off first (both sides)
//   secs     [off, on] in seconds, per side for sided items (human pace; polish: remover off one hand, paint and dry one hand)
//   words    what he might call it in a dress line ("off boots", "on my choker", "off left glove")
//   name     how it reads in ON YOU; doing: [taking it off, putting it on]
// usual: his day-0 outfit, the drawn canon (fly shut); the minor hold keeps every one of these on.
export const WARDROBE = /*JSON*/{
  "v": 1,
  "zones": ["neck", "torso", "chest", "legs", "feet", "hands", "nails", "face", "ears", "navel"],
  "sided": ["feet", "hands", "nails"],
  "multi": ["chest", "face", "ears", "navel"],
  "items": {
    "choker_plain": { "zone": "neck", "level": 1, "secs": [12, 12], "name": "plain black choker",
      "words": ["choker", "collar"], "doing": ["undoing your choker", "doing up your choker"] },
    "undershirt_black": { "zone": "torso", "level": 1, "secs": [12, 15], "name": "plain black tank",
      "words": ["tank", "tank top", "undershirt", "vest"], "doing": ["pulling off your tank", "pulling on your tank"] },
    "tee_erase": { "zone": "torso", "level": 2, "secs": [15, 20], "name": "the ERASE crop tee off your left shoulder", "offName": "your ERASE tee",
      "words": ["tee", "t-shirt", "tshirt", "shirt", "top", "crop top", "crop tee", "erase tee"],
      "doing": ["pulling off your tee", "pulling your tee back on"] },
    "p_nipple_R": { "zone": "chest", "level": 1, "secs": [20, 20], "piercing": true, "blockedBy": [["torso", 1]],
      "name": "right nipple bar", "words": ["right nipple bar", "right nipple barbell", "right nipple piercing"],
      "group": ["nipple bars", "nipple barbells", "nipple piercings"],
      "doing": ["taking out your right nipple bar", "putting your right nipple bar back in"] },
    "p_nipple_L": { "zone": "chest", "level": 1, "secs": [20, 20], "piercing": true, "blockedBy": [["torso", 1]],
      "name": "left nipple bar", "words": ["left nipple bar", "left nipple barbell", "left nipple piercing"],
      "group": ["nipple bars", "nipple barbells", "nipple piercings"],
      "doing": ["taking out your left nipple bar", "putting your left nipple bar back in"] },
    "briefs_black": { "zone": "legs", "level": 1, "secs": [15, 15], "name": "black briefs",
      "words": ["briefs", "underwear", "boxers"], "doing": ["taking off your briefs", "pulling on your briefs"] },
    "jeans_ripped": { "zone": "legs", "level": 3, "secs": [60, 90], "blockedBy": [["feet", 2]],
      "name": "the ripped glossy jeans", "words": ["jeans", "pants", "trousers", "ripped jeans"],
      "opts": { "fly": ["shut", "open"] }, "doing": ["peeling off your jeans", "working your jeans back on"] },
    "socks_black": { "zone": "feet", "level": 1, "secs": [10, 10], "name": "black socks", "one": "black sock",
      "words": ["socks", "sock"], "doing": ["pulling off your $side sock", "pulling on your $side sock"] },
    "boots_combat": { "zone": "feet", "level": 2, "secs": [45, 90], "name": "combat boots", "one": "combat boot",
      "words": ["boots", "boot", "combat boots", "shoes", "shoe"], "doing": ["unlacing your $side boot", "lacing up your $side boot"] },
    "gloves_fingerless": { "zone": "hands", "level": 1, "secs": [15, 15], "name": "fingerless gloves", "one": "fingerless glove",
      "words": ["gloves", "glove", "fingerless gloves"], "doing": ["peeling off your $side glove", "working your $side glove back on"] },
    "nails_black": { "zone": "nails", "level": 1, "secs": [60, 180], "name": "black nail polish", "one": "hand's black polish",
      "words": ["nail polish", "polish", "nails", "black nail polish", "black polish", "black nails", "nail varnish", "nail paint"],
      "doing": ["taking the polish off your $side hand", "painting the nails on your $side hand"] },
    "p_septum": { "zone": "face", "level": 1, "secs": [20, 20], "piercing": true, "name": "septum ring",
      "words": ["septum", "septum ring", "nose ring"], "doing": ["taking out your septum ring", "putting your septum ring back in"] },
    "p_brow": { "zone": "face", "level": 1, "secs": [20, 20], "piercing": true, "name": "brow bar",
      "words": ["brow bar", "brow barbell", "eyebrow bar", "eyebrow barbell", "eyebrow piercing", "brow piercing"],
      "doing": ["taking out your brow bar", "putting your brow bar back in"] },
    "p_vamp_R": { "zone": "face", "level": 1, "secs": [20, 20], "piercing": true, "name": "right vampire bite",
      "words": ["right vampire bite", "right lip stud", "right bite"], "group": ["vampire bites", "lip studs", "bites"],
      "doing": ["taking out your right lip stud", "putting your right lip stud back in"] },
    "p_vamp_L": { "zone": "face", "level": 1, "secs": [20, 20], "piercing": true, "name": "left vampire bite",
      "words": ["left vampire bite", "left lip stud", "left bite"], "group": ["vampire bites", "lip studs", "bites"],
      "doing": ["taking out your left lip stud", "putting your left lip stud back in"] },
    "p_helix_L": { "zone": "ears", "level": 1, "secs": [20, 20], "piercing": true, "name": "helix stud",
      "words": ["helix", "helix stud", "helix ball"], "group": ["left ear", "left ear piercings", "earrings", "ear piercings"],
      "doing": ["taking out your helix stud", "putting your helix stud back in"] },
    "p_midhoop_L": { "zone": "ears", "level": 1, "secs": [20, 20], "piercing": true, "name": "mid-helix hoop",
      "words": ["mid hoop", "mid-helix hoop", "mid helix hoop", "helix hoop"], "group": ["left ear", "left ear piercings", "earrings", "ear piercings"],
      "doing": ["taking out your mid-helix hoop", "putting your mid-helix hoop back in"] },
    "p_lobe_L": { "zone": "ears", "level": 1, "secs": [20, 20], "piercing": true, "name": "left lobe hoop",
      "words": ["left lobe hoop", "left lobe", "left hoop", "left earring"], "group": ["left ear", "left ear piercings", "lobe hoops", "earrings", "ear piercings", "hoops"],
      "doing": ["taking out your left lobe hoop", "putting your left lobe hoop back in"] },
    "p_rim_R": { "zone": "ears", "level": 1, "secs": [20, 20], "piercing": true, "name": "right rim hoop",
      "words": ["rim hoop", "right rim hoop", "rim"], "group": ["right ear", "right ear piercings", "earrings", "ear piercings", "hoops"],
      "doing": ["taking out your rim hoop", "putting your rim hoop back in"] },
    "p_lobe_R": { "zone": "ears", "level": 1, "secs": [20, 20], "piercing": true, "name": "right lobe hoop",
      "words": ["right lobe hoop", "right lobe", "right hoop", "right earring"], "group": ["right ear", "right ear piercings", "lobe hoops", "earrings", "ear piercings", "hoops"],
      "doing": ["taking out your right lobe hoop", "putting your right lobe hoop back in"] },
    "p_navel_skull": { "zone": "navel", "level": 1, "secs": [20, 20], "piercing": true, "name": "navel skull bar",
      "words": ["navel bar", "navel piercing", "navel skull", "belly bar", "belly button ring", "skull bar", "belly ring"],
      "doing": ["taking out your navel bar", "putting your navel bar back in"] }
  },
  "usual": ["choker_plain", "tee_erase", "p_nipple_R", "p_nipple_L", "jeans_ripped", "socks_black", "boots_combat",
    "gloves_fingerless", "nails_black", "p_septum", "p_brow", "p_vamp_R", "p_vamp_L", "p_helix_L", "p_midhoop_L", "p_lobe_L",
    "p_rim_R", "p_lobe_R", "p_navel_skull"],
  "usualOpts": { "jeans_ripped": { "fly": "shut" } }
}/*END*/;
