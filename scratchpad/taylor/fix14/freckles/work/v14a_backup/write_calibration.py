#!/usr/bin/env python3
"""Assemble calibration.json from the comic measurements (calibrate.py -> work/cal_measure.json), the
dot-size decision (dot_size_check.py), the tool parameters in use (freckles14.CAL) and the 1x numbers
measured on the demo renders (make_demos.py -> demo/<view>_stats.json).

freckles14 reads calibration.json["tool_params"] at import, so this file is written from CAL itself and
the two can never disagree."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import freckles14 as F  # noqa: E402


def hexc(rgb):
    return "#%02X%02X%02X" % tuple(int(round(v)) for v in rgb)


def main():
    with open(os.path.join(HERE, "work", "cal_measure.json")) as f:
        m = json.load(f)
    areas = {}
    for name, a in m["areas"].items():
        areas[name] = {}
        for mode, r in a.items():
            areas[name][mode] = {}
            for reg, v in r.items():
                if not isinstance(v, dict):
                    continue
                keep = {k: v[k] for k in ("n", "mean_per50", "win_max", "win_p90", "win_median", "d_median",
                                          "d_p10", "d_p90", "d_max", "contrast_median", "contrast_p90",
                                          "clark_evans", "nn_median_tpx", "core_dark", "core_median",
                                          "core_faint", "bg_median", "mult_dark", "mult_median", "mult_faint")
                        if k in v}
                for k in ("core_dark", "core_median", "core_faint", "bg_median"):
                    if k in keep:
                        keep[k + "_hex"] = hexc(keep[k])
                if v.get("win_max", 0) == 0:
                    for k in ("win_max", "win_p90", "win_median"):
                        keep.pop(k, None)
                    keep["note"] = "area narrower than a 50x50 window: only the area mean is meaningful"
                areas[name][mode][reg] = keep
    face = dict(m["face"])
    for k in ("core_dark", "core_median", "core_faint", "bg_median"):
        face[k + "_hex"] = hexc(face[k])

    verification = {}
    for v in ("back", "front", "herleft", "herright"):
        p = os.path.join(HERE, "demo", v + "_stats.json")
        if not os.path.exists(p):
            continue
        with open(p) as f:
            d = json.load(f)
        verification[v] = dict(
            acceptance_passed="%d/%d" % (sum(c["ok"] for c in d["acceptance"]), len(d["acceptance"])),
            erase=d["erase"],
            areas={a: dict(dots=s["count"], drawn_bare=s["drawn_bare"], drawn_clothed=s["drawn_clothed"],
                           drawn_bare_on_tan=s["drawn_bare_on_tan"], size=s.get("size"),
                           visible_1x={img: {rn: {k: (round(x[k], 2) if isinstance(x[k], float) else x[k])
                                                  for k in ("detected", "mean_per50", "win_max", "win_p90",
                                                            "d_median", "contrast_median")}
                                             for rn, x in r.items()}
                                       for img, r in s.get("visible_1x", {}).items()})
                   for a, s in d["stats"].items()})

    cal = dict(
        about="Calibration of the v14 body freckles (spec section 8) against the comic close-ups. All 'at "
              "turnaround' numbers are measured on the comic scaled to turnaround size with the same 1x "
              "detector that checks the renders (freckles14.detect_dots, min_contrast 8, max_d 6). Densities "
              "are visible dots per 50x50 px.",
        scale=dict(
            dbcb6747=dict(factor=0.621, how="rear close-up, both cheeks: hip width outline to outline 825 px "
                          "(left outline x~172, right x~997, y 350-450) vs back v13 512 px (x~571-574 to "
                          "1081-1085, y 1140-1160); per cheek 412 vs 256 px -> 0.621 both ways"),
            p1_page_9a2d88df=dict(factor=round(0.621 / 1.548, 4), how="dbcb6747 is a crop of page p1 at 1.548 "
                                  "page px per close-up px (origin -3, 1595); the page gives the same dots at "
                                  "higher resolution"),
            _3401617f=dict(factor=0.63, how="side-back close-up from the same page p1 (same 1.548 page scale "
                           "as dbcb6747 -> 0.621); thigh depth just below the buttock ~440 px (tilt-corrected) "
                           "vs herleft v13 280 px -> 0.61-0.64"),
            eb06e4b5=dict(factor=0.98, how="rear from below (page p3): hip width ~520 px vs 512 px; little "
                          "dot detail at that size, used only as a cross-check"),
            identical_files="54c7567f = dbcb6747, e7c77282 = 3401617f, de98bf99 = eb06e4b5 (byte-identical)"),
        comic_measurements=areas,
        face_reference=dict(face, where="front clothed_v13 cheeks (735-800, 285-330) and (830-905, 280-330)",
                            note="the face freckles are smaller (d 1.1 px) and darker/redder than the body "
                                 "freckles; they are approved canon and never changed"),
        targets=dict(
            crescent_visible_per50=dict(mean=[25, 37], win_max=[43, 51], win_p90=[40, 44],
                                        source="dbcb_L 37.4 / 50.9 / 44.4, page p1_L 30.9 / 43.2 / 39.9, "
                                               "dbcb_R 25.0 (narrow strip, mean only)"),
            tan_below_crescent_visible_per50=dict(mean=[15, 25], win_max=[36, 41],
                                                  source="dbcb_L tan 24.5, p1_L tan 23.4, 3401 (all tan) 15.3"),
            upper_buttock_visible_per50=[3, 8],
            shoulders_visible_per50="light dusting: mean <= ~8, never more than ~25 in any 50x50 window",
            visible_diameter_px=dict(median=[1.95, 2.26], p90=[3.0, 3.4], max=[4.0, 5.2]),
            contrast=dict(pale_median=[27, 32], pale_p90=[55, 62], tan_median=[18, 25], tan_over_pale=[0.6, 0.8]),
            colour_multiplier_core_over_skin_at_turnaround=dict(
                dark=areas["dbcb_L"]["at_turnaround"]["pale"]["mult_dark"],
                typical=areas["dbcb_L"]["at_turnaround"]["pale"]["mult_median"],
                faint=areas["dbcb_L"]["at_turnaround"]["pale"]["mult_faint"]),
            clumping=dict(
                clark_evans_detected_1x=[1.16, 1.33],
                note="The 1x detector merges dots closer than ~1 px gap, which pushes R up: a purely random "
                     "(Poisson) pattern at crescent density measures R 1.20-1.30 with it. The comic's 1.25-1.35 "
                     "therefore means 'about random, a little clumped' at the true resolution; native-resolution "
                     "tan regions measure 0.92-1.09. The tool's own dot list is checked instead: R 0.6-1.2 "
                     "(clumped to random, never even), touching share 0.08-0.50 in the dense crescent."),
            tone_variation="mixed: about a quarter dark, half typical, a quarter-third faint; dark dots are a "
                           "little larger on average (as in the comic)"),
        decisions=dict(
            dot_size=dict(
                chosen="size_median 2.05 px (lognormal sigma 0.28, 1.25-3.6 px) = visible half-max median 2.26 px "
                       "at 1x, the comic's 2.26",
                sheet="demo/calibration_dot_size_1x.png and _3x.png (dot_size_check.py)",
                measured={"x0.75": dict(visible_per50=32.3, d_median=1.95, contrast_median=25.0,
                                        look="fine grey sand at 1x, too uniform at 3x"),
                          "x1.00": dict(visible_per50=27.2, d_median=2.26, contrast_median=27.6,
                                        look="matches the comic crescent at 1x and 3x (chosen)"),
                          "x1.30": dict(visible_per50=20.8, d_median=2.52, contrast_median=29.1,
                                        look="blotchy, reads as spots/moles at 1x")},
                note="the detector counts fewer visible dots for bigger dots (neighbours merge), so the visual "
                     "comparison, not the count, decided the size"),
            density_unit="maps store expected dots per 50x50 px of the field (before clothing/lines hide "
                         "any); the 1x detector sees ~55-65% of them as separate dots in the dense crescent "
                         "(merges and the faintest specks), so a map peak of 55-66 gives the comic's ~28-40 "
                         "visible",
            tan_strength="0.5 (dots on tan keep half their darkening; tan/pale contrast 0.6-0.8 as in the comic)",
        ),
        render_verification=verification,
        acceptance=F.ACCEPT,
        tool_params=F.CAL,
    )
    with open(os.path.join(HERE, "calibration.json"), "w") as f:
        json.dump(cal, f, indent=1)
    print("wrote calibration.json")


if __name__ == "__main__":
    main()
