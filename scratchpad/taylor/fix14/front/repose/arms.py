import numpy as np, cv2
POLY = {
 'L_up': [(641,612),(628.5,660),(618.5,700),(608.5,740),(597,780),(578,812),(655,820),(670.5,780),(679,740),(683,700),(688,660),(690,638)],
 'L_fo': [(560,842),(549,860),(534.5,900),(522,940),(507,980),(491,1020),(548,1040),(575,980),(599.5,940),(624,900),(646,860),(650,842)],
 'R_up': [(1003,625),(1008,660),(1016,700),(1025,740),(1033,780),(1036,815),(1120,815),(1104,780),(1097,740),(1094,700),(1088,660),(1082,615)],
 'R_fo': [(1040,842),(1044,860),(1059,900),(1077,940),(1095,980),(1113,1020),(1128,1050),(1176,1040),(1173.5,1020),(1163,980),(1154.5,940),(1146.5,900),(1138,860),(1132,842)],
}
def poly_mask(shape, pts, dil=0):
    m=np.zeros(shape[:2],np.uint8)
    cv2.fillPoly(m,[np.round(np.array(pts)).astype(np.int32)],1)
    if dil>0: m=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*dil+1,2*dil+1)))
    if dil<0: m=cv2.erode(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(-2*dil+1,-2*dil+1)))
    return m
def ecc(O,G,mask,motion=cv2.MOTION_EUCLIDEAN,init=None):
    a=cv2.GaussianBlur(cv2.cvtColor(O.astype(np.uint8),cv2.COLOR_RGB2GRAY).astype(np.float32),(0,0),1.2)
    b=cv2.GaussianBlur(cv2.cvtColor(G.astype(np.uint8),cv2.COLOR_RGB2GRAY).astype(np.float32),(0,0),1.2)
    M=np.eye(2,3,dtype=np.float32) if init is None else init.astype(np.float32)
    crit=(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,500,1e-7)
    cc,M=cv2.findTransformECC(a,b,M,motion,crit,mask.astype(np.uint8),3)
    return M,cc
