import cv2,sys,json; sys.path.insert(0,'.')
from common14 import *
def M_of(f):
    th,s,tx,ty,cx,cy=f['th'],f['s'],f['tx'],f['ty'],f['cx'],f['cy']
    R=np.array([[np.cos(th),-np.sin(th)],[np.sin(th),np.cos(th)]])*s
    t=np.array([cx,cy])-R@np.array([cx,cy])+np.array([tx,ty])
    return np.hstack([R,t[:,None]])
def warp_front(img_flipped,f,interp=cv2.INTER_CUBIC):
    M=M_of(f)
    return cv2.warpAffine(img_flipped.astype(np.float32),M,(W,H),flags=interp,borderMode=cv2.BORDER_CONSTANT,borderValue=tuple(float(v) for v in BG))
