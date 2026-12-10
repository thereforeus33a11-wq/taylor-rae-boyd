"""Build the round-2 outputs (run from fix15/front_face).
clothed: r2/work/cfill_s0.png  = r1 clothed + square-on visor (r2/tools/visor2.py) + hair fill of the old visor's spare
         area (gen c1, seedream-v5-5-edit #0, r2/tools/align.py + holecomp.py)
bare:    r1 bare, with every pixel the visor work touched taken from r2/work/b_s2.png = the r2 clothed head with the visor
         footprint and its cast-shadow band filled with hair (gen bB, seedream-v5-5-edit #2)
then the same chain on both (above y 440 the bare then copies the clothed outside the visor area): freckles_face, eyes, chin, neck (v14 tones from the matching v14 image), hairedge, rim, cheek,
neckhair, fixes.common; and fixes.bare on the bare only."""
import numpy as np, sys, json
from PIL import Image
sys.path.insert(0, 'r2/tools')
import freckles_face, eyes, chin, neck, hairedge, rim, cheek, neckhair, fixes

P14 = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/'
ld = lambda p: np.asarray(Image.open(p).convert('RGB')).astype(np.float32)
c1, b1 = ld('clothed_v15face.png'), ld('bare_v15face.png')
v14c, v14b = ld(P14 + 'clothed_v14.png'), ld(P14 + 'bare_v14.png')
c = ld('r2/work/cfill_s0.png')
bs2 = ld('r2/work/b_s2.png')
hole_b2 = np.load('r2/work/hole_b2.npy'); hole_c = np.load('r2/work/hole_c.npy')
touched = (np.abs(c - c1).max(2) > 0) | hole_b2 | hole_c
r1diff = np.abs(c1 - b1).max(2) > 0
r1diff[440:] = False
take = touched | r1diff
take[440:] = False
b = b1.copy(); b[take] = bs2[take]
log = {}
def chain(img, v14, tag):
    st = {}
    img, s = freckles_face.apply(img); st['freckles_added'] = s['added']
    img, s = eyes.apply(img); st['iris_median_before'] = s['before'].round(1).tolist(); st['iris_median_after'] = np.round(s['after'], 1).tolist()
    img, s = chin.apply(img); st['chin'] = s
    img, s = neck.apply(img, v14); st['neck'] = s
    img, s = hairedge.apply(img); st['hairedge'] = s
    img, s = rim.apply(img); st['rim'] = s
    img, s = cheek.apply(img); st['cheek_rows'] = s['rows']
    img, s = neckhair.apply(img); st['neckhair'] = {k: (v.tolist() if hasattr(v, 'tolist') else v) for k, v in s.items()}
    img, s = fixes.common(img); st['fixes_common'] = s
    log[tag] = st
    return img
c2 = chain(c, v14c, 'clothed')
b2 = chain(b, v14b, 'bare')
b2, s = fixes.bare(b2); log['bare']['fixes_bare'] = s
# same head: above y 440, outside the visor area (the pixels taken from b_s2, grown 4 px), the bare takes the clothed
# pixels, so neighbourhood filters that saw the shirt vs skin below y 440 cannot leave 1-level differences
from scipy import ndimage as ndi
vis_area = ndi.binary_dilation(take, np.ones((3, 3)), iterations=4)
same = np.zeros(take.shape, bool); same[:440] = True; same &= ~vis_area
b2[same] = c2[same]
q = lambda x: np.clip(np.round(x), 0, 255).astype(np.uint8)
Image.fromarray(q(c2)).save('clothed_v15face_r2.png')
Image.fromarray(q(b2)).save('bare_v15face_r2.png')
json.dump(log, open('r2/build_log.json', 'w'), indent=1, default=str)
d = np.abs(q(c2).astype(int) - q(b2).astype(int)).max(2)
hd = d[:440] > 0
ys, xs = np.where(hd)
print('clothed vs bare above y 440:', int(hd.sum()), 'px; bbox x', xs.min(), xs.max(), 'y', ys.min(), ys.max())
print(json.dumps(log, default=str)[:1500])
