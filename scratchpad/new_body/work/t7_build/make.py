import numpy as np, json, hashlib, os
from PIL import Image
from scipy import ndimage
B='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/'
src={'T':'detail/mouth/final_E2_MB.png','D1':'decoys/D1.png','D2':'decoys/D2.png','D4':'decoys/D4.png','D7':'decoys/D7.png'}
groups={'p7a':{'r1':dict(T='2mknx',D1='75ilj',D2='idgun',D4='4qfi8',D7='gp215'),
'r2':dict(T='nbs7l',D1='csx1y',D2='vu6w2',D4='1nktc',D7='lw30w'),
'r3':dict(T='h6ixx',D1='s3xzg',D2='ylp4h',D4='2t0aq',D7='xrrkq'),
'r4':dict(T='8036b',D1='d939m',D2='lrhgj',D4='c4foh',D7='3j8a0'),
'r5':dict(T='1f8mf',D1='7z3oi',D2='j998b',D4='hjaor',D7='fgs7z')},
'p7b':{'r1':dict(T='y97x4',D1='8qs08',D2='7ea78',D4='vtb80',D7='v8qen'),
'r2':dict(T='x8bmv',D1='ovusd',D2='v3hn6',D4='idnv5',D7='1hsf0'),
'r3':dict(T='ao7yb',D1='913gc',D2='8mxls',D4='cu3db',D7='zjrdo'),
'r4':dict(T='wkili',D1='r6tq4',D2='8p55i',D4='hlt8n',D7='r66lf'),
'r5':dict(T='34ic8',D1='2vihh',D2='yqbv5',D4='ukhh3',D7='0lh9e')}}
W,H=1664,2496; BG=np.array([12,12,12],np.uint8); TARGET=2387; MARGIN=30
def figmask(a):
    dark=a.max(2)<=28
    lab,_=ndimage.label(dark)
    border=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
    bg=np.isin(lab,list(border)); fg=~bg
    fl,n=ndimage.label(fg); sz=ndimage.sum(fg,fl,range(1,n+1))
    return np.isin(fl,1+np.nonzero(sz>=200)[0]), int(bg.sum())
items={}; info={}
for k,p in src.items():
    a=np.asarray(Image.open(B+p).convert('RGB'))
    fg,bgpx=figmask(a)
    ys,xs=np.nonzero(fg); y0,y1,x0,x1=ys.min(),ys.max(),xs.min(),xs.max()
    h=y1-y0+1; w=x1-x0+1
    s=(TARGET+1)/h; nh=TARGET+1; nw=int(round(w*s)); fitted=False
    if nw>W-2*MARGIN:
        s=(W-2*MARGIN)/w; nw=W-2*MARGIN; nh=int(round(h*s)); fitted=True
    crop=np.where(fg[...,None],a,BG)[y0:y1+1,x0:x1+1]
    m=fg[y0:y1+1,x0:x1+1].astype(np.float32)
    if (nw,nh)==(w,h): rc=crop; rm=m
    else:
        rc=np.asarray(Image.fromarray(crop,'RGB').resize((nw,nh),Image.LANCZOS))
        rm=np.asarray(Image.fromarray(m,'F').resize((nw,nh),Image.BILINEAR))
    rc=np.where((rm>1/255)[...,None],rc,BG)
    out=np.empty((H,W,3),np.uint8); out[:]=BG
    ny0=(H-nh)//2; nx0=(W-nw)//2
    out[ny0:ny0+nh,nx0:nx0+nw]=rc
    # re-measure on output
    fo,_=figmask(out); oy,ox=np.nonzero(fo)
    full=Image.fromarray(out,'RGB'); half=full.resize((W//2,H//2),Image.LANCZOS)
    items[k]=(full,half)
    info[k]=dict(source=p,source_size=list(Image.open(B+p).size),source_bbox=[int(x0),int(y0),int(x1),int(y1)],
      source_outline_height=int(y1-y0),scale=round(float(s),6),scaled_size=[nw,nh],width_limited=fitted,
      out_bbox=[int(ox.min()),int(oy.min()),int(ox.max()),int(oy.max())],out_outline_height=int(oy.max()-oy.min()),
      bg_pixels_source=bgpx)
def save(im,path):
    Image.frombytes('RGB',im.size,im.tobytes()).save(path,'PNG',optimize=False)
NOTE='Built with work/t7_build/make.py, a copy of work/t5_build/make.py (test 5 method): background flood-filled from border (max channel<=28) and replaced with uniform RGB(12,12,12); figure bbox centred on 1664x2496; half = 832x1248 Lanczos; PNG re-encoded from raw pixels, no metadata. Each figure scaled uniformly with Lanczos so outline height (y1-y0) = 2387 px; pixels outside the resized mask reset to RGB(12,12,12). T = detail/mouth/final_E2_MB.png. Decoys D1, D2, D4, D7 checked against test 5 pack items (see decoy_check).'
for g,codes in groups.items():
  for r,m in codes.items():
    d=B+f'packs/{g}/{r}/'; os.makedirs(d,exist_ok=True)
    for k,c in m.items():
        save(items[k][0],d+f'{c}.png'); save(items[k][1],d+f'{c}_half.png')
  # hash check
  hc={}
  for k in src:
    for suf in ['','_half']:
        hs={hashlib.sha256(np.asarray(Image.open(B+f'packs/{g}/{r}/{codes[r][k]}{suf}.png')).tobytes()).hexdigest() for r in codes}
        hc[k+suf]=(len(hs)==1, sorted(hs)[0][:16])
  key=dict(test='t7',group=g,note=NOTE,
   target_outline_height=TARGET,items=info,readers={r:{c:k for k,c in m.items()} for r,m in codes.items()},
   pixel_hash_identical_across_readers={k:v[0] for k,v in hc.items()},pixel_sha256_prefix={k:v[1] for k,v in hc.items()})
  json.dump(key,open(B+f'work/{g}_key.json','w'),indent=1)
  print(g,hc)
print(json.dumps(info,indent=0))
