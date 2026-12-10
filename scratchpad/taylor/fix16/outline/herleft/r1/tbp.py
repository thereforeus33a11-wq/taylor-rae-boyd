import sys, time, numpy as np
sys.path.insert(0, '.')
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/tools')
from common import load_rgb, save_rgb, load_mask, poly_mask, parse_points
from bandpass import band_pass
k = sys.argv[1]
src = sys.argv[2] if len(sys.argv) > 2 else f'state/clean_{k}.png'
img = load_rgb(src)
prot = load_mask(f'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/tools/masks/protect_herleft_{k}.png', img.shape)
hp = poly_mask(img.shape, parse_points("690,440;845,440;845,480;690,480"))
HAIRX = "930,452;938,466;946,476;952,484;958,492;963,500;964,516;965,532;963,548;960,564;955,580;951,596;949,612;948,644;950,676;952,700;954,740;955,770;957,800;956,820;955,850;953,880;951,905;1130,905;1130,440;930,440"
from hairx import hair_poly
hx = hair_poly(load_rgb("state/clean_bare.png"), img.shape)
t = time.time()
out, ch, info = band_pass(img, prot, debug=True, hair_seeds=[(1050, 600)], hair_poly=hp | hx, nodom=hx)
print(time.time() - t, {a: b for a, b in info.items() if a != 'dbg'})
save_rgb(f'tst_bp_{k}.png', out)
d = info['dbg']; x0, y0, x1, y1 = d['roi']
from PIL import Image
v = np.zeros(img.shape, np.uint8); v[...] = (img * 0.5).astype(np.uint8)
dm = d['dom']
sub = v[y0:y1, x0:x1]
sub[d['hair']] = sub[d['hair']] // 2 + np.array([0, 0, 120], np.uint8)
sub[dm == 1] = (0, 255, 0); sub[dm == 2] = (255, 0, 0); sub[dm == 3] = (0, 0, 255)
sub[d['O']] = (255, 255, 0)
Image.fromarray(v).save(f'tst_bp_{k}_dbg.png')
