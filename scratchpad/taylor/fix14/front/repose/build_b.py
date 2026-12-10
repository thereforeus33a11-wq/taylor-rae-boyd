import numpy as np, sys
RP='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/repose/'
sys.path.insert(0,RP)
from PIL import Image
from compose_b import arm_layers_bare, compose
from fix_c_junction import left_junction
from bare_hand import full_layer
def save(C,p): Image.fromarray(np.clip(C+0.5,0,255).astype(np.uint8)).save(p)
Ob=np.array(Image.open(RP+'../work/b_s4.png').convert('RGB')).astype(np.float32)
G=np.array(Image.open(RP+'gen/reg_g1__nano-banana-pro-edit__1.png').convert('RGB')).astype(np.float32)
arms=arm_layers_bare(Ob)
B0,_=compose(Ob,G,arms,{})
B0=left_junction(B0,Ob)
hands={}
hands['L']=full_layer(B0,RP+'genb/bL__gpt-image-2-edit__0.png','L',tone=True)
hands['R']=full_layer(B0,RP+'genb/bR__nano-banana-pro-edit__0.png','R',tone=True)
for s in 'LR':
    np.save(RP+'gen/bhand_fg_%s.npy'%s,hands[s][0]); np.save(RP+'gen/bhand_a_%s.npy'%s,hands[s][1])
B,V=compose(Ob,G,arms,hands)
B=left_junction(B,Ob)
np.save(RP+'gen/B_stage1.npy',B)
from fix_items_b import forearm_rim_L, feet_lines, underbust_R, mauve_R
from tuft2 import retuft_bare
B=forearm_rim_L(B)
B,_=retuft_bare(B)
B=feet_lines(B)
B=underbust_R(B)
B=mauve_R(B)
np.save(RP+'gen/B_stage2.npy',B)
save(B,RP+'work_b2.png')
