import sys
import numpy as np
from PIL import Image
TOOLS = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/tools"
sys.path.insert(0, TOOLS)
from common import load_rgb, background_model
img = load_rgb(sys.argv[1]); x0, y0, x1, y1 = map(int, sys.argv[2:6]); out = sys.argv[6]
bgm, bg, _ = background_model(img)
c = img[y0:y1, x0:x1].astype(float).copy()
m = bg[y0:y1, x0:x1]
c[m] = c[m] * 0.4 + np.array([0, 255, 0]) * 0.6
im = Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)).resize(((x1 - x0) * 4, (y1 - y0) * 4), Image.NEAREST)
im.save(out)
