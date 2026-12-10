"""try_op.py STAGE|v14 OUT_PREFIX 'python op literal(s) using R/BA/B from ops_r1' [crop boxes...]
Runs ops on a copy of the stage state in memory and writes OUT_PREFIX_{bare,clothed}.png plus a crop sheet."""
import sys, importlib.util, json
sys.argv_ = list(sys.argv)
R1 = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/front/r1"
sys.path.insert(0, R1)
import drive
spec = importlib.util.spec_from_file_location("ops", R1 + "/ops_r1.py")
ops = importlib.util.module_from_spec(spec); spec.loader.exec_module(ops)
stage, outp, oplit = sys.argv[1], sys.argv[2], sys.argv[3]
boxes = sys.argv[4:]
ctx = drive.Ctx()
if stage != "v14":
    drive.load_state(ctx, stage)
env = {k: getattr(ops, k) for k in dir(ops) if not k.startswith("__")}
oplist = eval(oplit, env)
if isinstance(oplist, dict):
    oplist = [oplist]
for op in oplist:
    t = op.get("t", "reink")
    getattr(drive, {"reink": "do_reink", "clean": "do_clean", "paint": "do_paint", "copy": "do_copy", "restore": "do_restore", "auto": "do_auto"}[t])(ctx, op)
from common import save_rgb
for k in ("bare", "clothed"):
    save_rgb(f"{outp}_{k}.png", ctx.img[k])
if boxes:
    import subprocess
    subprocess.run(["python3", R1 + "/lk.py", f"{outp}_look.png", "--s", "4", "--grid", "10", "--img", "b14",
                    "--img", f"new={outp}_bare.png", "--img", "c14", "--img", f"newc={outp}_clothed.png"] + boxes)
