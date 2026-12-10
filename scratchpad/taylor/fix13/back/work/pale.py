from common import *
PA=np.array([0.83,0.80,0.78],np.float32); PB=np.array([54.,75.,74.],np.float32)
def skin_weight(a):
    R,G,B=a[...,0],a[...,1],a[...,2]; rb=R-B; ratio=(R-G)/(np.abs(rb)+1e-3); l=a.mean(2)
    w=np.clip((rb-30)/25,0,1)*np.clip((ratio-0.42)/0.15,0,1)*np.clip((l-55)/45,0,1)
    return cv2.GaussianBlur(w,(0,0),0.6)
def apply_pale(a,P):
    w=skin_weight(a)*P
    pale=a*PA+PB
    return a*(1-w[...,None])+pale*w[...,None]
