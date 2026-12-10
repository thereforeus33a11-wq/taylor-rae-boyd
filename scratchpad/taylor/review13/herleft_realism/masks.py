import numpy as np, cv2, sys
from PIL import Image
F=sys.argv[1]
b=np.array(Image.open(F+'/bare_v13.png')).astype(int); c=np.array(Image.open(F+'/clothed_v13.png')).astype(int)
diff=np.abs(b-c).sum(2)
R,G,B=[b[...,i] for i in range(3)]
skin=(R>150)&(R>G)&(G>B)&(R-B>40)
pale=skin&(G/np.maximum(R,1)>0.765)
# garment = where clothed differs from bare a lot
garm=(diff>40)
garm=cv2.morphologyEx(garm.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
garm=cv2.morphologyEx(garm,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
pale_u=cv2.morphologyEx(pale.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
o=b.astype(np.uint8).copy()
ge=cv2.Canny(garm*255,50,150)>0
pe=cv2.Canny(pale_u*255,50,150)>0
o[ge]=(0,200,255); o[pe]=(255,0,255)
Image.fromarray(o).save('overlay_bare.png')
np.save('garm.npy',garm); np.save('pale.npy',pale_u)
print(garm.sum(), pale_u.sum())
