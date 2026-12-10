"""Jaw outline (front): per row, the x of the dark face outline on each side, scanning outward from the
face centre through skin. Returns {y: (xl, xr)} for rows where both sides are found."""
import numpy as np
import sys
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/adult_cues/tools')
import canon as C


def outline_front(a, cx=842, rows=(440, 508), skip=36, dark=130, maxw=140):
    L = C.lum(a); sk = C.skinmask_wide(a)
    res = {}
    for y in range(*rows):
        st = skip if y < 478 else 0
        sides = []
        for sgn in (-1, 1):
            x = cx + sgn * st
            found = None
            for k in range(maxw):
                xx = x + sgn * k
                if L[y, xx] < dark and not sk[y, xx + sgn * 3] and not sk[y, xx + sgn * 4]:
                    found = xx; break
            sides.append(found)
        if None not in sides:
            res[y] = tuple(sides)
    return res


def chin_tip(a, cx=842, x_half=6, y_from=495, y_to=520, dark=130):
    """Lowest row of the chin outline near the centre."""
    L = C.lum(a)
    col = L[y_from:y_to, cx - x_half:cx + x_half + 1].min(1)
    ys = np.where(col < dark)[0]
    return int(y_from + ys.min()) if len(ys) else None
