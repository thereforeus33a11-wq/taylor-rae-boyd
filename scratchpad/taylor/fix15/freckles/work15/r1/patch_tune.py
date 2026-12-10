import sys, json, numpy as np
sys.dont_write_bytecode = True
FR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles"
sys.path.insert(0, FR)
import freckles15 as F
vname = sys.argv[1]
cfg = json.loads(sys.argv[2])
for k, v in cfg.get("PS", {}).items(): F.PATCH_SAMPLE[k] = tuple(v) if isinstance(v, list) else v
for k, v in cfg.get("V", {}).items(): F.V15[k] = v
IN = FR + "/demo/in/"
view = F.load_view(vname)
c = F.load_rgb(IN + vname + "_clothed.png")[..., :3]; b = F.load_rgb(IN + vname + "_bare.png")[..., :3]
masks = F.view_masks15(c, b, view)
H, W = masks["zone"].shape
out = []
for so in range(int(cfg.get("n", 3))):
    res = F.apply_view15(view, c, b, masks=masks, seed_offset=so)
    dd = res["dd"]
    regs = F.named_regions(view, res)
    cm = regs["patch_core"]
    D = res["dots"][res["kept_bare"]]; D = D[D[:, 9] == 0]
    xi = np.clip(D[:, 0].astype(int), 0, W - 1); yi = np.clip(D[:, 1].astype(int), 0, H - 1)
    sel = cm[yi, xi]
    nn = F.inhom_nn_index(D[sel, :2], dd["dens"], cm, seed=0)
    # Clark-Evans on core
    ce = F.clark_evans(D[sel, :2].astype(np.float64), cm.sum())
    # quadrat VMR vs map (25 px cells)
    cnt = np.zeros((H // 25 + 1, W // 25 + 1)); expc = np.zeros_like(cnt)
    np.add.at(cnt, (yi[sel] // 25, xi[sel] // 25), 1)
    ys, xs = np.nonzero(cm)
    np.add.at(expc, (ys // 25, xs // 25), dd["dens"][ys, xs] / 2500)
    full = np.zeros_like(cnt); np.add.at(full, (ys // 25, xs // 25), 1)
    q = full >= 500
    r = cnt[q] - expc[q] * (cnt[q].sum() / expc[q].sum())
    vmr = (r ** 2).sum() / max(expc[q].sum() * (cnt[q].sum() / expc[q].sum()), 1e-6)
    out.append((round(float(dd["dens"][cm].mean()), 1), round(nn, 3), round(float(ce if np.isscalar(ce) else ce[0]), 3), round(float(vmr), 2), round(sel.sum() / cm.sum() * 2500, 1)))
print(vname, cfg, out)
