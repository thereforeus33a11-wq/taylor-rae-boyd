#!/usr/bin/env python3
"""export_r1.py: write the round-1 back-view deliverables from state_r1/clean_{k}.png.

  {k}_v16outline.png            final image (RGB, pixels outside the change mask identical to v14)
  {k}_outline_change_mask.png   white = pixel differs from v14
  {k}_silhouette_mask.png       figure mask of the final (tools/silhouette.py figure.png)
  {k}_curves.json               every re-ink curve (editable ctrl rows) + the ordered op list (paint / clean / copy)
"""
import inspect
import json
import os
import shutil
import subprocess
import sys

import numpy as np
from PIL import Image

W = os.path.dirname(os.path.abspath(__file__))
BACK = os.path.dirname(W)
SCR = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor"
TOOLS = SCR + "/fix16/outline/tools"
STATE = W + "/state_r1"
sys.path.insert(0, W)
import ops_back  # noqa: E402


def op_list():
    rows = []
    for stage, ops in ops_back.STAGES:
        for op in ops:
            r = {"stage": stage, "name": op["n"], "type": op["t"], "kind": op["k"]}
            if op["t"] == "reink":
                r["args"] = op["a"]
                extra = {kk: vv for kk, vv in op.items() if kk not in ("n", "t", "k", "a") and not callable(vv)}
                if extra:
                    r["options"] = {kk: (list(vv) if isinstance(vv, tuple) else vv) for kk, vv in extra.items()}
                if any(callable(vv) for vv in op.values()):
                    r["protect_fn"] = True
            elif op["t"] == "paint":
                f = op["f"]
                doc = inspect.getdoc(f) or ""
                if not doc and getattr(f, "__closure__", None):
                    for c in f.__closure__:
                        try:
                            if callable(c.cell_contents):
                                doc = inspect.getdoc(c.cell_contents) or doc
                        except ValueError:
                            pass
                r["fn"] = getattr(f, "__qualname__", str(f))
                r["doc"] = doc.split("\n")[0] if doc else ""
            elif op["t"] in ("clean", "bg"):
                r["box"] = op.get("box") or op.get("a")
            elif op["t"] == "copy":
                r["src"] = op.get("src")
            rows.append(r)
    return rows


def main():
    ops = op_list()
    for k in ("bare", "clothed"):
        base = np.array(Image.open(f"{SCR}/fix14/back/{k}_v14.png").convert("RGB"))
        fin = np.array(Image.open(f"{STATE}/clean_{k}.png").convert("RGB"))
        chg = (fin != base).any(-1)
        # outside the mask byte-identical by construction; write the final from base + changed pixels
        out = base.copy()
        out[chg] = fin[chg]
        assert (out == fin).all()
        Image.fromarray(out, "RGB").save(f"{BACK}/{k}_v16outline.png")
        Image.fromarray((chg * 255).astype(np.uint8), "L").save(f"{BACK}/{k}_outline_change_mask.png")
        sd = f"{W}/sil_r1_{k}"
        subprocess.run([sys.executable, f"{TOOLS}/silhouette.py", f"{BACK}/{k}_v16outline.png", "--out", sd],
                       check=True, stdout=subprocess.DEVNULL)
        shutil.copyfile(f"{sd}/figure.png", f"{BACK}/{k}_silhouette_mask.png")
        specs = json.load(open(f"{STATE}/clean_{k}_specs.json"))
        kind_ops = [o for o in ops if o["kind"] in (k, "both")]
        doc = {"view": "back", "kind": k, "round": 1, "base": f"fix14/back/{k}_v14.png",
               "result": f"{k}_v16outline.png",
               "note": ("reink_curves: fitted outer-edge curves with per-sample width / band (reink_back.py edge mode; "
                        "edit 'ctrl' rows [x, y, width, band, corner, valid] and re-render with --from-json); "
                        "ops: the ordered op list of work/ops_back.py (paint ops are vector strokes / fills / local "
                        "cleans in work/fix_back.py and work/fix_r1.py; copy ops give clothed the bare pixels where "
                        "skin shows in both)"),
               "changed_px": int(chg.sum()), "reink_curves": specs, "ops": kind_ops}
        with open(f"{BACK}/{k}_curves.json", "w") as fh:
            json.dump(doc, fh)
        print(k, "changed", int(chg.sum()), "curves", len(specs), "ops", len(kind_ops))


if __name__ == "__main__":
    main()
