import cv2, numpy as np, json
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'; C=S+'/clean'
boxes=json.load(open(C+'/crops/crops.json'))['boxes_x0y0x1y1']
FULL=cv2.imread(S+'/new_body/detail/mouth/final_E2_MB.png')
P={'orig':None,'A_cugan':C+'/trial_A/cugan','A_w2xswin':C+'/trial_A/w2xswin','B':C+'/trial_B','C':C+'/trial_C','D':C+'/trial_D'}
def get(m,cr,s):
    x0,y0,x1,y1=boxes[cr]
    if m=='orig':
        o=FULL[y0:y1,x0:x1]; return o if s==1 else cv2.resize(o,None,fx=2,fy=2,interpolation=cv2.INTER_LANCZOS4)
    return cv2.imread(f'{P[m]}/{cr}_{s}x.png')
def row(cr,box1x,zoom,name):
    # box in crop 1x coords; zoom = display px per 1x px; uses 2x image, nearest
    x0,y0,x1,y1=box1x; tiles=[]
    for m in P:
        im=get(m,cr,2)[2*y0:2*y1,2*x0:2*x1]
        t=cv2.resize(im,None,fx=zoom/2,fy=zoom/2,interpolation=cv2.INTER_NEAREST)
        t=np.pad(t,((26,3),(3,3),(0,0))); cv2.putText(t,m,(5,19),0,0.6,(255,255,255),2); tiles.append(t)
    cv2.imwrite(f'look/z_{name}.png',np.concatenate(tiles,1))
row('c1_face',(82,172,122,206),8,'nose_8x')
row('c1_face',(150,40,185,75),8,'brow_8x')
row('c1_face',(145,85,215,125),4,'eye_4x')
row('c2_ears_choker',(110,120,200,170),4,'choker_4x')
row('c4_belt_navel_hem',(160,60,230,120),4,'navel_4x')
row('c3_hand_cuff',(220,0,350,120),2,'cuff_2x')
# 1x strip of all crops
for cr in ['c1_face','c2_ears_choker','c4_belt_navel_hem']:
    tiles=[]
    for m in P:
        t=np.pad(get(m,cr,1),((26,3),(3,3),(0,0))); cv2.putText(t,m,(5,19),0,0.5,(255,255,255),1); tiles.append(t)
    cv2.imwrite(f'look/x1_{cr}.png',np.concatenate(tiles,1))
