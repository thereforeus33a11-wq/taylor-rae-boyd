import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
import cl, visor_c
img = cl.load_rgb('work/s4a_clothed.png')
lab = np.asarray(Image.open('work/s1_clothed_labels.png'))
out, A, Ai, ex = visor_c.build(img, lab)
cl.save_rgb('work/t_visor.png', out)
