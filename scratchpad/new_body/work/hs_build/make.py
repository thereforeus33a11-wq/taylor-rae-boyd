import numpy as np, json, hashlib, os
from PIL import Image
from scipy import ndimage
B='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/'
VARIANTS=['h08','h16','h21','h32','h44','hog']
import sys
if len(sys.argv)>1: VARIANTS=sys.argv[1].split(',')
src0={'T':None,'D1':'decoys/D1.png','D2':'decoys/D2.png','D4':'decoys/D4.png','D7':'decoys/D7.png'}
groups={"h08a": {"r1": {"T": "phufu", "D1": "005tu", "D2": "3f1iz", "D4": "gl17d", "D7": "kwp2n"}, "r2": {"T": "f0ive", "D1": "a205g", "D2": "0voxd", "D4": "a2hyg", "D7": "eglh0"}, "r3": {"T": "v3ukl", "D1": "6bnbm", "D2": "t61ec", "D4": "rc2b4", "D7": "s65ev"}, "r4": {"T": "dwxi1", "D1": "5b03z", "D2": "6y7rs", "D4": "v9mnu", "D7": "2dgrb"}, "r5": {"T": "lnjz8", "D1": "w8fbd", "D2": "3xo0m", "D4": "daeul", "D7": "4j1i5"}}, "h08b": {"r1": {"T": "g14ae", "D1": "qsjbe", "D2": "01rtx", "D4": "1iawx", "D7": "ttk5g"}, "r2": {"T": "bsocv", "D1": "hxvy0", "D2": "msw6b", "D4": "rfmry", "D7": "3ujmh"}, "r3": {"T": "7noaj", "D1": "1miv9", "D2": "lfjd0", "D4": "rryen", "D7": "d46hc"}, "r4": {"T": "s0u11", "D1": "hjli1", "D2": "5qn4b", "D4": "neumc", "D7": "bwqh5"}, "r5": {"T": "4ffuj", "D1": "m4ipb", "D2": "yg5vw", "D4": "z6hjh", "D7": "k1ezy"}}, "h16a": {"r1": {"T": "qoc5c", "D1": "pbk48", "D2": "dvzxx", "D4": "x49dz", "D7": "nwmzn"}, "r2": {"T": "icxl1", "D1": "450aj", "D2": "g9zmc", "D4": "tuysw", "D7": "wq5al"}, "r3": {"T": "g66su", "D1": "wbv9y", "D2": "61c0f", "D4": "5fkos", "D7": "rrt8x"}, "r4": {"T": "rvd8k", "D1": "dw72s", "D2": "ed9hz", "D4": "mdvqn", "D7": "32dae"}, "r5": {"T": "shhu3", "D1": "0p7q6", "D2": "szz0m", "D4": "1fxu7", "D7": "d4xoe"}}, "h16b": {"r1": {"T": "8vv0u", "D1": "8ckio", "D2": "tkuy9", "D4": "aj95o", "D7": "5bhhu"}, "r2": {"T": "wg5w2", "D1": "kbgqu", "D2": "metwe", "D4": "osyw0", "D7": "2lxxz"}, "r3": {"T": "dfx0s", "D1": "9fjyv", "D2": "xoybr", "D4": "btmo5", "D7": "oyh98"}, "r4": {"T": "9ctll", "D1": "qe3rf", "D2": "8chh2", "D4": "z6oo8", "D7": "egb1z"}, "r5": {"T": "dp68p", "D1": "di7cw", "D2": "00p6t", "D4": "6q6c6", "D7": "9b7ml"}}, "h21a": {"r1": {"T": "8s6vp", "D1": "idlih", "D2": "mrk81", "D4": "6vlej", "D7": "uv5xr"}, "r2": {"T": "f44pl", "D1": "ax0ws", "D2": "aokj0", "D4": "y65px", "D7": "r0yo3"}, "r3": {"T": "mzmzs", "D1": "mh20g", "D2": "mlrk2", "D4": "ospxn", "D7": "47jju"}, "r4": {"T": "1u6hl", "D1": "48kfg", "D2": "h5wpz", "D4": "c13om", "D7": "5b74t"}, "r5": {"T": "sh3c5", "D1": "zggve", "D2": "dbwyv", "D4": "mapn6", "D7": "pyqpk"}}, "h21b": {"r1": {"T": "k2ylj", "D1": "uo8l2", "D2": "3q5p8", "D4": "pulz8", "D7": "9f7ts"}, "r2": {"T": "yag6i", "D1": "4xwi3", "D2": "kjpns", "D4": "x93sd", "D7": "88vei"}, "r3": {"T": "c0wdv", "D1": "yo2ce", "D2": "62efu", "D4": "39lfz", "D7": "4tj9g"}, "r4": {"T": "gsnxp", "D1": "pkww3", "D2": "g2cqn", "D4": "4lg2x", "D7": "mou49"}, "r5": {"T": "huk2m", "D1": "pvy03", "D2": "99bb5", "D4": "p2vll", "D7": "7u5m5"}}, "h32a": {"r1": {"T": "w4y48", "D1": "j9tww", "D2": "359xc", "D4": "vg3ba", "D7": "fsls1"}, "r2": {"T": "qu721", "D1": "kjc6c", "D2": "8xwfw", "D4": "9ugvk", "D7": "ayf3h"}, "r3": {"T": "ze61t", "D1": "ly4vp", "D2": "oozje", "D4": "c70n7", "D7": "ypaow"}, "r4": {"T": "zdgvn", "D1": "oatnh", "D2": "t1ku2", "D4": "3llhg", "D7": "7zoby"}, "r5": {"T": "x5tne", "D1": "cg6aw", "D2": "fcjou", "D4": "ya3c1", "D7": "phnpt"}}, "h32b": {"r1": {"T": "9ij3r", "D1": "k08si", "D2": "nygrw", "D4": "qht95", "D7": "455aw"}, "r2": {"T": "rl4em", "D1": "apysq", "D2": "b6ap9", "D4": "nuimh", "D7": "0bdgz"}, "r3": {"T": "hyngg", "D1": "tc203", "D2": "ver61", "D4": "yxgem", "D7": "htcsh"}, "r4": {"T": "lvznw", "D1": "y59mx", "D2": "1hvh0", "D4": "duyfw", "D7": "cujqm"}, "r5": {"T": "9mdm1", "D1": "ros6n", "D2": "flyby", "D4": "eapmb", "D7": "z98ux"}}, "h44a": {"r1": {"T": "65vry", "D1": "lwoqa", "D2": "i5pvz", "D4": "ron48", "D7": "pkiqo"}, "r2": {"T": "pn4vd", "D1": "r014g", "D2": "99quj", "D4": "n93gq", "D7": "e11cu"}, "r3": {"T": "m7oqa", "D1": "2qqrn", "D2": "akb68", "D4": "pj638", "D7": "su0io"}, "r4": {"T": "896wy", "D1": "ojqji", "D2": "jp9k9", "D4": "tc2l3", "D7": "dkeyi"}, "r5": {"T": "et044", "D1": "yhk2u", "D2": "lisia", "D4": "0vv3d", "D7": "yc24m"}}, "h44b": {"r1": {"T": "e159a", "D1": "85t7f", "D2": "mdkvy", "D4": "u3woi", "D7": "aq831"}, "r2": {"T": "r1569", "D1": "odqm2", "D2": "31all", "D4": "85as2", "D7": "zccpl"}, "r3": {"T": "m6h59", "D1": "gdbrt", "D2": "dofsi", "D4": "x9xnz", "D7": "hvqqu"}, "r4": {"T": "v2wtw", "D1": "npvjf", "D2": "e44pp", "D4": "n1gek", "D7": "djoss"}, "r5": {"T": "xu22w", "D1": "q5kf0", "D2": "7xf1e", "D4": "98hfn", "D7": "zrrhr"}}, "hoga": {"r1": {"T": "aovit", "D1": "2anoq", "D2": "aks3l", "D4": "0amqq", "D7": "u26n7"}, "r2": {"T": "j2qa1", "D1": "ya56c", "D2": "exbhl", "D4": "hcig0", "D7": "qrdt9"}, "r3": {"T": "rpfs4", "D1": "fhxtt", "D2": "cd8gj", "D4": "y3oje", "D7": "qi18r"}, "r4": {"T": "1hipz", "D1": "1ih3r", "D2": "3wbtp", "D4": "ng31o", "D7": "a0vz5"}, "r5": {"T": "wpjp6", "D1": "lbghu", "D2": "a9206", "D4": "wtkwu", "D7": "q7x8e"}}, "hogb": {"r1": {"T": "o2tc4", "D1": "eefov", "D2": "nr2uu", "D4": "s5bic", "D7": "p1yvd"}, "r2": {"T": "2o44m", "D1": "1m8nm", "D2": "beuyh", "D4": "8susa", "D7": "9ai1w"}, "r3": {"T": "nc98y", "D1": "8t5nx", "D2": "os8tk", "D4": "kbf2c", "D7": "s4em8"}, "r4": {"T": "2zj1w", "D1": "d9pst", "D2": "e56cs", "D4": "h4zwy", "D7": "a8l29"}, "r5": {"T": "7afb6", "D1": "bsjf8", "D2": "s371y", "D4": "85w58", "D7": "8q940"}}}
W,H=1664,2496; BG=np.array([12,12,12],np.uint8); TARGET=2387; MARGIN=30
def figmask(a):
    dark=a.max(2)<=28
    lab,_=ndimage.label(dark)
    border=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
    bg=np.isin(lab,list(border)); fg=~bg
    fl,n=ndimage.label(fg); sz=ndimage.sum(fg,fl,range(1,n+1))
    return np.isin(fl,1+np.nonzero(sz>=200)[0]), int(bg.sum())
def build(k,p):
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
    return (full,half), dict(source=p,source_size=list(Image.open(B+p).size),source_bbox=[int(x0),int(y0),int(x1),int(y1)],
      source_outline_height=int(y1-y0),scale=round(float(s),6),scaled_size=[nw,nh],width_limited=fitted,
      out_bbox=[int(ox.min()),int(oy.min()),int(ox.max()),int(oy.max())],out_outline_height=int(oy.max()-oy.min()),
      bg_pixels_source=bgpx)
def save(im,path):
    Image.frombytes('RGB',im.size,im.tobytes()).save(path,'PNG',optimize=False)
NOTE0='Reader copies of each item are hard links to one file. Built with work/hs_build/make.py, a copy of work/t7_build/make.py (test 5 method): background flood-filled from border (max channel<=28) and replaced with uniform RGB(12,12,12); figure bbox centred on 1664x2496; half = 832x1248 Lanczos; PNG re-encoded from raw pixels, no metadata. Each figure scaled uniformly with Lanczos so outline height (y1-y0) = 2387 px; pixels outside the resized mask reset to RGB(12,12,12). The head_sweep canvas top margin is background, so it does not enter the figure bbox and does not change T packed size or position. T = head_sweep/{v}.png (DECISIONS FN). Decoys D1, D2, D4, D7 checked against test 5 pack items (packs/t5/r1) and byte copies used where not identical.'
import shutil
T5DIR=B+'packs/t5/r1/'; T5CODE=dict(D1='7bsek',D2='5rdcy',D4='xjnt6',D7='d3sps')
dec={}; dinfo={}
for k in ['D1','D2','D4','D7']:
    dec[k],dinfo[k]=build(k,src0[k])
def fbytes(p): return open(p,'rb').read()
FIRST={}  # disk is nearly full: every later reader copy of an item is a hard link to its first file (same bytes)
def save_item(k,itm,path_noext):
    ck=(k if k in T5CODE else k+'_'+CURV)
    if ck in FIRST:
        for suf in ['','_half']: os.link(FIRST[ck]+suf+'.png',path_noext+suf+'.png')
        return
    FIRST[ck]=path_noext
    if k in T5CODE:
        for suf,im in [('',itm[0]),('_half',itm[1])]:
            ref=T5DIR+T5CODE[k]+suf+'.png'
            refpx=np.asarray(Image.open(ref).convert('RGB'))
            if not np.array_equal(refpx,np.asarray(im)): raise SystemExit('decoy pixels differ '+k+suf)
            save(im,path_noext+suf+'.png')
            if fbytes(path_noext+suf+'.png')!=fbytes(ref): shutil.copyfile(ref,path_noext+suf+'.png'); DECOY_COPIED.add(k+suf)
    else:
        save(itm[0],path_noext+'.png'); save(itm[1],path_noext+'_half.png')
DECOY_COPIED=set()
summary={}
for v in VARIANTS:
  CURV=v
  tp='head_sweep/'+v+'.png'
  titm,tinfo=build('T',tp)
  items=dict(dec); items['T']=titm; info=dict(dinfo); info['T']=tinfo
  for g in [v+'a',v+'b']:
    codes=groups[g]
    for r,m in codes.items():
      d=B+f'packs/hs/{g}/{r}/'; os.makedirs(d,exist_ok=True)
      for k,c in m.items(): save_item(k,items[k],d+c)
    hc={}
    for k in src0:
      for suf in ['','_half']:
        hs={hashlib.sha256(np.asarray(Image.open(B+f'packs/hs/{g}/{r}/{codes[r][k]}{suf}.png')).tobytes()).hexdigest() for r in codes}
        hc[k+suf]=(len(hs)==1, sorted(hs)[0][:16])
    key=dict(test='hs_'+v,group=g,note=NOTE0.format(v=v),
     target_outline_height=TARGET,items=info,readers={r:{c:k for k,c in m.items()} for r,m in codes.items()},
     pixel_hash_identical_across_readers={k:x[0] for k,x in hc.items()},pixel_sha256_prefix={k:x[1] for k,x in hc.items()})
    json.dump(key,open(B+f'work/hs_{g}_key.json','w'),indent=1)
    print(g,hc,flush=True)
  summary[v]=tinfo
print('decoy byte copies:',sorted(DECOY_COPIED))
print(json.dumps(summary))
