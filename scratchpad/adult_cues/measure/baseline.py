"""Baseline measurements of the canon clothed views (read-only). Writes baseline.json next to this file."""
import json, numpy as np
from PIL import Image
from scipy import ndimage as ndi
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help/turnaround/final/'
OUT='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/adult_cues/measure/baseline.json'

def load(name): return np.asarray(Image.open(T+name).convert('RGB')).astype(np.int32)
def figmask(a, thr=28, x0=400, x1=1300):
    bg=np.median(np.concatenate([a[:20].reshape(-1,3),a[:,:20].reshape(-1,3)]),axis=0)
    m=np.sqrt(((a-bg)**2).sum(-1))>thr; m[:,:x0]=False; m[:,x1:]=False
    lab,n=ndi.label(m); sz=ndi.sum(m,lab,range(1,n+1)); return lab==(np.argmax(sz)+1)
def width(fig,y):
    xs=np.where(fig[y])[0]; return int(xs.max()-xs.min()+1), int(xs.min()), int(xs.max())

res={}
# ---------- FRONT ----------
a=load('clothed_front.png'); fig=figmask(a); fig_soft=figmask(a,thr=15,x0=600,x1=1100)
R,G,B=a[...,0],a[...,1],a[...,2]
crown_strict=int(np.where(fig.any(1))[0].min()); crown_soft=int(np.where(fig_soft[:600].any(1))[0].min())
sole=int(np.where(fig.any(1))[0].max())
# chin: bottom of the dark chin outline in the centre column band x 835-850 (skin above, neck shadow below)
col=a[480:520,835:851].sum(-1).mean(1)
# first dark run (the chin outline) below the lips; the choker starts lower, after a lighter neck-shadow strip
y=0
while col[y]>=300: y+=1
while col[y]<300: y+=1
chin=int(480+y-1)
choker_rows=[y for y in range(500,560) if (a[y,805:890].sum(-1)<60).mean()>0.6]
choker=(min(choker_rows),max(choker_rows))
glint=np.unravel_index(np.argmax(a[395:445,815:875].sum(-1)),(50,60)); nose_tip=int(395+glint[0])
lip=int(445+np.argmin(a[445:475,815:870].sum(-1).mean(1)))
mx=a.max(-1)+1
vio=((B-G)/mx>0.15)&((R-G)/mx>0.10)&(mx<200)
irises={}
for nm,(x0,x1,y0,y1) in {'his_right':(725,815,345,405),'his_left':(850,955,340,400)}.items():
    v=vio[y0:y1,x0:x1]; lab,n=ndi.label(v); sz=ndi.sum(v,lab,range(1,n+1)); vv=lab==(np.argmax(sz)+1)
    ys,xs=np.where(vv); w=max(int(vv[r].sum()) for r in range(vv.shape[0]))
    irises[nm]=dict(centre_y=round(float(y0+ys.mean()),1), violet_width=w, visible_height=int(ys.max()-ys.min()+1))
eye_line=round((irises['his_right']['centre_y']+irises['his_left']['centre_y'])/2,1)
brow=336                       # his left brow inner head (HIM_DETAILS, checked on grid)
eye_width=61                   # corner to corner, mean of both eyes (HIM_DETAILS corners 738-798, 871-933; checked on 3x grid)
eye_open_h=25                  # lid line to lower lid, centre of each eye (3x grid)
iris_diam=36                   # violet span 34-35 px + dark rim
face_w=210                     # cheek to cheek at y ~410-430
skull_top_est=200              # hidden under hair: brow-to-chin ~= 0.55 of skull height (HIM_DETAILS critic estimate 204)
shoulder=width(fig,635)[0]     # bi-deltoid, skin outline
hips=width(fig,1300)[0]
hair_w=max(width(fig,y)[0] for y in range(150,420,5))  # spike tips included
hair_w_typ=int(np.median([width(fig,y)[0] for y in range(230,340,5)]))  # main hair mass
neck_w=choker[1] and int((a[(choker[0]+choker[1])//2,760:940].sum(-1)<45).sum())
ear_to_ear=318
h_vis=chin-crown_soft; h_skull=chin-skull_top_est
res['front']=dict(crown_hair_tip=crown_soft, crown_strict_mask=crown_strict, skull_top_estimate=skull_top_est, brow=brow,
    eye_line=eye_line, nose_tip=nose_tip, lip_line=lip, chin=chin, choker_rows=choker, sole=sole,
    figure_height=sole-crown_soft, head_visual_px=h_vis, head_skull_px_est=h_skull,
    heads_tall_visual=round((sole-crown_soft)/h_vis,2), heads_tall_skull_est=round((sole-skull_top_est)/h_skull,2),
    hair_silhouette_max_width=hair_w, hair_mass_typical_width=hair_w_typ, ear_to_ear=ear_to_ear, face_width=face_w, neck_width_at_choker=neck_w,
    shoulder_bideltoid=shoulder, hips=hips,
    ratio_hair_w_to_shoulder=round(hair_w/shoulder,2), ratio_hair_mass_to_shoulder=round(hair_w_typ/shoulder,2), ratio_ear_to_ear_to_shoulder=round(ear_to_ear/shoulder,2),
    ratio_face_w_to_shoulder=round(face_w/shoulder,2), ratio_neck_to_face_w=round(neck_w/face_w,2),
    ratio_hip_to_shoulder=round(hips/shoulder,2),
    eye_line_frac_from_skull_top=round((eye_line-skull_top_est)/h_skull,3), eye_line_frac_from_hair_tip=round((eye_line-crown_soft)/h_vis,3),
    eye_width=eye_width, eye_open_height=eye_open_h, ratio_eye_w_to_face_w=round(eye_width/face_w,2),
    ratio_eye_open_h_to_brow_chin=round(eye_open_h/(chin-brow),3),
    iris_diameter=iris_diam, ratio_iris_to_eye_w=round(iris_diam/eye_width,2), iris_fill_of_opening_h=round(22/eye_open_h,2),
    irises=irises,
    brow_to_chin=chin-brow, brow_to_nose_tip=nose_tip-brow, nose_tip_to_chin=chin-nose_tip, mouth_to_chin=chin-lip, eye_to_nose_tip=round(nose_tip-eye_line,1),
    ratio_lower_face=round((chin-nose_tip)/(chin-brow),3), ratio_lower_to_middle_third=round((chin-nose_tip)/(nose_tip-brow),2),
    jaw_width_y470=122, jaw_width_y490=62, visible_neck_above_choker=choker[0]-chin, chin_to_throat_notch=583-chin, throat_notch_y=583,
    face_blush_box=[731,380,945,450], face_blush_px=7413)
# ---------- HIS LEFT ----------
b=load('clothed_hisleft.png'); figb=figmask(b); figb_soft=figmask(b,thr=15,x0=600,x1=1100)
cb=int(np.where(figb_soft[:600].any(1))[0].min()); sb=int(np.where(figb.any(1))[0].max()); chin_b=501
res['hisleft']=dict(crown_hair_tip=cb, chin=chin_b, sole=sb, head_visual_px=chin_b-cb, heads_tall_visual=round((sb-cb)/(chin_b-cb),2),
    head_depth_with_hair_max=max(width(figb,y)[0] for y in range(150,420,5)), nose_tip=(662,402), lips_box=[682,425,708,464],
    choker_rows=[486,536], face_blush_box=[666,330,815,479], shoulder_blush_box=[780,520,964,663])
# ---------- head-scale table (front; chin-anchored; body pixels fixed) ----------
below=sole-chin
tab=[]
for s in [1.0,0.92,0.90,0.89,0.88,0.87,0.86,0.85,0.84,0.83,0.82]:
    for neck in [0,12]:
        hv=s*h_vis; crown=chin-neck-hv
        tab.append(dict(scale=s,neck_plus=neck,head_px=round(hv),crown_y=round(crown),heads_visual=round((sole-crown)/hv,2),
            heads_skull_est=round((sole-(chin-neck-s*h_skull))/(s*h_skull),2),hair_mass_to_shoulder=round(s*hair_w_typ/shoulder,2),
            face_w_to_shoulder=round(s*face_w/shoulder,2),neck_to_face=round(neck_w/(s*face_w),2)))
res['head_scale_table']=tab
json.dump(res,open(OUT,'w'),indent=1,default=int)
print(json.dumps({k:v for k,v in res.items() if k!='head_scale_table'},indent=1,default=int))
for r in tab: print(r)
