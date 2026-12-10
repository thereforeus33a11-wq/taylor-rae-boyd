import sys, struct, json, numpy as np; sys.dont_write_bytecode=True
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/detail/v3')
from common import *
import cv2
V4='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/detail/v4/'
def chunks(p):
    b=open(p,'rb').read(); i=8; out=[]
    while i<len(b):
        n=struct.unpack('>I',b[i:i+4])[0]; out.append(b[i+4:i+8].decode()); i+=12+n
    return out
OBJ=cv2.morphologyEx(dark.astype(np.uint8), cv2.MORPH_OPEN, np.ones((9, 9), np.uint8)) > 0
EYE_EYE = box(962, 306, 1066, 366) | box(864, 318, 938, 366)
res={}
for e in ['E1','E2']:
    S=np.asarray(Image.open(DET+f'/v3/T7_{e}.png').convert('RGB')).astype(int)
    O=np.asarray(Image.open(V4+f'T8_{e}.png').convert('RGB')).astype(int)
    ch=np.abs(O-S).max(2)>0
    ys,xs=np.nonzero(ch)
    r=dict(size=Image.open(V4+f'T8_{e}.png').size, chunks=sorted(set(chunks(V4+f'T8_{e}.png'))), changed=int(ch.sum()),
      bbox=[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())],
      eye_boxes=int((ch&EYE_EYE).sum()), eye_boxes_outside_flick=int((ch&EYE_EYE&~box(882,332,893,339)).sum()),
      grey_outline=int((ch&outline).sum()), background_T5max30_unchanged=int((ch&(T.max(2)<30)&(np.abs(S-T).max(2)==0)).sum()),
      objects_core=int((ch&OBJ).sum()), objects_core_outside_flick=int((ch&OBJ&~box(882,332,893,339)).sum()),
      tattoo=int((ch&tattoo).sum()), metal=int((ch&metal).sum()), below_y1470=int((ch&(YY>1470)).sum()),
      maxdiff=int(np.abs(O-S).max()))
    # silhouette: skin-or-ink vs background/outline class flips
    cls=lambda X: (np.abs(X[...,0]-X[...,2])<16)&(np.abs(X[...,0]-X[...,1])<16)
    r['neutral_class_flips']=int((cls(O)!=cls(S)).sum())
    res[e]=r; print(e,r)
E1=np.asarray(Image.open(V4+'T8_E1.png')).astype(int); E2=np.asarray(Image.open(V4+'T8_E2.png')).astype(int)
d=np.abs(E1-E2).max(2)>0; S1=np.asarray(Image.open(DET+'/v3/T7_E1.png')).astype(int); S2=np.asarray(Image.open(DET+'/v3/T7_E2.png')).astype(int)
d7=np.abs(S1-S2).max(2)>0
print('T8 E1 vs E2 differ px',d.sum(),'outside T7 E1/E2 diff set + flick box',(d&~d7&~box(882,332,893,339)).sum())
json.dump(res,open(V4+'work/verify4.json','w'),indent=1)
