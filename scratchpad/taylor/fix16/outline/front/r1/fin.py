"""fin.py [stage] [--marks] : r1/out/{k}.png + change masks from state/<stage>, then the gate into r1/gate."""
import sys, subprocess, os, numpy as np
from PIL import Image
SCR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor"
R1 = SCR + "/fix16/outline/front/r1"
args = [a for a in sys.argv[1:] if not a.startswith("--")]
stage = args[0] if args else "sync"
marks = "--marks" in sys.argv
for k in ("bare", "clothed"):
    base = np.asarray(Image.open(f"{SCR}/fix14/front/{k}_v14.png").convert("RGB"))
    res = np.asarray(Image.open(f"{R1}/state/{stage}_{k}.png").convert("RGB"))
    chg = (res != base).any(-1)
    Image.fromarray(res).save(f"{R1}/out/{k}.png")
    Image.fromarray((chg * 255).astype(np.uint8)).save(f"{R1}/out/{k}_chg.png")
    cmd = ["python3", SCR + "/fix16/outline/tools/gate.py", "--base", f"{SCR}/fix14/front/{k}_v14.png",
           "--result", f"{R1}/out/{k}.png", "--change", f"{R1}/out/{k}_chg.png",
           "--view", "front", "--kind", k, "--out", f"{R1}/gate", "--name", k, "--no-sheet"]
    if marks:
        cmd += ["--marks", f"{R1}/marks_{k}.json"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    print("==", k, "changed", int(chg.sum()))
    print(r.stdout[-2500:], r.stderr[-1500:])
