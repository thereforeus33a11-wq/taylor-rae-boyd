"""Write the v16outline images and change masks from the latest stage state, then run the gate."""
import sys, subprocess, numpy as np
from PIL import Image
SCR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor"
OUT = SCR + "/fix16/outline/front"
stage = sys.argv[1] if len(sys.argv) > 1 else "sync"
kinds = sys.argv[2].split(",") if len(sys.argv) > 2 else ["bare", "clothed"]
for k in kinds:
    base = np.asarray(Image.open(f"{SCR}/fix14/front/{k}_v14.png").convert("RGB"))
    res = np.asarray(Image.open(f"{OUT}/work/state/{stage}_{k}.png").convert("RGB"))
    chg = (res != base).any(-1)
    Image.fromarray(res).save(f"{OUT}/{k}_v16outline.png")
    Image.fromarray((chg * 255).astype(np.uint8)).save(f"{OUT}/{k}_outline_change_mask.png")
    print(k, "changed px", int(chg.sum()))
    r = subprocess.run(["python3", SCR + "/fix16/outline/tools/gate.py", "--base", f"{SCR}/fix14/front/{k}_v14.png",
                        "--result", f"{OUT}/{k}_v16outline.png", "--change", f"{OUT}/{k}_outline_change_mask.png",
                        "--view", "front", "--kind", k, "--out", f"{OUT}/gate", "--name", f"{k}_v16outline", "--no-sheet"],
                       capture_output=True, text=True)
    print(r.stdout[-3000:], r.stderr[-1500:])
