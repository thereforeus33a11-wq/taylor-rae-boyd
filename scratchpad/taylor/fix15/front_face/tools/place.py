"""place.py gen.png ipd eye_y axis_x out_prefix [angle_override]
Warp gen into full-image coords (1696x2528) with uniform scale so IPD=ipd, eye line level, eye-mid at (axis_x + dx_axis, eye_y).
Writes <out>_full.png (RGB, only region x 300..1300, y 0..800 valid; rest = gen bg replicate) and <out>_meta.json"""
import sys, json, cv2, numpy as np
from PIL import Image
sys.path.insert(0, 'tools')
exec(open('tools/facecrop.py').read().split("out,tile,cols")[0])
g, ipd_t, eye_y, ax, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
im = np.asarray(Image.open(g).convert('RGB'))
L, R = irises(im); mid = (L + R) / 2; ipd = np.hypot(*(R - L)); ang = np.degrees(np.arctan2(R[1] - L[1], R[0] - L[0]))
if len(sys.argv) > 6: ang = float(sys.argv[6])
s = ipd_t / ipd
SS = 2  # supersample
im2 = cv2.resize(im, (int(round(im.shape[1] * s * SS)), int(round(im.shape[0] * s * SS))), interpolation=cv2.INTER_AREA)
mid2 = mid * s * SS
M = cv2.getRotationMatrix2D((float(mid2[0]), float(mid2[1])), ang, 1.0)  # rotate so the eye line becomes level
M[0, 2] += ax * SS - mid2[0]; M[1, 2] += eye_y * SS - mid2[1]
W, H = 1696, 2528
X0, Y0, X1, Y1 = 300, 0, 1300, 800
M2 = M.copy(); M2[0, 2] -= X0 * SS; M2[1, 2] -= Y0 * SS
w = cv2.warpAffine(im2, M2, ((X1 - X0) * SS, (Y1 - Y0) * SS), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
w = cv2.resize(w, (X1 - X0, Y1 - Y0), interpolation=cv2.INTER_AREA)
full = np.zeros((H, W, 3), np.uint8); full[:] = 201
full[Y0:Y1, X0:X1] = w
Image.fromarray(full).save(out + '_full.png')
json.dump({'gen': g, 'ipd_src': float(ipd), 'ang_src': float(ang), 'scale': float(s), 'ipd': ipd_t, 'eye_y': eye_y, 'axis_x': ax, 'M2x': M.tolist()}, open(out + '_meta.json', 'w'))
print('src ipd %.1f ang %.2f scale %.4f' % (ipd, ang, s))
