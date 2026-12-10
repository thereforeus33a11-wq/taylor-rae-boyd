#!/usr/bin/env python3
"""Writes maps/{front,back,herleft,herright}.json: the v15 view definitions for freckles15.py.

A view json holds only ROUGH geometry; the tool reads the exact lines from the images:
  parts      body parts (torso, arms, legs): a rough polygon each, kind, side, y-levels of the segments
             (elbow, wrist, knee, ...). The art's own ink lines and the short `cuts` (shoulder and hip
             junctions, where no ink separates the parts) decide the real borders (part_labels()).
  nodot      polygons where no dot may go: head (face byte-identical), hair masses, and
  nodot_nontan  polygons where only the UNTANNED pixels are excluded (hair beside a tanned arm, the
             band-aid, ...): the tanned skin inside stays.
  patch_zone, fold_zone, cleft, crotch_end, landmarks.knee_y   the butt patch (DECISIONS L1/L6)
  spot_regions   where the covered-skin spots and moles of each buttock / hip may go (J4.3)
  landmarks.y_tee_split   above: white/red garments are the T-shirt; below: white is a pocket lining
  landmarks.y_feet_split  below: anything a garment covers (flip-flops) is not freckled skin
Coordinates are image pixels of the v14 turnaround (front 1696x2528, others 1664x2496).
herright = herleft mirrored (x -> 1663 - x), with her-right sides and its own exclusions (no band-aid).
"""
import copy
import json
import os
import sys

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "maps")

SPOT_SEED = 15777          # one seed for every covered-skin spot site: the same site in every view


def ellipse(cx, cy, rx, ry, n=16):
    """Polygon of an ellipse (round no-dot areas: a rectangle would leave a visibly square hole)."""
    import math
    return [(round(cx + rx * math.cos(2 * math.pi * k / n), 1), round(cy + ry * math.sin(2 * math.pi * k / n), 1))
            for k in range(n)]

# ---------------------------------------------------------------------------------------------- front
FRONT = dict(
    name="front", shape=[2528, 1696], facing=0, seed=15100, noise_seed=15150,
    landmarks=dict(y_tee_split=820, y_feet_split=2280, knee_y=1693),
    cuts=[
        [(642, 566), (634, 520), (612, 470), (596, 428)],          # her right shoulder (arm | chest)
        [(952, 566), (958, 520), (978, 470), (994, 428)],          # her left shoulder
        [(530, 1150), (797, 1150), (797, 1186)],                   # her right hip (torso | thigh)
        [(797, 1150), (1070, 1150)],                               # her left hip
    ],
    parts=[
        dict(name="torso", kind="torso", side="C", surface="body",
             poly=[(548, 430), (1048, 430), (1066, 700), (1066, 1158), (532, 1158), (528, 700)],
             levels=dict(y_chest=540, y_breast_bottom=668, y_waist=1000)),
        dict(name="leg_R", kind="leg", side="R", surface="body",
             poly=[(530, 1150), (799, 1150), (799, 2470), (530, 2470)],
             levels=dict(y_knee=1695, knee_half=40, y_ankle=2290)),
        dict(name="leg_L", kind="leg", side="L", surface="body",
             poly=[(797, 1150), (1075, 1150), (1075, 2470), (797, 2470)],
             levels=dict(y_knee=1690, knee_half=40, y_ankle=2290)),
        dict(name="arm_R", kind="arm", side="R", surface="arm_R",
             poly=[(400, 428), (600, 428), (646, 566), (628, 700), (614, 900), (582, 1060), (552, 1150),
                   (548, 1340), (400, 1340)],
             levels=dict(y_shoulder=560, y_elbow=880, y_wrist=1110)),
        dict(name="arm_L", kind="arm", side="L", surface="arm_L",
             poly=[(990, 428), (1296, 428), (1296, 1340), (1080, 1340), (1076, 1150), (1050, 1060),
                   (1036, 900), (1030, 700), (948, 566)],
             levels=dict(y_shoulder=560, y_elbow=880, y_wrist=1110)),
    ],
    nodot=dict(
        head=[[(0, 0), (1696, 0), (1696, 446), (0, 446)]],
        navel=[ellipse(800, 846, 16, 40)],
        areola=[ellipse(710, 574, 14, 14), ellipse(893, 574, 14, 14)],
    ),
    nodot_nontan=dict(
        hair=[[(380, 446), (548, 446), (546, 620), (500, 800), (470, 960), (380, 960)],
              [(598, 640), (662, 640), (668, 925), (598, 925)],
              [(988, 640), (1052, 640), (1052, 925), (986, 925)],
              [(1060, 446), (1316, 446), (1316, 960), (1160, 960), (1140, 800), (1110, 650), (1064, 620)]],
        bandaid=[[(852, 1576), (982, 1576), (982, 1702), (852, 1702)]],
        tuft=[[(720, 1000), (840, 1000), (840, 1105), (720, 1105)]],
    ),
    spot_regions=dict(
        hip_R=dict(poly=[(560, 990), (797, 990), (797, 1182), (560, 1182)], site="hip_R"),
        hip_L=dict(poly=[(797, 990), (1050, 990), (1050, 1182), (797, 1182)], site="hip_L"),
    ),
)

# ---------------------------------------------------------------------------------------------- back
BACK = dict(
    name="back", shape=[2496, 1664], facing=180, seed=15200, noise_seed=15250,
    landmarks=dict(y_tee_split=820, y_feet_split=2330, knee_y=1700, fold_y_default=1243),
    cuts=[
        [(654, 752), (640, 640), (620, 520), (604, 428)],          # her left shoulder (image left)
        [(994, 752), (1008, 640), (1028, 520), (1046, 428)],       # her right shoulder
        [(530, 1243), (664, 1241), (740, 1247), (800, 1241), (826, 1236)],   # her left hip, along the fold
        [(826, 1236), (850, 1241), (900, 1246), (1000, 1246), (1130, 1244)],  # her right hip
    ],
    parts=[
        dict(name="torso", kind="torso", side="C", surface="body",
             poly=[(540, 428), (1124, 428), (1124, 1246), (540, 1246)],
             levels=dict(y_chest=560, y_breast_bottom=700, y_waist=1000)),
        dict(name="leg_L", kind="leg", side="L", surface="body",
             poly=[(530, 1236), (826, 1236), (826, 2470), (530, 2470)],
             levels=dict(y_knee=1700, knee_half=40, y_ankle=2300)),
        dict(name="leg_R", kind="leg", side="R", surface="body",
             poly=[(826, 1236), (1134, 1236), (1134, 2470), (826, 2470)],
             levels=dict(y_knee=1700, knee_half=40, y_ankle=2300)),
        dict(name="arm_L", kind="arm", side="L", surface="arm_L",
             poly=[(396, 428), (606, 428), (642, 600), (660, 760), (600, 900), (520, 1080), (492, 1336),
                   (396, 1336)],
             levels=dict(y_shoulder=600, y_elbow=880, y_wrist=1125)),
        dict(name="arm_R", kind="arm", side="R", surface="arm_R",
             poly=[(1044, 428), (1270, 428), (1270, 1336), (1172, 1336), (1144, 1080), (1064, 900),
                   (988, 760), (1008, 600)],
             levels=dict(y_shoulder=600, y_elbow=880, y_wrist=1125)),
    ],
    nodot=dict(
        head=[[(0, 0), (1664, 0), (1664, 428), (0, 428)]],
        hair=[[(712, 425), (958, 425), (972, 478), (988, 520), (1000, 600), (1018, 700), (1024, 745),
               (660, 745), (672, 700), (684, 600), (700, 520), (707, 470)]],
    ),
    nodot_nontan=dict(
        hair=[[(636, 690), (1034, 690), (1034, 918), (636, 918)]],
    ),
    fold_zone=[[(600, 1222), (812, 1222), (822, 1196), (832, 1196), (842, 1222), (1056, 1222), (1056, 1264),
                (600, 1264)]],
    cleft=[(826, 1005), (829, 1060), (830, 1120), (829, 1180), (826, 1215)],
    crotch_end=[(803, 1244), (849, 1244)],
    patch_zone=[[(530, 1060), (1134, 1060), (1134, 1780), (530, 1780)]],
    spot_regions=dict(
        cheek_L=dict(poly=[(596, 940), (826, 940), (826, 1248), (596, 1248)], site="cheek_L"),
        cheek_R=dict(poly=[(826, 940), (1066, 940), (1066, 1248), (826, 1248)], site="cheek_R"),
    ),
)

# ---------------------------------------------------------------------------------------------- herleft
HERLEFT = dict(
    name="herleft", shape=[2496, 1664], facing=90, seed=15300, noise_seed=15350,
    landmarks=dict(y_tee_split=820, y_feet_split=2255, knee_y=1700, fold_y_default=1296),
    cuts=[
        [(806, 506), (840, 500), (900, 496), (966, 502), (990, 506)],   # her left shoulder (arm | trunk)
        [(630, 1146), (700, 1175), (800, 1215), (900, 1258), (975, 1300), (1010, 1306)],  # hip (trunk | leg)
    ],
    parts=[
        dict(name="torso", kind="torso", side="C", surface="body", run_include=["arm_L", "leg_L"],
             poly=[(600, 430), (1090, 430), (1090, 1312), (600, 1312)],
             levels=dict(y_chest=520, y_breast_bottom=665, y_waist=1000)),
        dict(name="leg_L", kind="leg", side="L", surface="body", run_include=["torso", "arm_L"],
             poly=[(600, 1146), (1070, 1146), (1070, 2440), (600, 2440)],
             levels=dict(y_knee=1700, knee_half=40, y_ankle=2280)),
        dict(name="leg_R", kind="leg", side="R", surface="body",
             poly=[(780, 2020), (846, 2020), (852, 2280), (836, 2302), (700, 2312), (626, 2312), (626, 2280),
                   (780, 2190)],
             levels=dict(y_knee=1700, knee_half=40, y_ankle=2262)),
        dict(name="arm_L", kind="arm", side="L", surface="arm_L",
             # traced along the arm's outline (its front edge is drawn partly by shading, not ink)
             poly=[(806, 506), (810, 560), (815, 600), (818, 640), (822, 680), (828, 720), (835, 760), (842, 790),
                   (845, 840), (847, 900), (850, 960), (852, 1000), (855, 1040), (858, 1080), (862, 1120),
                   (864, 1160), (856, 1190), (850, 1230), (852, 1262), (870, 1290), (900, 1302), (935, 1302),
                   (958, 1290), (966, 1262), (962, 1220), (948, 1180), (935, 1160), (930, 1100), (932, 1040),
                   (935, 980), (938, 920), (942, 850), (950, 760), (958, 680), (962, 600), (964, 520),
                   (966, 506)],
             levels=dict(y_shoulder=600, y_elbow=870, y_wrist=1130)),
    ],
    nodot=dict(
        head=[[(0, 0), (1664, 0), (1664, 440), (890, 440), (870, 482), (800, 486), (760, 456), (0, 456)]],
        areola=[ellipse(670, 586, 18, 16)],
        navel=[ellipse(672, 903, 18, 24)],
    ),
    nodot_nontan=dict(
        hair=[[(958, 440), (1120, 440), (1120, 925), (952, 925), (948, 800), (958, 650)]],
        bandaid=[[(760, 1608), (850, 1608), (850, 1726), (760, 1726)]],
        tuft=[[(636, 1036), (702, 1036), (702, 1112), (636, 1112)]],
    ),
    fold_zone=[[(926, 1280), (1004, 1280), (1004, 1314), (926, 1314)]],
    patch_zone=[[(610, 1080), (1090, 1080), (1090, 1790), (610, 1790)]],
    spot_regions=dict(
        cheek_L=dict(poly=[(856, 996), (1034, 996), (1034, 1214), (856, 1214)], site="cheek_L"),
        hip_L=dict(poly=[(636, 976), (856, 976), (856, 1204), (636, 1204)], site="hip_L"),
    ),
)

# Spot sites (anatomical, shared by all views): theta = surface direction (deg, 0 anterior, 90 her left,
# 180 posterior, 270 her right), v = 0 top .. 1 bottom of the covered region in that column. Drawn
# once from SPOT_SEED (in freckles15.spot_sites) so that a site sits on the same part of her body in
# every view that shows it, and the two cheeks get different, unmirrored spots.
SITES = dict(
    cheek_L=dict(side="L", theta=(120.0, 165.0), v=(0.30, 0.85), spots=(1, 2), mole_p=0.0),
    cheek_R=dict(side="R", theta=(195.0, 240.0), v=(0.30, 0.85), spots=(1, 2), mole_p=0.0),
    hip_L=dict(side="L", theta=(15.0, 60.0), v=(0.30, 0.80), group="groin"),
    hip_R=dict(side="R", theta=(300.0, 345.0), v=(0.30, 0.80), group="groin"),
)
# L1: "at most one or two faint spots" under the shorts -> no moles (mole_p 0; r1 review). The draws keep
# their order, so the spot sites are the same as before.
GROIN = dict(spots=(0, 1), mole_p=0.0)


def mirror_x(pts, W=1664):
    return [(W - 1 - x, y) for (x, y) in pts]


def swap_side(name):
    return name.replace("_L", "_TMP").replace("_R", "_L").replace("_TMP", "_R")


def mirror_view(v, name, facing, seed, noise_seed, drop_nodot=()):
    """her-right = her-left mirrored: polygons, cuts and polylines mirrored, L <-> R swapped. Its own dot seed
    AND its own patchiness noise (RULES_V15 6.2: "mirror_noise false; its own noise_seed": her right side is
    not her left side mirrored), so only the noise-free map is herleft's mirrored."""
    W = v["shape"][1]
    m = copy.deepcopy(v)
    m["name"] = name
    m["facing"] = facing
    m["seed"] = seed
    m["noise_seed"] = noise_seed
    m["mirror_noise"] = False
    m["mirror_of"] = v["name"]
    m["cuts"] = [mirror_x(c, W) for c in v["cuts"]]
    parts = []
    for p in v["parts"]:
        q = copy.deepcopy(p)
        q["name"] = swap_side(p["name"])
        q["side"] = {"L": "R", "R": "L"}.get(p["side"], p["side"])
        q["surface"] = swap_side(p.get("surface", "body"))
        q["poly"] = mirror_x(p["poly"], W)
        q["run_include"] = [swap_side(n) for n in p.get("run_include", [])]
        parts.append(q)
    m["parts"] = parts
    for key in ("nodot", "nodot_nontan"):
        m[key] = {k: [mirror_x(pl, W) for pl in pls] for k, pls in v.get(key, {}).items() if k not in drop_nodot}
    for key in ("fold_zone", "patch_zone"):
        if key in v:
            m[key] = [mirror_x(pl, W) for pl in v[key]]
    if "cleft" in v:
        m["cleft"] = mirror_x(v["cleft"], W)
    if "crotch_end" in v:
        m["crotch_end"] = mirror_x(v["crotch_end"], W)
    m["spot_regions"] = {swap_side(k): dict(poly=mirror_x(r["poly"], W), site=swap_side(r["site"]))
                         for k, r in v.get("spot_regions", {}).items()}
    return m


HERRIGHT = mirror_view(HERLEFT, "herright", 270, 15400, 15450, drop_nodot=("bandaid",))

VIEWS = dict(front=FRONT, back=BACK, herleft=HERLEFT, herright=HERRIGHT)


def _jsonable(o):
    if isinstance(o, dict):
        return {k: _jsonable(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_jsonable(v) for v in o]
    return o


def main(argv=None):
    """Writes maps/<view>.json and, from the bare image the polygons were fitted to (demo/in/<view>_bare.png,
    or `--sil view=path.png`), the reference silhouette maps/<view>_sil.png of the view guard."""
    argv = list(sys.argv[1:] if argv is None else argv)
    sil_src = {v: os.path.join(HERE, "demo", "in", v + "_bare.png") for v in VIEWS}
    while "--sil" in argv:
        i = argv.index("--sil")
        k, p = argv[i + 1].split("=", 1)
        sil_src[k] = p
        del argv[i:i + 2]
    os.makedirs(OUT, exist_ok=True)
    sys.path.insert(0, HERE)
    import freckles15 as F
    for name, v in VIEWS.items():
        j = _jsonable(dict(v, tool_version="15", spot_seed=SPOT_SEED, spot_sites=SITES, groin=GROIN))
        with open(os.path.join(OUT, name + ".json"), "w") as f:
            json.dump(j, f, indent=1)
        print("wrote", os.path.join(OUT, name + ".json"))
        if os.path.exists(sil_src[name]):
            F.write_sil_ref(name, F.load_rgb(sil_src[name])[..., :3])
            print("wrote", F.sil_ref_path(name), "from", sil_src[name])
        else:
            print("WARNING: no bare image for the %s silhouette reference (%s)" % (name, sil_src[name]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
