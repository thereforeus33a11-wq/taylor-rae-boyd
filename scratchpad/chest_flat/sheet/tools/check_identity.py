import hashlib, json, io, os
import numpy as np
from PIL import Image
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
CF=S+'/chest_flat'; CAN=S+'/venice_help/turnaround/final'
def arr(p): return np.asarray(Image.open(p).convert('RGB'))
def sha(a): return hashlib.sha1(np.ascontiguousarray(a).tobytes()).hexdigest()
R={}
HEAD={'front':600,'hisleft':594,'hisright':569,'back':2496}
for v,h in HEAD.items():
    a=arr(f'{CF}/final/clothed_{v}.png'); b=arr(f'{CAN}/clothed_{v}.png')
    d=(a!=b).any(-1); ys,xs=np.nonzero(d)
    R[v]={'size_same':a.shape==b.shape,'head_rows':[0,h],'head_identical':sha(a[:h])==sha(b[:h]),
          'head_sha1':sha(a[:h])[:12],'changed_px':int(d.sum()),
          'changed_box':[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())] if d.any() else None}
# the user-named check: final front head box vs canon front head box
a=arr(f'{CF}/final/clothed_front.png'); b=arr(f'{CAN}/clothed_front.png')
R['front_vs_canon_front_head_0_0_1664_600']=bool((a[:600]==b[:600]).all())
# sheet vs canon sheet: per panel, the head rows
A=arr(f'{CF}/SHEET_clothed_flat.png').astype(int); B=arr(S+'/venice_help/turnaround/SHEET_clothed.png').astype(int)
HD=210; panels=[('front',210,1373),('hisleft',1583,633),('back',2216,1341),('hisright',3557,623)]
R['sheet']={'size':list(A.shape[:2][::-1]),'same_size_as_canon_sheet':A.shape==B.shape}
for v,x,w in panels:
    h=HEAD[v] if v!='back' else 2496
    sub=(slice(HD,HD+min(h,2496)),slice(x,x+w))
    dd=np.abs(A[sub]-B[sub]).max(-1)
    # strict face box: head rows minus the bottom 40 rows (paste-mask feather zone)
    sub2=(slice(HD,HD+min(h,2496)-40),slice(x,x+w))
    R['sheet'][v]={'head_rows_diff_px':int((dd>0).sum()),'head_rows_max_diff':int(dd.max()),
                   'head_rows_minus40_identical':bool((A[sub2]==B[sub2]).all())}
    if (dd>0).any():
        ys,xs=np.nonzero(dd>0); R['sheet'][v]['head_rows_diff_box_img']=[int(xs.min()+0),int(ys.min()),int(xs.max()),int(ys.max())]
# JPEGs: encode the canon views with identical settings and compare the head rows after decode
def jpg_like(p):
    im=Image.open(p).convert('RGB'); s=min(1,2000/max(im.size))
    if s<1: im=im.resize((round(im.width*s),round(im.height*s)),Image.LANCZOS)
    bio=io.BytesIO(); im.save(bio,'JPEG',quality=88,optimize=True); bio.seek(0); return np.asarray(Image.open(bio).convert('RGB'))
R['jpeg']={}
for v,h in HEAD.items():
    j=arr(f'{CF}/drive/clothed_{v}_flat.jpg'); c=jpg_like(f'{CAN}/clothed_{v}.png')
    rows=int(h*2000/2496)-16 if v!='back' else j.shape[0]
    rows=(rows//16)*16
    R['jpeg'][v]={'size':[j.shape[1],j.shape[0]],'head_rows_checked':[0,rows],'identical_to_canon_encoded_same_way':bool((j[:rows]==c[:rows]).all()),
                  'bytes':os.path.getsize(f'{CF}/drive/clothed_{v}_flat.jpg')}
R['drive_files']={f:[*Image.open(f'{CF}/drive/{f}').size, os.path.getsize(f'{CF}/drive/{f}')] for f in sorted(os.listdir(CF+'/drive'))}
json.dump(R,open(CF+'/sheet/check/identity.json','w'),indent=1)
print(json.dumps(R,indent=1))
