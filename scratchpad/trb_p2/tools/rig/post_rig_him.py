"""Post-process HIS rig for the browser (adapted from the earlier taylor/face/post_rig.py).

python3 post_rig_him.py <rig_him dir> <rig dir>

  * eye overlays (plates/closed_*.png, plates/eye_*.png) get the eye-region alpha
  * opening masks (plates/*_open.png) become RGBA (white, alpha = mask), as rig.js clips irises with destination-in
  * body.jpg: repair/body_flat.png (body/body.png, his front, display version with the fly closed, background = rgb(201,201,204)) as JPEG
    quality 90, 4:4:4
  * weights.png: quarter size RGBA, same channel meaning as the old rig:
      R head (rigid head incl. hair and the background around it, fading down his short neck),
      G breathing chest, B hair sway (the long white-to-crimson strand and the shadowed nape tips), A face centre
  * rig.json: weights {file, scale 4, pivot}, body, regions (body step's regions.json)
"""
import sys, os, glob, json
import numpy as np, cv2
from PIL import Image

RH, RD = sys.argv[1], sys.argv[2]
er = np.asarray(Image.open(f'{RD}/plates/eye_region.png')).astype(np.float32) / 255
for p in glob.glob(f'{RD}/plates/closed_*.png') + glob.glob(f'{RD}/plates/eye_*.png'):
    if p.endswith('_open.png') or p.endswith('eye_region.png'):
        continue
    a = np.asarray(Image.open(p).convert('RGBA')).copy()
    own = f'{RH}/work_rig/overlay_alpha/' + os.path.basename(p)      # eye region minus both brows (build_rig_him.py)
    a[..., 3] = np.asarray(Image.open(own)) if os.path.exists(own) else np.round(er * 255).astype(np.uint8)
    Image.fromarray(a, 'RGBA').save(p)
for p in glob.glob(f'{RD}/plates/*_open.png'):
    im = Image.open(p)
    if im.mode == 'RGBA':
        continue
    m = np.asarray(im.convert('L'))
    a = np.dstack([np.full(m.shape, 255, np.uint8)] * 3 + [m])
    Image.fromarray(a, 'RGBA').save(p)

# repair step: the background is flattened to the app's GL clear colour rgb(201,201,204) (tools/flatten_bg_him.py)
body_png = Image.open(f'{RH}/repair/body_flat.png').convert('RGB')
body_png.save(f'{RD}/body.jpg', quality=90, subsampling=0, optimize=True)
body = np.asarray(body_png).astype(np.float32)
H, W = body.shape[:2]
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
M = lambda n: np.asarray(Image.open(f'{RH}/body/masks/{n}.png')) > 127
hair = M('hair')

# --- R: head ------------------------------------------------------------------------------------------------
CHIN, NECK_END = 500, 562            # chin bottom ~501, choker 507-530, neck-base shadow to ~552, chest below
head = np.zeros((H, W), np.float32)
head[(yy < 492) & (xx >= 556) & (xx <= 1124)] = 1                               # head, hair and the air around it
neck_col = (xx >= 786) & (xx <= 914)
head = np.where(neck_col & (yy >= 492), np.clip((NECK_END - yy) / (NECK_END - CHIN), 0, 1), head)
side = ~neck_col & (yy >= 492) & (xx >= 556) & (xx <= 1124)
head = np.where(side, np.clip((522 - yy) / 30, 0, 1), head)                       # background beside the jaw
# hanging hair (long strand on his left, nape tips both sides) follows the head partly, less toward the tip
hang = hair & (yy > 465) & (yy < 640)
hang = cv2.dilate(hang.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
hairw = np.where(hang, np.clip(1 - (yy - 465) / 220, 0.35, 0.92), 0)
headw = cv2.GaussianBlur(np.maximum(head, hairw).astype(np.float32), (0, 0), 8)
# --- G: breathing chest --------------------------------------------------------------------------------------
chest = np.clip(np.exp(-(((xx - 845) / 200) ** 2 + ((yy - 705) / 150) ** 2)) * 1.3, 0, 1)
# --- B: hair sway, strongest where the strand hangs free (choker level), easing where its tip rests on the shoulder
sway = np.where(hang, np.clip((yy - 450) / 120, 0, 1) * (1 - 0.45 * np.clip((yy - 552) / 46, 0, 1)), 0)
sway = cv2.GaussianBlur(sway.astype(np.float32), (0, 0), 4)
# --- A: face centre (features move more than the outline on a head turn) -------------------------------------
face = np.exp(-(((xx - 838) / 100) ** 2 + ((yy - 405) / 110) ** 2))
wm = np.dstack([headw, chest, sway, face])
wm = cv2.resize(wm, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
Image.fromarray(np.clip(np.round(wm * 255), 0, 255).astype(np.uint8), 'RGBA').save(f'{RD}/weights.png')
os.makedirs(f'{RH}/preview', exist_ok=True)
prev = (np.clip(wm[..., :3], 0, 1) * 255).astype(np.uint8)
Image.fromarray(prev).save(f'{RH}/preview/weights_rgb.png')
Image.fromarray((np.clip(wm[..., 3], 0, 1) * 255).astype(np.uint8)).save(f'{RH}/preview/weights_face_alpha.png')

m = json.load(open(f'{RD}/rig.json'))
m['weights'] = {'file': 'weights.png', 'scale': 4, 'pivot': [849, 545]}
m['body'] = 'body.jpg'
m['regions'] = json.load(open(f'{RH}/body/regions.json'))
m['regions']['_note'] = m['regions']['_note'].replace('body.png pixels', 'body.jpg pixels')
json.dump(m, open(f'{RD}/rig.json', 'w'), indent=1)
print('ok', os.path.getsize(f'{RD}/body.jpg'))
