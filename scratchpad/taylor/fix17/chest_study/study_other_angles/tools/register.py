import cv2, numpy as np, sys, json
U='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
def reg(big, small_page, box_page, scales):
    """find scale s and offset so that big (hi-res) resized by s matches small_page crop box_page"""
    B=cv2.imread(U+big, cv2.IMREAD_GRAYSCALE).astype(np.float32)
    P=cv2.imread(U+small_page, cv2.IMREAD_GRAYSCALE).astype(np.float32)
    x0,y0,x1,y1=box_page
    T=P[y0:y1,x0:x1]
    best=None
    for s in scales:
        Bs=cv2.resize(B,None,fx=s,fy=s,interpolation=cv2.INTER_AREA)
        if Bs.shape[0]<T.shape[0] or Bs.shape[1]<T.shape[1]: continue
        r=cv2.matchTemplate(Bs,T,cv2.TM_CCOEFF_NORMED)
        _,mv,_,ml=cv2.minMaxLoc(r)
        if best is None or mv>best[0]: best=(mv,s,ml)
    return best
if __name__=='__main__':
    pass
