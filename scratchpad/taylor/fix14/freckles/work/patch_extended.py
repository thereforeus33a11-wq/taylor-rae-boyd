p = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/freckles/freckles14.py'
s = open(p).read()
old = """            if ring.sum() >= 6 and (dark[ya:yb, xa:xb][ring] > 0.35 * pk).mean() > 0.22:
                continue
"""
new = """            if ring.sum() >= 6 and (dark[ya:yb, xa:xb][ring] > 0.35 * pk).mean() > 0.22:
                continue
            # a dot (or a clump of a few) is a closed island: the darker-than-half-peak area around it must
            # not run on past ~1.5 dot sizes (a tan-line corner, a shadow wedge or a band would)
            Rx = int(math.ceil(max_d * 1.5)) + 2
            pyg, pxg = y0 + py, x0 + px
            wa, wb = max(0, pyg - Rx), min(H, pyg + Rx + 1)
            va, vb = max(0, pxg - Rx), min(W, pxg + Rx + 1)
            isl = ((dark[wa:wb, va:vb] > 0.5 * pk) & region[wa:wb, va:vb]).astype(np.uint8)
            nl, ll = cv2.connectedComponents(isl, connectivity=8)
            lid = ll[pyg - wa, pxg - va]
            if lid > 0:
                comp = ll == lid
                if comp[0, :].any() or comp[-1, :].any() or comp[:, 0].any() or comp[:, -1].any():
                    continue
"""
assert old in s
s = s.replace(old, new)
open(p, 'w').write(s)
print('ok')
