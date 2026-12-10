import sys; sys.path.insert(0,'tools')
from reink import *
C=load('w/s2_C.png'); B=load('w/s2_B.png')
M12=load('w/mL12c.png'); M13b=load('w/mL13b.png')
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
# ---------- A. remove the v13 lock: restore the approved face / front strands ----------
lockpoly=poly([(915,205),(972,205),(975,300),(968,322),(905,372),(862,412),(845,460),(805,462),(812,425),(860,375),(912,330),(918,300)])>0.5
d=np.abs(C-M12).max(-1)>6
old=d&lockpoly
old=cv2.dilate(old.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7))).astype(bool)&lockpoly
# keep the brim itself (visor) untouched
visor=(yy<214)
old&=~visor
w=cv2.GaussianBlur(old.astype(np.float32),(0,0),1.0); w=np.maximum(w,old)
C=C*(1-w[...,None])+M12*w[...,None]
# bare: same face below the bangs; bangs/front strands from her-left bare above
db=np.abs(B-M12).max(-1)>6
oldb=db&lockpoly&(yy>=246)
oldb=cv2.dilate(oldb.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7))).astype(bool)&lockpoly&(yy>=244)
wb=cv2.GaussianBlur(oldb.astype(np.float32),(0,0),1.0); wb=np.maximum(wb,oldb)
B=B*(1-wb[...,None])+M12*wb[...,None]
oldt=(np.abs(B-M13b).max(-1)>6)&lockpoly&(yy<250)&(xx<968)
oldt=cv2.dilate(oldt.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7))).astype(bool)&lockpoly&(yy<252)
wt=cv2.GaussianBlur(oldt.astype(np.float32),(0,0),1.0); wt=np.maximum(wt,oldt)*(yy<252)
B=B*(1-wt[...,None])+M13b*wt[...,None]
save(C,'w/s3a_C.png'); save(B,'w/s3a_B.png')
np.save('w/s3_oldlock.npy',(old|oldb|oldt))
