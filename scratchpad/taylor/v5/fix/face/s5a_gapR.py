import numpy as np, sys
from util import *
from hairlib import *
src = sys.argv[1] if len(sys.argv) > 1 else 's4_hairhl.png'
img = load(src); orig = img.copy()
H, W = img.shape[:2]
# torso/shorts contour centre (left) and arm inner contour centre (right), measured per row
lc = interp_fn([800, 806, 812, 818, 824, 830, 836, 842, 848, 854, 860, 866, 872, 878, 884, 890, 896, 902, 908, 914, 920, 926, 932, 938, 944, 950, 956, 962, 968, 974, 980, 986, 992, 998, 1004, 1010, 1016, 1022, 1028, 1034, 1040, 1050, 1060, 1070],
               [934.5, 933, 933.5, 935, 936.5, 938, 939.5, 941, 942.5, 943.5, 944.5, 946.5, 949, 952.5, 956, 959, 962, 965, 968, 971, 974, 976, 979, 981, 984, 986, 989, 991, 993, 995, 997, 999, 1001, 1003, 1011, 1013.5, 1014.5, 1016.5, 1017.5, 1019, 1021, 1024.5, 1027.5, 1030.5])
rc = interp_fn([800, 806, 812, 818, 824, 830, 836, 842, 848, 854, 860, 866, 872, 878, 884, 890, 896, 902, 908, 914, 920, 926, 932, 938, 944, 950, 956, 962, 968, 974, 980, 986, 992, 998, 1004, 1010, 1016, 1022, 1028, 1034, 1040, 1050, 1060, 1070],
               [1036, 1036.5, 1037.5, 1037.5, 1038, 1038.5, 1039.5, 1040.5, 1041.5, 1043.5, 1044.5, 1046.5, 1048.5, 1051, 1053, 1055.5, 1057.5, 1060, 1062.5, 1065, 1068, 1070, 1073, 1076, 1079, 1081.5, 1084, 1087, 1090, 1093, 1095, 1098, 1101, 1103, 1106, 1109, 1111, 1114, 1116.5, 1119, 1121.5, 1125.5, 1128.5, 1131.5])
Y0, Y1 = 786, 1068
gm, info = gap_mask(img, Y0, Y1, lc, rc, rclip=3)
# --- cut boundary (tips pointing down)
edges = [
    ([(942.5, 849), (947, 853.5), (952.5, 857), (958, 859)], [1.8, 1.8, 1.1, 0.3]),                     # lock1 left (emerges from behind torso)
    ([(958, 859), (961.5, 855), (967.5, 848), (973.5, 839), (978, 829), (980.3, 819), (981, 811)], [0.3, 1.1, 2.0, 2.5, 2.3, 1.6, 1.0]),  # lock1 right
    ([(981, 811), (982.3, 821), (984.8, 831), (988.5, 840), (992.5, 846.5), (995.5, 850.5)], [1.0, 1.8, 2.4, 2.0, 1.1, 0.3]),  # lock2 left
    ([(995.5, 850.5), (997.8, 846.5), (1000.8, 840), (1003.6, 832), (1005.4, 825), (1006, 818)], [0.3, 1.1, 2.0, 2.3, 1.7, 1.0]),  # lock2 right
    ([(1006, 818), (1007.3, 829), (1009.8, 840), (1013.3, 849.5), (1017.3, 856), (1020.5, 860)], [1.0, 1.9, 2.5, 2.1, 1.1, 0.3]),  # lock3 left
    ([(1020.5, 860), (1022.6, 855.5), (1025.6, 848), (1028.6, 840), (1030.9, 832.5), (1032, 826)], [0.3, 1.1, 2.0, 2.3, 1.7, 1.0]),  # lock3 right
    ([(1032, 826), (1033.3, 833), (1035.8, 840.5), (1039, 846), (1041.5, 849)], [1.0, 1.8, 2.2, 2.4, 2.2]),                  # lock4, behind the arm
]
bpts = []
for c, w in edges:
    seg = catmull(c, 14)
    bpts.extend([tuple(p) for p in (seg if not bpts else seg[1:])])
# cut polygon: boundary + far corners below
poly = [(930, 849)] + bpts + [(1060, 850), (1140, 1075), (930, 1075)]
cv = Canvas(900, 790, 1160, 1080)
cv.poly(poly)
acut = cv.alpha_box() * gm[cv.y0:cv.y1, cv.x0:cv.x1]
bgn = bg_noise(img, cv.y1 - cv.y0, cv.x1 - cv.x0)
sl = img[cv.y0:cv.y1, cv.x0:cv.x1]
img[cv.y0:cv.y1, cv.x0:cv.x1] = sl * (1 - acut[..., None]) + bgn * acut[..., None]
# unmix the AA pixels of the body contours where the gap became background
unmix_contour_edges(img, orig, info, acut, cv, Y0, Y1)
# --- arm contour: rows where hair-lock outlines had merged into it -> clear extra ink, redraw the left half cleanly
for y in range(905, 961):
    c = rc(y)
    for x in range(int(c) - 9, int(np.floor(c - 1.0))):
        if x > info[y][0] + 1:
            img[y, x] = bg_noise(img, 1, 1)[0, 0]
cva = Canvas(1050, 895, 1100, 970)
ys_ = np.arange(900, 966, 3)
cva.stroke([(rc(y), y) for y in ys_], [4.4] * len(ys_), n=6)
aa = cva.alpha_box()
# only use the left half of the stroke (right half = original ink kept)
xx = np.arange(cva.x0, cva.x1)[None, :]
yy = np.arange(cva.y0, cva.y1)[:, None]
left = (xx < np.vectorize(rc)(yy)) & (yy >= 905) & (yy <= 960)
comp(img, cva, hexc('140B0E'), alpha=np.where(left, aa, 0))
# --- remove the cream lit strand remnant above the cut inside tip3 (paint khaki)
# (handled visually below if needed)
# --- outline strokes
cv2_ = Canvas(900, 790, 1160, 1080)
for c, w in edges:
    cv2_.stroke(c, w, n=14)
clip = (gm[cv2_.y0:cv2_.y1, cv2_.x0:cv2_.x1]).astype(np.float32)
comp(img, cv2_, hexc('140B0E'), region=clip)
# --- interior strand lines rising from the notches
cv3 = Canvas(900, 760, 1160, 900)
cv3.stroke([(1006, 819), (1006, 806), (1005.5, 793)], [1.1, 0.9, 0.15], n=12)
cv3.stroke([(1032, 827), (1032, 814), (1031.5, 803)], [1.1, 0.8, 0.15], n=12)
comp(img, cv3, hexc('2A1608'), region=gm[cv3.y0:cv3.y1, cv3.x0:cv3.x1].astype(np.float32))
save(img, 's5a_gapR.png')
np.save('mask_gapR.npy', gm)
d = np.abs(img - orig).max(2) > 0.5
ys, xs = np.where(d); print('changed', d.sum(), 'bbox', xs.min(), xs.max(), ys.min(), ys.max())
