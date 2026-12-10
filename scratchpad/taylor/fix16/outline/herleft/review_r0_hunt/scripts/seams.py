import numpy as np
from PIL import Image
from scipy import ndimage as ndi
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
H=S+'/fix16/outline/herleft'
for k in ['bare','clothed']:
    a=np.array(Image.open(S+f'/fix14/herleft/{k}_v14.png').convert('RGB')).astype(float)
    b=np.array(Image.open(H+f'/{k}_v16outline.png').convert('RGB')).astype(float)
    m=np.array(Image.open(H+f'/{k}_outline_change_mask.png'))>0
    La=a.mean(2); Lb=b.mean(2)
    # skin-ish: not ink, not bg, not band (band is bluish: b>r)
    def skin(img):
        r,g,bb=img[...,0],img[...,1],img[...,2]
        return (r-bb>25)&(img.mean(2)>90)
    sk=skin(b)&skin(a)
    hits=np.zeros(m.shape,bool)
    score=np.zeros(m.shape)
    for dy,dx in ((0,1),(1,0),(0,-1),(-1,0)):
        q_m=np.roll(np.roll(m,dy,0),dx,1)
        q_sk=np.roll(np.roll(sk,dy,0),dx,1)
        db=np.abs(b-np.roll(np.roll(b,dy,0),dx,1)).max(2)
        da=np.abs(a-np.roll(np.roll(a,dy,0),dx,1)).max(2)
        edge=m&~q_m&sk&q_sk
        s=(db-da)*edge
        score=np.maximum(score,s)
    bad=score>10
    lab,n=ndi.label(ndi.binary_dilation(bad,iterations=3))
    out=[]
    for sl in ndi.find_objects(lab):
        c=bad[sl].sum()
        if c>=3:
            out.append((sl[1].start,sl[1].stop,sl[0].start,sl[0].stop,int(c),score[sl].max()))
    print(k,'mask-boundary skin seams (step increase >10):',len(out))
    for o in sorted(out,key=lambda o:-o[4])[:40]:
        print('  x%d-%d y%d-%d n=%d max+%.0f'%o)
