"""seamtest.py KIND: run fix2_hr.shin_seam on tmp_pre_KIND.png -> tmp_seam_KIND.png (fast iteration)"""
import sys, importlib
sys.path.insert(0, "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/tools")
import numpy as np
from PIL import Image
from common import load_rgb, background_model
SCR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor"
fn = sys.argv[2] if len(sys.argv) > 2 else "shin_seam"
import fix2_hr as F2
class Ctx: pass
ctx = Ctx(); ctx.img, ctx.base, ctx.bgm, ctx.noise = {}, {}, {}, {}
for k in sys.argv[1].split(","):
    ctx.base[k] = load_rgb(f"{SCR}/fix14/herright/{k}_v14.png")
    bgm, _, noise = background_model(ctx.base[k]); ctx.bgm[k], ctx.noise[k] = bgm, noise
    ctx.img[k] = load_rgb(f"tmp_pre_{k}.png").astype(np.float32)
    out = getattr(F2, fn)(ctx, k)
    Image.fromarray(np.clip(np.rint(out), 0, 255).astype(np.uint8)).save(f"tmp_seam_{k}.png")
