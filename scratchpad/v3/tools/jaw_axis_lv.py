# copy of jaw_axis.py: outline row range, output prefix and optional face-rows json as arguments (argv: src outprefix y0 y1 [face.json])
# Face outline by scanning outward from the face centre to the first dark outline pixel,
# then fit (a) a rotated ellipse, (b) a mirror-symmetry axis to the jaw/cheek outline.
import sys, json, math, numpy as np, cv2
from PIL import Image
src=sys.argv[1]; outp=sys.argv[2]
a=np.array(Image.open(src).convert('RGB')).astype(int); L=a.mean(2)
cx0=838
left=[];right=[]
for y in range(380,500):
    # leftwards
    for x in range(cx0-15,690,-1):
        if L[y,x]<75 and L[y,x-1]<90:
            left.append((x,y)); break
    for x in range(cx0+15,990):
        if L[y,x]<75 and L[y,x+1]<90:
            right.append((x,y)); break
left=np.array(left,float); right=np.array(right,float)
res={'left_raw':left.tolist(),'right_raw':right.tolist()}
json.dump(res,open(outp+'_outline.json','w'))
print(len(left),len(right))
for y in range(380,500,6):
    l=left[left[:,1]==y]; r=right[right[:,1]==y]
    print(y, l[0][0] if len(l) else None, r[0][0] if len(r) else None)

def clean(P,y0,y1):
    P=P[(P[:,1]>=y0)&(P[:,1]<=y1)]
    for it in range(4):
        c=np.polyfit(P[:,1],P[:,0],3); r=P[:,0]-np.polyval(c,P[:,1])
        keep=np.abs(r)<max(3,2.5*np.std(r)); P=P[keep]
    return P
fr=json.load(open(sys.argv[5]))['rows'] if len(sys.argv)>5 else None
Y0,Y1=int(sys.argv[3]),int(sys.argv[4])
Lp=clean(left,Y0,Y1)
Rp=np.array([(v[1]+1,int(k)) for k,v in fr.items() if Y0<=int(k)<=Y1],float) if fr else clean(right,Y0,Y1)
Rp=clean(Rp,Y0,Y1)
print('clean',len(Lp),len(Rp))
def refl(P,phi,xc,yc=450.0):
    # axis through (xc,yc), direction (sin phi, cos phi) (phi>0: lower end to image-right)
    d=np.array([math.sin(phi),math.cos(phi)]); q=P-[xc,yc]; t=q@d
    proj=np.outer(t,d); return [xc,yc]+2*proj-q
from scipy.spatial import cKDTree
tr=cKDTree(Rp)
best=None
for phi in np.radians(np.arange(-12,12.01,0.1)):
    for xc in np.arange(825,862,0.25):
        M=refl(Lp,phi,xc); dd,_=tr.query(M)
        # only count reflected points that fall in right's y range
        s=np.mean(np.minimum(dd,8)**2)
        if best is None or s<best[0]: best=(s,math.degrees(phi),xc)
print('mirror axis: rms',math.sqrt(best[0]),'phi_deg',best[1],'xc@450',best[2])
# ellipse fit on combined outline (rotated)
P=np.vstack([Lp,Rp]).astype(np.float32)
el=cv2.fitEllipse(P)
print('ellipse',el)
res.update(left=Lp.tolist(),right=Rp.tolist(),mirror=dict(rms=math.sqrt(best[0]),phi_deg=best[1],xc_at_y450=best[2]),ellipse=dict(center=el[0],axes=el[1],angle=el[2]))
json.dump(res,open(outp+'_outline.json','w'))
