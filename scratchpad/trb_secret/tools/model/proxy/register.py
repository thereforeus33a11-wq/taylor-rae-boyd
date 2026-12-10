"""Horizontal registration of the four views into one body frame.
Body frame (pixels of the aligned 1664x2496 frames, 1 unit = 1 px):
  X = his left (+) / his right (-), Y = image row (down), Z = his front (+) / back (-).
Orthographic cameras (assumption, tested in the report):
  front    u = cxF + X     (image-right = his left)
  back     u = cxB - X
  hisleft  u = czL - Z     (he faces image-left)
  hisright u = czR + Z     (he faces image-right)
Rows are shared (the turnaround is already crown/sole aligned to the canon front).
"""
from common import *

M = masks()


def mirror_iou(a, b, rows, shifts):
    """IoU of a vs horizontally mirrored b, mirrored about column c (b'(u) = b(2c - u)), best c."""
    best = None
    A = a[rows]
    Bf = b[rows][:, ::-1]  # b'(u) = b(W-1-u)
    for s in shifts:
        # shift mirrored b by s: column u of result = Bf[u - s]
        Bs = np.zeros_like(Bf)
        if s >= 0:
            Bs[:, s:] = Bf[:, :W - s]
        else:
            Bs[:, :W + s] = Bf[:, -s:]
        inter = np.logical_and(A, Bs).sum(); uni = np.logical_or(A, Bs).sum()
        iou = inter / uni
        if best is None or iou > best[1]:
            best = (s, iou)
    return best


def torso_mid(m, rows):
    mids = []
    for y in rows:
        iv = intervals(m[y])
        # widest interval = torso
        s, e = max(iv, key=lambda t: t[1] - t[0])
        mids.append((s + e) / 2)
    return float(np.median(mids))


rows_body = np.arange(560, 2440)
# front midline from torso rows (waist..hip, arms separate there)
cxF = torso_mid(M['front'], range(880, 1000))
# back: mirror-IoU against the front over the body (head excluded: the front head is rolled 6 deg)
s, iouFB = mirror_iou(M['front'], M['back'], rows_body, range(-200, 201))
# mirrored back column u maps to back column W-1-u+s ... back pixel ub shows X = cxB - ub; mirrored to front frame:
# u_front = W-1-ub+s  ->  X = u_front - cxF = W-1-ub+s-cxF  ->  cxB = W-1+s-cxF
cxB = W - 1 + s - cxF
# sides: mirror-IoU his-right vs his-left
s2, iouLR = mirror_iou(M['hisleft'], M['hisright'], np.arange(80, 2440), range(-300, 301))
# Z origin: centre of his-left waist/hip interval (rows 880-1000) => Z=0 there
czL = torso_mid(M['hisleft'], range(880, 1000))
# his-right column ur shows Z = ur - czR; mirrored into his-left frame: uL = W-1-ur+s2 shows Z = czL - uL
# => ur - czR = czL - (W-1-ur+s2)  for all ur  => czR = W-1+s2-czL
czR = W - 1 + s2 - czL
reg = {'cxF': cxF, 'cxB': cxB, 'czL': czL, 'czR': czR,
       'mirror_iou_front_back_body_rows': round(float(iouFB), 4),
       'mirror_iou_hisleft_hisright_all_rows': round(float(iouLR), 4),
       'note': 'front u=cxF+X; back u=cxB-X; hisleft u=czL-Z; hisright u=czR+Z; rows shared'}
# also the head-only mirror IoU of the side pair and the torso-only, to show where they disagree
for name, rr in [('head_80_500', np.arange(80, 500)), ('torso_560_1000', np.arange(560, 1000)),
                 ('hips_1000_1400', np.arange(1000, 1400)), ('legs_1400_2440', np.arange(1400, 2440))]:
    a = M['hisleft'][rr]; b = M['hisright'][rr][:, ::-1]
    sh = s2
    Bs = np.zeros_like(b)
    if sh >= 0: Bs[:, sh:] = b[:, :W - sh]
    else: Bs[:, :W + sh] = b[:, -sh:]
    reg['side_pair_iou_' + name] = round(float(np.logical_and(a, Bs).sum() / np.logical_or(a, Bs).sum()), 4)
    a = M['front'][rr]; b = M['back'][rr][:, ::-1]
    Bs = np.zeros_like(b)
    if s >= 0: Bs[:, s:] = b[:, :W - s]
    else: Bs[:, :W + s] = b[:, -s:]
    reg['front_back_iou_' + name] = round(float(np.logical_and(a, Bs).sum() / np.logical_or(a, Bs).sum()), 4)
save_json(reg, WORK + 'registration.json')
print(json.dumps(reg, indent=1))
