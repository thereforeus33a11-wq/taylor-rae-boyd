import sys; sys.path.insert(0,'code')
from z import *
v=sys.argv[1] if len(sys.argv)>1 else 'E1_MA'
F=fin(v); M1=np.asarray(Image.open(f'../master_1x/final_{v}_1x.png')); M2=np.asarray(Image.open(f'../master_2x/final_{v}_2x.png'))
def tri(box,k,name):
    x0,y0,x1,y1=box
    c2=M2[2*y0:2*y1,2*x0:2*x1]
    a=[zoom(F[y0:y1,x0:x1],k),zoom(M1[y0:y1,x0:x1],k), cv2.resize(c2,(x1-x0,y1-y0),interpolation=cv2.INTER_AREA) if k==1 else zoom(c2,k//2)]
    sep=np.full((a[0].shape[0],6,3),(255,0,255),np.uint8)
    Image.fromarray(np.concatenate([a[0],sep,a[1],sep,a[2]],1)).save('look/'+name)
tri((900,1070,995,1160),4,'v_navel_4x.png')
tri((850,950,1050,1300),1,'v_navel_1x.png')
tri((1000,470,1070,535),8,'v_spike_8x.png')
tri((960,440,1080,540),2,'v_choker_2x.png')
