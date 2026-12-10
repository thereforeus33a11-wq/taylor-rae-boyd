import numpy as np, sys, cv2
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/repose')
from common import *
from build_hands import color_model, hand_layer
from finish_hand import finish, nc_fill
RP='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/repose/'
def load_arm(s, H, W):
    box=(400,560,760,1140) if s=='L' else (960,560,1260,1140)
    x0,y0,x1,y1=box
    A=np.zeros((H,W,3),np.float32); M=np.zeros((H,W),np.float32)
    A[y0:y1,x0:x1]=np.load(RP+'gen/A_%s.npy'%s); M[y0:y1,x0:x1]=np.clip(np.load(RP+'gen/Mw_%s.npy'%s),0,1)
    return A,M
def compose(O, G, base_fill='G'):
    H,W=O.shape[:2]
    out=O.copy()
    V=np.load(RP+'gen/V.npy')
    # vacated: background where G shows bg; else G content
    bgc=np.array([205,201,204.])
    Gbg=(np.abs(G-bgc).max(-1)<9)
    Obg=(np.abs(O-np.array([202,202,202.])).max(-1)<7)
    old=(np.load(RP+'gen/M_L_raw.npy')>0)|(np.load(RP+'gen/M_R_raw.npy')>0)|np.load(RP+'gen/O_oldhands.npy')
    oldd=cv2.dilate(old.astype(np.uint8),np.ones((5,5),np.uint8))>0
    bgfill=nc_fill(O,Obg&~oldd)
    Vd=cv2.dilate(V.astype(np.uint8),np.ones((3,3),np.uint8))>0
    fillv=np.where(Gbg[...,None],bgfill,G)
    w=cv2.GaussianBlur(Vd.astype(np.float32),(0,0),0.8); w=np.maximum(w,V)
    out=out*(1-w[...,None])+fillv*w[...,None]
    for s in 'LR':
        A,M=load_arm(s,H,W)
        out=out*(1-M[...,None])+A*M[...,None]
    for s in 'LR':
        fg=np.load(RP+'gen/hand_fg2_%s.npy'%s); a=np.load(RP+'gen/hand_a2_%s.npy'%s)
        out=out*(1-a[...,None])+fg*a[...,None]
    return out
