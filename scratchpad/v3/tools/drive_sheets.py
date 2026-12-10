"""Build the Drive before/after sheets (clothed front and back). Reads only; writes to v3/drive/."""
import math, sys
from PIL import Image, ImageDraw, ImageFont
S = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad"
FB = f"{S}/fly_closed/final/clothed_front.png"; FA = f"{S}/v3/front/front_v3a.png"
BB = f"{S}/fly_closed/final/clothed_back.png";  BA = f"{S}/v3/back/back_v3a.png"
OUT = f"{S}/v3/drive"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONTB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
BG = (24, 22, 28); FG = (235, 232, 240); SUB = (170, 165, 180); GUIDE = (80, 220, 255)
W = 1440; M = 24
def f(sz, b=False): return ImageFont.truetype(FONTB if b else FONT, sz)

def inv_front(x, y, dx=0.0):
    """after -> before position (undo the 5.75 deg clockwise roll about (846,500), and an x shift)."""
    t = math.radians(-5.75); cx, cy = 846, 500; x -= dx
    ddx, ddy = x - cx, y - cy
    return cx + math.cos(t)*ddx - math.sin(t)*ddy, cy + math.sin(t)*ddx + math.cos(t)*ddy

def crop(im, cx, cy, hw, hh): return im.crop((round(cx-hw), round(cy-hh), round(cx+hw), round(cy+hh)))

class Sheet:
    def __init__(s): s.parts = []
    def add(s, im, h): s.parts.append((im, h))
    def title(s, text, sz=34, sub=None):
        im = Image.new("RGB", (W, sz + 26 + (30 if sub else 0)), BG); d = ImageDraw.Draw(im)
        d.text((M, 12), text, font=f(sz, True), fill=FG)
        if sub: d.text((M, sz + 22), sub, font=f(20), fill=SUB)
        s.parts.append((im, None))
    def pair(s, a, b, la="Before", lb="After", h=None, w=None):
        # two images side by side, scaled to the same size, labelled
        cw = (W - 3*M)//2
        sc = cw / a.width
        if h: sc = min(sc, h / a.height)
        tw, th = round(a.width*sc), round(a.height*sc)
        im = Image.new("RGB", (W, th + 40), BG); d = ImageDraw.Draw(im)
        for i, (x, lab) in enumerate(((a, la), (b, lb))):
            ox = M + i*(cw + M) + (cw - tw)//2
            im.paste(x.resize((tw, th), Image.LANCZOS), (ox, 36))
            d.text((ox, 4), lab, font=f(24, True), fill=FG)
        s.parts.append((im, None))
    def save(s, path):
        H = sum(p.height for p, _ in s.parts) + M
        out = Image.new("RGB", (W, H), BG); y = 0
        for p, _ in s.parts: out.paste(p, (0, y)); y += p.height
        out.save(path, quality=90, optimize=True); print(path, out.size)

def guides(im, x0, y0, sc, hy=None, vx=None):
    """draw dashed guides in crop coords (hy: image row, vx: image column)."""
    d = ImageDraw.Draw(im)
    if hy is not None:
        yy = round((hy - y0)*sc)
        for x in range(0, im.width, 14): d.line([(x, yy), (x+7, yy)], fill=GUIDE, width=2)
    if vx is not None:
        xx = round((vx - x0)*sc)
        for y in range(0, im.height, 14): d.line([(xx, y), (xx, y+7)], fill=GUIDE, width=2)
    return im

def front():
    b, a = Image.open(FB).convert("RGB"), Image.open(FA).convert("RGB")
    sh = Sheet()
    sh.title("Taylor - front, clothed: before / after",
             sub="Head level and facing straight ahead, detailed piercings, soft chest. Nothing else changed.")
    sh.pair(b, a, h=1100)
    # face close-up with guides: eye line (after) and neck centre line
    x0, y0, x1, y1 = 660, 250, 1040, 560; sc = 1.75
    fb = b.crop((x0, y0, x1, y1)).resize((round((x1-x0)*sc), round((y1-y0)*sc)), Image.LANCZOS)
    fa = a.crop((x0, y0, x1, y1)).resize(fb.size, Image.LANCZOS)
    for im in (fb, fa): guides(im, x0, y0, sc, hy=369.4, vx=849)
    sh.title("Face", sz=26, sub="Blue dashes: level eye line and neck centre. Before: head tipped to his right, nose and mouth off centre.")
    sh.pair(fb, fa)
    # chest
    x0, y0, x1, y1 = 670, 620, 1020, 840; sc = 1.85
    cb = b.crop((x0, y0, x1, y1)).resize((round((x1-x0)*sc), round((y1-y0)*sc)), Image.LANCZOS)
    ca = a.crop((x0, y0, x1, y1)).resize(cb.size, Image.LANCZOS)
    sh.title("Chest", sz=26, sub="A slight swell: light across the top of each pec and a shadow where the tee turns under. Still a flat male chest.")
    sh.pair(cb, ca)
    # piercing row: (label, after centre, half size, x shift applied by the face fix)
    items = [("Brow barbell", (938.5, 328), 26, 0), ("Septum + vampire bites", (848, 452), 42, 5),
             ("His left ear", (988, 412), 52, 0), ("His right ear", (721, 420), 42, 0),
             ("Navel skull", (839, 986), 52, None)]
    n = len(items); cw = (W - (n+1)*16)//n
    row = Image.new("RGB", (W, 2*cw + 90), BG); d = ImageDraw.Draw(row)
    for i, (lab, (cx, cy), hw, dx) in enumerate(items):
        ox = 16 + i*(cw + 16)
        bx, by = (cx, cy) if dx is None else inv_front(cx, cy, dx)
        pb = crop(b, bx, by, hw, hw).resize((cw, cw), Image.LANCZOS)
        pa = crop(a, cx, cy, hw, hw).resize((cw, cw), Image.LANCZOS)
        d.text((ox, 2), lab, font=f(18, True), fill=FG)
        row.paste(pb, (ox, 30)); d.text((ox+6, 34), "Before", font=f(16, True), fill=(255, 255, 255))
        row.paste(pa, (ox, 30 + cw + 8)); d.text((ox+6, 34 + cw + 8), "After", font=f(16, True), fill=(255, 255, 255))
    sh.title("Piercings, close up", sz=26, sub="Flat black dots and flat rings before; round, shiny beads and thick metal hoops after.")
    sh.add(row, None)
    sh.save(f"{OUT}/front_before_after.jpg")

def back():
    b, a = Image.open(BB).convert("RGB"), Image.open(BA).convert("RGB")
    sh = Sheet()
    sh.title("Taylor - back, clothed: before / after",
             sub="Head rolled level (it tipped about 11-12 deg) and detailed ear piercings. Body, choker and neck unchanged.")
    sh.pair(b, a, h=1100)
    x0, y0, x1, y1 = 590, 150, 1060, 560; sc = 1.5
    hb = b.crop((x0, y0, x1, y1)).resize((round((x1-x0)*sc), round((y1-y0)*sc)), Image.LANCZOS)
    ha = a.crop((x0, y0, x1, y1)).resize(hb.size, Image.LANCZOS)
    hy = float(sys.argv[1]) if len(sys.argv) > 1 else 389.0
    for im in (hb, ha): guides(im, x0, y0, sc, hy=hy)
    sh.title("Head", sz=26, sub="Blue dashes: a level line through the lobe hoops after the fix.")
    sh.pair(hb, ha)
    sh.save(f"{OUT}/back_before_after.jpg")

front(); back()
