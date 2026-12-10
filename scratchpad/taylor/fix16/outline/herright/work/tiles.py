"""tiles.py STAGE KIND TAG x0 y0 x1 y1 [scale]: v14 | stage side by side"""
import sys, subprocess
st, k, tag = sys.argv[1:4]
x0, y0, x1, y1 = sys.argv[4:8]
s = sys.argv[8] if len(sys.argv) > 8 else "2"
base = "look/_a.png" if k == "bare" else "look/_c.png"
res = st if st.endswith(".png") else f"state/{st}_{k}.png"
subprocess.run(["python3", "look.py", f"{base}|{res}", x0, y0, x1, y1, s, f"look/{tag}.png", "50"])
