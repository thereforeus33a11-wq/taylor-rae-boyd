from common import *
def bead_fix(a, box, thr=95, k=3, maxlum=255, iters=1):
    """close small light holes inside dark ink lines within box (x0,y0,x1,y1)"""
    x0,y0,x1,y1=box
    sub=a[y0:y1,x0:x1].copy(); l=sub.mean(2)
    ink=(l<thr).astype(np.uint8)
    ker=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k))
    cl=cv2.morphologyEx(ink,cv2.MORPH_CLOSE,ker,iterations=iters)
    new=(cl>0)&(ink==0)&(l<=maxlum)
    # colour: darkest neighbour ink colour
    dk=cv2.erode(sub,np.ones((3,3),np.uint8))
    sub[new]=dk[new]*0.5+INK*0.5
    a[y0:y1,x0:x1]=sub
    return new.sum()
