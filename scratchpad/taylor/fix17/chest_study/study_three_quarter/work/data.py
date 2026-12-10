# Landmarks read on the originals for the three-quarter study.
# A = 9a2d88df page, top-right standing panel (pixel-identical to 0d02bfb4 at x+1374).
#     All A coordinates are in the R25 frame: the page rotated 25 deg CCW about (1880, 800)
#     (PIL Image.rotate(25, center=(1880,800))). to_rot()/from_rot() in rotgrid.py convert.
# B = 7570699c (the higher-res copy of the 33a7fbe2 middle panel). File pixels, no rotation.
import json

A = {
    "HH": 404, "crown_page": (2093, 224), "chin_page": (2025, 623),
    "crown": (1829.6, 187.9), "chin": (1936.6, 578.3),
    "iris_L": (1825.5, 435.8), "iris_R": (1949.2, 395.1),
    "midline_x": 1868, "vtip": (1901.7, 692.8), "throat": (1939.5, 667.4), "navel": (1842, 1130),
    "nip_far": (1717, 765), "nip_near": (1975, 752),
    "balls_far": [(1702, 773), (1744, 766)], "balls_near": [(1946, 758), (2005, 759)],
    "bump_far_size": (20, 21), "bump_near_size": (35, 24), "ball_size": (13, 12),
    "near_curve": [(1900, 805), (1908, 815), (1914, 820), (1920, 825), (1926, 829), (1935, 834),
                   (1947, 840), (1960, 844), (1974, 845), (1986, 846), (1995, 847), (2004, 846),
                   (2010, 845), (2022, 840), (2028, 836), (2034, 831), (2040, 825), (2046, 819), (2052, 810)],
    "far_sil_upper": [(1742, 712), (1730, 722), (1720, 732), (1712, 742), (1706, 752), (1702, 762),
                      (1701, 772), (1704, 782), (1707, 792)],
    "far_curve": [(1710, 805), (1714, 818), (1720, 831), (1726, 841), (1732, 850), (1738, 851),
                  (1744, 848), (1750, 845), (1756, 841), (1762, 837), (1768, 833), (1774, 830),
                  (1780, 827), (1786, 824)],
    "far_curve_uninked": [(1786, 824), (1800, 818), (1815, 811), (1830, 806), (1835, 805)],
    "flank_far": [(1733, 851), (1730, 865), (1725, 880)],
    "near_low": (1995, 847), "far_low": (1735, 851),
    "near_medial_end": (1900, 805), "near_lateral_end": (2052, 810), "far_medial_end": (1835, 805),
    "hem_top_near": 780, "hem_bot_near": 795, "hem_top_far": 782, "hem_bot_far": 795,
    "hem_centre_bot": 806,
}
B = {
    "HH": 410, "crown_y": 73, "chin_y": 483, "iris_L": (709.0, 313.7), "iris_R": (863.5, 322.2),
    "midline_x": 740, "vtip": (780, 632), "face_cx": 786,
    "nip_R": (849.4, 706.0), "nip_L_inferred": (630, 699),
    "balls_R": [(818.6, 708.6), (876.0, 717.0)], "ball_L_inner": (660, 701),
    "bump_size": (27.5, 25), "ball_size": (15.5, 14),
    "right_curve": [(775, 737), (781, 747), (787, 751), (793, 754), (799, 757), (805, 760), (811, 762),
                    (817, 765), (823, 766), (829, 768), (835, 769), (844, 769), (853, 769), (859, 768),
                    (865, 767), (871, 765), (880, 761), (890, 758)],
    "right_curve_hidden": [(890, 758), (896, 754), (900, 751)],
    "left_curve": [(602, 746), (608, 747), (614, 749), (620, 751), (626, 752), (632, 754), (638, 756),
                   (644, 755), (650, 754), (656, 753), (662, 752), (668, 750), (674, 748), (680, 746),
                   (690, 740), (700, 734), (704, 730)],
    "right_low": (844, 769), "left_low": (638, 756),
    "right_medial_end": (775, 737), "right_lateral_end": (900, 751), "left_medial_end": (703, 730),
    "torso_edge_R": 940,
    "hem_top_R": 724, "hem_bot_R": 737, "hem_top_L": 713, "hem_bot_L": 726, "hem_centre_bot": 735,
}
V14 = {"HH": 331, "midline_x": 800, "nip": (891, 579), "hem_top": 600, "hem_bot": 613, "strip_end": 623,
       "low": (898, 645), "medial_end_x": 810, "lateral_x": 942}

if __name__ == "__main__":
    json.dump({"A": A, "B": B, "V14": V14}, open("landmarks.json", "w"), indent=1)
