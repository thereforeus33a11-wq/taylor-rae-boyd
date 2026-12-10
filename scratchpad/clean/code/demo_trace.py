# feasibility demo only: dark line work of the face crop -> centre lines + widths -> re-rendered at 2x;
# brow stud -> circle fit -> rendered sphere at 2x. Not a trial result.
import numpy as np, cv2, time, json
from PIL import Image
from scipy import ndimage as ndi
from skimage.morphology import skeletonize
import potrace
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean/'
im=np.asarray(Image.open(S+'crops/c1_face.png').convert('RGB')).astype(np.float32)
L=cv2.cvtColor(im/255.,cv2.COLOR_RGB2LAB)[...,0]
t=time.time()
ink=L<38            # dark line work (lashes, lid, brow, mouth line); hair also dark
sk=skeletonize(ink); dist=ndi.distance_transform_edt(ink)
w=dist[sk]*2
t1=time.time()-t
# potrace the ink mask at 2x (bitmap upsampled), render filled curves at 2x with AA
t=time.time()
bm=potrace.Bitmap(cv2.resize((~ink).astype(np.uint8),None,fx=2,fy=2,interpolation=cv2.INTER_NEAREST)>0)  # potracer traces the False pixels
plist=bm.trace(turdsize=4,alphamax=1.0,opticurve=True,opttolerance=0.2)
H,W=ink.shape[0]*2,ink.shape[1]*2; SS=4
canvas=np.zeros((H*SS,W*SS),np.uint8)
def bez(p0,p1,p2,p3,n=12):
    tt=np.linspace(0,1,n)[:,None]; return ((1-tt)**3*p0+3*(1-tt)**2*tt*p1+3*(1-tt)*tt**2*p2+tt**3*p3)
polys=[]
for c in plist:
    P=lambda q: np.array([q.x,q.y],float) if hasattr(q,"x") else np.array(q,float)
    pts=[P(c.start_point)]
    for seg in c.segments:
        if seg.is_corner: pts+= [P(seg.c),P(seg.end_point)]
        else: pts+=list(bez(pts[-1],P(seg.c1),P(seg.c2),P(seg.end_point))[1:])
    polys.append((np.array(pts)*SS).astype(np.int32))
for pl in polys:
    tmp=np.zeros_like(canvas); cv2.fillPoly(tmp,[pl],255); canvas^=tmp   # even-odd: holes cancel
mask2=cv2.resize(canvas.astype(np.float32)/255.,(W,H),interpolation=cv2.INTER_AREA)
t2=time.time()-t
Image.fromarray((255-mask2*255).astype(np.uint8)).save(S+'work/code_demo/face_ink_potrace_2x.png')
# brow stud circle fit (crop coords: stud at final (1034,283) -> crop (174,43))
cy,cx,r=43.0,174.0,4.6
yy,xx=np.mgrid[0:H*SS,0:W*SS]/ (2*SS)
d=np.hypot(yy-cy,xx-cx)
sph=np.clip(1-(d/r)**2,0,1)
Image.fromarray((cv2.resize((d<r).astype(np.float32),(W,H),interpolation=cv2.INTER_AREA)*255).astype(np.uint8)).save(S+'work/code_demo/stud_disc_2x.png')
json.dump(dict(skeleton_seconds=round(t1,2),n_skeleton_px=int(sk.sum()),median_ink_width_px=float(np.median(w)),potrace_render_seconds=round(t2,2),n_paths=len(plist)),open(S+'work/code_demo/demo.json','w'),indent=1)
print(open(S+'work/code_demo/demo.json').read())
