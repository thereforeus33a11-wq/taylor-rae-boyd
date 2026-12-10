from common import *
def garment_masks():
    al=clothes_alpha()
    m=(al>0.02).astype(np.uint8)
    n,lab,st,cen=cv2.connectedComponentsWithStats(m,connectivity=8)
    out={'shirt':np.zeros((H,W),bool),'shorts':np.zeros((H,W),bool),'gloves':np.zeros((H,W),bool),'flip':np.zeros((H,W),bool)}
    for i in range(1,n):
        x,y,w,h,a=st[i]
        if a<30: 
            # tiny bits: assign by location
            pass
        cy=y+h/2; cx=x+w/2
        if cy<700: k='shirt'
        elif cy<1300 and 560<cx<1100 and a>1000: k='shorts'
        elif cy<1300 and (cx<560 or cx>1100): k='gloves'
        elif cy>2200: k='flip'
        else: k='shorts' if 900<cy<1300 else 'shirt'
        out[k]|=lab==i
    return out,al
