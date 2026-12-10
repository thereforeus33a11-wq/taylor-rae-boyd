import sys; sys.path.insert(0,'tools')
from restore import *
C=C13(); B=B13(); R=L12c()
oc,wc,bc,Oc=restore_lines(C,R)
ob,wb,bb,Ob=restore_lines(B,R)
save(oc,'w/s1_C.png'); save(ob,'w/s1_B.png')
np.save('w/s1_wc.npy',wc.astype(np.float16)); np.save('w/s1_wb.npy',wb.astype(np.float16))
for k,img,w,b in [('c',C,wc,bc),('b',B,wb,bb)]:
    v=(img*0.6+60).astype(np.uint8)
    bg=pockets(img); dbg=cv2.distanceTransform((~bg).astype(np.uint8),cv2.DIST_L2,5); dfig=cv2.distanceTransform(bg.astype(np.uint8),cv2.DIST_L2,5)
    Z=((~bg)&(dbg<=4))|(bg&(dfig<=4))
    v[Z&(w>0.5)]=[0,170,0]; v[Z&(w<=0.5)]=[255,0,0]
    Image.fromarray(v).save('v/s1_map_%s.png'%k)
