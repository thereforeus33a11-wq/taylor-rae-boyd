# Composite the model's re-rendered jewellery back into a COPY of the canon front through tight feathered masks.
# Reads the canon + model outputs in work/; writes only under piercing_detail/model/.
import sys, json, cv2; sys.path.insert(0,__file__.rsplit('/',1)[0])
from common import *
from scipy import ndimage as ndi
from PIL import ImageDraw
S=8  # supersample factor for masks and the model image
import os
PIECES=json.load(open(os.environ.get('PIECES',M+'/tools/pieces_final.json')))

def model_at(g,tag,scale):
    """model output registered to the canon crop, at `scale` x the canon (area-downsampled from 8x)."""
    x0,y0,x1,y1=GROUPS[g]; w,h=x1-x0,y1-y0
    inp4=load(f'{W}/in_{g}.png')
    raw=Image.open(f'{W}/{tag}_{g}.png').convert('RGB')
    # registration at x4 (cached)
    cache=f'{W}/warp_{tag}_{g}.json'
    try: warp=np.array(json.load(open(cache)),np.float32)
    except Exception:
        from align import align
        _,_,warp,_=align(g,tag); json.dump(warp.tolist(),open(cache,'w'))
    big=np.asarray(raw.resize((w*S,h*S),Image.LANCZOS)).astype(np.float32)
    wS=warp.copy(); wS[:,2]*=S/UP
    big=cv2.warpAffine(big,wS,(w*S,h*S),flags=cv2.INTER_LANCZOS4|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
    if scale==S: return big
    return cv2.resize(big,(w*scale,h*scale),interpolation=cv2.INTER_AREA)

def draw_shape(dr,sh,ox,oy,sc,fill):
    k=sh[0]
    if k=='ellipse':
        cx,cy,rx,ry=sh[1:5]; dr.ellipse(((cx-rx-ox)*sc,(cy-ry-oy)*sc,(cx+rx-ox)*sc,(cy+ry-oy)*sc),fill=fill)
    elif k=='box':
        a,b,c,d=sh[1:5]; dr.rectangle(((a-ox)*sc,(b-oy)*sc,(c-ox)*sc,(d-oy)*sc),fill=fill)
    elif k=='poly':
        dr.polygon([((x-ox)*sc,(y-oy)*sc) for x,y in sh[1]],fill=fill)

def piece_mask(p,canon,mod8,scale_out):
    """soft mask (0..1) for one piece over its group crop, at scale_out x canon."""
    g=p['g']; x0,y0,x1,y1=GROUPS[g]; w,h=x1-x0,y1-y0
    roi=Image.new('L',(w*S,h*S),0); dr=ImageDraw.Draw(roi)
    for sh in p['roi']: draw_shape(dr,sh,x0,y0,S,255)
    for sh in p.get('excl',[]): draw_shape(dr,sh,x0,y0,S,0)
    roi=np.asarray(roi)>127
    if p.get('seg'):
        c8=cv2.resize(canon[y0:y1,x0:x1],(w*S,h*S),interpolation=cv2.INTER_CUBIC)
        def jew(a):
            sat=a.max(-1)-a.min(-1); L=a@np.array([.299,.587,.114],np.float32)
            return (sat<p['seg']['sat'])|(L<p['seg']['L'])
        J=(jew(c8)|jew(mod8))&roi
        J=ndi.binary_opening(J,iterations=2)
        J=ndi.binary_fill_holes(J)
        d=int(round(p['seg']['dil']*S))
        J=ndi.binary_dilation(J,structure=np.ones((3,3)),iterations=d) if d>0 else J
        m=(J&roi).astype(np.float32)
    elif p.get('diff'):
        # keep canon wherever the model left it alone (background, ear line art); take the model where it changed
        c8=cv2.resize(canon[y0:y1,x0:x1],(w*S,h*S),interpolation=cv2.INTER_CUBIC)
        mo=colour_fit(c8,mod8,roi.astype(np.float32),it=6*S)
        D=np.abs(mo-c8).max(-1)
        D=cv2.GaussianBlur(D,(0,0),0.35*S)
        J=(D>p['diff'])&roi
        J=ndi.binary_opening(J,iterations=S//2)
        J=ndi.binary_closing(J,iterations=S)
        J=ndi.binary_fill_holes(J)
        lab,n=ndi.label(J)
        if n>1:
            sz=ndi.sum(J,lab,range(1,n+1)); keep=[i+1 for i,v in enumerate(sz) if v>=0.12*sz.max()]
            J=np.isin(lab,keep)
        d=int(round(p.get('dil',0.75)*S))
        J=ndi.binary_dilation(J,structure=np.ones((3,3)),iterations=d)
        m=(J&roi).astype(np.float32)
    else:
        m=roi.astype(np.float32)
    m=cv2.GaussianBlur(m,(0,0),p.get('feather',0.5)*S)
    if p.get('excl'):   # hard exclusion after feathering, so nothing from the model bleeds into it
        ex=Image.new('L',(w*S,h*S),0); de=ImageDraw.Draw(ex)
        for sh in p['excl']: draw_shape(de,sh,x0,y0,S,255)
        m*=1-np.asarray(ex,np.float32)/255
    if scale_out!=S: m=cv2.resize(m,(w*scale_out,h*scale_out),interpolation=cv2.INTER_AREA)
    return np.clip(m,0,1)

def colour_fit(c,mo,m,it=6):
    """per-channel gain/offset model->canon fitted on a ring just outside the mask, robust."""
    ring=(ndi.binary_dilation(m>0.02,iterations=it))&~(ndi.binary_dilation(m>0.02,iterations=max(1,it//6)))
    d=np.abs(c-mo).max(-1); ring&=d<30
    if ring.sum()<30: return mo
    out=mo.copy()
    for ch in range(3):
        A=np.stack([mo[...,ch][ring],np.ones(ring.sum())],1); b=c[...,ch][ring]
        (ga,of),*_=np.linalg.lstsq(A,b,rcond=None)
        ga=float(np.clip(ga,0.85,1.15)); of=float(np.clip(of,-25,25))
        out[...,ch]=mo[...,ch]*ga+of
    return out

def build(scale=1, base=None, only=None):
    """returns (image, per-piece info). scale 1 -> canon size; scale 2 -> the head at 2x is done separately."""
    canon=load(CANON)
    img=canon.copy() if base is None else base.copy()
    info={}
    cache={}
    for p in PIECES:
        if only and p['id'] not in only: continue
        g=p['g']; x0,y0,x1,y1=GROUPS[g]; key=(g,p['tag'])
        if key not in cache: cache[key]=(model_at(g,p['tag'],S),model_at(g,p['tag'],1))
        mod8,mod1=cache[key]
        m=piece_mask(p,canon,mod8,1)
        c=canon[y0:y1,x0:x1]
        mo=colour_fit(c,mod1,m)
        if p.get('warm'):
            # the model drew these blacks slightly cool; give the dark pixels the canon stud's warm chroma (#221717)
            Lm=mo@np.array([.299,.587,.114],np.float32); sat=mo.max(-1)-mo.min(-1)
            wgt=np.clip((150-Lm)/90,0,1)*(sat<40)
            warm=np.array([7.7,-3.3,-3.3],np.float32)
            mo=Lm[...,None]+(mo-Lm[...,None])*(1-wgt[...,None])+warm*wgt[...,None]
        reg=img[y0:y1,x0:x1]
        img[y0:y1,x0:x1]=reg*(1-m[...,None])+mo*m[...,None]
        ys,xs=np.nonzero(m>0.004)
        info[p['id']]=dict(name=p['name'],tag=p['tag'],bbox=[int(x0+xs.min()),int(y0+ys.min()),int(x0+xs.max()),int(y0+ys.max())])
    return img,info

if __name__=='__main__':
    img,info=build()
    save(img,os.environ.get('OUT',M+'/front_detailed.png'))
    json.dump(info,open(M+'/work/pieces_info.json','w'),indent=1)
    print(json.dumps(info))
