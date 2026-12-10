#!/usr/bin/env python3
"""Write maps/<view>.json: the anatomical inputs of every freckle area for the v13 geometry.

All coordinates are image pixels of fix13/<view>/{clothed,bare}_v13.png.
  kind     butt | shoulder (picks freckles14.BUTT_PARAMS / SHOULDER_PARAMS and the sampling style)
  seed     the area's own seed (noise fields and dots)
  params   overrides of the kind's density parameters (normally none: both back cheeks share them)
  support  hard polygon: where this area's dots may exist at all (stops at the cleft, the hand/arm,
           the hair; reaches past the body outline, where the silhouette simply cuts the field)
  extent   soft polygon: the field fades out (noise-modulated, ~26 px) outside it
  blobs    the dense zone as a few rounded, overlapping lobes: c=[x, y] centre, r=[rx, ry] radii,
           a=angle (deg), w=weight (share of peak). Density = floor + (peak - floor) * union(lobes),
           in noise-warped coordinates. Lobes are placed on anatomy (lower/outer curve of the cheek, the
           shoulder top, the back of the upper arm), never along a hem or tan line.
  fold     gluteal-fold polyline: no dots within fold_gap px, fading in over fold_fade px
  cleft    cleft polyline: density thins toward it (to cleft_min) over cleft_fade px
  upper    stat region: the top of the buttock (light sprinkle)
  arm_visible  shoulder areas: false where the back/outer upper arm is not visible (front view), so the
           'carries onto the tan arm' checks do not apply
View keys:
  erase          polygons in which the v13 body freckles are removed before the new field is drawn
  erase_protect  polygons nothing may change in and no dot may show in (hair)
Hems, tan lines, outlines, the crescent and the tan bands are derived from the images
(freckles14.view_masks / view_regions), so they are not drawn here.
The back her-right cheek is her-left mirrored about the cleft (x -> 1662 - x) with its own seed; the
herright profile is the herleft profile mirrored (x -> 1663 - x) with its own seeds.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
OUT = os.path.join(HERE, "maps")


def area(kind, seed, **kw):
    a = dict(kind=kind, seed=seed, params={})
    p = kw.pop("params", None)
    if p:
        a["params"].update(p)
    a.update(kw)
    return a


def mirror_pts(pts, W=1664):
    return [(W - 1 - p[0], p[1]) + tuple(p[2:]) for p in pts]


def mirror_area(a, seed, W=1664, nudge=None):
    """Mirror an area's geometry: x -> W - 1 - x (polygons, polylines and blob centres/angles).
    `nudge` {blob index: dict(dc=[dx, dy]) and/or other blob keys to set} adapts single lobes to the
    mirrored side's own lines (the two sides are never exact mirrors); sizes and weights stay shared."""
    b = json.loads(json.dumps(a))
    b["seed"] = seed
    for k, v in list(b.items()):
        if k == "blobs":
            b[k] = [dict(bl, c=[W - 1 - bl["c"][0], bl["c"][1]], a=-bl.get("a", 0.0)) for bl in v]
        elif isinstance(v, list) and v and isinstance(v[0], (list, tuple)):
            b[k] = mirror_pts([tuple(p) for p in v], W)
    for i, nd in (nudge or {}).items():
        bl = b["blobs"][i]
        for k, val in nd.items():
            if k == "dc":
                bl["c"] = [bl["c"][0] + val[0], bl["c"][1] + val[1]]
            else:
                bl[k] = val
    return b


# ------------------------------------------------------------------------------------------------ back
# her-left cheek (image-left). The pale crescent runs from the outer hip (600, 1080-1100) down to the
# cleft end (790, 1215-1235); the hem lies along its top, the tan step along its bottom.
BACK_BUTT_L = area(
    "butt", 14151,
    support=[(552, 940), (800, 940), (826, 1008), (830, 1060), (832, 1120), (830, 1180), (825, 1208),
             (806, 1236), (760, 1248), (700, 1248), (640, 1242), (552, 1236)],
    extent=[(555, 1000), (600, 990), (700, 985), (800, 995), (845, 1010), (845, 1215), (805, 1238), (740, 1248),
            (680, 1244), (630, 1230), (592, 1205), (560, 1172)],
    blobs=[
        dict(c=[640, 1097], r=[85, 60], a=10, w=1.0),     # dense patch over the lower/outer curve
        dict(c=[612, 1056], r=[28, 48], a=80, w=0.7),     # lobe up the outer cheek
        dict(c=[716, 1160], r=[42, 46], a=0, w=0.5),     # weaker middle
        dict(c=[773, 1210], r=[46, 44], a=40, w=0.65),     # inner end peak (lower than the outer patch)
        dict(c=[708, 1078], r=[115, 72], a=20, w=0.06, p=1.4),     # broad light wash
    ],
    fold=[(600, 1232), (650, 1238), (700, 1244), (740, 1246), (775, 1240), (805, 1230)],
    cleft=[(826, 1012), (830, 1060), (832, 1120), (830, 1180), (826, 1208)],
    upper=[(596, 1000), (700, 992), (826, 1012), (828, 1045), (700, 1035), (590, 1042)],
)
BACK_SH_L = area(
    "shoulder", 14303,
    support=[(560, 430), (700, 430), (712, 452), (693, 580), (677, 660), (665, 716), (560, 716)],
    extent=[(560, 440), (712, 440), (702, 600), (692, 680), (620, 700), (560, 696)],
    blobs=[
        dict(c=[650, 492], r=[50, 38], a=-10, w=1.0),     # shoulder top
        dict(c=[686, 548], r=[22, 40], a=10, w=0.55),     # upper back beside the hair (scapula)
        dict(c=[624, 650], r=[30, 46], a=0, w=0.42),      # back of the upper arm, ~1/3 to the elbow
    ],
)
BACK_SH_R = area(
    "shoulder", 14404,
    support=[(982, 430), (1110, 430), (1110, 716), (1012, 716), (1003, 660), (991, 580), (979, 452)],
    extent=[(976, 440), (1110, 440), (1110, 696), (1050, 702), (1000, 686), (988, 600)],
    blobs=[
        dict(c=[1014, 494], r=[50, 38], a=10, w=1.0),
        dict(c=[1000, 552], r=[18, 38], a=-10, w=0.5),
        dict(c=[1040, 652], r=[30, 46], a=0, w=0.42),
    ],
)
back = dict(
    name="back", shape=[2496, 1664],
    note="Seen from behind: her LEFT buttock/shoulder is image-left.",
    areas=dict(
        butt_herleft=BACK_BUTT_L,
        # mirrored about the cleft (x = 831); the middle lobe and the inner peak nudged to this side's tan line
        butt_herright=mirror_area(BACK_BUTT_L, 14322, W=1663, nudge={2: dict(dc=[0, -10]), 3: dict(a=0.0)}),
        shoulder_herleft=BACK_SH_L,
        shoulder_herright=BACK_SH_R,
    ),
    erase=[
        [(540, 950), (1120, 950), (1120, 1260), (540, 1260)],     # both buttocks, hips, tan below to the fold
        [(560, 420), (725, 420), (700, 740), (560, 740)],        # her left shoulder / upper arm / back
        [(965, 420), (1110, 420), (1110, 740), (990, 740)],      # her right shoulder / upper arm
        [(690, 800), (990, 800), (990, 950), (690, 950)],        # lower back (v13 smudge at 716,824)
    ],
    erase_protect=[   # the hair down her back: nothing may change there (and no dot may show there)
        [(712, 425), (958, 425), (972, 478), (988, 520), (1000, 600), (1018, 700), (1024, 745), (660, 745),
         (672, 700), (684, 600), (700, 520), (707, 470)],
    ],
)

# ------------------------------------------------------------------------------------------------ front
# Only the shoulder tops (under the crop top, hidden in the clothed image). From the front the outer
# upper arm is seen edge-on and the rest of the arm is its front (spec 8: no freckles there).
front = dict(
    name="front", shape=[2528, 1696],
    note="Seen from the front: her RIGHT shoulder is image-left. Buttocks are not visible.",
    areas=dict(
        shoulder_herright=area(
            "shoulder", 14505, arm_visible=False,
            support=[(650, 440), (765, 440), (765, 458), (740, 470), (712, 488), (690, 506), (680, 540),
                     (676, 596), (648, 596), (648, 480)],
            extent=[(655, 445), (760, 445), (735, 472), (700, 498), (684, 540), (676, 590), (650, 590)],
            blobs=[dict(c=[704, 468], r=[44, 22], a=-18, w=1.0),
                   dict(c=[668, 512], r=[15, 30], a=5, w=0.55)],
        ),
        shoulder_herleft=area(
            "shoulder", 14606, arm_visible=False,
            support=[(972, 440), (1095, 440), (1095, 572), (1072, 572), (1060, 540), (1040, 506), (1012, 484),
                     (984, 470)],
            extent=[(978, 445), (1090, 445), (1090, 568), (1074, 566), (1060, 532), (1038, 500), (1000, 476)],
            blobs=[dict(c=[1036, 464], r=[44, 22], a=18, w=1.0),
                   dict(c=[1072, 505], r=[15, 30], a=-5, w=0.55)],
        ),
    ),
    erase=[
        [(630, 425), (760, 425), (745, 470), (720, 500), (705, 545), (700, 720), (630, 720)],
        [(985, 425), (1110, 425), (1110, 720), (1040, 720), (1030, 560), (1010, 500), (985, 470)],
    ],
    erase_protect=[   # hair beside both shoulders
        [(590, 425), (690, 425), (690, 440), (670, 455), (657, 480), (654, 520), (651, 560), (647, 640), (638, 720),
         (590, 720)],
        [(1052, 425), (1130, 425), (1130, 720), (1095, 720), (1092, 640), (1088, 560), (1084, 520), (1078, 490),
         (1066, 465), (1052, 452)],
    ],
)

# ------------------------------------------------------------------------------------------------ herleft
herleft = dict(
    name="herleft", shape=[2496, 1664],
    note="Profile facing image-left: her LEFT side; her back is image-right. The hand covers the front of "
         "the buttock.",
    areas=dict(
        butt=area(
            "butt", 14707,
            support=[(941, 980), (1050, 980), (1050, 1275), (980, 1275), (955, 1262), (953, 1200), (946, 1150),
                     (939, 1100), (936, 1040)],
            extent=[(930, 1002), (1050, 1000), (1050, 1236), (1000, 1244), (960, 1236), (935, 1226)],
            blobs=[
                dict(c=[994, 1124], r=[50, 40], a=30, w=1.0),      # lower/outer curve, across the hem
                dict(c=[1008, 1186], r=[26, 30], a=40, w=0.8),     # lower peak toward the back/bottom
                dict(c=[1008, 1097], r=[22, 44], a=70, w=0.3),     # lobe up the back of the cheek
                dict(c=[985, 1060], r=[90, 75], a=10, w=0.05),     # broad light wash over the side of the cheek
            ],
            upper=[(938, 995), (985, 1010), (1002, 1050), (940, 1050)],
        ),
        shoulder=area(
            "shoulder", 14808,
            support=[(848, 440), (935, 448), (950, 478), (958, 530), (956, 600), (954, 700), (872, 700),
                     (862, 600), (850, 520)],
            extent=[(850, 445), (960, 450), (958, 600), (950, 664), (900, 676), (870, 654), (860, 560)],
            blobs=[
                dict(c=[900, 494], r=[46, 32], a=0, w=1.0),       # shoulder cap
                dict(c=[938, 532], r=[16, 38], a=0, w=0.5),       # back of the shoulder
                dict(c=[914, 630], r=[32, 44], a=0, w=0.42),      # outer/back upper arm, ~1/3 to the elbow
            ],
        ),
    ),
    erase=[
        [(930, 960), (1060, 960), (1060, 1300), (930, 1300)],    # visible buttock behind the hand
        [(820, 430), (965, 430), (965, 720), (820, 720)],        # shoulder and upper arm
        [(780, 1090), (845, 1090), (845, 1170), (780, 1170)],    # side hip in front of the hand (v13 strays)
    ],
    erase_protect=[
        # hair above the shoulder and behind the arm (shadowed hair passes as skin by colour)
        [(820, 425), (965, 425), (965, 520), (951, 520), (947, 492), (936, 470), (916, 458), (895, 454), (872, 457),
         (851, 465), (834, 476), (820, 486)],
        [(952, 470), (965, 470), (965, 725), (948, 725), (948, 600), (951, 520)],
        [(812, 552), (832, 552), (832, 580), (812, 580)],        # armpit crease tail
    ],
)

herright = dict(
    name="herright", shape=[2496, 1664],
    note="Profile facing image-right: her RIGHT side. Geometry = her-left mirrored (x -> 1663 - x); "
         "the dots use their own seeds (real freckles are not mirror-symmetric).",
    # the density maps are her-left's maps mirrored (`mirror_map`), so both profiles carry the same field;
    # the dots use their own seeds
    areas=dict(butt=dict(mirror_area(herleft["areas"]["butt"], 15029), mirror_map=herleft["areas"]["butt"]),
               shoulder=dict(mirror_area(herleft["areas"]["shoulder"], 15010),
                             mirror_map=herleft["areas"]["shoulder"])),
    erase=[mirror_pts([tuple(p) for p in e]) for e in herleft["erase"]] + [
        [(815, 1095), (875, 1095), (875, 1170), (815, 1170)]],   # v13 strays in front of the glove
    erase_protect=[mirror_pts([tuple(p) for p in e]) for e in herleft["erase_protect"]],
)

VIEWS = dict(back=back, front=front, herleft=herleft, herright=herright)


def main():
    os.makedirs(OUT, exist_ok=True)
    for v in (back, front, herleft, herright):
        with open(os.path.join(OUT, v["name"] + ".json"), "w") as f:
            json.dump(v, f, indent=1)
        print("wrote", v["name"])


if __name__ == "__main__":
    main()
