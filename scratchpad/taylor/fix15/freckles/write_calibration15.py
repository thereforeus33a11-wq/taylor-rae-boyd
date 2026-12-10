#!/usr/bin/env python3
"""Write calibration.json for freckles15 (tool_version "15").

Sources: the tool's own parameters (CAL, V15, FACTORS_*, *_SAMPLE, SPOT_PARAMS, TAN_ANCHORS, ACCEPT15,
ZONE_ORDER), the v14b comic measurements (legacy_v14/calibration_v14b.json: scale, comic_measurements,
face_reference, v14b targets), the demo comic scales (make_demos15.COMIC) and the demo results
(demo/densities.json, demo/acceptance_summary.json, demo/crossview.json, demo/repaint/*_repaint_check.json).

`tool_params` is CAL exactly as the module defines it, so freckles15 reading it back changes nothing.
Usage: python3 write_calibration15.py      (after make_demos15.py and the repaint checks)
"""
import glob
import json
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import freckles15 as F  # noqa: E402
import make_demos15 as MD  # noqa: E402


def load(p, default=None):
    if not os.path.exists(p):
        return default
    with open(p) as f:
        return json.load(f)


def main():
    old = load(os.path.join(HERE, "legacy_v14", "calibration_v14b.json"), {})
    dens = load(os.path.join(HERE, "demo", "densities.json"), {})
    summ = load(os.path.join(HERE, "demo", "acceptance_summary.json"), {})
    cv = load(os.path.join(HERE, "demo", "crossview.json"), [])
    rep = {}
    for p in sorted(glob.glob(os.path.join(HERE, "demo", "repaint", "*_repaint_check.json"))):
        r = load(p)
        rep["%s/%s" % (r["view"], r.get("tag"))] = {
            k: r[k] for k in ("params", "method", "med_e", "repaint", "repainted", "levels_clean", "levels_repainted",
                              "thresholds_repainted", "truth_tee_in_TEE", "truth_tan_in_TAN", "truth_denim_in_DENIM",
                              "boundary_shift_px", "map_truth", "acceptance_n", "criteria", "ok") if k in r}
        rep["%s/%s" % (r["view"], r.get("tag"))]["acceptance_failed"] = [c["name"] for c in r.get("acceptance_failed", [])]
    scale = dict(old.get("scale", {}))
    for k, c in MD.COMIC.items():
        if k in ("9a2d88df", "6df88b20"):
            scale[k + "_demo_crops"] = dict(factor=c["scale"], how=c["how"])
    out = dict(
        about=("Calibration of the v15 body freckles (DECISIONS L1, L2, L5, L6; research/RULES_J.md J4.1-J4.4). "
               "Densities are expected dots per 50x50 px of the field (the map); 'visible_1x' numbers are what the "
               "v14b 1x detector (detect_dots, min_contrast 8, max_d 6) finds in the render. The patch level is "
               "the v14b-calibrated comic crescent density (map 78-85); everything else is set relative to it."),
        tool_version=F.TOOL_VERSION,
        tool_params=dict(F.CAL),
        v15_params={k: (list(v) if isinstance(v, tuple) else v) for k, v in F.V15.items()},
        factors_tan=F.FACTORS_TAN,
        factors_tee=F.FACTORS_TEE,
        patch_sample={k: (list(v) if isinstance(v, tuple) else v) for k, v in F.PATCH_SAMPLE.items()},
        scatter_sample={k: (list(v) if isinstance(v, tuple) else v) for k, v in F.SCATTER_SAMPLE.items()},
        spot_params={k: (list(v) if isinstance(v, tuple) else v) for k, v in F.SPOT_PARAMS.items()},
        tan_anchors=F.TAN_ANCHORS,
        input_guards={k: (list(v) if isinstance(v, tuple) else v) for k, v in F.GUARD15.items()},
        expected_checks={v: F.expected_checks(dict(name=v)) for v in ("front", "back", "herleft", "herright")},
        acceptance=dict(limits={k: (list(v) if isinstance(v, tuple) else v) for k, v in F.ACCEPT15.items()},
                        zone_order=[[s, list(d)] for s, d in F.ZONE_ORDER]),
        targets_v15=dict(
            patch_core_map=dict(target=F.V15["patch_target"], range=[78, 85],
                                source="L6: the v14b-calibrated comic crescent (map 78-85 for 31-35 visible at 1x)"),
            scatter_densest_over_patch=dict(target=round(1 / 3, 3), source="L6: densest scatter zone ~1/3 of the patch"),
            L=dict(value=round(F.V15["L"], 3), how="81 / 3 / 1.6 (forearm P/Lat and thigh A carry factor 1.6)"),
            under_tee=dict(value="0.05-0.4 x L", source="J4.3 zone map; soft ramps W 25 (sleeve, V-neck), 80 (crop hem, "
                                                      "G3 default b; --w-crop 40 = G3 a)"),
            hands=dict(value="hand_factor x L on the backs of the hands; code default 0 (G4 a), the rulebook run 1.4 "
                             "(G4 c), palms 0", source="RULES_V15 rev 2 G4 / T4; J4.3"),
            shorts_ramp=dict(W=F.V15["W_denim"], source="L6: crisp, W 7-14"),
            covered_spots="per buttock 1-2 faint spots; front hip/groin 0-1 faint spot; no moles (L1 'at most one or two "
                          "faint spots'; RULES_V15 T2); >= 15 px from cleft, hem, tan line; not mirrored (L2)",
            zero_zones="band-aid, strap marks, palms, soles, nipples/areolae, navel ring, pubic tuft, face, hair, ink",
            fold="0 within 3 px of the gluteal fold, x0.5 within 10 px",
            cleft="inner third x0.35; last 20 px at the crotch end 0; no cleft-end lobes",
            patch_extent="down the backs of the thighs, faded to the scatter level by mid-thigh (t = 0.55)"),
        demo=dict(inputs=summ.get("inputs"), params=summ.get("params"), acceptance=summ.get("views"),
                  crossview=summ.get("crossview"),
                  densities=dens),
        repaint_test=rep,
        v14b=dict(scale_note="unchanged from v14b", targets=old.get("targets"), decisions=old.get("decisions"),
                  acceptance=old.get("acceptance")),
        scale=scale,
        comic_measurements=old.get("comic_measurements"),
        face_reference=old.get("face_reference"),
    )
    with open(os.path.join(HERE, "calibration.json"), "w") as f:
        json.dump(out, f, indent=1, default=float)
    print("calibration.json written (tool_version %s)" % F.TOOL_VERSION)


if __name__ == "__main__":
    main()
