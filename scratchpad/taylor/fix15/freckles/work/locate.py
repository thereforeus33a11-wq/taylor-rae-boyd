import cv2, numpy as np, sys
U='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
def g(f): return cv2.cvtColor(cv2.imread(U+f,cv2.IMREAD_COLOR),cv2.COLOR_BGR2GRAY)
pages={'p1':g('9a2d88df-image.jpg'),'p3':g('f0e82b9e-image.png')}
for cf in ['dbcb6747-image.png','3401617f-image.png','eb06e4b5-image.png','54c7567f-image.png','e7c77282-image.png','de98bf99-image.png']:
    c=g(cf); best=None
    for pn,P in pages.items():
        ds=0.25; Ps=cv2.resize(P,None,fx=ds,fy=ds,interpolation=cv2.INTER_AREA)
        for s in np.arange(0.8,3.0,0.02):  # page px per closeup px
            T=cv2.resize(c,None,fx=s*ds,fy=s*ds,interpolation=cv2.INTER_AREA)
            if T.shape[0]>=Ps.shape[0] or T.shape[1]>=Ps.shape[1]: continue
            r=cv2.matchTemplate(Ps,T,cv2.TM_CCOEFF_NORMED); _,mv,_,ml=cv2.minMaxLoc(r)
            if best is None or mv>best[0]: best=(mv,pn,s,ml[0]/ds,ml[1]/ds)
    print(cf,'score %.3f page %s scale(page/closeup) %.3f at (%.0f,%.0f)'%best)
