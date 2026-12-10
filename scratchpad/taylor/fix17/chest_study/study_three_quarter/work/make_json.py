import json, math
OUT = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix17/chest_study/study_three_quarter/measurements.json'
col = json.load(open('colours.json'))

def norm(px, HH, IN, extra=None):
    d = {"px": px, "HH": round(px / HH, 3), "IN": round(px / IN, 3)}
    if extra:
        for k, v in extra.items(): d[k] = round(px / v, 3)
    return d

A_HH, A_IN = 404, 258
B_HH, B_IN, B_W, B_SH = 410, 219, 400, 493
s333 = lambda px, HH: round(px * 333 / HH, 1)

def mA(px): r = norm(px, A_HH, A_IN); r["at_HH333"] = s333(px, A_HH); return r
def mB(px): r = norm(px, B_HH, B_IN, {"torso_w": B_W, "shoulder_w": B_SH}); r["at_HH333"] = s333(px, B_HH); return r

J = {
 "meta": {
  "study": "fix17 chest study, group 'Three-quarter originals'",
  "units": "px in each panel's own frame; HH = crown-to-chin head height; IN = nipple-to-nipple distance; torso_w = torso width at the under-bust; shoulder_w = outer sleeve-to-sleeve width; at_HH333 = value rescaled to our front scale (1 HH = 333 px)",
  "panels": {
   "A": {"file": "/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/9a2d88df-image.jpg (2459x4322), top-right standing panel",
         "duplicates": ["0d02bfb4: pixel-identical crop of the same panel (page x = x_0d02 + 1374, y same; mean abs diff 1.8 grey levels after alignment, i.e. JPEG noise)",
                        "05b4bed0: textless, lower-res, smoothed copy of the same drawing",
                        "52eda1e5, c7f59bf5, d177380e: byte-identical to 9a2d88df (same md5)"],
         "independence": "ONE drawing. 0d02bfb4 adds no independent evidence.",
         "frame": "R25: page rotated 25 deg CCW about page (1880,800) with PIL Image.rotate(25, center=(1880,800)); x' = 1880 + dx cos25 + dy sin25, y' = 800 - dx sin25 + dy cos25",
         "why_rotated": "she leans: page nipple line 22 deg, hem 25-27 deg; at 25 deg the hem's flat parts over both breasts read level (794-795)",
         "HH": {"px": 404, "crown_page": [2093, 224], "chin_page": [2025, 623], "method": "Euclidean crown (outer hair edge over skull, no ahoge) to chin (bottom of chin skin); projection on the head axis 403.7; eye-to-chin 170 (7570699c 165) confirms the two panels are within ~3 % in scale"},
         "IN": {"px": 258, "method": "R25 distance between the nipple-bump centres (1717,765) and (1975,752); projected, panel turned ~18 deg"},
         "shoulder_w": "not measurable: her right shoulder is inside the raised arm",
         "torso_w": ">= 340 px at R25 y 860 (far flank 1730; near flank hidden behind the bag at >= 2070)"},
   "B": {"file": "/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/7570699c-image.png (1584x831)",
         "duplicates": ["higher-res copy of the 33a7fbe2 page middle panel ('Welp, we're on American soil'); not independent of 33a7fbe2"],
         "frame": "file px, no rotation (bust tilt 2.3 deg, right side lower: inner balls 660,701 and 818.6,708.6)",
         "HH": {"px": 410, "crown": [800, 72], "chin": [788, 482], "method": "G1 values 73/483 re-checked on 3x crops (72/482)"},
         "IN": {"px": 219, "method": "right nipple bump centre x 849.4 (measured) minus left nipple x 630 (hidden under hair; inferred from the visible left inner ball at 660 plus the right breast's 31 px ball spacing; the left lowest crease point at 638 agrees within 8 px); +-7"},
         "torso_w": {"px": 400, "method": "2 x (right torso edge 940 - midline 740) at y 750-770; left edge hidden by hair and a foreground head"},
         "shoulder_w": {"px": 493, "method": "outer edge of the left sleeve 563 to the right sleeve 1056 at y 580 (puffed sleeves, shrug pose); low confidence"}}
  },
  "occlusion_notes": [
   "A: the near breast's lateral half above the hem and the near flank are hidden by the shirt and bag; the far breast's medial under-curve is not inked (shading edge only).",
   "B: the left nipple, outer ball and the left breast's lateral end are under hair strands; the right breast's lateral end (877-905) is under a hair strand; the bottom of the panel cuts at y ~805 and a foreground head covers the lower left."
  ]
 },
 "turn_and_view": {
  "A": {"turn_deg": 18, "range_deg": [12, 25], "direction": "torso faces toward her right; image-left (her right breast) is the FAR side, image-right (her left breast) is NEAR; head turned the other way",
        "in_plane_lean_deg": 25,
        "estimators": [
          {"name": "nipple offsets from the bust midline", "far": 151, "near": 108, "P_sin_t": 21.5, "assumed_P_HH": [0.13, 0.21], "result_deg": [15, 24]},
          {"name": "lowest crease points vs nipples", "shift_px": [18, 20], "assumed_depth_HH": [0.15, 0.22], "result_deg": [12, 18], "note": "in the frontal B the lowest points sit under the nipples"},
          {"name": "navel between the waist flanks (R25 y 940: 1760 / 1995, linea ~1855)", "result_deg": 15},
          {"name": "barbell spacing ratio far/near 19.5/31.5", "result_deg": [26, 41], "used": False, "why": "3 px reading error per gap and unknown nipple outward angle"},
          {"name": "V-neck tip", "used": False, "why": "it sits 34 px (A) and 40 px (B, frontal bust) to her left of the bust midline in both panels"}],
        "camera": "about chest level or a little below (under-curve reads deep: 0.13 HH)"},
  "B": {"turn_deg_bust": 0, "range_deg": [-4, 4], "evidence": "inner balls 660 / 818.6 symmetric about 739.3; lowest crease points 638 / 844 symmetric about 741; hem dip apex 740",
        "caveat": "face centre (786), chin (788) and shoulder centre (~807) sit 46-67 px to her left of the bust midline 740; the upper torso may be turned or shifted while the bust is drawn frontal",
        "camera": "head-centred framing; the shallow lune (0.078 HH) suggests the bust is seen from level or slightly above, or a lifted shrug pose; cause not separable"}
 },
 "landmarks": {
  "A_R25": {"bust_midline_x": 1868, "midline_evidence": "gap centre ~1870, hem centre dip 1846-1858, sternum line 1865-1875",
            "nipple_far": [1717, 765], "nipple_near": [1975, 752],
            "balls_far": [[1702, 773], [1744, 766]], "balls_near": [[1946, 758], [2005, 759]],
            "near_under_curve": [[1900, 805], [1908, 815], [1914, 820], [1920, 825], [1926, 829], [1935, 834], [1947, 840], [1960, 844], [1974, 845], [1986, 846], [1995, 847], [2004, 846], [2010, 845], [2022, 840], [2028, 836], [2034, 831], [2040, 825], [2046, 819], [2052, 810]],
            "far_silhouette_upper": [[1742, 712], [1730, 722], [1720, 732], [1712, 742], [1706, 752], [1702, 762], [1701, 772], [1704, 782], [1707, 792]],
            "far_under_curve_inked": [[1710, 805], [1714, 818], [1720, 831], [1726, 841], [1732, 850], [1738, 851], [1744, 848], [1750, 845], [1756, 841], [1762, 837], [1768, 833], [1774, 830], [1780, 827], [1786, 824]],
            "far_under_curve_uninked_to": [1835, 805],
            "hem_top_over_breasts": [780, 783], "hem_bottom_over_breasts": [794, 796], "hem_bottom_centre_dip": 806,
            "hem_bottom_near_lateral": {"2018": 801, "2034": 806, "2058": 816},
            "V_tip": [1901.7, 692.8], "throat": [1939.5, 667.4], "navel": [1842, 1130],
            "crown": [1829.6, 187.9], "chin": [1936.6, 578.3]},
  "B": {"bust_midline_x": 740, "nipple_R": [849.4, 706.0], "nipple_L_inferred": [630, 699],
        "balls_R": [[818.6, 708.6], [876.0, 717.0]], "ball_L_inner": [660, 701],
        "right_under_curve": [[775, 737], [781, 747], [787, 751], [793, 754], [799, 757], [805, 760], [811, 762], [817, 765], [823, 766], [829, 768], [835, 769], [844, 769], [853, 769], [859, 768], [865, 767], [871, 765], [880, 761], [890, 758]],
        "right_lateral_end_hidden": [900, 751],
        "left_under_curve": [[602, 746], [608, 747], [626, 752], [632, 754], [638, 756], [644, 755], [650, 754], [656, 753], [662, 752], [668, 750], [674, 748], [680, 746], [690, 740], [700, 734], [704, 730]],
        "hem_top_R": [720, 724], "hem_bottom_R": [734, 738], "hem_top_L": 713, "hem_bottom_L": 726, "hem_bottom_centre": 735,
        "hem_bottom_right_lateral": {"865": 741, "889": 746, "919": 754},
        "V_tip": [780, 632], "face_centre_x": 786, "torso_edge_R": 940}
 },
 "metrics": {
  "1_size": {
   "lune_chord_width_at_hem": {"A_near": mA(152), "A_far_approx": mA(134), "B_right": mB(125), "note": "visible underboob width where the under-curve meets the hem; a lower bound of breast width (the widest part is under the shirt). A is turned, B frontal. B +-8 (lateral end under hair)."},
   "breast_height_bulge_start_to_fold": {"A_far": mA(126), "note": "+-12 px. Top = where the far silhouette starts to bulge (R25 y ~725); fold 851. Top not visible on any other breast. Low confidence."},
   "nipple_to_crease_lower_pole": {"A_near": mA(95), "A_far": mA(86), "B_right": mB(63)},
   "projection_estimate": {"HH_range": [0.13, 0.21], "at_HH333": [43, 70], "method": "turn model P*sin(t)=21.5 px with t 15-24 deg, and far-silhouette protrusion beyond the flank 24-32 px at t ~18 deg (allowing 0-10 px lateral overhang). No true profile in this group. Low-medium confidence."},
   "nipple_offset_from_midline": {"A_near": mA(108), "A_far": mA(151), "B_right": mB(110), "note": "B = 0.55 of the torso half-width (200)"},
   "medial_end_from_midline": {"A_near": mA(32), "B_right": mB(35), "B_left": mB(37)},
   "lateral_end_from_midline": {"A_near_projected": mA(184), "B_right": mB(160)},
   "torso_half_width": {"B": mB(200)}
  },
  "2_shape": {
   "lowest_point_vs_nipple_dx": {"A_near": 20, "A_far": 18, "B_right": -5, "B_left_vs_inferred": 8, "note": "B (frontal): the lowest crease point is directly under the nipple; A shifts 18-20 px toward the near side (turn)"},
   "lowest_point_along_chord_from_medial": {"A_near": 0.63, "B_right": 0.55},
   "depth_below_chord_over_half_chord": {"A_near": round(39 / 76, 2), "B_right": round(24 / 62.5, 2)},
   "medial_contour_angle_below_horizontal_first_10px": {"A_near_deg": [43, 50], "B_right_deg": 59},
   "lateral_rise_angle_last_10px": {"A_near_deg": [45, 56], "B_right": "hidden"},
   "nipple_position_across_chord_from_medial": {"A_near": round((1975 - 1900) / 152, 2), "B_right": round((849.4 - 775) / 125, 2)},
   "upper_pole_fraction_A_far": {"value": 0.33, "range": [0.29, 0.38], "note": "(nipple - bulge start)/(fold - bulge start); nipple at ~67 % of the height from the bottom; low confidence"},
   "far_silhouette_A": {"apex": [1701, 772], "apex_vs_nipple_level": "same level (nipple 765, +-5)", "upper_slope": "41 px out over 60 px down (34 deg from vertical) from (1742,712) to the apex, nearly straight", "hem_end_inset_from_apex_px": [6, 9], "lower_pole": "convex, tucks back 25-32 px over 49 px from the hem end (1707,802) to the fold (1733,851)", "protrusion_beyond_flank_px": [24, 32]},
   "gap_at_hem": {"A": mA(65), "A_tol": 10, "B": mB(72), "B_tol": 6},
   "gap_opening_below_hem": {"B": "119 px apart 13 px below the hem (y 750), ~160 px at y 760", "A": "~80 px 15 px below the hem, ~146 px 35 px below"}
  },
  "3_crop_top": {
   "hem_top_below_nipple": {"A_near": mA(28), "A_far": mA(24), "B_right": mB(18), "method": "nipple-bump centre to the hem upper outer ink edge in the same column"},
   "hem_bottom_below_nipple": {"A_near": mA(43), "A_far": mA(37), "B_right": mB(32)},
   "hem_top_as_fraction_of_lower_pole": {"A_near": 0.29, "A_far": 0.28, "B_right": 0.29},
   "hem_bottom_as_fraction_of_lower_pole": {"A_near": 0.45, "A_far": 0.43, "B_right": 0.51},
   "exposed_below_hem_depth": {"A_near": mA(51), "A_far": mA(54), "B_right": mB(32), "B_left": mB(30), "method": "hem lower outer ink edge to the top of the crease ink, at the lowest point"},
   "exposed_as_fraction_of_lower_pole": {"A_near": 0.54, "A_far": 0.63, "B_right": 0.51},
   "exposed_as_fraction_of_breast_height_A_far": {"value": 0.43, "range": [0.39, 0.47], "note": "54 / 126 +-12; low confidence"},
   "exposed_area_fraction": "not judgeable: the upper breast's outline is hidden under the shirt in both panels",
   "hem_band_thickness_outer_ink_to_outer_ink": {"A": mA(15), "B": mB(13.5), "red_core_px": [10, 11]},
   "hem_centre_V_dip": {"A": mA(11), "B": mB(5), "note": "B after removing the 2.3 deg tilt"},
   "hem_path": "nearly straight bridge: flat over each breast, a small V-dip at the centre front, and it drops 15-21 px toward each side as it wraps the torso (A near: 795 -> 816 over 60 px; B right: 734 -> 754 over 120 px)",
   "shirt_over_bust": "taut and plain white; no drag lines or folds across the bust; lavender-grey form shadow (#A8AEBC) on the far breast's upper/outer side and a grey wedge on the medial side of the near breast where the fabric bridges the gap (A); B shows only grey side wedges",
   "logo": "JIM'S DELIVERY sits on her LEFT breast's upper-lateral quadrant; its bottom edge is right at the top of the nipple bump (B: 3-4 px above; A: touching), its medial edge at the nipple x (A) or 22 px medial of it (B)",
   "neckline_and_sleeves": "red-trimmed V-neck; its tip is 0.17 HH above the nipple line in B (632 vs 706) and sits 34-40 px to her left of the bust midline in both panels; short white sleeves with a red band"
  },
  "4_barbells": {
   "count": "three separate bumps per breast (ball, nipple, ball) wherever visible",
   "nipple_bump_size": {"A_near": [35, 24], "B_right": [27.5, 25], "A_far": [20, 21], "at_HH333": {"A_near": [28.8, 19.8], "B_right": [22.3, 20.3]}},
   "ball_size": {"A": [12, 14], "B": [15, 15.6], "at_HH333": [10, 12.7]},
   "ball_centre_offsets_from_nipple_x": {"A_near": [-29, 30], "A_far": [-14, 27], "B_right": [-31, 27], "at_HH333": [-25, 24]},
   "ball_y_below_nipple_centre": {"A_near": [6, 7], "B_right": [3, 11]},
   "gaps_between_bumps_px": {"A": [5, 6], "B": [6, 10]},
   "bump_bottom_to_hem_top_px": {"A": [12, 15], "B": [4, 6]},
   "render": "A: ink arcs only (open brackets) on the white shirt. B: ink arc on one side and the bottom, grey shadow fill lower-right, white highlight upper-left, thin white halo",
   "agreement_with_G2_B": "G2 = B (nipple bumps 22x19, balls 12x10, +-23 at HH 333) matches B and is inside A's range"
  },
  "5_skin_and_tan": {
   "underboob_tone": "same tan family as the abdomen, not pale",
   "pale_band_under_hem": {"width_px": {"A": [8, 10], "B": [9, 10]}, "in_gap_px": [1, 3], "colours": {"A_near": col["A_near_band_just_under_hem"]["median_rgb"], "A_far": col["A_far_underboob_highlight"]["median_rgb"], "B_right": col["B_right_band_just_under_hem"]["median_rgb"]}, "note": "follows the hem on the breasts and on B's torso side, but not across the sternum gap; reads as tan strip + sheen; matches RULES_V15 crop strip (9 px on breasts, 4 between) in width; A's value is near the gloss-highlight value"},
   "vertical_tone_sequence_A_near_x1975": "hem ink 794-795 | pale band 797-804 | mid tone 805-815 (219,162,137) | light blob 816-833 (233,177,151) | core shadow gradient 834-843 down to (178,135,116) | crease ink 844-846 (94,61,54) | 2 px warm halo | rib skin (214,155,125)",
   "vertical_tone_sequence_B_right_x820": "hem ink 732-734 | pale band 736-740 (243-249,201-223,178-202) | 741-745 (239,181,160) | mid 746-763 (226,164,138) | 1 px light 764 | crease ink 765-766 (51,4,3) | rib skin (228,167,144), a touch lighter than the underboob",
   "colours": {k: {"rgb": v["median_rgb"], "hex": "#%02X%02X%02X" % tuple(v["median_rgb"]), "box": v.get("box_rot25") or v.get("box"), "frame": "R25" if "box_rot25" in v else "file"} for k, v in col.items()}
  },
  "6_ink_and_shading": {
   "crease_ink": {"A_near": {"width_px": [2, 4], "colour_darkest": [73, 37, 37], "structure": "three tapered strokes: medial side (1900-1940), bottom (1955-2005, thickest), lateral (2015-2052); short breaks/tapers between"},
                  "B": {"width_px": 2, "colour_darkest": [42, 7, 6], "structure": "one continuous stroke, tapering to 1 px at the medial end"}},
   "medial_contour": "inked in both (A 1.5-3 px brown; B 1-2 px), steep where it leaves the hem",
   "far_breast_silhouette_A": "bold black outer contour 5-7 px",
   "far_breast_medial_under_curve_A": "not inked, only a shading edge",
   "cel_shading": "lit upper-middle of the lune with a soft-edged light blob, darker medial/lower zone and a core shadow gradient into the crease; no strong cast shadow below the crease (2 px warm halo only)",
   "highlights": "glossy cream highlight streaks directly under the hem (A far breast #F6E4D4) and the pale band; light oval blob mid-lune (A near #E7B096)",
   "sweat": "sweat trails start under the hem in the sternum gap and run down (A R25 x 1880-1890; B drop at 705,783)"
  },
  "7_other": {
   "vertical_placement": {"B_crown_to_nipple_HH": round(633 / 410, 2), "B_chin_to_nipple_HH": round(224 / 410, 2), "B_crown_to_crease_HH": round(697 / 410, 2), "B_crown_to_hem_bottom_HH": round(665 / 410, 2), "A_nipple_to_navel_HH": round(372 / 404, 2), "A_crown_to_nipple_euclid_HH": [1.45, 1.46], "A_note": "A's head is tilted ~19 deg against the torso; use B and G1 (nipple 1.50-1.54) for levels"},
   "wide_set": "nipples at 0.55 of the torso half-width from the midline (B), same as our front; the breasts themselves are compact with a clear gap (medial ends 0.08 HH from the midline)",
   "bust_offset_from_head": "both panels draw the bust 34-40 px to her right of the V-neck tip and 46-67 px (B) to her right of the face/shoulder centre"
  }
 },
 "predicted_views_at_HH333": {
  "true_front": {
   "nipples_from_midline": 89, "medial_end_at_hem_from_midline": [26, 29], "gap_at_hem": [53, 59],
   "lateral_end_at_hem_from_midline": 130, "visible_lune_chord": [100, 125],
   "hem_top_below_nipple": [15, 23], "hem_bottom_below_nipple": [26, 35], "lowest_crease_below_nipple": [51, 78],
   "lowest_crease_x": "under the nipple (+-5)", "exposed_depth": [26, 43],
   "band_thickness": [11, 12], "centre_V_dip": [4, 9], "hem_over_breast": "flat, then down 15-20 px toward the side seams",
   "bumps": "nipple bump 22-29 x 20, balls 10-13, centres +-23-25, balls 2-9 px lower, bump bottoms 3-12 px above the hem top",
   "confidence": "medium: B is frontal but cut by hair; A is turned"},
  "true_profile": {
   "nipple_level_HH_below_crown": [1.50, 1.54], "upper_slope_above_nipple": [33, 50], "lower_pole_nipple_to_fold": [70, 78],
   "projection_nipple_from_chest": [43, 70], "hem_top_below_apex": [13, 23],
   "hem_front_end_behind_apex_line": [5, 7], "exposed_lower_pole_height": [42, 44],
   "shape": "nearly straight upper slope to an apex at nipple level, a full convex lower pole that tucks back to the fold",
   "confidence": "low-medium: no original in this group is a true profile; from A's far silhouette at ~18 deg and the turn model"}
 },
 "comparison_v14_front_at_HH333": {
  "note": "our rejected look, for orientation only (not a target)",
  "A_near_333": {"nipple_from_midline": 88, "hem_top": 23, "hem_bottom": 35, "lowest": 78, "exposed": 43, "medial_end": 26, "lateral_end": 152, "chord": 125},
  "B_right_333": {"nipple_from_midline": 89, "hem_top": 15, "hem_bottom": 25, "lowest": 51, "exposed": 26, "medial_end": 28, "lateral_end": 130, "chord": 102},
  "v14_333": {"nipple_from_midline": 92, "hem_top": 21, "hem_bottom": 34, "lowest": 66, "exposed": 32, "medial_end": "10-26", "lateral_end": 143, "chord": 133},
  "hem_shape_at_333": {"v14_centre_dip": 7, "originals_centre_dip": [4, 9], "v14_fall_within_40px_lateral_of_nipple": 20, "originals_fall_within_40px_lateral_of_nipple": [7, 10], "method": "red-core top edge per column on fix14/front/clothed_v14.png (596 at x 740-760, 601 at the nipple x 709, 621 at x 670); originals from the hem traces"},
  "reading": "v14 levels are inside or near the originals' ranges; the mismatch is the medial extent (gap 20-28 vs 53-59), each mound too wide (chord 133 vs 100-125), the shape and ink of the lune (faint 1 px crease, no medial contour vs a bold U with an inked steep medial side), the lateral hem fall, the missing bumps and the flat shading"
 },
 "contradictions": [
  "Bust width vs head: A's projected nipple spacing is 0.64 HH (true >= 0.64-0.67 after the turn) but B's is 0.53 HH; A's near lune chord is 0.38 HH vs B's 0.30. Both heads measure 404-410 px with the same eye-to-chin (165-170). The artist drew A's bust ~20 % wider relative to the head.",
  "Under-curve depth: A 0.13 HH exposed, 0.21-0.24 HH lower pole; B 0.08 HH exposed, 0.15 HH lower pole. Camera height and B's shrug may explain part; not separable.",
  "Hem top vs nipple in HH: A 0.059-0.069, B 0.044; but as a fraction of nipple-to-crease all three breasts agree at 0.28-0.29. The hem position is best transferred as that fraction.",
  "V-neck and head vs bust: in both panels the V tip sits 34-40 px to her left of the bust midline; in B the face/shoulder centre is 46-67 px to her left while the bust itself is symmetric. Use the bust's own landmarks for its midline.",
  "Previous fix16 MEASURE.md said each OG breast is 0.82-0.90 of the nipple spacing; in this group the visible lune chord is 0.57-0.59 of it (the full breast width is hidden under the shirt, so the two numbers measure different things).",
  "Barbell spacing ratio suggests a 26-41 deg turn for A; the other cues give 12-25 deg. The spacing is too noisy to use."
 ]
}
json.dump(J, open(OUT, 'w'), indent=1)
print('written', OUT)
