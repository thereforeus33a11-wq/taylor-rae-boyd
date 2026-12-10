import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from s6_waist import denim_specks
F = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front'

BAND_LO_L = [(728, 1187.6), (732, 1188.9), (740, 1192.2), (748, 1195.8), (756, 1199.3),
             (762, 1202.0), (767, 1204.5), (772.5, 1207.2)]


def legband_left(C):
    """her right inner thigh: band lower edge near the crotch as one smooth crisp edge (no stairs, no extra
    highlight stripe)."""
    g = L(C); ink = dil(g < 100, 1)
    R, G_, B = C[..., 0], C[..., 1], C[..., 2]
    band = (R > 200) & (G_ > 158) & (G_ < 205) & (B < G_ - 15) & ~ink
    tan = (R > 140) & (G_ < 150) & (G_ > 90) & (B < G_ - 5) & ~ink
    H, W = g.shape
    xx = np.arange(W)[None, :].repeat(H, 0)
    ok = xx <= 772
    pts = [(x + 0.5, y) for x, y in BAND_LO_L]
    # curve runs rightwards: side A (sd>0) is below (tan), side B above (band)
    out, _ = reedge(C, pts, (695, 1165, 780, 1222), r=2.4, soft=0.6, src_w=2.5, protect=ink | ~ok,
                    validA=tan & ok, validB=band & ok, ramp_t=0.12)
    # the stepped shadow edge just under the band: soften inside the tan only
    sd, tp, _ = curve_field(pts, (695, 1165, 780, 1222), ss=1)
    SD = np.full((H, W), -99.0, np.float32); SD[1165:1222, 695:780] = sd
    zone = (SD > 1.8) & (SD < 11) & ok & ~ink & (xx >= 730)
    out = masked_blur(out, zone, 1.3, feather=1.0)
    return out


def cuff_left(C):
    g = L(C); ink = dil(g < 100, 1)
    meas = []
    for x in range(596, 681, 2):
        col = g[1115:1160, x]
        for i in range(1, 45):
            if col[i] >= 165 and col[i - 1] < 165 and col[i - 1] > 60:
                meas.append((x, 1115 + i - 1 + 0.5 + (165 - col[i - 1]) / (col[i] - col[i - 1]))); break
    mx, my = np.array(meas).T
    p = np.polyfit(mx, my, 2); r = my - np.polyval(p, mx); k = np.abs(r) < 1.5; p = np.polyfit(mx[k], my[k], 2)
    pts = [(x + 0.5, np.polyval(p, x)) for x in np.arange(597, 684, 6, dtype=float)]
    out, _ = reedge(C, pts, (588, 1118, 690, 1160), r=2.2, soft=0.6, src_w=3, protect=ink, validA=~ink, validB=~ink,
                    ramp_t=0.06)
    return out


if __name__ == '__main__':
    C = load(F + '/work/c_s6.png')
    C = legband_left(C)
    C = cuff_left(C)
    # denim specks on this side down to the cuff (denim only, not the light cuff)
    C, _ = denim_specks(C, box=(560, 1100, 760, 1165))
    save(C, F + '/work/c_s7.png')
