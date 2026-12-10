import sys, numpy as np
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/bulge_match/measure/tools')
from common import load, luma, front_edge, DISP
A=load(DISP+'clothed_hisleft.png'); B=load(DISP+'clothed_hisright.png',mirror=True)
S=np.zeros_like(B); S[:,:-5]=B[:,5:]
LA,LS=luma(A),luma(S)
fa=front_edge(A,1150,1320); fs=front_edge(S,1150,1320)
for y in range(1170,1316,3):
    print(y, round(fa[y],1), round(fs[y],1), round(fs[y]-fa[y],1),
      ' A row', ' '.join('%3d'%v for v in LA[y,int(fa[y])-4:int(fa[y])+8]),
      ' | S row', ' '.join('%3d'%v for v in LS[y,int(fs[y])-4:int(fs[y])+8]))
# background
for y0 in (1180,1240,1290):
    print('bg rows',y0, 'A', np.round(np.median(A[y0:y0+20,620:650].reshape(-1,3),0),1), 'S', np.round(np.median(S[y0:y0+20,620:650].reshape(-1,3),0),1),
          'A std',round(LA[y0:y0+20,620:650].std(),2),'S std',round(LS[y0:y0+20,620:650].std(),2))
for (y0,y1,x0,x1) in [(1150,1185,686,715),(1160,1180,700,740),(1300,1330,686,700),(1250,1300,690,700)]:
    print('denim',y0,y1,x0,x1,'A',np.median(A[y0:y1,x0:x1].reshape(-1,3),0),'S',np.median(S[y0:y1,x0:x1].reshape(-1,3),0))
