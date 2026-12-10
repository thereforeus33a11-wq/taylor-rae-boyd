import sys,os,json,hashlib,shutil,struct,zlib
import numpy as np
from PIL import Image
S=sys.argv[1]; TB=S+'/true_blind2'; W=TB+'/work'; SRC=W+'/pack3_src'; PK=TB+'/packs'
items={'T':S+'/fly_closed/final/clothed_front.png'}
for d in [1,3,4,5,6,7]: items['D%d'%d]=TB+'/decoys/D%d.png'%d   # D2 dropped by last check
codes={
'r1':dict(T='Y6',D1='K9',D2='A3',D3='Q5',D4='D3',D5='D8',D6='W6',D7='Q6'),
'r2':dict(T='P7',D1='M8',D2='F7',D3='Q7',D4='M3',D5='W3',D6='J8',D7='T4'),
'r3':dict(T='Z6',D1='J7',D2='D6',D3='Q5',D4='F6',D5='V2',D6='C4',D7='W4'),
'r4':dict(T='S4',D1='Z2',D2='G4',D3='Y6',D4='Y7',D5='B3',D6='U8',D7='H2'),
'r5':dict(T='S9',D1='Q4',D2='K6',D3='F6',D4='S5',D5='P6',D6='W8',D7='A5')}
def chunks(p):
    b=open(p,'rb').read(); i=8; out=[]
    while i<len(b):
        n=struct.unpack('>I',b[i:i+4])[0]; out.append(b[i+4:i+8].decode()); i+=12+n
    return out
def ph(a): return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
src={}
for k,p in items.items():
    a=np.asarray(Image.open(p).convert('RGB'))
    assert a.shape==(2496,1664,3),(k,a.shape)
    full=Image.fromarray(a.copy(),'RGB'); half=full.resize((832,1248),Image.LANCZOS)
    f=SRC+'/%s.png'%k; h=SRC+'/%s_half.png'%k
    full.save(f,format='PNG',compress_level=9); half.save(h,format='PNG',compress_level=9)
    src[k]=dict(full=ph(np.asarray(Image.open(f))),half=ph(np.asarray(Image.open(h))),src_px=ph(a))
    assert src[k]['full']==src[k]['src_px']
if os.path.isdir(PK): shutil.rmtree(PK)
key={}; rows=[]
for r,cm in codes.items():
    os.makedirs(PK+'/'+r)
    key[r]={}
    for k in items:
        c=cm[k]; key[r][c]=k
        for suf in ['','_half']:
            shutil.copyfile(SRC+'/%s%s.png'%(k,suf),PK+'/%s/%s%s.png'%(r,c,suf))
    # also record dropped D2 codes as unused
    key[r]['_unused_D2_code']=cm['D2']
ok=True
for r in codes:
    files=sorted(os.listdir(PK+'/'+r))
    exp=sorted([codes[r][k]+s+'.png' for k in items for s in ['','_half']])
    if files!=exp: ok=False; print('FILESET MISMATCH',r,files)
    for k in items:
        c=codes[r][k]
        for suf,lab in [('','full'),('_half','half')]:
            p=PK+'/%s/%s%s.png'%(r,c,suf); im=Image.open(p)
            h=ph(np.asarray(im)); ch=chunks(p)
            good=(h==src[k][lab]) and set(ch)<= {'IHDR','IDAT','IEND'} and not im.info
            ok&=good
            rows.append((r,c+suf,k,lab,im.size,h[:16],','.join(sorted(set(ch))),good))
json.dump(key,open(W+'/pack3_key.json','w'),indent=1)
json.dump({k:v for k,v in src.items()},open(W+'/pack3_hashes.json','w'),indent=1)
with open(W+'/pack3_qa.txt','w') as f:
    for x in rows: f.write('\t'.join(map(str,x))+'\n')
# per-item cross-reader consistency
for k in items:
    for lab,suf in [('full',''),('half','_half')]:
        hs={ph(np.asarray(Image.open(PK+'/%s/%s%s.png'%(r,codes[r][k],suf)))) for r in codes}
        print(k,lab,'readers=5 distinct_pixel_hashes=',len(hs),list(hs)[0][:16])
        ok&=len(hs)==1
print('ALL_OK',ok)
