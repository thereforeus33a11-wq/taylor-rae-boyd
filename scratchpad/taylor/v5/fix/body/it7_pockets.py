import sys, numpy as np
from lib import *
src, dst = sys.argv[1], sys.argv[2]
GRAIN = float(sys.argv[3]) if len(sys.argv)>3 else 0.0
MED = int(sys.argv[4]) if len(sys.argv)>4 else 1
a = load(src).astype(float); o = a.copy(); L = lum(a)
H, W = L.shape
# centrelines (traced from luminance minima)
Lout = [(633,1053),(632,1054.5),(631,1057),(630,1059.5),(629,1061),(628,1062.5),(627,1064),(626,1065),(625,1066),(624,1067),(623,1068),
        (621,1069),(618,1070),(614,1071),(609,1072),(605,1073),(600,1073.2),(595,1073.6),(590,1073.4),(586,1073),(583,1072.5),(580,1072),(578,1071.8)]
Lin  = [(645,1043.6),(645,1045),(644,1046.5),(644,1049),(643,1050.5),(643,1053),(642,1054.5),(642,1056),(641,1057.5),(640,1060),(639,1062),
        (638,1063.5),(637,1065.5),(636,1067),(635,1068.5),(634,1070),(633,1071),(632,1072),(631,1073),(630,1074),(628,1075),(627,1076),(625,1077),
        (620,1077.6),(615,1077.3),(610,1078),(600,1078),(590,1078),(587,1078.2),(584,1078.5),(578,1078.6)]
Rj   = [(913,1053),(913,1055),(914,1056.5),(915,1059),(916,1061.5),(917,1063.5),(918,1065.5),(919,1067),(920,1068.5),(921,1070),(922,1071),(923,1072),
        (924,1073),(925,1074),(926,1075),(927,1076),(928,1077),(930,1078),(932,1078.7),(935,1079),(937,1078.5),(940,1077),(943,1075.5),(946,1074),
        (949,1073),(952,1072),(955,1071),(958,1070),(961,1069),(964,1068),(967,1067),(970,1066),(973,1065),(976,1064),(979,1063),(982,1062),(985,1061),
        (988,1060),(991,1059),(994,1058.4),(997,1058.4),(1000,1058),(1003,1057),(1006,1056),(1009,1055.3),(1012,1054.8),(1016,1054.2)]
Rq   = [(946,1079.2),(950,1078.7),(953,1077.8),(956,1076.8),(959,1075.8),(962,1074.8),(965,1073.8),(968,1072.8),(971,1071.8),(974,1070.8),(977,1069.8),
        (980,1068.9),(983,1068),(986,1067),(989,1066),(992,1065.4),(995,1064.8),(998,1064),(1001,1063.2),(1004,1062.4),(1007,1061.8),(1010,1061),(1013,1060.6)]
Rj2  = [(923,1068.5),(923.5,1070),(925,1071),(926,1072),(927,1073),(928.5,1074),(930,1075),(931.5,1076),(933,1076.8),(936,1077),(939,1076.6),(941,1076)]
Rf   = [(932,1083.2),(934,1082.6),(938,1081.2),(942,1080.2),(946,1079.4)]
lines = [('Lout',Lout,2.6),('Lin',Lin,2.1),('Rj',Rj,2.6),('Rq',Rq,2.4),('Rj2',Rj2,1.7),('Rf',Rf,1.9)]

def seginfo(P, px, py):
    best = (1e9, None, None)
    for (x1,y1),(x2,y2) in zip(P[:-1],P[1:]):
        dx,dy = x2-x1, y2-y1; l2 = dx*dx+dy*dy
        t = np.clip(((px-x1)*dx+(py-y1)*dy)/l2, 0, 1)
        cx,cy = x1+t*dx, y1+t*dy
        d = np.hypot(px-cx, py-cy)
        if d < best[0]:
            n = np.array([-dy,dx])/np.sqrt(l2)
            best = (d, n, (cx,cy))
    return best

mask = np.zeros((H,W),bool); info = {}
for name,P,hw in lines:
    xs=[p[0] for p in P]; ys=[p[1] for p in P]
    for y in range(int(min(ys)-4), int(max(ys)+5)):
        for x in range(int(min(xs)-4), int(max(xs)+5)):
            d,n,c = seginfo(P, x, y)
            if d <= hw:
                # endpoint / exclusion rules
                if name=='Lout' and x < 578: continue       # silhouette ink / its AA
                if name=='Lin' and (y < 1044 or x < 578 or x > 646): continue   # never touch the waistband ink AA
                if name=='Rj' and x > 1016: continue
                if name=='Rq' and x > 1013: continue
                # notch taper weights (1 = fully removed)
                w = 1.0
                if name=='Lout' and c[1] < 1059:
                    w = np.clip((y-1054.5)/3.5 + d/hw*0.6, 0, 1)
                if name=='Rj' and c[1] < 1058 and c[0] < 916:
                    w = np.clip((y-1053.5)/3.5 + d/hw*0.6, 0, 1)
                if name=='Rf':
                    w = np.clip((x-931)/5.0, 0, 1)
                if name=='Rq' and x <= 948:
                    w = min(w, 0.5 + 0.25*(x-946))
                if w <= 0: continue
                mask[y,x] = True
                # interpolation direction: true normal, vertical near the side planes
                if (name in ('Rj','Rq') and x >= 998) or name=='Rf' or (name in ('Lout','Lin') and 584 < x <= 590): n = np.array([0.,1.])
                if name in ('Lout','Lin') and x <= 584: n = np.array([-0.22,1.])/np.hypot(0.22,1.)   # along the silhouette / rim band
                prev = info.get((x,y))
                if prev is None or w > prev[0]: info[(x,y)] = (w, n)

# gap between the two tail lines (U and Q) on image-right: fill it too (its soft dark AA would remain as a streak)
RjT = [p for p in Rj if p[0] >= 940]
for x in range(946, 1009):
    yu = np.interp(x, [p[0] for p in RjT], [p[1] for p in RjT]); yq = np.interp(x, [p[0] for p in Rq], [p[1] for p in Rq])
    for y in range(int(np.ceil(yu)), int(np.floor(yq))+1):
        if not mask[y,x]:
            mask[y,x] = True; info[(x,y)] = (1.0, np.array([0.,1.]))

def first_free(x, y, n, sgn, lmin=None):
    for k in range(1, 30):
        t = k*0.5
        qx, qy = int(round(x + sgn*t*n[0])), int(round(y + sgn*t*n[1]))
        if not mask[qy,qx]:
            t2 = t + 1.0
            q = (int(round(x + sgn*t2*n[0])), int(round(y + sgn*t2*n[1])))
            if lmin is None: return t2, q
            # image-right: background denim is L>=95 everywhere; never source from ink
            for kk in range(0, 16):
                tt = t + kk*0.5
                q = (int(round(x + sgn*tt*n[0])), int(round(y + sgn*tt*n[1])))
                if not mask[q[1],q[0]] and L[q[1],q[0]] >= lmin: return tt, q
            return None, None
    return None, None

blur = np.zeros_like(a)
import cv2
for k in range(3): blur[...,k] = cv2.blur(a[...,k], (3,3))
def srcval(q):
    x,y = q
    if not MED: return a[y,x]
    win = a[y-2:y+3, x-2:x+3].reshape(-1,3); mw = mask[y-2:y+3, x-2:x+3].reshape(-1)
    lw = L[y-2:y+3, x-2:x+3].reshape(-1)
    sel = win[~mw]
    if x > 880 and x < 990:
        sel2 = win[(~mw) & (lw >= 92)]
        if len(sel2) >= 3: sel = sel2
    return np.median(sel, axis=0) if len(sel) else a[y,x]
cnt = 0
for (x,y),(w,n) in info.items():
    lm = 92 if 880 < x < 990 else None
    t1,q1 = first_free(x,y,n,+1,lm); t2,q2 = first_free(x,y,n,-1,lm)
    if q1 is None and q2 is None: continue
    if q1 is None: f = srcval(q2); t1 = t2
    elif q2 is None: f = srcval(q1); t2 = t1
    else:
        c1 = srcval(q1); c2 = srcval(q2)
        f = (t2*c1 + t1*c2)/(t1+t2)
    if GRAIN > 0:
        # grain: high-pass residual from ~4 px beyond the mask on the nearer side
        sg = +1 if t1 <= t2 else -1; tt = (t1 if sg>0 else t2) + 3
        gx, gy = int(round(x+sg*tt*n[0])), int(round(y+sg*tt*n[1]))
        if L[gy,gx] > 70 and not mask[gy,gx]:
            f = f + GRAIN*(a[gy,gx]-blur[gy,gx])
    o[y,x] = w*f + (1-w)*a[y,x]
    cnt += 1
# smooth along the line tangent (image-right tails only) to remove streaks
TS = int(sys.argv[5]) if len(sys.argv)>5 else 6
pts = [(x,y,n) for (x,y),(w,n) in info.items() if 925 <= x <= 997 and w >= 1.0]
def bil(img, x, y):
    x0,y0 = int(np.floor(x)), int(np.floor(y)); fx,fy = x-x0, y-y0
    return (img[y0,x0]*(1-fx)*(1-fy) + img[y0,x0+1]*fx*(1-fy) + img[y0+1,x0]*(1-fx)*fy + img[y0+1,x0+1]*fx*fy)
for it in range(TS):
    cur = o.copy()
    for x,y,n in pts:
        tx,ty = n[1], -n[0]
        o[y,x] = (bil(cur,x+tx,y+ty) + 2*cur[y,x] + bil(cur,x-tx,y-ty))/4
save(o, dst)
np.save('pocket_mask.npy', mask)
ch = np.any(np.round(o)!=a, axis=2); ys,xs = np.nonzero(ch)
print('filled', cnt, 'changed', ch.sum(), 'x', xs.min(), xs.max(), 'y', ys.min(), ys.max())
