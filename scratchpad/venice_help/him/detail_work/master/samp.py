from PIL import Image
import numpy as np
im=np.array(Image.open('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help/him/him_front_Apose.png').convert('RGB')).astype(int)
def med(x,y,r=3):
    p=im[y-r:y+r+1,x-r:x+r+1].reshape(-1,3)
    m=np.median(p,axis=0).astype(int)
    return '#%02x%02x%02x'%tuple(m)
pts={'bg':(150,150),'hair_white_top':(860,150),'hair_black':(760,250),'red_lock':(950,265),
'skin_forehead':(880,280),'skin_chest':(880,610),'skin_belly':(800,930),'cheek_blush_hisright':(760,420),
'cheek_blush_hisleft':(915,420),'lip_lower':(840,465),'shirt':(700,820),'jeans_thigh':(700,1450),
'jeans_lowerleg':(700,1900),'boot':(560,2150),'glove':(330,1180),'choker':(850,525),'belly_blush':(835,1065),
'button':(714,1121)}
for k,(x,y) in pts.items(): print(k,(x,y),med(x,y))
# waistband: first dark pixel going down in columns
for x in [650,680,700,960,990,1020]:
    col=im[950:1150,x].sum(axis=1)
    idx=np.argmax(col<200)
    print('col',x,'first dark y',950+idx)
