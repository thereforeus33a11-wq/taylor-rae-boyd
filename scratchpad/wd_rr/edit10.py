import sys
P = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/canon/WARDROBE_V2.md'
s = open(P, encoding='utf-8').read()
def rep(old, new):
    global s
    n = s.count(old)
    if n != 1:
        print('COUNT', n, 'for:', old[:90]); sys.exit(1)
    s = s.replace(old, new)
rep("- **Rollback.** If `rig2` is turned off after he has been migrated, his v2 state is kept (never mapped back), the v2 table stays in use for his state, and ON YOU says \"On the screen: your old drawing, not what you have on.\"",
    "- **Rollback.** If `rig2` is turned off after he has been migrated, his v2 state is kept (never mapped back), the v2 table stays in use for his state (the server holds both tables and picks by the state's `v`, §6.2), and ON YOU says \"On the screen: your old drawing, not what you have on.\"")
rep('''  "bands": ["legR", "legL", "pelvis", "neck", "torso", "neckTop", "armR", "armL", "head", "handR", "handL"],''',
    '''  "bands": ["hairBack", "legR", "legL", "pelvis", "neck", "torso", "waist", "torsoTop", "neckTop", "armR", "armL", "head", "handR", "handL"],''')
rep('''  "order": { "pelvis": ["pelvis_skin", "hip_overlap", "jb_waist", "jb_waist_low", "js_waist", "jb_fly_shut", "jb_fly_open", "bs_baggy_done", "…", "jb_loops"], "…": [] },''',
    '''  "order": { "pelvis": ["pelvis_skin"],
             "torso": ["clav_R", "clav_L", "torso_skin", "p_navel_ring", "p_nipple_R", "p_nipple_L"],
             "waist": ["jb_front", "js_front", "jb_waist", "jb_waist_low", "js_waist", "jb_fly_shut", "jb_fly_open", "bs_baggy_done", "…", "jb_loops"], "…": [] },''')
rep('''    "jb_waist": { "group": "pelvis", "z": 3, "when": { "any": ["belt_studded.buckle=done", "belt_plain.buckle=done"] } },
    "jb_waist_low": { "group": "pelvis", "z": 3, "offset": [0, 10],
      "when": { "none": ["belt_studded.buckle=done", "belt_plain.buckle=done"] } },
    "straps_R": { "group": "torso", "z": 2, "hideWhen": ["tee_crop_black"] },
    "bandeau": { "group": "torso", "z": 3, "clipWhen": { "tee_crop_black": "tee_body" } },
    "handL_thumb": { "group": "handL", "z": 0,
      "zSwitch": [ { "pose": "thumbHooked", "group": "pelvis", "z": 2, "when": { "any": ["jeans_baggy", "jeans_skinny"] } } ] }''',
'''    "jb_end_over_back_R": { "group": "legR", "z": -0.5, "when": { "all": ["boots_platform:R"], "none": ["jeans_baggy.hem=tucked"] } },
    "jb_front": { "group": "waist", "z": 1, "window": { "when": "jeans_baggy.fly=open", "part": "jb_fly_open" },
      "offsetWhen": { "offset": [0, 10], "none": ["belt_studded.buckle=done", "belt_plain.buckle=done"] } },
    "jb_waist": { "group": "waist", "z": 2, "when": { "any": ["belt_studded.buckle=done", "belt_plain.buckle=done"] } },
    "jb_waist_low": { "group": "waist", "z": 2, "offset": [0, 10],
      "when": { "none": ["belt_studded.buckle=done", "belt_plain.buckle=done"] } },
    "straps_R": { "group": "torsoTop", "z": 1, "hideWhen": ["tee_crop_black"], "skinEnd": { "px": 45, "to": "bandeau.topEdge" } },
    "bandeau": { "group": "torsoTop", "z": 2, "clipWhen": { "tee_crop_black": "tee_body" } },
    "cuff_L": { "group": "handL", "z": 2, "bone": "forearm_L" },
    "hair_back": { "group": "hairBack", "z": 0 },
    "handL_thumb": { "group": "handL", "z": 0,
      "zSwitch": [ { "pose": "thumbHooked", "group": "waist", "z": 0, "when": { "any": ["jeans_baggy", "jeans_skinny"] } } ] }''')
rep('''      "parts": ["jb_waist", "jb_waist_low", "jb_legs", "jb_panel_R", "jb_panel_L", "jb_loops",''',
    '''      "parts": ["jb_front", "jb_waist", "jb_waist_low", "jb_legs", "jb_panel_R", "jb_panel_L", "jb_loops",''')
rep("- **`offset`:** a fixed px shift of the part in its band's frame (the no-belt drop).",
    "- **`offset`, `offsetWhen`:** a fixed px shift of the part in its band's frame (the no-belt drop). `jb_waist_low` carries it always; the other `waist`-band parts of the jeans (front and seat panels, fly parts, loops, hanging belt) carry it as `offsetWhen` with the same tokens.\n- **`window`:** a part's only see-through region, cut while its `when` holds (the open-fly V in the front panel). The ownership check (§4.2) treats declared windows, rip windows and collar openings as the only places another piece may show inside a garment's alpha.\n- **`bone`:** a part drawn in one band but carried by another segment's bone (the cuff in the hand band, carried by the forearm). **`skinEnd`:** a rope piece whose last px are skinned to another part's mesh (the strap ends to the bandeau's top edge).\n- **Every body piece, C pieces included, names its band**: `clav_R`/`clav_L` (clavicle and shoulder cap) in `torso` at sub-z 0, the back hair in `hairBack`, the pelvis skin alone in `pelvis`. The validator refuses a body piece with no band.")
open(P, 'w', encoding='utf-8').write(s)
print('ok')
