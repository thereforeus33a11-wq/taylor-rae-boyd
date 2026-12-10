import numpy as np, json, cv2, struct, zlib
from PIL import Image
from skimage.morphology import skeletonize
from skimage.color import rgb2lab
T=np.array(Image.open('../../tall5/T5.png').convert('RGB')).astype(np.int16)
C=np.array(Image.open('../cand_A.png').convert('RGB')).astype(np.int16)
H,W=T.shape[:2]; YY,XX=np.mgrid[0:H,0:W]
res={}
EYES=np.load('work/EYES.npy'); frk=np.load('work/face_frk_mask.npy'); fl=np.load('work/flush_mask.npy')
d=np.abs(C-T).max(2)
res['eye_boxes_changed_px']=int((d[EYES]>0).sum()); res['eye_boxes_px']=int(EYES.sum())
head=(YY<495)&(XX>=740)&(XX<1160)
frk_d=cv2.dilate(frk.astype(np.uint8),np.ones((5,5),np.uint8))>0
fl_d=cv2.dilate(fl.astype(np.uint8),np.ones((5,5),np.uint8))>0
md=np.abs(C-T).mean(2)
res['head_mean_absdiff_all']=round(float(md[head].mean()),3)
res['head_mean_absdiff_excl_freckles']=round(float(md[head&~frk_d].mean()),3)
res['head_mean_absdiff_excl_freckles_and_flush']=round(float(md[head&~frk_d&~fl_d].mean()),4)
face=head&(XX>=845)&(XX<1065)&(YY>=230)
res['face_box_mean_absdiff_excl_freckles']=round(float(md[face&~frk_d].mean()),3)
res['head_px_changed_outside_freckle_flush']=int(((d>0)&head&~frk_d&~fl_d).sum())
# silhouette / proportions
def sil(A):
    g=A.mean(2); return g>45   # background ~13, outline 170
sT,sC=sil(T),sil(C)
res['silhouette_px_differ_note']='widths measured on g>45 mask; outline/background pixel counts below are the real silhouette check'
outl=lambda A:(np.abs(A[...,0]-A[...,2])<16)&(A.mean(2)>120)&(A.mean(2)<215)
def widths(s,y):
    xs=np.where(s[y])[0]; return int(xs.max()-xs.min()+1) if len(xs) else 0
for nm,y in (('waist_y1110',1110),('hip_y1300',1300),('hip_y1380',1380),('thigh_y1550',1550),('thigh_y1700',1700)):
    # body only: restrict to x between the hands' inner edges
    m=np.zeros_like(sT); m[:,560:1380]=True
    res['width_'+nm]={'T5':widths(sT&m,y),'A':widths(sC&m,y)}
rows=np.where(sC.any(1))[0]
res['figure_rows_T5_A']=[int(np.where(sT.any(1))[0].min()),int(np.where(sT.any(1))[0].max()),int(rows.min()),int(rows.max())]
res['head_count']='7.997 (skull top y159.3, chin y495, soles y2844.0 per tall5/BUILD.md; all three landmarks are unchanged pixels)'
# unchanged areas
body_changed=(d>0)
nonskin_zone=(YY>1200)  # jeans/boots/belt region below hands
Ti=T.astype(int)
olm=(np.abs(Ti[...,0]-Ti[...,2])<16)&(np.abs(Ti[...,0]-Ti[...,1])<16)&(T.mean(2)>120)&(T.mean(2)<215)
bgn=(np.abs(Ti[...,0]-Ti[...,2])<6)&(Ti.max(2)<32)
res['changed_px_on_T5_outline_grey']=int((d[olm]>0).sum()); res['changed_px_on_T5_neutral_background']=int((d[bgn]>0).sum())
res['px_changed_below_y1470']=int(body_changed[1470:].sum())
res['px_changed_total']=int(body_changed.sum())
# line weights: width = area/skeleton length of ink pixels (alpha>0.5 against local skin)
def lw(A,mask):
    lab=rgb2lab(A.astype(np.uint8)/255.)[...,0]
    objs=cv2.morphologyEx((A.mean(2)<90).astype(np.uint8),cv2.MORPH_OPEN,np.ones((9,9),np.uint8))>0
    objs=cv2.dilate(objs.astype(np.uint8),np.ones((7,7),np.uint8))>0
    gr=(np.abs(A[...,0]-A[...,2])<16)&(A.mean(2)>100)
    core=(lab<40)&mask&~objs&~gr
    skel=skeletonize(core)
    near=cv2.dilate(skel.astype(np.uint8),np.ones((9,9),np.uint8))>0
    alpha=np.clip((72-lab)/(72-12),0,1)*near*mask*~objs*~gr
    return round(float(alpha.sum()/max(skel.sum(),1)),2)
headm=(YY>380)&(YY<495)&(XX>850)&(XX<1060)   # jaw/mouth/nose lines (eyes excluded)
armm=((XX>200)&(XX<720)&(YY>800)&(YY<1460))|((XX>1220)&(XX<1810)&(YY>800)&(YY<1460))
res['line_width_px']={'head_T5':lw(T,headm),'body_T5':lw(T,armm),'head_A':lw(C,headm),'body_A':lw(C,armm)}
# line colour
def lc(A,mask):
    lab=rgb2lab(A.astype(np.uint8)/255.); m=mask&(lab[...,0]<30)&(lab[...,0]>5)&(np.abs(A[...,0]-A[...,2])>8)
    return '#%02x%02x%02x'%tuple(np.median(A[m],0).astype(int))
res['line_colour_median']={'head_T5':lc(T,headm),'body_T5':lc(T,armm),'body_A':lc(C,armm)}
# metadata chunks
raw=open('../cand_A.png','rb').read(); i=8; ch=[]
while i<len(raw):
    n=struct.unpack('>I',raw[i:i+4])[0]; ch.append(raw[i+4:i+8].decode()); i+=12+n
res['png_chunks']=sorted(set(ch)); res['size']=[W,H]
print(json.dumps(res,indent=1)); json.dump(res,open('measure_A.json','w'),indent=1)
