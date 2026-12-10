import sys; sys.path.insert(0,'.')
from load import *
import cv2
def blobs(k,box,thr=75,amin=10,amax=120):
    a=arr(k)[box[1]:box[3],box[0]:box[2]]
    dark=(a.max(2)<thr).astype(np.uint8)
    n,lab,st,cen=cv2.connectedComponentsWithStats(dark,8)
    out=[]
    for i in range(1,n):
        x,y,w,h,ar=st[i]
        if amin<=ar<=amax and 0.5<w/max(h,1)<2.0:
            cx,cy=cen[i]; cx+=box[0]; cy+=box[1]
            # glint: brightest pixel within r=5 of centroid
            r=6; sub=arr(k)[int(cy)-r:int(cy)+r+1,int(cx)-r:int(cx)+r+1]
            yy,xx=np.mgrid[-r:r+1,-r:r+1]; m=(xx**2+yy**2)<=16
            core=arr(k)[int(round(cy))-2:int(round(cy))+3,int(round(cx))-2:int(round(cx))+3]
            out.append(dict(c=(round(cx,1),round(cy,1)),wh=(int(w),int(h)),area=int(ar),core_mean=int(core.mean()),max_in_r4=int(sub[m].max())))
    return out
if __name__=='__main__':
    boxes={'front':(790,440,890,500),'front_v2':(790,445,890,520),'hisleft':(670,440,740,500),'hisleft_v2':(670,440,740,510),'hisright':(920,420,980,480),'hisright_v2':(920,420,980,490)}
    for k,b in boxes.items():
        print(k,blobs(k,b))
