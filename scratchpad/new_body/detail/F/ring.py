import sys,numpy as np, cv2; from PIL import Image
t=np.asarray(Image.open('E/t5_head4x.png').convert('RGB')).astype(float)
L=lambda a:.3*a[...,0]+.59*a[...,1]+.11*a[...,2]
for p in sys.argv[1:]:
    e=np.asarray(Image.open(p).convert('RGB')).astype(float); Lt,Le=L(t),L(e)
    for nm,(x0,x1,y0,y1) in {'L':(995,1066,312,345),'R':(880,930,330,350)}.items():
        ys,xs=slice((y0-56)*4,(y1-56)*4),slice((x0-704)*4,(x1-704)*4)
        d=(Le-Lt)[ys,xs]; st=(Le[ys,xs]<60).astype(np.uint8)
        ring=(cv2.dilate(st,np.ones((13,13)))>0)&(st==0)
        print(p[-22:],nm,'ring dL %.1f'%d[ring].mean(),'lighter>15 %.2f'%(d[ring]>15).mean())
