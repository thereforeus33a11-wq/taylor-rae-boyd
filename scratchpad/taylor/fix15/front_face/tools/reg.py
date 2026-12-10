"""Register generated crops to the v14 crop frame (800x800, crop origin (400,0) in the full image).
python reg.py out_dir gen1.png gen2.png ...
Uses SIFT matches on the shirt/shoulder region (crop y > 470) -> similarity transform (RANSAC).
Writes out_dir/<name>_reg.png (800x800, crop frame) and out_dir/<name>_reg2x.png (1600x1600) and prints the transform."""
import sys, os, json
import cv2, numpy as np

out = sys.argv[1]; os.makedirs(out, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
ref = cv2.imread(os.path.join(HERE, "..", "in", "cur_crop.png"))
S = 2  # work at 2x of crop frame
ref2 = cv2.resize(ref, (800 * S, 800 * S), interpolation=cv2.INTER_CUBIC)
g_ref = cv2.cvtColor(ref2, cv2.COLOR_BGR2GRAY)
mask_ref = np.zeros_like(g_ref); mask_ref[480 * S:, :] = 255
sift = cv2.SIFT_create(8000)
kr, dr = sift.detectAndCompute(g_ref, mask_ref)
res = {}
for f in sys.argv[2:]:
    im = cv2.imread(f)
    sc = 1600.0 / im.shape[1]
    im2 = cv2.resize(im, (1600, int(im.shape[0] * sc)), interpolation=cv2.INTER_AREA)
    g = cv2.cvtColor(im2, cv2.COLOR_BGR2GRAY)
    m = np.zeros_like(g); m[int(g.shape[0] * 0.45):, :] = 255
    kg, dg = sift.detectAndCompute(g, m)
    bf = cv2.BFMatcher()
    mt = bf.knnMatch(dg, dr, k=2)
    good = [a for a, b in mt if a.distance < 0.75 * b.distance]
    src = np.float32([kg[a.queryIdx].pt for a in good]); dst = np.float32([kr[a.trainIdx].pt for a in good])
    M, inl = cv2.estimateAffinePartial2D(src, dst, method=cv2.RANSAC, ransacReprojThreshold=4.0, maxIters=20000)
    n_in = int(inl.sum()) if inl is not None else 0
    scale = float(np.hypot(M[0, 0], M[1, 0])); ang = float(np.degrees(np.arctan2(M[1, 0], M[0, 0])))
    w2 = cv2.warpAffine(im2, M, (800 * S, 800 * S), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    name = os.path.splitext(os.path.basename(f))[0]
    cv2.imwrite(f"{out}/{name}_reg2x.png", w2)
    cv2.imwrite(f"{out}/{name}_reg.png", cv2.resize(w2, (800, 800), interpolation=cv2.INTER_AREA))
    # full-res transform: gen full px -> crop(1x) px
    Mf = M.copy(); Mf[:, :2] *= sc / S; Mf[:, 2] /= S
    json.dump({"matches": len(good), "inliers": n_in, "scale2x": scale, "angle": ang, "M_full_to_crop": Mf.tolist()}, open(f"{out}/{name}_reg.json", "w"))
    res[name] = {"matches": len(good), "inliers": n_in, "scale2x": scale, "angle": ang, "M_full_to_crop": Mf.tolist()}
    print(name, len(good), n_in, round(scale, 4), round(ang, 3))
