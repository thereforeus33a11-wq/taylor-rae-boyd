import numpy as np, json
from PIL import Image
from scipy import ndimage as ndi
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
H=T+'/fix16/defs/herright'; M=T+'/fix16/defs/tools/masks'
def L(p,mode=None):
    im=Image.open(p); 
    if mode: im=im.convert(mode)
    return np.asarray(im)
res={}
comp={}
for k in ['bare','clothed']:
    b=L(f'{T}/fix14/herright/{k}_v14.png','RGBA').astype(int)
    c=L(f'{H}/{k}_v16defs.png','RGBA').astype(int)
    comp[k]=(b,c)
    lay=L(f'{H}/{k}_defs_layer.png','RGBA')
    mask=L(f'{H}/{k}_defs_mask.png')
    if mask.ndim==3: mask=mask[...,0]
    mask=mask>0
    diff=(np.abs(b-c).max(-1)>0)
    print(k,'shape',b.shape, 'base alpha uniq',np.unique(b[...,3])[:5], 'comp alpha uniq', np.unique(c[...,3])[:5])
    print(' diff px',diff.sum(),'mask px',mask.sum(),'layer alpha>0',(lay[...,3]>0).sum())
    print(' diff outside mask',(diff&~mask).sum(),' mask but no diff',(mask&~diff).sum())
    ys,xs=np.nonzero(diff); print(' diff bbox x',xs.min(),xs.max(),'y',ys.min(),ys.max())
    print(' diff rows y<473',diff[:473].sum(), ' layer alpha y<473',(lay[:473,:,3]>0).sum())
    skin=L(f'{M}/herright_{k}_skin.png'); skin=(skin[...,0] if skin.ndim==3 else skin)>127
    body=L(f'{M}/herright_{k}_body.png'); body=(body[...,0] if body.ndim==3 else body)>127
    print(' diff outside skin',(diff&~skin).sum(),' diff outside body',(diff&~body).sum())
    ys,xs=np.nonzero(diff&~skin)
    if len(xs):
        lab,n=ndi.label(diff&~skin, np.ones((3,3)))
        for i,sl in enumerate(ndi.find_objects(lab)):
            cnt=(lab[sl]==i+1).sum()
            print('   off-skin comp',sl[1].start,sl[0].start,sl[1].stop,sl[0].stop,'n',cnt, 'maxdelta', np.abs(b[sl]-c[sl]).max())
    hand=L(f'{H}/clip/hand_{k}.png'); hand=(hand[...,0] if hand.ndim==3 else hand)>127
    print(' diff in hand mask',(diff&hand).sum(), 'max delta in hand', (np.abs(b-c).max(-1)*hand).max())
    # lightening
    lb=0.299*b[...,0]+0.587*b[...,1]+0.114*b[...,2]; lc=0.299*c[...,0]+0.587*c[...,1]+0.114*c[...,2]
    print(' any channel increase px',((c[...,:3]>b[...,:3]).any(-1)).sum(),' luma increase>=1',(lc-lb>=1).sum(), 'max luma drop', (lb-lc).max())
    # bust region profile: underbust fold (880,618)-(981,647); check rows 500-670, x 860-1010
    bust=np.zeros_like(diff); bust[480:672,855:1012]=True
    print(' diff in bust box (855-1011,480-671)',(diff&bust).sum())
    ys,xs=np.nonzero(diff&bust)
    if len(xs): print('   bbox',xs.min(),xs.max(),ys.min(),ys.max())
# shared pixels
bb,cb=comp['bare']; bc,cc=comp['clothed']
same=(np.abs(bb-bc).max(-1)==0)
d=(np.abs(cb-cc).max(-1)>0)&same
print('shared base px',same.sum(),' shared px where composites differ',d.sum())
