import json, numpy as np, cv2; from PIL import Image
T=np.array(Image.open('../../tall5/T5.png').convert('RGB')).astype(int)
V1=np.array(Image.open('cand_A_v1.png').convert('RGB')).astype(int)
A2=np.array(Image.open('cand_A2.png').convert('RGB')).astype(int)
H,W=T.shape[:2]; YY,XX=np.mgrid[0:H,0:W]
def box(x0,y0,x1,y1): return (XX>=x0)&(XX<x1)&(YY>=y0)&(YY<y1)
R,G,B=T[...,0],T[...,1],T[...,2]; g=T.mean(2)
EYES=box(862,292,946,372)|box(952,276,1068,364)
outline=(np.abs(R-B)<16)&(np.abs(R-G)<16)&(g>120)&(g<215)
bgn=(np.abs(R-B)<6)&(T.max(2)<32)
blk=T.max(2)<30
dT=np.abs(A2-T).max(2)>0; dV=np.abs(A2-V1).max(2)>0
metal=box(912,1058,982,1150)&(((R-B)<22)|(g<175))
out={}
out['eye_boxes_changed_vs_T5']=int((dT&EYES).sum())
out['T5_nearblack_max<30_changed_vs_T5']={'v1':int(((np.abs(V1-T).max(2)>0)&blk).sum()),'A2':int((dT&blk).sum())}
out['outline_grey_changed_vs_T5']=int((dT&outline).sum())
out['neutral_background_changed_vs_T5']=int((dT&bgn).sum())
out['px_changed_vs_v1_below_y1436']=int(dV[1436:].sum())
out['px_changed_vs_T5_below_y1470']=int(dT[1470:].sum())
out['ring_metal_changed_vs_v1']=int((dV&metal).sum())
out['ring_metal_changed_vs_T5']=int((dT&metal).sum())
regions={'face(y<500)':YY<500,'neck/collar(500-640)':(YY>=500)&(YY<640),'arm_L(x<700,y640-1240)':(XX<700)&(YY>=640)&(YY<1240),
 'arm_R(x>1220,y640-1240)':(XX>1220)&(YY>=640)&(YY<1240),'belly(x700-1220,y1000-1200)':box(700,1000,1220,1200),'hands(y>=1240)':YY>=1240}
out['px_changed_vs_v1_by_region']={k:int((dV&m).sum()) for k,m in regions.items()}
out['px_changed_vs_v1_total']=int(dV.sum()); out['px_changed_vs_T5_total']=int(dT.sum())
# freckle size check (alpha > 0.25 blobs) on the face
fa=np.load('work/face_frk_alpha.npy')
m=(fa>0.25).astype(np.uint8); n,l,st,_=cv2.connectedComponentsWithStats(m)
ds=[]
for i in range(1,n):
    ys,xs=np.nonzero(l==i)
    # extent along the longest axis (Feret approx)
    pts=np.c_[xs,ys].astype(np.float32)
    if len(pts)>1:
        (cx,cy),(w,h),a=cv2.minAreaRect(pts); ds.append(round(float(max(w,h)+1),1))
    else: ds.append(1.0)
ds=sorted(ds)
out['face_freckles']={'count_blobs_alpha>0.25':len(ds),'extent_px_sorted':ds,'max':max(ds),'n_3_to_5':int(sum(3<=d<=5 for d in ds))}
# PNG chunks
data=open('cand_A2.png','rb').read(); i=8; ch=[]
while i<len(data):
    ln=int.from_bytes(data[i:i+4],'big'); ch.append(data[i+4:i+8].decode()); i+=12+ln
out['png_chunks']=sorted(set(ch))
print(json.dumps(out,indent=1)); json.dump(out,open('measure_A2.json','w'),indent=1)
