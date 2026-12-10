import numpy as np, json
from PIL import Image, ImageDraw
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/'
H=T+'fix16/defs/herleft/'; R=H+'review_r0_quality/'
base=np.array(Image.open(T+'fix14/herleft/bare_v14.png').convert('RGB'))
comp=np.array(Image.open(H+'bare_v16defs.png').convert('RGB'))
crops=[('v14 serratus (ref)',base,(768,684,800,716)),('v14 ab/hip line (ref)',base,(704,950,736,982)),
       ('NEW rib margin',comp,(736,800,768,832)),('NEW glute fold',comp,(936,1280,968,1312)),
       ('NEW knee crease',comp,(886,1640,918,1672)),('NEW patellar',comp,(812,1704,844,1736))]
s=8; W=32*s; pad=6
out=Image.new('RGB',(len(crops)*(W+pad),W+70),(40,40,40)); d=ImageDraw.Draw(out)
prof=json.load(open(R+'prof_bare.json'))
cores={'v14 serratus (ref)':'v14_serratus','v14 ab/hip line (ref)':'v14_abline','NEW rib margin':'NEW rib_margin','NEW glute fold':'NEW glute_fold_crease','NEW knee crease':'NEW knee_back_crease','NEW patellar':'NEW knee_patellar_back'}
pm={p['name']:p for p in prof}
for i,(nm,img,(x0,y0,x1,y1)) in enumerate(crops):
    c=Image.fromarray(img[y0:y1,x0:x1]).resize((W,W),Image.NEAREST); X=i*(W+pad); out.paste(c,(X,0))
    p=pm[cores[nm]]; cr=tuple(p['core_rgb']); rt=p['ratio']
    d.rectangle([X,W+4,X+30,W+34],fill=cr); d.rectangle([X+32,W+4,X+62,W+34],fill=tuple(p['skin_rgb']))
    d.text((X+66,W+4),nm,fill=(255,255,255)); d.text((X+66,W+18),f'core {cr}',fill=(255,255,255))
    d.text((X+66,W+32),f'core/skin {rt}',fill=(255,255,0)); d.text((X,W+50),f'box x{x0}-{x1} y{y0}-{y1}  8x',fill=(180,180,180))
out.save(R+'colour_core_compare_8x.png'); print(R+'colour_core_compare_8x.png')
