import hashlib, io, json, os, secrets
from PIL import Image, ImageDraw, ImageFont
R='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean'
crops=['c1_face','c2_ears_choker','c3_hand_cuff','c4_belt_navel_hem','c5_boot_jeanshem']
methods={'G2':'trial_G/G2/{c}_2x.png','G3a':'trial_G3/G3a/{c}_2x.png','G3b':'trial_G3/G3b/{c}_2x.png'}
if os.path.isdir(f'{R}/trial_G3/G3E'): methods['G3E']='trial_G3/G3E/{c}_2x.png'
def clean_bytes(im):
    im=im.convert('RGB'); b=io.BytesIO(); im.save(b,'PNG',optimize=False); return im,b.getvalue()
key={'note':'original = crop of final_E2_MB.png upscaled 2x with Lanczos; order = random shuffle per crop (secrets.SystemRandom); options re-encoded as plain RGB PNG with no metadata','crops':{}}
try: font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',40)
except Exception: font=ImageFont.load_default()
rng=secrets.SystemRandom()
for n,c in enumerate(crops,1):
    o=Image.open(f'{R}/crops/{c}.png').convert('RGB'); W,H=o.size[0]*2,o.size[1]*2
    items={'original_lanczos2x':o.resize((W,H),Image.LANCZOS)}
    for m,p in methods.items():
        f=f'{R}/'+p.format(c=c)
        im=Image.open(f).convert('RGB'); assert im.size==(W,H),(f,im.size,(W,H)); items[m]=im
    ent=[]
    for m,im in items.items():
        im,b=clean_bytes(im); ent.append((hashlib.sha256(b).hexdigest(),m,b,im))
    rng.shuffle(ent)
    d=f'{R}/judge_G3/crop_{n}'; os.makedirs(d,exist_ok=True)
    k={}
    for i,(h,m,b,im) in enumerate(ent,1):
        open(f'{d}/option_{i}.png','wb').write(b); k[f'option_{i}']={'method':m,'sha256':h}
    gap=16; lab=56
    s=Image.new('RGB',(len(ent)*W+(len(ent)+1)*gap,H+lab+gap),(255,255,255)); dr=ImageDraw.Draw(s)
    for i,(h,m,b,im) in enumerate(ent):
        x=gap+i*(W+gap); s.paste(im,(x,lab)); dr.text((x+W//2-12,6),str(i+1),fill=(0,0,0),font=font)
    s.save(f'{d}/strip.png')
    key['crops'][f'crop_{n}']={'crop':c,'size_2x':[W,H],'options':k}
json.dump(key,open(f'{R}/judge_G3_key.json','w'),indent=1)
print('built')
