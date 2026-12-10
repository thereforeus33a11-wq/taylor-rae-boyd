import sys, numpy as np, cv2
FR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/freckles"
sys.path.insert(0, FR); import freckles14 as F
for v in ["back", "front", "herleft", "herright"]:
    z = np.load(f"{FR}/check_tool/dump_{v}.npz")
    for nm, before, after, vis, lines in (("clothed", z["cc"], z["oc"], z["vis_c"], z["lines_c"]), ("bare", z["cb"], z["ob"], z["vis_b"], z["lines_b"])):
        dif = np.abs(after.astype(int) - before.astype(int)).max(-1)
        L = F.lum(before)
        ink = L < 110
        nonvis = ~vis
        print(f"{v:8s} {nm:7s} changed px {int((dif>0).sum()):6d}; on non-visible px {int(((dif>0)&nonvis).sum()):5d} (max {int(dif[nonvis].max())}); on ink(L<110) {int(((dif>0)&ink).sum())} (max {int(dif[ink].max()) if ink.any() else 0}); on line mask {int(((dif>0)&lines).sum())} (max {int(dif[lines].max())})")
        # hard pixel check: per changed connected blob, peak delta and whether it's a single hard pixel
        ch = (dif >= 6).astype(np.uint8)
        n, lab, st, _ = cv2.connectedComponentsWithStats(ch, 8)
        single = 0; hard = 0
        for i in range(1, n):
            if st[i, 4] == 1:
                y, x = np.argwhere(lab == i)[0]
                nb = dif[max(0,y-1):y+2, max(0,x-1):x+2].copy(); pk = nb[1,1] if nb.shape == (3,3) else nb.max()
                single += 1
                if nb.shape == (3,3) and np.sort(nb.ravel())[-2] < 0.25 * pk and pk >= 15: hard += 1
        print(f"           blobs(>=6) {n-1}, single-pixel blobs {single}, hard isolated pixels (neighbours <25% of peak, peak>=15): {hard}")
