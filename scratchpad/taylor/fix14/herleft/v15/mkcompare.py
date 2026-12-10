"""compare images: v13 vs v14 per view (whole body + detail crops), and the flipped side-by-side of both views"""
from common import *
F13=FX+'../fix13/'
def lab(img,txt):
    t=np.full((26,img.shape[1],3),255,np.uint8); cv2.putText(t,txt,(4,18),cv2.FONT_HERSHEY_SIMPLEX,0.55,(0,0,0),1,cv2.LINE_AA)
    return np.concatenate([t,img],0)
def row(ims,gap=6):
    h=max(i.shape[0] for i in ims); out=[]
    for i in ims:
        p=np.full((h,i.shape[1],3),255,np.uint8); p[:i.shape[0]]=i; out+= [p,np.full((h,gap,3),255,np.uint8)]
    return np.concatenate(out[:-1],1)
def col(ims,gap=8):
    w=max(i.shape[1] for i in ims); out=[]
    for i in ims:
        p=np.full((i.shape[0],w,3),255,np.uint8); p[:,:i.shape[1]]=i; out+=[p,np.full((gap,w,3),255,np.uint8)]
    return np.concatenate(out[:-1],0)
def crop(img,b,s):
    x0,y0,x1,y1=b; c=img[y0:y1,x0:x1].astype(np.uint8)
    return cv2.resize(c,None,fx=s,fy=s,interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_NEAREST)
def view(v,mirror_boxes=False):
    c13=load(F13+v+'/clothed_v13.png'); b13=load(F13+v+'/bare_v13.png')
    c14=load(FX+v+'/clothed_v14.png'); b14=load(FX+v+'/bare_v14.png')
    if v=='herleft': B=(600,0,1150,2430)
    else: B=(1663-1150,0,1663-600,2430)
    whole=row([lab(crop(c13,B,0.5),'clothed v13'),lab(crop(c14,B,0.5),'clothed v14'),lab(crop(b13,B,0.5),'bare v13'),lab(crop(b14,B,0.5),'bare v14')])
    save(whole,FX+v+'/compare_v13_v14.png')
    # details (master coords; mirrored for her-right)
    D={'head':(640,60,1000,460),'chest':(620,430,980,700),'navel_mons':(640,820,800,1220),'butt_hand':(800,930,1120,1320),'knee':(740,1580,900,1800),'feet':(640,2250,1000,2410)}
    rows=[]
    for k,(x0,y0,x1,y1) in D.items():
        if v=='herright': x0,x1=1663-x1,1663-x0
        bb=(x0,y0,x1,y1); s=1 if (x1-x0)>300 else 2
        rows.append(lab(row([crop(c13,bb,s),crop(c14,bb,s),crop(b13,bb,s),crop(b14,bb,s)]),f'{k} {bb} x{s}: clothed v13 | clothed v14 | bare v13 | bare v14'))
    save(col(rows),FX+v+'/compare_v13_v14_details.png')
def sidebyside():
    for k in ('clothed','bare'):
        hl=load(FX+'herleft/%s_v14.png'%k); hr=mir(load(FX+'herright/%s_v14.png'%k))
        B=(600,0,1150,2430)
        a=crop(hl,B,0.5); b=crop(hr,B,0.5)
        # difference overlay: where the two differ (side-specific parts + freckle dots)
        d=(np.abs(hl.astype(int)-hr.astype(int)).max(-1)>24)
        ov=hl.copy().astype(np.float32); ov[d]=ov[d]*0.3+np.array([255,0,255])*0.7
        c=crop(ov,B,0.5)
        yield k,row([lab(a,f'her-left {k} v14'),lab(b,f'her-right {k} v14 (flipped)'),lab(c,'differences (magenta)')])
if __name__=='__main__':
    view('herleft'); view('herright')
    parts=[im for k,im in sidebyside()]
    sb=row(parts,gap=20)
    save(sb,FX+'herleft/compare_sides_flipped_v14.png'); save(sb,FX+'herright/compare_sides_flipped_v14.png')
    # 1x detail of flipped side-by-side at the key shared elements
    rows=[]
    for k in ('clothed','bare'):
        hl=load(FX+'herleft/%s_v14.png'%k); hr=mir(load(FX+'herright/%s_v14.png'%k))
        for nm,bb in {'chest':(620,430,980,700),'butt':(800,930,1120,1320),'feet':(640,2250,1000,2410)}.items():
            rows.append(lab(row([crop(hl,bb,1),crop(hr,bb,1)]),f'{k} {nm} {bb}: her-left | her-right flipped'))
    d=col(rows)
    save(d,FX+'herleft/compare_sides_flipped_details_v14.png'); save(d,FX+'herright/compare_sides_flipped_details_v14.png')
