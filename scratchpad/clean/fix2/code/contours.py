import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean/fix2/code')
from common import *
f=rd(FIN.format('E2_MB')); m2=rd(sys.argv[1] if len(sys.argv)>1 else M2.format('E2_MB'))
tag=sys.argv[2] if len(sys.argv)>2 else 'cur'
def ov(box,T,sense,z,out):
    x0,y0,x1,y1=box
    b=cv2.resize(f[y0:y1,x0:x1],None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC); m=m2[2*y0:2*y1,2*x0:2*x1]
    mb=((lum(b)-T)*sense>0).astype(np.uint8); mm=((lum(m)-T)*sense>0).astype(np.uint8)
    print(out, 'area bicubic',mb.sum(),'master',mm.sum(), f'{(mm.sum()/mb.sum()-1)*100:+.1f}%')
    im=cv2.resize(m,None,fx=z,fy=z,interpolation=cv2.INTER_NEAREST)
    im2=cv2.resize(b,None,fx=z,fy=z,interpolation=cv2.INTER_NEAREST)
    for M,c in [(mb,(255,0,0)),(mm,(0,255,0))]:
        cs,_=cv2.findContours(cv2.resize(M,None,fx=z,fy=z,interpolation=cv2.INTER_NEAREST),cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE)
        im=np.ascontiguousarray(im); cv2.drawContours(im,cs,-1,c,1)
        im2=np.ascontiguousarray(im2); cv2.drawContours(im2,cs,-1,c,1)
    wr(out,np.hstack([im2,np.full((im.shape[0],4,3),255,np.float32),im]))
ov((900,1055,990,1165),150,-1,3,f'../look/{tag}_cont_navel.png')
ov((315,1160,470,1265),85,1,3,f'../look/{tag}_cont_cuffL.png')
