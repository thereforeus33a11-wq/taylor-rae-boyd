import json, numpy as np
from PIL import Image
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
A=S+'/layers/A_layers2d/'
m=json.load(open(A+'layers/manifest.json'))
print(len(m['layers']), [l['name'] for l in m['layers']])
out=None
for l in sorted(m['layers'],key=lambda l:l['z']):
    im=np.asarray(Image.open(A+l['file']).convert('RGBA')).astype(np.float64)/255
    if out is None: out=im[...,:3]*im[...,3:]; continue
    a=im[...,3:]; out=im[...,:3]*a+out*(1-a)
res=np.clip(np.round(out*255),0,255).astype(np.int16)
src=np.asarray(Image.open(S+'/venice_help/turnaround/v2/final/clothed_front_v2.png').convert('RGB')).astype(np.int16)
d=np.abs(res-src).max(2)
print('max',d.max(),'identical %.4f'%(100*(d==0).mean()), 'gt1',(d>1).sum(),'gt2',(d>2).sum())
