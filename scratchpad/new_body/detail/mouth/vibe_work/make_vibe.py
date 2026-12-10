import hashlib, json, os
from PIL import Image
D='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/detail'
src={'T7_E2 (now)':D+'/v3/T7_E2.png','mouth_MA':D+'/mouth/mouth_MA.png','mouth_MB':D+'/mouth/mouth_MB.png'}
box=(840,268,1090,503); S=4
os.makedirs(D+'/mouth/vibe',exist_ok=True)
crops={}
for k,p in src.items():
    im=Image.open(p).convert('RGB').crop(box)
    im=im.resize((im.width*S,im.height*S),Image.LANCZOS)
    tmp=D+'/mouth/vibe_work/'+k.split()[0]+'_crop.png'
    im.save(tmp,optimize=False)
    crops[k]=(tmp,hashlib.sha256(open(tmp,'rb').read()).hexdigest())
order=sorted(crops,key=lambda k:crops[k][1])
key={'method':'sorted by sha256 of the saved crop PNG bytes','crop_box_xyxy':list(box),'scale':'4x Lanczos','size':[(box[2]-box[0])*S,(box[3]-box[1])*S],'key':{}}
for i,k in enumerate(order,1):
    out=D+f'/mouth/vibe/face_{i}.png'
    Image.open(crops[k][0]).save(out)  # plain PNG, no text chunks
    key['key'][f'face_{i}.png']={'is':k,'source':src[k],'crop_sha256':crops[k][1]}
json.dump(key,open(D+'/mouth/vibe_key.json','w'),indent=1)
print(json.dumps(key['key'],indent=1))
