"""gate_run.py STAGE [kinds] [--final]: gate the stage state against v14 (writes to work/gate unless --final)"""
import sys, subprocess, json, numpy as np
from PIL import Image
SCR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor"
HL = SCR + "/fix16/outline/herright"
stage = sys.argv[1]
kinds = sys.argv[2].split(",") if len(sys.argv) > 2 and not sys.argv[2].startswith("--") else ["bare", "clothed"]
final = "--final" in sys.argv
sheet = "--sheet" in sys.argv
for k in kinds:
    base = np.asarray(Image.open(f"{SCR}/fix14/herright/{k}_v14.png").convert("RGB"))
    res = np.asarray(Image.open(f"{HL}/work/state/{stage}_{k}.png").convert("RGB"))
    chg = (res != base).any(-1)
    if final:
        rp, cp = f"{HL}/{k}_v16outline.png", f"{HL}/{k}_outline_change_mask.png"
    else:
        rp, cp = f"{HL}/work/gate/{k}_res.png", f"{HL}/work/gate/{k}_chg.png"
    Image.fromarray(res).save(rp)
    Image.fromarray((chg * 255).astype(np.uint8)).save(cp)
    args = ["python3", SCR + "/fix16/outline/tools/gate.py", "--base", f"{SCR}/fix14/herright/{k}_v14.png", "--result", rp,
            "--change", cp, "--view", "herright", "--kind", k, "--out", f"{HL}/work/gate", "--name", f"{k}_{stage}"]
    if not sheet:
        args.append("--no-sheet")
    r = subprocess.run(args, capture_output=True, text=True)
    print(k, "changed", int(chg.sum()))
    print(r.stdout[-2500:], r.stderr[-800:])
