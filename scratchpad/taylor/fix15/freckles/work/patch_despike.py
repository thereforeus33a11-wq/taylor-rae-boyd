p = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/freckles/freckles14.py'
s = open(p).read()
old = """    keep2 = (length2 >= 22) & (ratio2 >= 3.5) & (mean_th >= 6.0)
    keep2[0] = False
    return lines | keep2[lab2]
"""
new = """    keep2 = (length2 >= 22) & (ratio2 >= 3.5) & (mean_th >= 6.0)
    keep2[0] = False
    softm = keep2[lab2]
    if softm.any():
        # a freckle sitting on a soft stroke is not part of the stroke: drop strong compact spikes
        med = np.zeros(n2, np.float32)
        for i in np.nonzero(keep2)[0]:
            med[i] = np.median(th[lab2 == i])
        mc = med[lab2]
        spike = softm & (th > np.maximum(2.5 * mc, mc + 18.0))
        if spike.any():
            ns, labs, sts, _ = cv2.connectedComponentsWithStats(spike.astype(np.uint8), 8)
            small = np.zeros(ns, bool)
            small[1:] = (sts[1:, 4] <= 30) & (np.maximum(sts[1:, 2], sts[1:, 3]) <= 8)
            sp = cv2.dilate(small[labs].astype(np.uint8), disk(1)).astype(bool) & (th > mc + 4.0)
            softm = softm & np.logical_not(sp)
    if return_parts:
        return lines, softm & np.logical_not(lines)
    return lines | softm
"""
assert old in s
s = s.replace(old, new)
s = s.replace("def line_mask(img, region=None, ink_thresh=100, tophat_r=4, min_dark=8):",
              "def line_mask(img, region=None, ink_thresh=100, tophat_r=4, min_dark=8, return_parts=False):")
old2 = """        lines = line_mask(out.astype(np.uint8), region)
        prot = lines.copy()"""
new2 = """        hard, softl = line_mask(out.astype(np.uint8), region, return_parts=True)
        lines = hard | softl
        prot = lines.copy()"""
assert old2 in s
s = s.replace(old2, new2)
old3 = """        dlin = edt(lines)
        near_line = dlin <= 2.5"""
new3 = """        dlin = edt(hard)                # ink lines; a soft shading stroke may carry freckles
        near_line = dlin <= 2.5"""
assert old3 in s
s = s.replace(old3, new3)
open(p, 'w').write(s)
print('patched')
