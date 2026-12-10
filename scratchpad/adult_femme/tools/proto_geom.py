"""Quick geometry prototype (canon-size face, front): lower-face lengthening, inward lower-cheek taper,
mouth squash/stretch, cupid's bow notch, corner lift. Writes only to /dev/shm. Used to fix plan numbers."""
import sys, json, numpy as np
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/adult_femme/tools')
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/adult_cues/tools')
import canon as C, facecues as FC, femme_measure as FM
from PIL import Image

SCR = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'


def inv_gauss(cx, cy, dx, dy, sx, sy):
    def f(x, y):
        g = np.exp(-((x - cx) / sx) ** 2 - ((y - cy) / sy) ** 2)
        return x - dx * g, y - dy * g
    return f


def field(p):
    F = FC.Field((690, 430, 1000, 560))
    F.add_last(FC.inv_mouth(squash=p['squash'], stretch=p['stretch']))
    # cupid's bow: centre of the upper-lip top edge down, the two peaks up a touch
    F.add_last(inv_gauss(842.0, 449.5, 0, p['bow'], 3.2, 2.6))
    for px in (835.0, 849.0):
        F.add_last(inv_gauss(px, 449.5, 0, -p['peak'], 3.0, 2.4))
    # mouth corners up (level the downturn); his-left corner (image right) can get an extra lift (smirk)
    F.add_last(inv_gauss(820.0, 461.5, 0, -p['corner_l'], 4.0, 3.0))
    F.add_last(inv_gauss(862.0, 459.0, 0, -p['corner_r'], 4.0, 3.0))
    F.add_last(FC.inv_chin(p['chin']))
    if p['taper']:
        F.add_last(FC.inv_push([((768.0, 466.0), (0.62, -0.30)), ((906.0, 462.0), (-0.62, -0.30))], p['taper'], 12.0))
    return F


P = {'E': dict(squash=0.88, stretch=1.07, bow=1.5, peak=0.5, corner_l=2.0, corner_r=2.0, chin=4.0, taper=2.0),
     'G': dict(squash=0.80, stretch=1.10, bow=2.0, peak=0.6, corner_l=2.5, corner_r=3.5, chin=6.0, taper=3.0)}

if __name__ == '__main__':
    a = C.load(SCR + '/chest_swell/final/clothed_front.png')
    res = {}
    tiles = [a[380:540, 720:960]]
    for k, p in P.items():
        F = field(p)
        out = np.clip(np.rint(F.apply(a)), 0, 255).astype(np.uint8)
        np.save('/dev/shm/af/proto_%s.npy' % k, out)
        # the tip moves down by c: measure the jaw with the tip shifted
        o = FM.jaw.outline_front(out, rows=(440, 508 + int(p['chin'])))
        ys = np.array(sorted(o)); xl = np.array([o[y][0] for y in ys], float); xr = np.array([o[y][1] for y in ys], float)
        tip = 503 + int(round(p['chin']))
        ml = (ys >= tip - 36) & (ys <= tip - 8); mr = (ys >= tip - 18) & (ys <= tip - 6)
        sl = np.polyfit(ys[ml], xl[ml], 1)[0]; sr = np.polyfit(ys[mr], xr[mr], 1)[0]
        al = np.degrees(np.arctan2(1, abs(sl))); ar = np.degrees(np.arctan2(1, abs(sr)))
        w = {d: int(o[tip - d][1] - o[tip - d][0]) for d in (10, 25, 40, 50) if tip - d in o}
        res[k] = dict(chin_v=round(180 - al - ar, 1), widths=w, taper=round(w[10] / w[40], 3), lips=FM.lips_front(out))
        tiles.append(out[380:540, 720:960])
    print(json.dumps(res, indent=1, default=int))
    Image.fromarray(np.concatenate(tiles, 1)).resize((240 * 3 * 3, 160 * 3), Image.LANCZOS).save('/dev/shm/af/proto_geom.png')
