import sys, json, numpy as np, cv2
from PIL import Image
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/'
O=S+'chest_restore/check_fidelity_1/'
P=json.load(open(S+'new_body/tall5/work/build_params.json'))
K=P['k'];CX=P['CX'];YB=P['YB'];DX=P['DX'];WT,HT=P['canvas']
print(P)
def t2s(x,y): return CX+(x-DX-CX)/K, YB+(y-YB)/K
ref=np.asarray(Image.open(S+'new_body/user_front_clothed_51489.png').convert('RGB')).astype(np.float32)
Yo,Xo=np.mgrid[0:HT,0:WT].astype(np.float32)
mx,my=t2s(Xo,Yo)
T=cv2.remap(ref,mx.astype(np.float32),my.astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
T=np.clip(np.round(T),0,255).astype(np.uint8)
Image.fromarray(T).save(O+'T_51489_mine.png')
