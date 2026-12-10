import json, sys, numpy as np
from PIL import Image
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/body2d'
r=json.load(open(S+'/app/rig/rig.json')); L=r['layers']
IW,IH=r['size'] if 'size' in r else L['frame']
print('size',r.get('size'),L['frame'])
at=[np.array(Image.open(S+'/app/rig/'+a['file']).convert('RGBA')) for a in L['atlases']]
print('atlas mode', Image.open(S+'/app/rig/'+L['atlases'][0]['file']).mode)
# default look
keep=set(L['body'])
for a in L['items'].values():
    keep|=set(a.get('parts',[]))
    for l in a.get('sides',{}).values(): keep|=set(l)
refs=set()
for u in L['under'].values():
    for n in u['parts']:
        if n not in keep: refs.add(n)
parts=[n for n in L['order'] if n in L['parts'] and not L['parts'][n].get('slot') and L['parts'][n].get('tiles') and n not in refs]
print(len(parts),parts)
T=L['tile']
def part_img(n):
    out=np.zeros((IH,IW,4),np.uint8)
    for a,ax,ay,fx,fy in L['parts'][n]['tiles']:
        w=min(T,IW-fx); h=min(T,IH-fy)
        out[fy:fy+h,fx:fx+w]=at[a][ay:ay+h,ax:ax+w]
    return out
bg=np.array(L['bg'],np.float64)
# float
cf=np.zeros((IH,IW,3))+bg
c8=np.zeros((IH,IW,3),np.uint8)+np.array(L['bg'],np.uint8)
imgs={}
for n in parts:
    p=part_img(n); imgs[n]=p
    a=p[...,3:4].astype(np.float64)/255
    cf=p[...,:3]*a+cf*(1-a)
    # 8-bit step: src premult rounded? GPU: fragment output c.rgb*c.a in float, blended in float, stored rounded
    c8=np.clip(np.round(p[...,:3]*a+c8*(1-a)),0,255).astype(np.uint8)
ref=np.array(Image.open('/home/user/kyoko-agent/taylor/live/rig/body.jpg').convert('RGB')).astype(int)
for name,c in [('float',np.clip(np.round(cf),0,255).astype(int)),('8bit',c8.astype(int))]:
    d=np.abs(c-ref).max(axis=2)
    print(name,'max',d.max(),'off1',(d==1).sum(),'off2+',(d>=2).sum(),'of',d.size)
Image.fromarray(c8).save(sys.argv[1] if len(sys.argv)>1 else '/dev/null','PNG') if len(sys.argv)>1 else None
np.save('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/body2d/verify_art/parts_alpha_cov.npy', np.stack([imgs[n][...,3] for n in parts]).max(0))
# coverage: pixels where total alpha (union) < 255 -> bg shows
cov=np.zeros((IH,IW))
for n in parts:
    a=imgs[n][...,3]/255; cov=a+cov*(1-a)
print('pixels with coverage<1:', (cov<0.999).sum(), 'cov==0:', (cov==0).sum())
