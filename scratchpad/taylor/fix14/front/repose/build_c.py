import numpy as np, sys
RP='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/repose/'
sys.path.insert(0,RP)
from PIL import Image
from compose_c2 import compose
from fix_c_junction import left_junction
import fix_items_c as F
def save(C,p): Image.fromarray(np.clip(C+0.5,0,255).astype(np.uint8)).save(p)
O=np.array(Image.open(RP+'in/front_c.png').convert('RGB')).astype(np.float32)
G=np.array(Image.open(RP+'gen/reg_g1__nano-banana-pro-edit__1.png').convert('RGB')).astype(np.float32)
C,V=compose(O,G)
C=left_junction(C,O)
for f in [F.crotch,F.corner_R,F.shorts_left,F.armpit_R,F.strip_R]:
    C=f(C)
np.save(RP+'gen/C_stage1.npy',C)
from tuft2 import retuft_clothed
C,_=retuft_clothed(C)
np.save(RP+'gen/C_stage2.npy',C)
save(C,RP+'work_c5.png')
