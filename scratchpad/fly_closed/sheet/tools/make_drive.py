"""Drive JPEGs for the closed-fly set: the sheet and the four views. Long side <= 2000 px, quality 90.
python3 -I make_drive.py <scratchpad>"""
import os, sys, json
from PIL import Image
S = sys.argv[1]; F = S + '/fly_closed'; OUT = F + '/drive'
os.makedirs(OUT, exist_ok=True)
def save_jpg(src, path, Q=90, MAXS=2000):
    im = Image.open(src).convert('RGB'); w, h = im.size
    s = min(1.0, MAXS / max(w, h))
    if s < 1.0:
        im = im.resize((round(w * s), round(h * s)), Image.LANCZOS)
    im.save(path, quality=Q, optimize=True)
    return im.size
rep = {'SHEET_clothed.jpg': save_jpg(F + '/SHEET_clothed.png', OUT + '/SHEET_clothed.jpg')}
for v in ['front', 'hisleft', 'hisright', 'back']:
    rep[f'clothed_{v}.jpg'] = save_jpg(f'{F}/final/clothed_{v}.png', f'{OUT}/clothed_{v}.jpg')
for k, sz in rep.items():
    print(k, sz, os.path.getsize(f'{OUT}/{k}'))
