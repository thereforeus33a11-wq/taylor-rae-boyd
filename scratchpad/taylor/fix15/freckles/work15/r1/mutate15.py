"""Mutation tests for acceptance15 (r1 review: 'acceptance masks patch_share >= 0.5 in the ramp checks,
mutation tests pass'). usage: mutate15.py view  (needs work15/r1/q_<view>_dots.json from quick.py)"""
import sys, json, numpy as np
sys.dont_write_bytecode = True
FR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles"
sys.path.insert(0, FR)
import freckles15 as F
F.V15["hand_factor"] = 1.4
from scipy import ndimage as ndi
v = sys.argv[1]
view = F.load_view(v)
c = F.load_rgb(FR + "/demo/in/%s_clothed.png" % v)[..., :3]
b = F.load_rgb(FR + "/demo/in/%s_bare.png" % v)[..., :3]
masks = F.view_masks15(c, b, view)
dd = F.density15(view, masks)
D0 = F.as_dots(F.dots_from_json(json.load(open(FR + "/work15/r1/q_%s_dots.json" % v))))
z = masks["zone"]; dden = dd["d_den"]; ps = dd["patch_share"]; vis = F.freckle_visible(masks)
H, W = z.shape
fr = D0[:, 9] == F.KIND_FRECKLE
template = D0[fr][0].copy()
xi = np.clip(D0[:, 0].astype(int), 0, W - 1); yi = np.clip(D0[:, 1].astype(int), 0, H - 1)
out = {}

def mk(x, y, kind=F.KIND_FRECKLE):
    r = template.copy(); r[0] = x; r[1] = y; r[2] = 2.2; r[5] = 1; r[9] = kind; return r

BASE = []


def run(name, D, must=None):
    res = F.apply_view15(view, c, b, dots=D, masks=masks)
    st = F.stats15(view, res, detect=False)
    acc = F.acceptance15(view, res, st)
    bad = [a["name"] for a in acc if not a["ok"]]
    if must is None:
        BASE[:] = bad          # the detector-only checks fail as "not evaluated" without detect
    new_ = [x for x in bad if x not in BASE]
    caught = None if must is None else bool(new_)
    print("%-62s checks %d, new failures %s %s" % (name, len(acc), new_ if must is not None else bad,
                                                   "" if must is None else ("CAUGHT" if caught else "MISSED")), flush=True)
    prof = {a["name"]: a["value"][0] for a in acc if a["name"].startswith("drawn_profile")}
    out[name] = dict(failed=bad, new_failures=new_, caught=caught, profiles=prof)

rng = np.random.default_rng(1)
run("baseline (--dots-in of the quick run)", D0)
if (ps > 0.9).any():
    cand = np.argwhere((z == F.Z_TAN) & vis & (dden >= 4) & (dden < 9) & (ps > 0.9) & (masks["sil_dist"] > 30))
    sel = cand[rng.choice(len(cand), min(80, len(cand)), replace=False)]
    run("M2 +80 dots in a 4-9 px band along the shorts line (patch)",
        np.concatenate([D0, np.array([mk(x + 0.5, y + 0.5) for y, x in sel])], 0),
        ["drawn_profile_denim_patch", "drawn_profile_denim", "ramp_half_denim", "ramp_at_line_denim"])
    inpatch = fr & (ps[yi, xi] > 0.9) & (dden[yi, xi] > 14) & (dden[yi, xi] < 40)
    run("M2b remove patch dots 14-40 px from the line", D0[~inpatch],
        ["drawn_profile_denim_patch", "drawn_profile_denim", "zone_drawn_vs_map", "patch_core_visible_bare"])
    inpatch = fr & (ps[yi, xi] > 0.5) & (dden[yi, xi] < 12)
    run("M2c remove patch dots within 12 px of the line (hard edge)", D0[~inpatch],
        ["drawn_profile_denim_patch", "drawn_profile_denim"])
# M3: hard tee edge: remove tee-zone ramp dots (TEE side within W of the line) and add a dense row band
dt = dd["d_tee"]
cand = np.argwhere((z == F.Z_TAN) & vis & (dt >= 0) & (dt < 5) & (masks["sil_dist"] > 20))
if len(cand) > 60:
    sel = cand[rng.choice(len(cand), 60, replace=False)]
    run("M3 +60 dots within 5 px of the tee line",
        np.concatenate([D0, np.array([mk(x + 0.5, y + 0.5) for y, x in sel])], 0),
        ["drawn_profile_tee", "ramp_at_line_tee", "beyond_ramp_band_tee"])
# M4: empty strip along the clothed hems
occ = masks["occ_clothed"]
docc = ndi.distance_transform_edt(~occ)
strip = fr & (docc[yi, xi] < 12)
run("M4 remove all dots within 12 px of the clothed hems (%d)" % strip.sum(), D0[~strip], ["clothed_hem_band"])
# M5: one zone drawn light (r1 realism: herright forearm 0.73 of herleft)
parts = dd["parts"]
keys = F.zone_keys(view, dd, masks)
st0 = F.stats15(view, F.apply_view15(view, c, b, dots=D0, masks=masks), detect=False)
big = sorted(((e["map_mean"] * e["area_px"] / 2500, k) for k, e in st0["zones"].items() if k.endswith("/tan")), reverse=True)
kz = [k for n, k in big if "forearm" in k or "shank" in k][:1] or [big[0][1]]
zk, znames = keys
print("light zone:", kz)
if kz[0] in znames:
    inz = fr & (zk[yi, xi] == znames.index(kz[0]))
    drop = inz & (rng.random(len(D0)) < 0.3)
    run("M5 drop 30 %% of the dots in %s" % kz[0], D0[~drop], ["zone_drawn_vs_map"])
# M6: a dark mole and extra spots under the shorts
sp = [k for k in view.get("spot_regions", {})]
if sp:
    r = view["spot_regions"][sp[0]]
    pm = F.poly_mask((H, W), r["poly"])
    yx = np.argwhere(pm)[len(np.argwhere(pm)) // 2]
    m = mk(yx[1] + 0.5, yx[0] + 0.5, F.KIND_MOLE); m[2] = 4.0
    run("M6 + a mole at %s" % sp[0], np.concatenate([D0, m[None]], 0), ["spots_covered", "spots_faint"])
# M7: every dot doubled 3 px to the right
D7 = D0[fr].copy(); D7[:, 0] += 3.0
run("M7 every freckle doubled 3 px away", np.concatenate([D0, D7], 0), ["zone_drawn_vs_map", "line_clumps_bare", "isolated_specks_bare"])
json.dump(out, open(FR + "/work15/r1/mut/mut_%s.json" % v, "w"), indent=1)
