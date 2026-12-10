"""Clean-up of the verified v9 review findings. Writes F9c, B9c, HL9b, HR9b."""
import numpy as np, cv2
from PIL import Image
def L(n): return np.asarray(Image.open(n).convert('RGB')).astype(np.float32)
def save(a, n): Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(n)
def lum(a): return 0.3 * a[..., 0] + 0.59 * a[..., 1] + 0.11 * a[..., 2]
def gr(a): return a[..., 1] / np.maximum(a[..., 0], 1)
K = np.array([33 / 40, 36 / 46, 36 / 48]); C = np.array([210, 168, 136]) - K * np.array([188, 116, 90])
def restore(cur, old, box, cond=None):
    x0, y0, x1, y1 = box
    sl = (slice(y0, y1), slice(x0, x1))
    m = np.ones((y1 - y0, x1 - x0), bool) if cond is None else cond(cur[sl], old[sl])
    cur[sl][m] = old[sl][m]
    return int(m.sum())

# ---------------- front ----------------
f, f8 = L('F9b.png'), L('F8h.png')
n = 0
n += restore(f, f8, (604, 972, 654, 1010))                                   # band left end seam + ghost step
n += restore(f, f8, (700, 986, 732, 1014), lambda c, o: gr(o) < 0.74)          # lighter block / specks above band
n += restore(f, f8, (740, 998, 812, 1019), lambda c, o: gr(o) < 0.74)          # hazy glow above band
n += restore(f, f8, (953, 963, 1000, 1004))                                  # pink wedge + jagged corner
n += restore(f, f8, (874, 1147, 894, 1160))                                  # smudge at cuff notch
n += restore(f, f8, (660, 985, 694, 1022), lambda c, o: gr(o) > 0.76)          # flatten the doubled V-line in band
# redraw her right V-line through the band as one crisp tapered stroke
p0, p1 = np.array([670.5, 995.0]), np.array([680.5, 1016.5])
band = (gr(f) > 0.76) & (lum(f) > 150)
stroke_tan = np.array([115, 58, 46], np.float32)
stroke_pale = stroke_tan * K + C
yy, xx = np.mgrid[980:1024, 655:700]
d = p1 - p0; Ld = np.hypot(*d); u = d / Ld; nrm = np.array([-u[1], u[0]])
rel = np.stack([xx - p0[0], yy - p0[1]], -1)
s = rel @ u; w = rel @ nrm
taper = np.clip(1 - s / (Ld + 2), 0, 1) ** 0.5 * (s >= -1)
width = 0.9 * taper + 0.25
a = np.exp(-0.5 * (w / np.maximum(width, 0.3)) ** 2) * taper
reg = band[980:1024, 655:700]
sub = f[980:1024, 655:700]
sub[reg] = (sub * (1 - a[..., None]) + stroke_pale * a[..., None])[reg]
# soften the streaky inner-thigh band (keep the shading, lose the streaks)
x0, y0, x1, y1 = 684, 1150, 738, 1182
sub = f[y0:y1, x0:x1]; m = (gr(sub) > 0.76) & (lum(sub) > 150)
bl = cv2.bilateralFilter(np.clip(sub, 0, 255).astype(np.uint8), 7, 18, 5).astype(np.float32)
bl = cv2.GaussianBlur(bl, (0, 0), 1.2)
sub[m] = bl[m]
save(f, 'F9c.png'); print('front restored px', n)

# ---------------- back ----------------
b, b8 = L('B9b.png'), L('B0p.png')
n = restore(b, b8, (936, 1118, 977, 1152))                                   # ghost smudge under hem
# dimple strokes through the waist band: 1.5x their contrast inside the band
x0, y0, x1, y1 = 760, 926, 902, 952
sub = b[y0:y1, x0:x1]; Y = lum(sub)
band = (gr(sub) > 0.76)
base = cv2.medianBlur(np.clip(sub, 0, 255).astype(np.uint8), 9).astype(np.float32)
dk = (lum(base) - Y)
m = band & (dk > 6)
sub[m] = np.clip(base[m] - (base[m] - sub[m]) * 1.5, 0, 255)
save(b, 'B9c.png'); print('back restored px', n, 'dimple px', int(m.sum()))

# ---------------- her left ----------------
h, h8 = L('HL9a.png'), L('HLs.png')
n = 0
red = lambda c, o: (o[..., 0] > o[..., 1] + 40) & (o[..., 0] > o[..., 2] + 30)
n += restore(h, h8, (780, 1108, 812, 1192), red)                             # glove cuff smear
n += restore(h, h8, (896, 910, 914, 992))                                    # pale leak on arm rim + yellow wedge
n += restore(h, h8, (946, 1246, 994, 1338), lambda c, o: lum(o) > 205)        # peach line on butt/thigh rim
n += restore(h, h8, (676, 1038, 702, 1066))                                  # front tip smudge
n += restore(h, h8, (742, 968, 822, 992), lambda c, o: gr(o) < 0.74)           # fringe above band next to arm
x0, y0, x1, y1 = 726, 1126, 786, 1200                                        # light specks in the new pale area
sub = h[y0:y1, x0:x1]; m = (gr(sub) > 0.76)
md = cv2.medianBlur(np.clip(sub, 0, 255).astype(np.uint8), 3).astype(np.float32)
sp = m & (np.abs(lum(sub) - lum(md)) > 4)
sub[sp] = md[sp]
save(h, 'HL9b.png'); print('herleft restored px', n, 'specks', int(sp.sum()))

# ---------------- her right ----------------
r, r8 = L('HR9a.png'), L('HRm.png')
n = 0
n += restore(r, r8, (926, 1250, 976, 1340))                                  # thigh streak leak
n += restore(r, r8, (978, 926, 999, 1021), lambda c, o: lum(o) > 200)         # belly rim light
n += restore(r, r8, (934, 1026, 987, 1068), lambda c, o: lum(c) - lum(o) > 20)  # hip line reaches the waistband again
save(r, 'HR9b.png'); print('herright restored px', n)
