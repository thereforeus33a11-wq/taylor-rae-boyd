"""Register every face variant to the base head crop (head600) with an ECC affine fit on the parts that should not
change (hair, visor, background, shoulders); write aligned/<tag>_<k>.png and a score table."""
import glob, os, json
import numpy as np, cv2
from PIL import Image, ImageDraw
base = np.asarray(Image.open('head600.png').convert('RGB')).astype(np.float32)
H, W = base.shape[:2]
FACE = [(160, 205), (375, 205), (380, 300), (335, 380), (255, 405), (220, 380), (195, 335), (160, 300)]
fm = Image.new('L', (W, H), 0); ImageDraw.Draw(fm).polygon(FACE, fill=255)
face = np.asarray(fm) > 0
keep = ~(cv2.dilate(face.astype(np.uint8), np.ones((25, 25), np.uint8)) > 0)
g = lambda a: cv2.cvtColor(a.astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)
gb = g(base)
os.makedirs('aligned2', exist_ok=True)
res = {}
for p in sorted(glob.glob('gen2/*.png')):
    tag = os.path.basename(p).split('__')[0] + '_' + os.path.basename(p).split('__')[-1][:-4]
    v = np.asarray(Image.open(p).convert('RGB').resize((W, H), Image.LANCZOS)).astype(np.float32)
    warp = np.eye(2, 3, dtype=np.float32)
    try:
        _, warp = cv2.findTransformECC(gb, g(v), warp, cv2.MOTION_AFFINE,
                                       (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 200, 1e-6), keep.astype(np.uint8), 5)
    except cv2.error as e:
        print('ECC failed', tag, e); continue
    a = cv2.warpAffine(v, warp, (W, H), flags=cv2.INTER_CUBIC + cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
    err_keep = float(np.abs(a - base)[keep].mean())
    err_face = float(np.abs(a - base)[face].mean())
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(f'aligned2/{tag}.png')
    res[tag] = {'keep_err': round(err_keep, 2), 'face_diff': round(err_face, 2), 'warp': warp.round(4).tolist()}
    print(f'{tag:16s} keep_err {err_keep:5.2f} face_diff {err_face:5.2f}  scale {warp[0,0]:.3f} {warp[1,1]:.3f} t {warp[0,2]:.1f} {warp[1,2]:.1f}')
json.dump(res, open('aligned2/scores.json', 'w'), indent=1)
