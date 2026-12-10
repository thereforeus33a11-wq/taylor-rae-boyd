"""Head-and-shoulders app icons from the neutral plate composited on body.jpg (rest gaze = the canon iris position).
python3 icons_him.py <rig_him dir>"""
import sys, os
import numpy as np
from PIL import Image, ImageFilter
RH = sys.argv[1]
sys.argv = ['preview', RH + '/rig', RH + '/preview', RH]
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'preview_rig_him.py')).read()
exec(src.split("if __name__ == '__main__':")[0])
img = compose('neutral', gaze=(0.0, 0.0))
# square around his head and shoulders: hair tip y 72, chin 501, shoulder caps ~560-640; centre on the face (x ~845)
x0, y0, S0 = 545, 50, 600
tile = Image.fromarray(to8(img[y0:y0 + S0, x0:x0 + S0]))
os.makedirs(RH + '/icons', exist_ok=True)
tile.resize((512, 512), Image.LANCZOS).save(RH + '/icons/icon-512.png', optimize=True)
small = tile.resize((192, 192), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=0.8, percent=60, threshold=2))
small.save(RH + '/icons/icon-192.png', optimize=True)
print('ok', tile.size)
