import numpy as np, hashlib, json
from PIL import Image
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
crops={
 'front':{'head_face_hair_piercings_choker (0,0,1664,600)':(0,0,1664,600),'arms_gloves_left (0,600,640,1700)':(0,600,640,1700),'arms_gloves_right (1030,600,1664,1700)':(1030,600,1664,1700),'midriff_navel_hips_jeans_boots (0,850,1664,2496)':(0,850,1664,2496)},
 'hisleft':{'head_face_piercings_choker (0,0,1664,590)':(0,0,1664,590),'back_arm_sleeve_butt (840,0,1664,2496)':(840,0,1664,2496),'below_hem (0,845,1664,2496)':(0,845,1664,2496),'bg_left (0,0,590,2496)':(0,0,590,2496)},
 'hisright':{'head_face_piercings_choker (0,0,1664,565)':(0,0,1664,565),'back_arm_sleeve_butt (0,0,840,2496)':(0,0,840,2496),'below_hem (0,818,1664,2496)':(0,818,1664,2496),'bg_right (1060,0,1664,2496)':(1060,0,1664,2496)},
}
res={}
for v,cs in crops.items():
    A=Image.open(f'{S}/venice_help/turnaround/final/clothed_{v}.png').convert('RGB'); B=Image.open(f'{S}/chest_flat/final/clothed_{v}.png').convert('RGB')
    for k,b in cs.items():
        ha=hashlib.sha1(A.crop(b).tobytes()).hexdigest()[:12]; hb=hashlib.sha1(B.crop(b).tobytes()).hexdigest()[:12]
        print(v,k,ha,hb,'IDENTICAL' if ha==hb else 'DIFFERENT')
