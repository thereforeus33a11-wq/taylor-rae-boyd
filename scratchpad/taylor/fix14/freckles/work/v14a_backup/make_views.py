#!/usr/bin/env python3
"""Write maps/<view>.json: the anatomical inputs of every freckle area for the v13 geometry.

All coordinates are image pixels of fix13/<view>/{clothed,bare}_v13.png.
  support  hard polygon: where this area's dots may exist at all (stops at the cleft, the hand/arm,
           the hair; reaches past the body outline, where the silhouette simply cuts the field)
  extent   soft polygon: the field fades out (noise-modulated, ~28 px) outside it
  dense    polygon (or polyline) of the dense zone; density falls off with distance from it
  fold     gluteal-fold polyline: no dots within fold_gap px, fading in over fold_fade px
  cleft    cleft polyline: density thins toward it (to cleft_min) over cleft_fade px
  erase    polygons in which the v13 body freckles are removed before the new field is drawn
  tan_line / hem / outline polylines are only used by the stats (stencil and line-hugging checks)
her-right is her-left mirrored (x -> 1663 - x), with its own seeds.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "maps")

BUTT = dict(kind="butt", params=dict(peak=62.0, floor=1.6, falloff=46.0, shape_p=1.0, falloff_jitter=0.45,
                                      warp_px=20.0, warp_scale=60.0, noise_amp=0.32, noise_scale=42.0,
                                      extent_fade=26.0, fold_gap=8.0, fold_fade=16.0, cleft_fade=75.0,
                                      cleft_min=0.42))
SHOULDER = dict(kind="shoulder", params=dict(peak=11.0, floor=2.6, falloff=60.0, shape_p=1.3, falloff_jitter=0.35,
                                              warp_px=12.0, warp_scale=45.0, noise_amp=0.45, noise_scale=36.0,
                                              extent_fade=24.0))


def area(base, seed, **kw):
    a = json.loads(json.dumps(base))
    a["seed"] = seed
    p = kw.pop("params", None)
    if p:
        a["params"].update(p)
    a.update(kw)
    return a


# ------------------------------------------------------------------------------------------------ back
back = dict(
    name="back", shape=[2496, 1664],
    note="Seen from behind: her LEFT buttock/shoulder is image-left.",
    areas=dict(
        butt_herleft=area(
            BUTT, 14101, params=dict(falloff=36.0),     # 46 left the top at ~11 visible / 50x50 (target 3-8)
            support=[(552, 940), (800, 940), (826, 1008), (830, 1060), (832, 1120), (830, 1180), (825, 1208),
                     (806, 1236), (760, 1248), (700, 1248), (640, 1242), (552, 1236)],
            extent=[(555, 1030), (585, 1012), (630, 1000), (690, 992), (745, 994), (795, 1002), (845, 1012),
                    (845, 1212), (805, 1226),
                    (750, 1230), (700, 1230), (660, 1220), (630, 1196), (606, 1166), (582, 1138), (555, 1126)],
            dense=[(590, 1066), (614, 1080), (640, 1076), (668, 1108), (700, 1104), (728, 1138), (752, 1140),
                   (770, 1172), (772, 1194), (752, 1208), (712, 1204), (676, 1196), (648, 1178), (624, 1152),
                   (604, 1122)],
            fold=[(600, 1232), (650, 1238), (700, 1244), (740, 1246), (775, 1240), (805, 1230)],
            cleft=[(826, 1012), (830, 1060), (832, 1120), (830, 1180), (826, 1208)],
            hem=[(598, 1076), (630, 1080), (662, 1096), (690, 1112), (718, 1128), (742, 1140), (766, 1168),
                 (790, 1200), (806, 1232)],
            tan_line=[(602, 1096), (618, 1140), (642, 1184), (682, 1204), (742, 1212), (798, 1224)],
            crescent=[(598, 1076), (630, 1080), (662, 1096), (690, 1112), (718, 1128), (742, 1140), (766, 1168),
                      (790, 1200), (806, 1232), (798, 1224), (742, 1212), (682, 1204), (642, 1184), (618, 1140),
                      (602, 1096)],
            upper=[(596, 1000), (700, 992), (826, 1012), (828, 1045), (700, 1035), (590, 1042)],
        ),
        butt_herright=area(
            BUTT, 14202, params=dict(peak=66.0),
            support=[(1112, 940), (862, 940), (837, 1008), (834, 1060), (833, 1120), (835, 1180), (840, 1208),
                     (858, 1232), (900, 1248), (960, 1248), (1020, 1240), (1112, 1232)],
            extent=[(1108, 1024), (1075, 1008), (1030, 996), (975, 990), (915, 994), (865, 1004), (822, 1012),
                    (822, 1214), (860, 1230),
                    (905, 1236), (950, 1236), (995, 1228), (1028, 1206), (1052, 1170), (1080, 1140), (1108, 1120)],
            dense=[(1072, 1050), (1048, 1062), (1022, 1092), (998, 1090), (972, 1098), (948, 1134), (922, 1132),
                   (904, 1160), (890, 1198), (900, 1214), (934, 1212), (972, 1194), (1008, 1172), (1040, 1146),
                   (1066, 1112)],
            fold=[(860, 1228), (900, 1240), (940, 1244), (980, 1238), (1012, 1228), (1050, 1222)],
            cleft=[(834, 1012), (832, 1060), (833, 1120), (834, 1180), (838, 1208)],
            hem=[(860, 1224), (900, 1176), (940, 1136), (964, 1118), (1000, 1100), (1028, 1084), (1056, 1074)],
            tan_line=[(880, 1222), (920, 1200), (972, 1160), (1008, 1144), (1036, 1120), (1058, 1084)],
            crescent=[(860, 1224), (900, 1176), (940, 1136), (964, 1118), (1000, 1100), (1028, 1084), (1056, 1074),
                      (1058, 1084), (1036, 1120), (1008, 1144), (972, 1160), (920, 1200), (880, 1222)],
            upper=[(1068, 1000), (964, 992), (838, 1012), (836, 1045), (964, 1035), (1074, 1042)],
        ),
        shoulder_herleft=area(
            SHOULDER, 14303,
            support=[(560, 430), (700, 430), (712, 452), (693, 580), (677, 660), (665, 716), (560, 716)],
            extent=[(560, 440), (712, 440), (702, 600), (694, 690), (620, 705), (560, 700)],
            dense=[(612, 474), (650, 462), (690, 478), (684, 512), (648, 526), (616, 512)],
            sleeve_line=[(596, 598), (630, 606), (660, 616), (684, 626)],
            outline=[(624, 476), (600, 540), (596, 620), (588, 684)],
        ),
        shoulder_herright=area(
            SHOULDER, 14404,
            support=[(982, 430), (1110, 430), (1110, 716), (1012, 716), (1003, 660), (991, 580), (979, 452)],
            extent=[(976, 440), (1110, 440), (1110, 700), (1050, 705), (1000, 690), (988, 600)],
            dense=[(1004, 470), (1040, 464), (1064, 488), (1056, 520), (1022, 526), (1002, 506)],
            sleeve_line=[(1000, 622), (1030, 612), (1060, 604), (1076, 598)],
            outline=[(1048, 476), (1068, 540), (1072, 620), (1080, 684)],
        ),
    ),
    erase=[
        [(540, 950), (1120, 950), (1120, 1260), (540, 1260)],     # both buttocks, hips, tan below to the fold
        [(560, 420), (725, 420), (700, 740), (560, 740)],        # her left shoulder / upper arm / back
        [(965, 420), (1110, 420), (1110, 740), (990, 740)],      # her right shoulder / upper arm
        [(690, 800), (990, 800), (990, 950), (690, 950)],        # lower back (v13 smudge at 716,824)
    ],
)

# ------------------------------------------------------------------------------------------------ front
front = dict(
    name="front", shape=[2528, 1696],
    note="Seen from the front: her RIGHT shoulder is image-left. Buttocks are not visible.",
    areas=dict(
        shoulder_herright=area(
            SHOULDER, 14505, params=dict(peak=13.0, falloff=45.0),
            support=[(640, 455), (745, 450), (745, 470), (712, 500), (700, 540), (698, 600), (694, 720),
                     (630, 720)],
            extent=[(650, 460), (735, 460), (712, 500), (698, 560), (692, 640), (640, 650)],
            dense=[(666, 472), (700, 466), (728, 468), (716, 490), (694, 500), (672, 496)],
            sleeve_line=[(652, 586), (676, 594), (698, 600)],
            outline=[(735, 455), (687, 463), (677, 493), (670, 533), (660, 600), (653, 660)],
        ),
        shoulder_herleft=area(
            SHOULDER, 14606, params=dict(peak=10.0, falloff=45.0),
            support=[(985, 445), (1100, 445), (1100, 720), (1045, 720), (1035, 600), (1025, 540), (1010, 500),
                     (990, 470)],
            extent=[(995, 455), (1100, 455), (1100, 640), (1045, 650), (1036, 580), (1020, 520), (1000, 480)],
            dense=[(1020, 462), (1050, 458), (1078, 472), (1080, 495), (1056, 494), (1032, 480)],
            sleeve_line=[(1036, 578), (1060, 572), (1084, 566)],
            outline=[(1000, 452), (1033, 448), (1067, 467), (1077, 507), (1073, 553), (1080, 620)],
        ),
    ),
    erase=[
        [(630, 425), (760, 425), (745, 470), (720, 500), (705, 545), (700, 720), (630, 720)],
        [(985, 425), (1110, 425), (1110, 720), (1040, 720), (1030, 560), (1010, 500), (985, 470)],
    ],
)

# ------------------------------------------------------------------------------------------------ herleft
herleft = dict(
    name="herleft", shape=[2496, 1664],
    note="Profile facing image-left: her LEFT side; her back is image-right. The hand covers the front of "
         "the buttock.",
    areas=dict(
        butt=area(
            BUTT, 14707, params=dict(peak=55.0, falloff=32.0),
            support=[(941, 980), (1050, 980), (1050, 1275), (980, 1275), (955, 1262), (953, 1200), (946, 1150),
                     (939, 1100), (936, 1040)],
            extent=[(930, 1002), (1050, 1000), (1050, 1232), (1000, 1240), (960, 1232), (935, 1222)],
            dense=[(934, 1086), (960, 1080), (984, 1098), (1008, 1110), (1044, 1124), (1046, 1196), (1018, 1206),
                   (990, 1200), (962, 1188), (936, 1166)],
            hem=[(940, 1100), (970, 1115), (995, 1132), (1010, 1152)],
            tan_line=[(945, 1145), (965, 1150), (980, 1170), (995, 1185), (1010, 1190)],
            crescent=[(940, 1100), (970, 1115), (995, 1132), (1010, 1152), (1012, 1190), (995, 1185), (980, 1170),
                      (965, 1150), (945, 1145)],
            upper=[(938, 995), (985, 1010), (1002, 1050), (940, 1050)],
            outline=[(935, 990), (975, 1030), (1000, 1070), (1015, 1125), (1017, 1170), (1012, 1210), (1000, 1250)],
        ),
        shoulder=area(
            SHOULDER, 14808,
            support=[(848, 440), (935, 448), (950, 478), (958, 530), (956, 600), (954, 700), (872, 700),
                     (862, 600), (850, 520)],
            extent=[(850, 445), (960, 450), (958, 600), (950, 660), (900, 672), (870, 650), (860, 560)],
            dense=[(888, 456), (922, 458), (948, 480), (944, 510), (918, 512), (896, 494)],
            sleeve_line=[(842, 578), (880, 580), (920, 578), (952, 576)],
            outline=[(840, 465), (880, 457), (920, 465), (945, 490), (955, 530), (952, 570)],
        ),
    ),
    erase=[
        [(930, 960), (1060, 960), (1060, 1300), (930, 1300)],    # visible buttock behind the hand
        [(820, 430), (965, 430), (965, 720), (820, 720)],        # shoulder and upper arm
        [(780, 1090), (845, 1090), (845, 1170), (780, 1170)],    # side hip in front of the hand (v13 strays)
    ],
)


def mirror_pts(pts, W=1664):
    return [(W - 1 - p[0], p[1]) + tuple(p[2:]) for p in pts]


def mirror_area(a, seed):
    b = json.loads(json.dumps(a))
    b["seed"] = seed
    for k, v in list(b.items()):
        if isinstance(v, list) and v and isinstance(v[0], (list, tuple)):
            b[k] = mirror_pts([tuple(p) for p in v])
    return b


herright = dict(
    name="herright", shape=[2496, 1664],
    note="Profile facing image-right: her RIGHT side. Geometry = her-left mirrored (x -> 1663 - x); "
         "the dots use their own seeds (real freckles are not mirror-symmetric).",
    areas=dict(butt=mirror_area(herleft["areas"]["butt"], 14979),
               shoulder=mirror_area(herleft["areas"]["shoulder"], 15010)),
    erase=[mirror_pts([tuple(p) for p in e]) for e in herleft["erase"]] + [
        [(815, 1095), (875, 1095), (875, 1170), (815, 1170)]],   # v13 strays in front of the glove
)


def main():
    os.makedirs(OUT, exist_ok=True)
    for v in (back, front, herleft, herright):
        with open(os.path.join(OUT, v["name"] + ".json"), "w") as f:
            json.dump(v, f, indent=1)
        print("wrote", v["name"])


if __name__ == "__main__":
    main()
