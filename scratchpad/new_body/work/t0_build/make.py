import numpy as np, json, hashlib, os, io
from PIL import Image
from scipy import ndimage
B='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/'
src={'T':'test/T0.png','D1':'decoys/D1.png','D2':'decoys/D2.png','D4':'decoys/D4.png','D7':'decoys/D7.png'}
codes={'r1':dict(T='x95pr',D1='6gw4t',D2='raetp',D4='nbg6b',D7='uw25k'),
'r2':dict(T='qcwxd',D1='r67m9',D2='aj6a4',D4='cxu6x',D7='n6seb'),
'r3':dict(T='3en7m',D1='qvr4r',D2='sqtqf',D4='m5k96',D7='pzk4c'),
'r4':dict(T='852vs',D1='985tr',D2='xg8en',D4='zmvj9',D7='jry3b'),
'r5':dict(T='wfhgp',D1='w6mxv',D2='3xtd5',D4='4bwq3',D7='cjh4z')}
W,H=1664,2496; BG=np.array([12,12,12],np.uint8)
items={}; info={}
for k,p in src.items():
    a=np.asarray(Image.open(B+p).convert('RGB'))
    assert a.shape==(H,W,3)
    dark=a.max(2)<=28
    lab,_=ndimage.label(dark)
    border=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
    bg=np.isin(lab,list(border))
    fg=~bg
    # drop tiny specks
    fl,n=ndimage.label(fg); sz=ndimage.sum(fg,fl,range(1,n+1))
    fg=np.isin(fl,1+np.nonzero(sz>=200)[0])
    ys,xs=np.nonzero(fg); y0,y1,x0,x1=ys.min(),ys.max(),xs.min(),xs.max()
    dy=int(round((H-1)/2-(y0+y1)/2)); dx=int(round((W-1)/2-(x0+x1)/2))
    out=np.empty_like(a); out[:]=BG
    src_fg=np.where(fg[...,None],a,BG)
    ny0,nx0=y0+dy,x0+dx
    out[ny0:y1+dy+1,nx0:x1+dx+1]=src_fg[y0:y1+1,x0:x1+1]
    full=Image.fromarray(out,'RGB'); half=full.resize((W//2,H//2),Image.LANCZOS)
    items[k]=(full,half); info[k]=dict(source=p,bbox=[int(x0),int(y0),int(x1),int(y1)],shift=[dx,dy],bg_pixels=int(bg.sum()))
def save(im,path):
    im2=Image.frombytes('RGB',im.size,im.tobytes())  # fresh, no info
    im2.save(path,'PNG',optimize=False)
for r,m in codes.items():
    d=B+f'packs/t0/{r}/'; os.makedirs(d,exist_ok=True)
    for k,c in m.items():
        save(items[k][0],d+f'{c}.png'); save(items[k][1],d+f'{c}_half.png')
key=dict(test='t0',note='Packs built from listed sources only; background flood-filled from border (max channel<=28) and replaced with uniform RGB(12,12,12); figure bbox centred on 1664x2496; half = 832x1248 Lanczos; PNG re-encoded from raw pixels, no metadata chunks.',
 items=info,readers={r:{c:k for k,c in m.items()} for r,m in codes.items()})
json.dump(key,open(B+'work/t0_key.json','w'),indent=1)
