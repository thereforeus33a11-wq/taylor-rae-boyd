from PIL import Image
import json
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
F=S+'/new_body/detail/mouth/final_%s.png'
C={'c1_face':(860,240,1080,470),'c2_ears_choker':(820,370,1100,545),'c3_hand_cuff':(130,1130,480,1460),
   'c4_belt_navel_hem':(760,990,1140,1270),'c5_boot_jeanshem':(940,2380,1220,2850),'t400':(800,150,1200,550)}
for v in ['E2_MB','E1_MA','E1_MB','E2_MA']:
    im=Image.open(F%v)
    for n,b in C.items():
        if v!='E2_MB' and n!='c1_face': continue
        im.crop(b).save(S+'/clean/crops/%s%s.png'%(n,'' if v=='E2_MB' else '_'+v))
json.dump({'source':'final_E2_MB.png unless suffixed','boxes_x0y0x1y1':C},open(S+'/clean/crops/crops.json','w'),indent=1)
