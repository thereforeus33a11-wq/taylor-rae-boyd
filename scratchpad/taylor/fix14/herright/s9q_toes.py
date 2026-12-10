# s9q: bare feet line junctions left by s9a (bare foot = clothed foot minus the flip-flop):
#  - near big toe: its top outline (x 972-997) was the edge against the far flip-flop's dark sole in the clothed
#    image; with the sole gone only a faint 1 px grey line was left (ghost line, no outline). Its tip had a hook
#    where the sole stroke ended past the toe's front line (doubled blob + protruding tick). Redrawn as one stroke
#    from the instep stroke over the toe top, round the tip, into the toe's underside.
#  - far big toe tip: the front outline broke for 4 rows (skin square poking into the background). Redrawn.
#  - far foot top contour: a nub and a stair step where the clothed line met the s9a instep stroke (x 930-939).
import sys; sys.path.insert(0,'tools')
from lib14 import *
from segdraw import segdraw
C=load('w/s9p_C.png'); B=load('w/s9p_B.png')
near=[(958,2332.6),(961,2333.6),(964,2334.5),(967,2335.6),(970,2336.6),(973,2337.6),(976,2338.4),(979,2339.0),(982,2339.4),
      (985,2339.6),(988,2339.8),(991,2340.1),(994,2340.8),(996.6,2342.1),(998.4,2344.0),(999.3,2346.4),(999.5,2349.0),
      (999.0,2351.4),(997.8,2353.5),(996.2,2355.4),(994.6,2357.2),(993.0,2358.9),(991.0,2360.2),(988.6,2361.0),
      (986.6,2362.0),(984.8,2363.6),(983.0,2365.3)]
B2=segdraw(B,near,[2.7,2.7,2.6,2.6,2.6,2.7,2.9,3.0],outside_pt=(985,2330),
           clean={'f':[0,0.5,0.62,0.68,0.9,0.96,1],'v':[0.6,0.6,0.9,3.4,3.4,1.2,1.2]},
           inner_off={'f':[0,0.62,0.68,0.9,0.96,1],'v':[1.4,1.4,3.8,3.8,1.4,1.4]},
           fade=4.0,verbose=[(996.6,2342.1),(999.4,2349),(998,2353.5),(994.6,2357.2),(991,2360.2),(986.6,2362)])
far_tip=[(1006.0,2292.8),(1007.4,2293.6),(1008.7,2294.9),(1009.8,2296.5),(1010.8,2298.4),(1011.5,2300.4),(1011.9,2302.5),
         (1011.9,2304.6),(1011.6,2306.6),(1011.0,2308.5),(1010.0,2310.2),(1008.8,2311.7),(1007.2,2313.1),(1005.3,2314.3),
         (1003.0,2315.3)]
B2=segdraw(B2,far_tip,2.5,outside_pt=(1020,2303),clean=1.6,fade=3.0,verbose=True)
from lib13 import _g1d
from linemeas import centre_width
L=lum(B2)
xs=np.arange(909,958,3); cy=np.array([centre_width(L[2240:2290,x],2240)[0] for x in xs])
ok=~((xs>=930)&(xs<=939)); cyf=np.polyval(np.polyfit(xs[ok],cy[ok],3),xs)
print('far top measured',np.round(cy,2)); print('far top fit     ',np.round(cyf,2))
far_top=[(float(x),float(y)) for x,y in zip(xs,cyf)]
B2=segdraw(B2,far_top,[2.8,2.8,2.7,2.6,2.5],outside_pt=(935,2255),clean=1.4,fade=5.0,verbose=True)
save(B2,'w/s9q_B.png'); save(C,'w/s9q_C.png')
up=lambda I,x0,y0,x1,y1:cv2.resize(I[y0:y1,x0:x1],None,fx=8,fy=8,interpolation=cv2.INTER_NEAREST)
r1=np.concatenate([up(B,950,2326,1012,2368),up(B2,950,2326,1012,2368)],1)
r2=np.concatenate([up(B,905,2250,967,2292),up(B2,905,2250,967,2292)],1)
r3=np.concatenate([up(B,988,2284,1020,2318),up(B2,988,2284,1020,2318)],1)
save(r1,'v/t94a.png'); save(r2,'v/t94b.png'); save(r3,'v/t94c.png')
