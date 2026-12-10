"""s6_visor.py KIND: clothed -> composite the new visor over s5; bare -> copy s5."""
import os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cl, visor_c
kind = sys.argv[1]
W = os.path.join(cl.F17, 'C', 'work')
img = cl.load_rgb(os.path.join(W, 's5_%s.png' % kind))
if kind == 'clothed':
    lab = np.asarray(Image.open(os.path.join(W, 's1_%s_labels.png' % kind)))
    alt = cl.load_rgb(os.path.join(W, 's3_bare.png'))
    img, A, Ai, ex = visor_c.build(img, lab, alt=alt)
    Image.fromarray((ex * 255).astype(np.uint8)).save(os.path.join(W, 's6_exposed.png'))
    np.save(os.path.join(W, 's6_visor_alpha.npy'), A.astype(np.float32))
cl.save_rgb(os.path.join(W, 's6_%s.png' % kind), img)
