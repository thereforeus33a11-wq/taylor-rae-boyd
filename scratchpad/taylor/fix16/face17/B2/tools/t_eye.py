import sys, os, json, numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dr, eyes
v14 = dr.load_rgb(dr.V14['clothed'])
l14 = np.asarray(Image.open(os.path.join(dr.F17, 'maps', 'v14_clothed_labels.png')))
sa = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
P, lab, O, info = eyes.build_right_eye_warp(v14, l14)
print(json.dumps(info))
base = dr.load_rgb(os.path.join(dr.F17, 'B2/work/pal_clothed_result.png'))
x0, y0, x1, y1 = info['box']
crop_b = base[y0:y1, x0:x1]
s = 6
row = np.concatenate([crop_b, P, v14[y0 - 8:y1 - 8, x0 - 4:x1 - 4]], 1)
Image.fromarray(np.clip(row, 0, 255).astype(np.uint8)).resize((row.shape[1] * s, row.shape[0] * s), Image.NEAREST).save(os.path.join(dr.F17, 'B2/look/t_eye6x.png'))
