"""Full-size face warps for the adult-femme options (from proto_geom.py): relaxed mouth with a cupid's bow and
level corners, a touch longer lower face with a tapered (never wider) V, and in profile the lips back and the chin
point a little forward. Nothing here pushes the jaw outward."""
import numpy as np
import base  # noqa: F401
import facecues as FC

PARAMS = {
 'E': dict(squash=0.88, stretch=1.07, bow=1.5, peak=0.5, corner_l=2.0, corner_r=2.0, chin=4.0, taper=2.0,
           lip_back=2.0, chin_fwd=2.0),
 'G': dict(squash=0.80, stretch=1.10, bow=2.0, peak=0.6, corner_l=2.5, corner_r=3.5, chin=6.0, taper=3.0,
           lip_back=3.0, chin_fwd=3.0),
}
PARAMS['F'] = dict(PARAMS['E'])


def inv_gauss(cx, cy, dx, dy, sx, sy):
    def f(x, y):
        g = np.exp(-((x - cx) / sx) ** 2 - ((y - cy) / sy) ** 2)
        return x - dx * g, y - dy * g
    return f


def front(p):
    F = FC.Field((690, 430, 1000, 560))
    F.add_last(FC.inv_mouth(squash=p['squash'], stretch=p['stretch']))
    F.add_last(inv_gauss(842.0, 449.5, 0, p['bow'], 3.2, 2.6))
    for px in (835.0, 849.0):
        F.add_last(inv_gauss(px, 449.5, 0, -p['peak'], 3.0, 2.4))
    F.add_last(inv_gauss(820.0, 461.5, 0, -p['corner_l'], 4.0, 3.0))
    F.add_last(inv_gauss(862.0, 459.0, 0, -p['corner_r'], 4.0, 3.0))
    F.add_last(FC.inv_chin(p['chin']))
    if p['taper']:
        # lower cheeks taper INWARD (normals point toward the face centre)
        F.add_last(FC.inv_push([((768.0, 466.0), (0.62, -0.30)), ((906.0, 462.0), (-0.62, -0.30))], p['taper'], 12.0))
    return F


def profile(p):
    F = FC.Field((640, 420, 830, 560))
    F.add_last(FC.inv_bump_x(689.0, 452.0, p['lip_back'], 16.0, 12.0))
    F.add_last(FC.inv_chin_profile(p['chin']))
    if p['chin_fwd']:
        # chin point a little forward (content moves toward -x), after the lengthening (chin point now lower)
        F.add_last(FC.inv_push([((712.0, 488.0 + p['chin'] * 0.7), (-1.0, 0.0))], p['chin_fwd'], 8.0))
    return F
