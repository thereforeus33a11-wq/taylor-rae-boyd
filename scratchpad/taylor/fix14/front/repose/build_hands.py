import numpy as np, sys, cv2
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/repose')
from common import *
from handproc import *
def color_model(O,G):
    pS=[];pT=[]
    Og=np.concatenate([O[1000:1300,340:520][cls_glove(O[1000:1300,340:520])],O[1040:1300,1160:1340][cls_glove(O[1040:1300,1160:1340])]])
    Gg=np.concatenate([G[1050:1330,440:600][cls_glove(G[1050:1330,440:600])],G[1070:1330,1060:1230][cls_glove(G[1070:1330,1060:1230])]])
    Gg=Gg[(Gg[:,0]-Gg[:,1])>80]; Og=Og[(Og[:,0]-Og[:,1])>60]
    S,T=lut_pairs(Gg,Og,nb=10); pS+=S; pT+=T
    Os=np.concatenate([O[880:1020,520:620][cls_skin(O[880:1020,520:620])],O[880:1040,1080:1160][cls_skin(O[880:1040,1080:1160])]])
    Gs=np.concatenate([G[1180:1330,440:600][cls_skin(G[1180:1330,440:600])],G[1200:1330,1060:1230][cls_skin(G[1200:1330,1060:1230])],G[900:1040,520:620][cls_skin(G[900:1040,520:620])],G[900:1040,1050:1140][cls_skin(G[900:1040,1050:1140])]])
    S,T=lut_pairs(Gs,Os); pS+=S; pT+=T
    pS+=[np.array([20,15,18.]),np.array([205,201,204.]),np.array([60,40,45.]),np.array([200,212,225.]),np.array([170,180,195.])]
    pT+=[np.array([14,10,10.]),np.array([202,202,202.]),np.array([55,35,40.]),np.array([192,208,220.]),np.array([175,184,197.])]
    return fit_color(pS,pT)
def hand_layer(O,G,Wc,side,dy=-15):
    m=np.load('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/repose/gen/Hm%s_t.npy'%side).astype(np.float32)
    # alpha: inside 1; outer AA from distance to bg
    bgc=np.array([205,201,204.])
    d=np.abs(G-bgc).max(-1)
    a=np.clip(d/40.0,0,1)
    m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7))).astype(np.float32)
    er=cv2.erode(m,np.ones((5,5),np.uint8))
    alpha=np.where(er>0,1.0,m*a).astype(np.float32)
    col=apply_color(G,Wc)
    # un-premultiply the bg from edge pixels so they composite over new bg cleanly
    BG=np.array([202,202,202.])
    edge=(alpha>0.02)&(alpha<0.999)
    fg=col.copy()
    fg[edge]=(col[edge]-BG*(1-alpha[edge,None]))/alpha[edge,None]
    fg=np.clip(fg,0,255)
    M=np.float32([[1,0,0],[0,1,dy]])
    H,W=alpha.shape
    fg=cv2.warpAffine(fg,M,(W,H),flags=cv2.INTER_LINEAR); alpha=cv2.warpAffine(alpha,M,(W,H),flags=cv2.INTER_LINEAR)
    return fg,alpha
