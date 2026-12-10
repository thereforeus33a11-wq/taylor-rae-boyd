import sys, numpy as np, cv2
FR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/freckles"
sys.path.insert(0, FR); import freckles14 as F
CT = FR + "/check_tool"
for v in ["back", "front", "herleft", "herright"]:
    z = np.load(f"{CT}/dump_{v}.npz")
    cc, cb, oc, ob = z["cc"].astype(int), z["cb"].astype(int), z["oc"].astype(int), z["ob"].astype(int)
    same0 = np.abs(cc - cb).max(-1) == 0
    same2 = np.abs(cc - cb).max(-1) <= 2
    diff_after = np.abs(oc - ob).max(-1)
    chg_c = np.abs(oc - cc).max(-1) > 0; chg_b = np.abs(ob - cb).max(-1) > 0
    # pixels that were identical skin before and differ after
    bad = same0 & (diff_after > 0)
    print(f"== {v}: identical-before px that differ after: {bad.sum()}  (max diff {diff_after[bad].max() if bad.any() else 0}), of which >=8: {(bad & (diff_after>=8)).sum()}")
    kc, kb, D = set(z["kc"].tolist()), set(z["kb"].tolist()), z["D"]
    print("  kept clothed:", len(kc), " kept bare:", len(kb), " clothed-only:", len(kc - kb))
    # bare-only dots whose footprint lies on skin visible in clothed and identical before
    vis_c = z["vis_c"]; shared = vis_c & same2
    n_part = 0; n_major = 0; ex = []
    for i in sorted(kb - kc):
        m, x0, y0 = F._dot_stamp(D[i])
        h, w = m.shape
        H, W = shared.shape
        ya, yb, xa, xb = max(y0, 0), min(y0 + h, H), max(x0, 0), min(x0 + w, W)
        sub = m[ya - y0:yb - y0, xa - x0:xb - x0]
        cov = sub > 0.08
        fr = (shared[ya:yb, xa:xb] & cov).sum() / max(cov.sum(), 1)
        if fr > 0: n_part += 1
        if fr >= 0.5: n_major += 1; ex.append((round(float(D[i,0]),1), round(float(D[i,1]),1), round(float(fr),2)))
    print(f"  bare-only dots overlapping clothed-visible shared skin: {n_part}; >=50% of footprint visible in clothed: {n_major}")
    print("   examples:", ex[:8])
    # per area
    names, offs = z["names"], z["offs"]
    for nm, (a, bnd) in zip(names, offs):
        sel = [i for i in range(a, bnd)]
        nb = sum(i in kb for i in sel); nc = sum(i in kc for i in sel)
        print(f"   {nm}: total {bnd-a}, kept bare {nb}, kept clothed {nc}")
