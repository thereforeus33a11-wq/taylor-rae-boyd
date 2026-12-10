import numpy as np, cv2
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
f=cv2.imread(S+'/new_body/detail/mouth/final_E2_MB.png').astype(np.float32)
m2=cv2.imread(S+'/clean/master_2x/final_E2_MB_2x.png')
d=cv2.resize(m2,(1936,2903),interpolation=cv2.INTER_AREA).astype(np.float32)
# figure mask: where detail exists
g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY)
best=None
for s in [0.3,0.5,0.7,0.9,1.1,1.3]:
    r=cv2.GaussianBlur(d,(0,0),s); e=np.abs(r-f).max(2)
    print(s, e.mean().round(3), np.percentile(e,99.9).round(1))
