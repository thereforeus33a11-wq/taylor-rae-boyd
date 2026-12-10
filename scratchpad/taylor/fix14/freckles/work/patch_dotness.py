p = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/freckles/freckles14.py'
s = open(p).read()

helper = '''
def _dotness(L, mask=None, length=9, ndir=8):
    """Isotropic darkness: min over `ndir` directions of (median of a `length`-px line through the
    pixel - L). A dot is darker than its surroundings along every direction; a line is not along
    its own direction. Computed only inside the bounding box of `mask`."""
    H, W = L.shape
    out = np.zeros((H, W), np.float32)
    if mask is not None:
        ys, xs = np.nonzero(mask)
        if len(ys) == 0:
            return out
        pad = length
        y0, y1 = max(0, ys.min() - pad), min(H, ys.max() + pad + 1)
        x0, x1 = max(0, xs.min() - pad), min(W, xs.max() + pad + 1)
    else:
        y0, y1, x0, x1 = 0, H, 0, W
    A = L[y0:y1, x0:x1].astype(np.float32)
    h = length // 2
    Ap = cv2.copyMakeBorder(A, h, h, h, h, cv2.BORDER_REPLICATE)
    best = None
    for k in range(ndir):
        a = math.pi * k / ndir
        offs = [(int(round(t * math.sin(a))), int(round(t * math.cos(a)))) for t in range(-h, h + 1)]
        stack = np.stack([Ap[h + dy:h + dy + A.shape[0], h + dx:h + dx + A.shape[1]] for dy, dx in offs], 0)
        d = np.median(stack, 0) - A
        best = d if best is None else np.minimum(best, d)
    out[y0:y1, x0:x1] = best
    return out

'''
anchor = "def line_mask(img, region=None"
assert anchor in s and "_dotness" not in s
s = s.replace(anchor, helper.lstrip('\n') + "\n" + anchor, 1)

old = """    if return_parts:
        return lines, softm & np.logical_not(lines)
    return lines | softm
"""
new = """    # a freckle touching a line's soft edge or a shading band is not part of the line: remove small
    # isotropic dark spikes (dark along every direction) from both masks
    allm = lines | softm
    if allm.any():
        dn = _dotness(L, allm)
        spike = allm & (dn > np.maximum(12.0, 0.55 * th)) & (L >= ink_thresh * 0.6)
        if spike.any():
            ns, labs, sts, _ = cv2.connectedComponentsWithStats(spike.astype(np.uint8), 8)
            small = np.zeros(ns, bool)
            small[1:] = (sts[1:, 4] <= 30) & (np.maximum(sts[1:, 2], sts[1:, 3]) <= 7)
            sp = cv2.dilate(small[labs].astype(np.uint8), disk(1)).astype(bool) & (dn > 5.0)
            lines = lines & np.logical_not(sp)
            softm = softm & np.logical_not(sp)
    if return_parts:
        return lines, softm & np.logical_not(lines)
    return lines | softm
"""
assert old in s
s = s.replace(old, new)
open(p, 'w').write(s)
print('patched')
