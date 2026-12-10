import os, sys, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gcommon import *
import render, patches
patches.install()
B, F = render.field()
img, info = render.render(V14B, 'bare', B, F)
print(json.dumps(info['jaw']['rcorner'], indent=0)[:1500])
save(img, os.path.join(GW, 'bare_rc.png'))
