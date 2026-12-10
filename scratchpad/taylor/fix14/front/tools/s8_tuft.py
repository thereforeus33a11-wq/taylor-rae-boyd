import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from tuft import fringe_strands, render, wb_top, CX
F = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front'


def band_top(x):
    xa = np.asarray(x, float)
    left = np.interp(xa, [700, 720, 728, 736, 744, 748], [1008.6, 1010.0, 1011.5, 1012.5, 1015.0, 1015.5])
    right = np.interp(xa, [828, 836, 844, 852, 860], [1006.5, 1005.5, 1004.0, 1002.6, 1001.4])
    off = np.interp(xa, [748, 828], [19.5, 21.5])
    mid = wb_top(xa) - off
    return np.where(xa < 748, left, np.where(xa > 828, right, mid))


def clear_old_tuft(C, box=(728, 992, 840, 1040)):
    """remove the old fringe and rebuild the pale strip / tan under it (strip top as one smooth AA curve)."""
    x0, y0, x1, y1 = box
    H, W = C.shape[:2]
    g = L(C)
    R, G_, B = C[..., 0], C[..., 1], C[..., 2]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    inb = (xx >= x0) & (xx < x1) & (yy >= y0) & (yy < y1)
    above_wb = (yy + 0.5) < wb_top(xx + 0.5) - 0.6
    yel = G_ - 0.8 * R
    m0 = inb & above_wb & (yel > 10) & (R > 150)
    # faint hair pixels over the tan: lighter than the tan around them
    tanlike = (G_ < 150)
    bt = band_top(xx + 0.5)
    sd = (yy + 0.5) - bt                          # >0 below the strip top (strip side)
    medG = cv2.medianBlur(np.clip(G_, 0, 255).astype(np.uint8), 7).astype(np.float32)
    m0 |= inb & above_wb & (sd < -1.5) & (G_ > medG + 5)
    reg = dil(m0, 2) & inb & above_wb
    validT = ~reg & (sd < -1.5) & above_wb & (g > 80) & (yel < 0)
    validS = ~reg & (sd > 1.5) & above_wb & (g > 120) & (yel > -8) & (yel < 12)
    tanf = nc_fill(C, ~validT, valid=validT)
    strf = nc_fill(C, ~validS, valid=validS)
    a = np.clip(0.5 + sd / 1.4, 0, 1)[..., None]   # crisp 1-2 px step
    bg = tanf * (1 - a) + strf * a
    # repaint: the old hair region, plus the strip top along the whole old-tuft span
    rep = reg | (inb & above_wb & (np.abs(sd) < 3.0) & (xx >= 742) & (xx < 834))
    w = cv2.GaussianBlur(rep.astype(np.float32), (0, 0), 0.7)
    w = np.maximum(w, rep) * above_wb
    out = C * (1 - w[..., None]) + bg * w[..., None]
    return out, reg


def hair_clip(img):
    """1 where hair may show (above the waistband top, behind its ink edge)."""
    H, W = img.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    g = L(img)
    above = np.clip(wb_top(xx + 0.5) - (yy + 0.5) + 0.5, 0, 1)
    ink_a = np.clip((150 - g) / 130.0, 0, 1)
    return above * (1 - ink_a)


if __name__ == '__main__':
    C = load(F + '/work/c_s7.png')
    C, reg = clear_old_tuft(C)
    save(C, F + '/work/c_s8_clear.png')
    S = fringe_strands()
    C2, cov = render(C, S, clip=hair_clip(C))
    x0, y0, x1, y1 = int(CX - 47), 980, int(CX + 47), 1035
    print('coverage %.1f%%' % (100 * cov[y0:y1, x0:x1].mean()), 'bbox of hair:',
          np.nonzero(cov.max(0) > 0.2)[0][[0, -1]], np.nonzero(cov.max(1) > 0.2)[0][[0, -1]])
    save(C2, F + '/work/c_s8.png')
