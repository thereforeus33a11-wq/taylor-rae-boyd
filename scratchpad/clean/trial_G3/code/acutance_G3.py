"""A rough crispness proxy (not part of the bar): on c1_face at 2x, the mean gradient magnitude on the original's own
edges (Canny 30/80 of the Lanczos 2x, dilated 1 px) and the high-frequency energy (|x - blur sigma 1|) on the same
pixels, for the original Lanczos 2x, G2, G3a and G3b. Higher = crisper edges; it says nothing about faithfulness."""
import json, cv2, numpy as np
from scipy import ndimage as ndi
S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
lum = lambda a: a.astype(np.float32) @ np.array([0.114, 0.587, 0.299], np.float32)
P = {'original_lanczos2x': S + '/clean/trial_G3/look/orig_c1_lz2x.png', 'G2': S + '/clean/trial_G/G2/c1_face_2x.png',
     'G3a': S + '/clean/trial_G3/G3a/c1_face_2x.png', 'G3b': S + '/clean/trial_G3/G3b/c1_face_2x.png'}
O = lum(cv2.imread(P['original_lanczos2x']))
E = ndi.binary_dilation(cv2.Canny(np.clip(O, 0, 255).astype(np.uint8), 30, 80) > 0, iterations=1)
out = {}
for k, p in P.items():
    L = lum(cv2.imread(p)); gx = cv2.Sobel(L, cv2.CV_32F, 1, 0); gy = cv2.Sobel(L, cv2.CV_32F, 0, 1)
    g = np.hypot(gx, gy) / 8; hf = np.abs(L - cv2.GaussianBlur(L, (0, 0), 1.0))
    out[k] = dict(edge_grad=round(float(g[E].mean()), 2), edge_hf=round(float(hf[E].mean()), 2), flat_hf=round(float(hf[~ndi.binary_dilation(E, iterations=3)].mean()), 3))
    print(k, out[k])
json.dump(out, open(S + '/clean/trial_G3/measure/acutance_c1.json', 'w'), indent=1)
