# prep_crop.py: cut a view crop and upscale it x4 (Lanczos) as the model's input.
# usage: python3 prep_crop.py IMG x0 y0 x1 y1 OUT.png      (the model then redraws only the jewellery in OUT)
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
from pd_common import safe_out
img, out = sys.argv[1], sys.argv[6]; x0, y0, x1, y1 = map(int, sys.argv[2:6])
c = Image.open(img).convert('RGB').crop((x0, y0, x1, y1)); c = c.resize((c.width * 4, c.height * 4), Image.LANCZOS)
c.save(safe_out(out)); print(out, c.size)
