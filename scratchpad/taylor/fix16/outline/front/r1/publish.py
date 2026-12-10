"""publish.py: round-1 outputs into fix16/outline/front (round-0 outputs kept in front/r0_backup)."""
import sys, os, json, shutil, subprocess, glob as _g
import numpy as np
from PIL import Image
SCR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor"
F = SCR + "/fix16/outline/front"
R1 = F + "/r1"
TOOLS = SCR + "/fix16/outline/tools"
sys.path.insert(0, TOOLS)
from common import load_rgb
import silhouette
bk = F + "/r0_backup"
os.makedirs(bk, exist_ok=True)
names = [f"{k}_{s}" for k in ("bare", "clothed") for s in ("v16outline.png", "outline_change_mask.png", "silhouette_mask.png", "curves.json")] + ["sheet_front.png"]
for n in names:
    if os.path.exists(f"{F}/{n}") and not os.path.exists(f"{bk}/{n}"):
        shutil.copy2(f"{F}/{n}", f"{bk}/{n}")
stages = ["legs", "waist", "arms", "hands", "feet", "crotch", "clean", "sync"]
for k in ("bare", "clothed"):
    shutil.copy2(f"{R1}/out/{k}.png", f"{F}/{k}_v16outline.png")
    shutil.copy2(f"{R1}/out/{k}_chg.png", f"{F}/{k}_outline_change_mask.png")
    img = load_rgb(f"{F}/{k}_v16outline.png")
    A = silhouette.analyse(img)
    Image.fromarray((A["figure"].astype(np.uint8) * 255)).save(f"{F}/{k}_silhouette_mask.png")
    ops = []
    for st in stages:
        p = f"{R1}/state/{st}_{k}_specs.json"
        if os.path.exists(p):
            J = json.load(open(p))
            for e in (J if isinstance(J, list) else J.get("ops", [J])):
                if isinstance(e, dict):
                    e = dict(e); e["stage"] = st
                ops.append(e)
    doc = {"view": "front", "kind": k, "round": 1, "base": f"{SCR}/fix14/front/{k}_v14.png",
           "pipeline": f"{R1}/drive.py {R1}/ops_r1.py (stages {', '.join(stages)})",
           "ops": ops}
    if k == "clothed":
        doc["notes"] = ("Clothed takes the bare result by copy (op syncGeneral: wherever bare changed, +3 px, and the crotch "
                        "and waist strips, except within 2 px of anything clothed draws differently; recomposited onto "
                        "clothed's own skin colour; op syncAnkle2: the four ankle sides down to the sandal straps). "
                        "Clothed-only re-inks: LslvC/RslvC (shirt shoulder and sleeve edge, band off), LthighC/RthighC "
                        "(thigh line under the shorts' leg cuffs, where clothed's own line differs from bare's hip line "
                        "down to about y 1170); band fades at the sleeve hems, glove cuffs and shorts' hem; v14 garment "
                        "pixels kept at the cuff linings and inside the sleeves.")
    json.dump(doc, open(f"{F}/{k}_curves.json", "w"), indent=1, default=str)
    cmd = ["python3", TOOLS + "/gate.py", "--base", f"{SCR}/fix14/front/{k}_v14.png", "--result", f"{F}/{k}_v16outline.png",
           "--change", f"{F}/{k}_outline_change_mask.png", "--view", "front", "--kind", k, "--out", f"{F}/gate",
           "--name", f"{k}_v16outline", "--no-sheet", "--marks", f"{R1}/marks_{k}.json"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    print("==", k); print(r.stdout[-1800:])
r = subprocess.run(["python3", F + "/work/sheet.py"], capture_output=True, text=True)
print(r.stdout[-600:], r.stderr[-600:])
