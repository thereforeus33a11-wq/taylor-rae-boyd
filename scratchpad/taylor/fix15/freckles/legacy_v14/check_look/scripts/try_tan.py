import sys, pickle, numpy as np, cv2
FR="/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/freckles"
sys.path.insert(0, FR); import freckles14 as F
sys.path.insert(0, FR+"/check_look/scripts")
R=pickle.load(open(FR+"/check_look/run/back.pkl","rb"))
def lab(rgb):
    a=np.array(rgb,np.float32).reshape(-1,1,3)/255.
    return cv2.cvtColor(a,cv2.COLOR_RGB2Lab).reshape(-1,3)
def measure(imc, tag):
    sh=imc.shape[:2]; out=[]
    for an in ['butt_herleft','butt_herright']:
        a=R['view']['areas'][an]
        cres=F.poly_mask(sh,a['crescent'])&R['vis_clothed']
        sup=F.poly_mask(sh,a['support'])&R['vis_clothed']
        det0=F.detect_dots(R['clean_clothed'],sup,8,6); p0=np.array([[d['x'],d['y']] for d in det0]).reshape(-1,2)
        det=F.detect_dots(imc,sup,8,6)
        det=[d for d in det if len(p0)==0 or np.min(np.hypot(p0[:,0]-d['x'],p0[:,1]-d['y']))>2]
        for side in ['pale','tan']:
            dd=[d for d in det if (R['tan'][int(d['y']),int(d['x'])]>=0.5)==(side=='tan')]
            c=lab([d['core'] for d in dd]); b=lab([d['bg'] for d in dd])
            out.append(f"{an[5:]} {side}: n{len(dd)} dL* {np.median(c[:,0]-b[:,0]):.1f} con {np.median([d['contrast'] for d in dd]):.1f}")
    print(tag,' | '.join(out))
base=F.load_rgb(FR+"/demo/back_clothed.png")
measure(base,'current')
variants={'A tan0.75':dict(tan_strength=0.75),
          'B tan0.75 typ-lighter':dict(tan_strength=0.75, mult_typ=[0.83,0.775,0.74], mult_dark=[0.74,0.66,0.61])}
crops=[base[1060:1180,590:820]]
for k,ch in variants.items():
    old={kk:F.CAL[kk] for kk in ch}
    F.CAL.update(ch)
    pr=F.apply_pair(R['clean_clothed'],R['clean_bare'],R['allD'],masks={'vis_bare':R['vis_bare'],'vis_clothed':R['vis_clothed'],'tan':R['tan'],'lines_bare':R['lines_bare'],'lines_clothed':R['lines_clothed']})
    F.CAL.update(old)
    measure(pr['clothed'],k)
    crops.append(pr['clothed'][1060:1180,590:820])
    F.save_rgb(pr['bare'][930:1260,540:1120],FR+f"/check_look/try_{k.split()[0]}_bare_1x.png")
U="/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/"
img=F.load_rgb(U+"dbcb6747-image.png"); s=0.621
im2=cv2.resize(img,(round(img.shape[1]*s),round(img.shape[0]*s)),interpolation=cv2.INTER_AREA)
crops=[im2[int(105*s):int(105*s)+120, int(230*s):int(230*s)+230]]+crops
k=3
row=[]
for c in crops: row+= [cv2.resize(c,(c.shape[1]*k,c.shape[0]*k),interpolation=cv2.INTER_CUBIC), np.full((120*k,8,3),255,np.uint8)]
F.save_rgb(np.concatenate(row[:4],1),FR+"/check_look/try_tan_3x_a.png")
F.save_rgb(np.concatenate(row[4:],1),FR+"/check_look/try_tan_3x_b.png")
