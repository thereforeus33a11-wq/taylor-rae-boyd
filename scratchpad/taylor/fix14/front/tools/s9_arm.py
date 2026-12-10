import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
F = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front'

SLV = [(1000, 622.2), (1010, 616.2), (1018, 611.4), (1025, 607.2), (1034, 600.6), (1043, 594.4)]


def inner_arm_block(C):
    """her left inner arm under the sleeve: the pale band reaches the arm contour (no mid-tone block with a vertical
    edge); it darkens only slightly toward the contour."""
    H, W = C.shape[:2]; g = L(C)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    cx = [p[0] + 0.5 for p in SLV]; cy = [p[1] + 0.5 for p in SLV]
    curve = np.interp(xx + 0.5, cx, cy)
    above = (yy + 0.5) < curve
    box = (xx >= 1000) & (xx < 1040) & (yy >= 596) & (yy < 626)
    ink = g < 110
    # contour inner edge per row
    edge = np.full(H, 0.0)
    for y in range(596, 626):
        xs = [x for x in range(996, 1013) if g[y, x] < 60]
        edge[y] = (max(xs) + 1) if xs else 1003
    right_of_contour = xx >= edge[:, None]
    R_ = box & above & right_of_contour & (xx < 1015) & ~ink
    band_src = box & (yy + 0.5 < curve - 1.2) & (xx >= 1015) & (g > 185) & ~ink
    fill = nc_fill(C, ~band_src, valid=band_src)
    sh = 1.0 - 0.06 * np.clip((1014 - xx) / 9.0, 0, 1)
    fill = fill * sh[..., None]
    a = np.clip(curve - (yy + 0.5) + 0.5, 0, 1)                  # band coverage along the lower edge
    ai = np.clip((150 - g) / 130.0, 0, 1)                         # contour AA stays
    new = C * (1 - a[..., None]) + fill * a[..., None]
    new = new * (1 - ai[..., None]) + INK * ai[..., None]
    R0, G0, B0 = C[..., 0], C[..., 1], C[..., 2]
    skinlike = (G0 > 95) & (R0 - B0 > 20) & (yy >= 602)
    skinlike = cv2.erode(skinlike.astype(np.uint8), np.ones((1, 1), np.uint8)).astype(bool)
    w = (box & right_of_contour & (xx < 1016) & ((yy + 0.5) < curve + 1.5) & (skinlike | (ai > 0) & (yy >= 604))).astype(np.float32)
    w *= np.clip((1016 - xx) / 2.0, 0, 1)
    return C * (1 - w[..., None]) + new * w[..., None]


if __name__ == '__main__':
    C = load(F + '/work/c_s8.png')
    C = inner_arm_block(C)
    save(C, F + '/work/c_s9.png')
