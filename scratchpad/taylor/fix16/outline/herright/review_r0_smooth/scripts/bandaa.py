import numpy as np, sys, os
from PIL import Image
band=np.array([176,185,197])
def analyze(path,label,cm=None):
    a=np.array(Image.open(path).convert('RGB')).astype(float)
    H,W,_=a.shape
    isband=np.linalg.norm(a-band,axis=2)<4
    luma=a@[0.299,0.587,0.114]
    hard=np.zeros((H,W),bool); soft=np.zeros((H,W),bool)
    for dy,dx in [(0,1),(0,-1),(1,0),(-1,0)]:
        n1=np.roll(np.roll(a,-dy,0),-dx,1); n2=np.roll(np.roll(a,-2*dy,0),-2*dx,1)
        nb_band=np.roll(np.roll(isband,-dy,0),-dx,1)
        l1=n1@[0.299,0.587,0.114]
        cand=isband & ~nb_band & (l1>110) & ((n1[...,0]-n1[...,2])>25)  # neighbour skin-ish
        same=np.linalg.norm(n1-n2,axis=2)<12
        far=np.linalg.norm(n1-band,axis=2)>50
        hard|=cand&same&far
        soft|=cand&~(same&far)
    if cm is not None:
        hard&=cm; soft&=cm
    tot=hard.sum()+soft.sum()
    print(f'{label}: inner-edge band px {tot}, hard (no AA step) {hard.sum()} = {hard.sum()/max(tot,1):.0%}')
    return hard
if __name__=='__main__':
    SCR='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
    R=SCR+'/fix16/outline/herright'
    for k in ['bare','clothed']:
        cm=np.array(Image.open(f'{R}/{k}_outline_change_mask.png').convert('L'))>0
        h=analyze(f'{R}/{k}_v16outline.png',f'herright {k} v16 (in change mask)',cm)
        np.save(f'{R}/review_r0_smooth/{k}_hardband.npy',h)
        hl=f'{SCR}/fix16/outline/herleft/{k}_v16outline.png'
        if os.path.exists(hl):
            analyze(hl,f'herleft {k} v16 (whole)')
        # also v14 for reference on its band colour? v14 band colour differs; skip
