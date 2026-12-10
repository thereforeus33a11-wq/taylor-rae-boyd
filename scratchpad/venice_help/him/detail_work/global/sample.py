from PIL import Image, ImageDraw
import numpy as np
P='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help/him/'
im=Image.open(P+'him_front_Apose.png').convert('RGB')
a=np.array(im).astype(int)
pts={
 'hair_white_top':(850,135),'hair_white_imgleft':(700,250),'hair_white_imgright':(1000,230),
 'hair_black':(765,240),'hair_black2':(760,300),
 'red_streak_upper':(955,262),'red_strand_tip':(942,545),
 'iris_hisright':(768,383),'iris_hisleft':(893,372),'pupil_hisright':(776,377),
 'sclera_hisright':(745,385),
 'skin_forehead':(870,330),'skin_neck':(840,540),'skin_chest':(835,610),'skin_abdomen':(840,930),'skin_abdomen_side':(760,950),
 'skin_forearm_lit':(450,1000),'skin_thigh_hole':(800,1335),
 'skin_shadow_underchin':(830,503),'skin_shadow_waistside':(740,920),
 'blush_cheek_hisright':(790,420),'blush_cheek_hisleft':(895,412),
 'blush_shoulder_hisright':(680,585),'blush_shoulder_hisleft':(1005,585),
 'blush_elbow_hisright':(560,880),'blush_lowerbelly':(840,1060),
 'lips':(840,458),'lips_upper':(838,452),
 'shirt_black':(800,760),'shirt_black2':(700,700),
 'jeans_base':(700,1460),'jeans_base2':(980,1500),'jeans_dark':(640,1800),
 'boots_base':(580,2200),'boots_base2':(1050,2150),
 'choker':(840,515),'glove':(320,1180),
 'nose_ring':(838,440),
}
out=[]
for k,(x,y) in pts.items():
    p=a[y-3:y+4,x-3:x+4].reshape(-1,3)
    med=np.median(p,0).astype(int)
    out.append((k,x,y,'#%02X%02X%02X'%tuple(med),p.std(0).mean().round(1)))
for o in out: print(*o)
# marker image
c=im.copy(); d=ImageDraw.Draw(c)
for k,(x,y) in pts.items():
    d.ellipse([x-6,y-6,x+6,y+6],outline=(0,255,0),width=2)
c.crop((200,60,1460,2496)).resize((630,1218)).save(P+'detail_work/global/sample_points.png')
c.crop((600,80,1100,620)).save(P+'detail_work/global/sample_points_head.png')
