"""One-time helper: convert her-left op coordinates (ops_hl.py) to her-right image coordinates (x' = 1663 - x).
Only a starting point: every op is then checked and tuned on the her-right image itself."""
import re, sys
W = 1663
src = open(sys.argv[1]).read()

def fx(v):
    v = float(v)
    r = W - v
    return (f"{r:.1f}".rstrip("0").rstrip(".")) if abs(r - round(r)) > 1e-6 else str(int(round(r)))

def box(m):
    x0, y0, x1, y1 = m.group(1), m.group(2), m.group(3), m.group(4)
    return f'"--box", "{fx(x1)}", "{y0}", "{fx(x0)}", "{y1}"'
src = re.sub(r'"--box", "([\d.]+)", "([\d.]+)", "([\d.]+)", "([\d.]+)"', box, src)

def pt(m):
    return f'"{m.group(1)}", "{fx(m.group(2))},{m.group(3)}{m.group(4) or ""}"'
src = re.sub(r'"(--pick|--corner|--push|--nudge)", "([\d.]+),([\d.]+)((?:,[-\d.]+)*)"', pt, src)

def polystr(s):
    out = []
    for p in s.split(";"):
        x, y = p.split(",")
        out.append(f"{fx(x)},{y}")
    return ";".join(out[::-1])
src = re.sub(r'"--poly", "([\d.,;]+)"', lambda m: f'"--poly", "{polystr(m.group(1))}"', src)
src = re.sub(r'"poly": "([\d.,;]+)"', lambda m: f'"poly": "{polystr(m.group(1))}"', src)
src = re.sub(r'^(NAVEL|FING) = "([\d.,;]+)"', lambda m: f'{m.group(1)} = "{polystr(m.group(2))}"', src, flags=re.M)
src = re.sub(r'outdir="([-\d.]+),([-\d.]+)"', lambda m: f'outdir="{-float(m.group(1)):g},{m.group(2)}"', src)
def cbox(m):
    x0, y0, x1, y1 = m.group(2), m.group(3), m.group(4), m.group(5)
    return f'{m.group(1)}[{fx(x1)}, {y0}, {fx(x0)}, {y1}]'
src = re.sub(r'(C\("[^"]+", "[a-z]+", )\[(\d+), (\d+), (\d+), (\d+)\]', cbox, src)
src = src.replace("masks_hl", "masks_hr").replace("fix_hl", "fix_hr").replace("her-left", "her-right")
print(src)
