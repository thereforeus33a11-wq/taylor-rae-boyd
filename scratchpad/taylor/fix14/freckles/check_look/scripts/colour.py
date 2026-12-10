import sys, os, pickle, numpy as np, cv2
FR="/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/freckles"
sys.path.insert(0, FR); sys.path.insert(0, FR)
import freckles14 as F
import calibrate as C
U="/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/"
def lab(rgb):
    a=np.array(rgb,np.float32).reshape(-1,1,3)/255.
    return cv2.cvtColor(a,cv2.COLOR_RGB2Lab).reshape(-1,3)
def summarize(tag, dots):
    if not dots: print(tag,'none'); return
    core=np.array([d['core'] for d in dots]); bg=np.array([d['bg'] for d in dots])
    Lc,Lb=lab(core),lab(bg)
    dL=Lc[:,0]-Lb[:,0]; Cc=np.hypot(Lc[:,1],Lc[:,2]); Cb=np.hypot(Lb[:,1],Lb[:,2])
    hc=np.degrees(np.arctan2(Lc[:,2],Lc[:,1])); hb=np.degrees(np.arctan2(Lb[:,2],Lb[:,1]))
    con=np.array([d['contrast'] for d in dots]); dd=np.array([d['d'] for d in dots])
    q=lambda v:'%.1f/%.1f/%.1f'%tuple(np.percentile(v,[25,50,75]))
    medc=np.median(core,0); medb=np.median(bg,0)
    print(f"{tag:28s} n={len(dots):4d} dL*={q(dL)} chroma core/bg={np.median(Cc):.1f}/{np.median(Cb):.1f} hue core/bg={np.median(hc):.0f}/{np.median(hb):.0f} contrast={q(con)} d={q(dd)} core#%02X%02X%02X bg#%02X%02X%02X"%(tuple(int(x) for x in medc)+tuple(int(x) for x in medb)))
# comic at turnaround scale
for nm in ['dbcb_L','dbcb_R']:
    f,sk,pale,tanp,excl=C.AREAS[nm]
    img=F.load_rgb(U+f); s=C.SCALES[sk]
    H,W=img.shape[:2]; im2=cv2.resize(img,(round(W*s),round(H*s)),interpolation=cv2.INTER_AREA)
    sc=lambda P:[(x*s,y*s) for x,y in P]
    sh=im2.shape[:2]
    ex=np.zeros(sh,bool)
    for e in excl: ex|=F.poly_mask(sh,sc(e))
    pm=F.poly_mask(sh,sc(pale))&~ex; tm=F.poly_mask(sh,sc(tanp))&~ex
    summarize('comic '+nm+' pale @1x', F.detect_dots(im2,pm,min_contrast=8,max_d=6))
    summarize('comic '+nm+' tan @1x', F.detect_dots(im2,tm,min_contrast=8,max_d=6))
    summarize('comic '+nm+' pale native', F.detect_dots(img,F.poly_mask((H,W),pale)&~F.poly_mask((H,W),excl[0]),min_contrast=8,max_d=9))
# renders
for v in ['back','herleft','herright']:
    R=pickle.load(open(FR+f"/check_look/run/{v}.pkl","rb"))
    imc=F.load_rgb(FR+f"/demo/{v}_clothed.png"); imb=F.load_rgb(FR+f"/demo/{v}_bare.png")
    sh=imc.shape[:2]
    for an,a in R['view']['areas'].items():
        if a['kind']!='butt': continue
        cres=F.poly_mask(sh,a['crescent'])&R['vis_clothed']
        before=F.detect_dots(R['clean_clothed'],cres,8,6)
        det=F.detect_dots(imc,cres,8,6)
        p0=np.array([[d['x'],d['y']] for d in before]).reshape(-1,2)
        det=[d for d in det if len(p0)==0 or np.min(np.hypot(p0[:,0]-d['x'],p0[:,1]-d['y']))>2]
        pale=[d for d in det if R['tan'][int(d['y']),int(d['x'])]<0.5]
        tan=[d for d in det if R['tan'][int(d['y']),int(d['x'])]>=0.5]
        summarize(f'{v} {an} clothed pale',pale); summarize(f'{v} {an} clothed tan',tan)
        sup=F.poly_mask(sh,a['support'])&R['vis_bare']
        det=F.detect_dots(imb,sup,8,6)
        summarize(f'{v} {an} bare all',det)
# face
fr=F.load_rgb("/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix13/front/clothed_v13.png")
m=np.zeros(fr.shape[:2],bool); m[285:330,735:800]=True; m[280:330,830:905]=True
summarize('face canon', F.detect_dots(fr,m,8,6))
