import numpy as np, hashlib, json
from PIL import Image
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
O=S+'/venice_help/turnaround/final/'; F=S+'/chest_flat/final/'
crops={
 'front':{'head_face_piercings_choker':(0,0,1664,600),'arm_glove_L':(0,600,640,1700),'arm_glove_R':(1030,600,1664,1700),
          'midriff_navel_hips_jeans_boots':(0,850,1664,2496),'neckline_band':(640,560,1060,617),
          'sleeve_L':(560,600,659,840),'sleeve_R':(1014,600,1120,840),'hem_band':(640,834,1060,880)},
 'hisleft':{'head_face_piercings_choker':(0,0,1664,594),'hair_strand_area':(790,540,850,640),'sleeve_arm_butt':(833,0,1664,2496),
            'below_hem_navel_hips_jeans':(0,842,1664,2496),'bg_left':(0,0,593,2496)},
 'hisright':{'head_face_piercings_choker':(0,0,1664,569),'sleeve_arm_butt':(0,0,843,2496),
            'below_hem_navel_hips_jeans':(0,816,1664,2496),'bg_right':(1056,0,1664,2496)},
 'back':{'whole':(0,0,1664,2496)},
}
res={}
for v,cs in crops.items():
    A=Image.open(O+f'clothed_{v}.png').convert('RGB'); B=Image.open(F+f'clothed_{v}.png').convert('RGB')
    for k,b in cs.items():
        ha=hashlib.sha1(A.crop(b).tobytes()).hexdigest(); hb=hashlib.sha1(B.crop(b).tobytes()).hexdigest()
        res[f'{v}:{k}']={'box':b,'identical':ha==hb}
        print(v,k,b,'IDENTICAL' if ha==hb else 'DIFF')
json.dump(res,open('shas.json','w'),indent=1)
