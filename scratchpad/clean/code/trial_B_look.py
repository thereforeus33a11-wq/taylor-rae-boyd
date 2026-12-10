import cv2, numpy as np, json
C='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean'; D=C+'/trial_B'
PLAN=json.load(open(D+'/inputs/plan.json'))
O={k:cv2.imread(f'{C}/crops/{k}.png') for k in PLAN}; V2={k:cv2.imread(f'{D}/{k}_2x.png') for k in PLAN}; V1={k:cv2.imread(f'{D}/{k}_1x.png') for k in PLAN}
def lab(im,t):
    im=im.copy(); cv2.putText(im,t,(4,16),cv2.FONT_HERSHEY_SIMPLEX,0.5,(0,0,0),3); cv2.putText(im,t,(4,16),cv2.FONT_HERSHEY_SIMPLEX,0.5,(0,255,255),1); return im
def pair(k,box,z):
    bx=PLAN[k]['box']; x0,y0,x1,y1=box; a=O[k][y0-bx[1]:y1-bx[1],x0-bx[0]:x1-bx[0]]
    v=V2[k][(y0-bx[1])*2:(y1-bx[1])*2,(x0-bx[0])*2:(x1-bx[0])*2]
    A=cv2.resize(a,None,fx=z,fy=z,interpolation=cv2.INTER_NEAREST); B=cv2.resize(v,(A.shape[1],A.shape[0]),interpolation=cv2.INTER_NEAREST)
    return np.hstack([lab(A,f'orig {z}x'),np.full((A.shape[0],4,3),255,np.uint8),lab(B,f'venice {z}x')])
def stack(rows):
    W=max(r.shape[1] for r in rows); return np.vstack([np.pad(r,((0,4),(0,W-r.shape[1]),(0,0)),constant_values=255) for r in rows])
# 1x
cv2.imwrite(D+'/look/all_1x.png',stack([np.hstack([lab(O[k],'orig 1x'),np.full((O[k].shape[0],4,3),255,np.uint8),lab(V1[k],'venice->1x')]) for k in PLAN]))
F4=[('c1_face',(875,318,935,362)),('c1_face',(960,312,1062,358)),('c1_face',(905,415,1000,462)),('c1_face',(872,352,948,400)),('c1_face',(975,348,1048,390)),
    ('c2_ears_choker',(836,400,872,468)),('c2_ears_choker',(1044,384,1074,450)),('c2_ears_choker',(862,488,1052,536)),
    ('c3_hand_cuff',(305,1135,475,1275)),('c3_hand_cuff',(135,1340,260,1460)),('c4_belt_navel_hem',(912,1062,980,1148)),('c4_belt_navel_hem',(860,1160,1100,1265)),
    ('c5_boot_jeanshem',(960,2700,1160,2845))]
for i,(k,b) in enumerate(F4):
    z=4 if (b[2]-b[0])<=110 else 2
    cv2.imwrite(f'{D}/look/z4_{i:02d}_{k}_{b[0]}_{b[1]}.png',pair(k,b,z))
F8=[('c1_face',(1026,275,1044,292)),('c1_face',(916,380,946,412)),('c2_ears_choker',(1046,384,1068,404)),('c2_ears_choker',(940,497,966,523)),
    ('c2_ears_choker',(898,494,928,520)),('c3_hand_cuff',(362,1192,398,1226)),('c4_belt_navel_hem',(934,1064,958,1112)),('c4_belt_navel_hem',(900,1205,945,1235)),
    ('c3_hand_cuff',(140,1395,220,1455)),('c1_face',(910,430,935,460))]
for i,(k,b) in enumerate(F8):
    cv2.imwrite(f'{D}/look/z8_{i:02d}_{k}_{b[0]}_{b[1]}.png',pair(k,b,8))
