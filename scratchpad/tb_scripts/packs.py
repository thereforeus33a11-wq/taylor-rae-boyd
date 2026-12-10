import os, io, json, hashlib, random, zlib, struct
import numpy as np
from PIL import Image
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
TB=S+'/true_blind'; PK=TB+'/packs'; WK=TB+'/work'
src={'T':S+'/fly_closed/final/clothed_front.png'}
for i in range(1,8):
    p=f'{TB}/decoys/D{i}.png'
    if os.path.exists(p): src[f'D{i}']=p
codes={
'r1':dict(T='N3',D1='D3',D2='T5',D3='W3',D4='Q7',D5='X5',D6='S3',D7='K3'),
'r2':dict(T='T8',D1='R2',D2='P9',D3='Y9',D4='M8',D5='G2',D6='X9',D7='G8'),
'r3':dict(T='G3',D1='C7',D2='N7',D3='B5',D4='K4',D5='R8',D6='J8',D7='P6'),
'r4':dict(T='M2',D1='R7',D2='D2',D3='A2',D4='V7',D5='J3',D6='Q9',D7='C2'),
'r5':dict(T='G3',D1='B9',D2='X6',D3='Q5',D4='U2',D5='C6',D6='V6',D7='Z4')}
W,H=1664,2496
def enc(arr):
    b=io.BytesIO(); Image.fromarray(arr,'RGB').save(b,'PNG',compress_level=9); return b.getvalue()
def chunks(data):
    out=[];i=8
    while i<len(data):
        n=struct.unpack('>I',data[i:i+4])[0]; out.append(data[i+4:i+8].decode()); i+=12+n
    return out
items={}
for k,p in src.items():
    im=Image.open(p); im.load()
    rgb=np.array(im.convert('RGB'))  # drops alpha/ICC/text; fresh array
    assert rgb.shape==(H,W,3),(k,rgb.shape)
    half=np.array(Image.fromarray(rgb).resize((W//2,H//2),Image.LANCZOS))
    f,h=enc(rgb),enc(half)
    items[k]=dict(full=f,half=h,
      pix_full=hashlib.sha256(rgb.tobytes()).hexdigest(),pix_half=hashlib.sha256(half.tobytes()).hexdigest())
os.makedirs(PK,exist_ok=True)
T0=1765238400  # fixed timestamp for every pack file
rnd=random.SystemRandom()
for r,cm in codes.items():
    assert len(set(cm.values()))==len(cm), r
    d=f'{PK}/{r}'; os.makedirs(d,exist_ok=True)
    for fn in os.listdir(d): os.remove(f'{d}/{fn}')
    jobs=[(k,c,v) for k,c in cm.items() if k in items for v in ('full','half')]
    rnd.shuffle(jobs)
    for k,c,v in jobs:
        fn=f'{d}/{c}.png' if v=='full' else f'{d}/{c}_half.png'
        open(fn,'wb').write(items[k][v])
    for fn in os.listdir(d): os.utime(f'{d}/{fn}',(T0,T0))
    os.utime(d,(T0,T0))
# verification by re-reading from disk
qa={'items':{},'readers':{},'checks':[]}
ok=True
for k in items:
    rows={}
    for r,cm in codes.items():
        c=cm[k]
        for v,suf in (('full',''),('half','_half')):
            fn=f'{PK}/{r}/{c}{suf}.png'; data=open(fn,'rb').read()
            im=Image.open(fn); a=np.asarray(im)
            ph=hashlib.sha256(a.tobytes()).hexdigest()
            ch=chunks(data)
            rows.setdefault(v,[]).append((r,c,ph,hashlib.sha256(data).hexdigest(),ch,im.size,im.mode,list(im.info.keys())))
    for v in ('full','half'):
        ph={x[2] for x in rows[v]}; fh={x[3] for x in rows[v]}; chs={tuple(x[4]) for x in rows[v]}
        good=len(ph)==1 and len(fh)==1 and ph=={items[k]['pix_'+v]} and all(set(c)<= {'IHDR','IDAT','IEND'} for c in chs) and all(x[7]==[] for x in rows[v])
        ok&=good
        qa['items'].setdefault(k,{})[v]=dict(pixel_sha256=ph.pop(),file_sha256=fh.pop(),chunks=sorted(set(sum(map(list,chs),[]))),size=rows[v][0][5],identical_across_readers=good)
for r in codes:
    qa['readers'][r]=sorted(os.listdir(f'{PK}/{r}'))
hidden=[f for r in codes for f in os.listdir(f'{PK}/{r}') if f.startswith('.')]
stray=[f for r in codes for f in os.listdir(f'{PK}/{r}') if not f.endswith('.png')]
qa['checks']=dict(all_items_identical_and_clean=bool(ok),hidden_files=hidden,non_png=stray,
   distinct_pixel_hashes_full=len({qa['items'][k]['full']['pixel_sha256'] for k in items}))
key={r:{c:k for k,c in cm.items() if k in items} for r,cm in codes.items()}
json.dump(dict(key=key,sources=src),open(WK+'/UNBLINDED_KEY.json','w'),indent=1)
json.dump(qa,open(WK+'/pack_QA.json','w'),indent=1)
print(json.dumps(qa['checks']))
for k in items: print(k,qa['items'][k]['full']['pixel_sha256'][:16],qa['items'][k]['half']['pixel_sha256'][:16],qa['items'][k]['full']['identical_across_readers'],qa['items'][k]['half']['identical_across_readers'],qa['items'][k]['full']['chunks'],len(items[k]['full']),len(items[k]['half']))
