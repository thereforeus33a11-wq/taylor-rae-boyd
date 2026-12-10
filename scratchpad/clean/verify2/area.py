import numpy as np, cv2
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
f=cv2.imread(S+'/new_body/detail/mouth/final_E2_MB.png',0).astype(np.float32)
m2=cv2.imread(S+'/clean/master_2x/final_E2_MB_2x.png',0).astype(np.float32)
d=cv2.resize(m2,(1936,2903),interpolation=cv2.INTER_AREA)
up=cv2.resize(f,(3872,5806),interpolation=cv2.INTER_LINEAR)
# (name, box1x, threshold, sense) sense +1: object brighter than surroundings
items=[('navel ring+balls (dark on skin)',(900,1055,990,1165),150,-1),
('cuffL studs/spikes (bright on black)',(300,1140,470,1265),75,1),
('cuffR studs/spikes',(1440,1150,1575,1265),75,1),
('choker studs/spikes',(860,485,1060,530),55,1),
('brow stud (dark on skin)',(1020,265,1060,295),200,-1),
('nose stud (dark on skin)',(905,375,955,420),150,-1),
('earR hoop (bright on dark)',(1045,405,1075,450),90,1),
('earL hoop',(835,405,875,465),90,1),
('buckle (dark on belt? bright edges)',(900,1165,995,1205),60,1),
('fangs (white)',(895,420,1010,465),215,1)]
for n,(x0,y0,x1,y1),t,s in items:
    a=f[y0:y1,x0:x1]; b=d[y0:y1,x0:x1]; c=m2[2*y0:2*y1,2*x0:2*x1]; u=up[2*y0:2*y1,2*x0:2*x1]
    A=((a-t)*s>0).sum(); B=((b-t)*s>0).sum(); C=((c-t)*s>0).sum()/4; U=((u-t)*s>0).sum()/4
    print(f'{n:40s} orig1x {A:6d} up2x {U:8.0f} master2x {C:8.0f} ({(C/U-1)*100:+.1f}%)  down {B:6d} ({(B/A-1)*100:+.1f}%)')
print('--- cuff studs, local boxes')
for n,(x0,y0,x1,y1),t in [('cuffL round stud',(364,1193,398,1226),85),('cuffL lower cone',(398,1220,426,1254),85),('cuffL upper cone',(322,1165,360,1198),85),
  ('cuffR stud1',(1525,1188,1548,1212),85),('cuffR stud2',(1482,1217,1506,1241),85),('choker center stud',(945,498,968,520),45)]:
    a=f[y0:y1,x0:x1]; c=m2[2*y0:2*y1,2*x0:2*x1]; u=up[2*y0:2*y1,2*x0:2*x1]
    U=(u>t).sum()/4; C=(c>t).sum()/4
    print(f'{n:22s} orig {(a>t).sum():5d} up {U:7.0f} master {C:7.0f} ({(C/U-1)*100:+.1f}%)')
