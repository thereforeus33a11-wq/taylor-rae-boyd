import numpy as np, sys
RP='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/repose/'
sys.path.insert(0,RP)
from PIL import Image
import fix_items_c as F
def save(C,p): Image.fromarray(np.clip(C+0.5,0,255).astype(np.uint8)).save(p)
C=np.load(RP+'gen/C_stage2.npy'); B=np.load(RP+'gen/B_stage2.npy')
for f in [F.knee_L,F.waist_R,F.elbow_R,F.ankle_rimstep_L,F.ankles_outer,F.ankle_ghosts,F.hair_specks_R,F.ankle_inner_L2]:
    C=f(C); B=f(B)
C=F.speck_shirt(C)
C=F.glove_specks(C)
from fix_vneck import vneck_edge
B=vneck_edge(B)
import fix_items_b as FB
B=FB.forearm_outer_bare(B)
B=FB.forearm_inner_bare(B)
B=FB.foot_edge_R(B)
np.save(RP+'gen/C_stage3.npy',C); np.save(RP+'gen/B_stage3.npy',B)
save(C,RP+'work_c6.png'); save(B,RP+'work_b3.png')
