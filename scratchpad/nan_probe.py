import sys, os, importlib.util, numpy as np
W="/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/back/work"
sys.path.insert(0, W)
os.environ["BACK_STATE"] = W + "/state_r1"
import drive_back as D
spec = importlib.util.spec_from_file_location("ops", W + "/ops_back.py"); ops = importlib.util.module_from_spec(spec); spec.loader.exec_module(ops)
ctx = D.Ctx(); D.load_state(ctx, "junc")
for k in ctx.img: print(k, "nan before", np.isnan(ctx.img[k]).sum(), "zero", (ctx.img[k][795:806,1010:1046].sum(-1)==0).sum())
for op in dict(ops.STAGES)["feet"]:
    t = op.get("t", "reink")
    getattr(D, "do_" + t)(ctx, op)
    for k in ctx.img: print("  after", op["n"], k, "nan", np.isnan(ctx.img[k]).sum(), "zero", (ctx.img[k][795:806,1010:1046].sum(-1)==0).sum())
